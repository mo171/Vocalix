"""
Per-word pronunciation scoring for AudioWorkbench.

Strategy:
- Run Wav2Vec2 on the full audio
- Get logit confidence per time segment
- Map confidence to word score using MFA alignment timestamps
- Flag words below threshold as incorrect
"""

import torch
import torchaudio
import httpx
import tempfile
import os
import numpy as np
from src.lib.logger import get_logger

logger = get_logger(__name__)

# Thresholds
CORRECT_THRESHOLD   = 75.0
PARTIAL_THRESHOLD   = 50.0


async def score_words(
    audio_url: str,
    alignments: list[dict],
) -> list[dict]:
    """
    Score each word in the alignment using Wav2Vec2 confidence.

    alignments: [{"word": str, "start_ms": int, "end_ms": int, "phonemes": list}]

    Returns:
    [
        {
            "word":       str,
            "score":      float,
            "status":     "correct"|"incorrect"|"partial",
            "start_ms":   int,
            "end_ms":     int,
            "phonemes":   str,
        }
    ]
    """
    if not alignments:
        return []

    import torchaudio

    # Download audio
    async with httpx.AsyncClient() as client:
        response = await client.get(audio_url, timeout=30.0)
        response.raise_for_status()
        audio_bytes = response.content

    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        waveform, sample_rate = torchaudio.load(tmp_path)

        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform  = resampler(waveform)

        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        waveform_np    = waveform.squeeze().numpy()
        total_duration = len(waveform_np) / 16000  # seconds

        from src.services.scoring.pronunciation import _get_wav2vec
        model, processor = _get_wav2vec()

        input_values = processor(
            waveform_np,
            sampling_rate=16000,
            return_tensors="pt",
        ).input_values

        with torch.no_grad():
            logits = model(input_values).logits

        probs = torch.softmax(logits, dim=-1)  # (1, time_steps, vocab)

        scored_words = []
        for alignment in alignments:
            word_score = _score_word_segment(
                probs=probs,
                waveform_length=len(waveform_np),
                start_ms=alignment.get("start_ms", 0),
                end_ms=alignment.get("end_ms", 500),
                total_duration_sec=total_duration,
            )

            phonemes_list = alignment.get("phonemes", [])
            phoneme_str   = " ".join(f"/{p}/" for p in phonemes_list) if phonemes_list else None

            status = _get_status(word_score)

            scored_words.append({
                "word":     alignment["word"],
                "score":    round(word_score, 2),
                "status":   status,
                "start_ms": alignment.get("start_ms"),
                "end_ms":   alignment.get("end_ms"),
                "phonemes": phoneme_str,
            })

        logger.info(
            "Word scoring complete",
            extra={"word_count": len(scored_words)},
        )
        return scored_words

    finally:
        os.unlink(tmp_path)


def _score_word_segment(
    probs: torch.Tensor,
    waveform_length: int,
    start_ms: int,
    end_ms: int,
    total_duration_sec: float,
) -> float:
    """
    Extract mean max-probability for a word's time segment.
    Maps logit confidence → 0-100 score.
    """
    total_steps  = probs.shape[1]
    start_ratio  = (start_ms / 1000) / total_duration_sec
    end_ratio    = (end_ms / 1000) / total_duration_sec

    start_step = max(0, int(start_ratio * total_steps))
    end_step   = min(total_steps, int(end_ratio * total_steps))

    if start_step >= end_step:
        end_step = start_step + 1

    segment_probs = probs[0, start_step:end_step, :]  # (steps, vocab)
    max_probs     = segment_probs.max(dim=-1).values   # (steps,)
    mean_conf     = float(max_probs.mean().item())

    # Scale: Wav2Vec2 confidence is typically 0.3-0.95 for good speech
    # Map 0.3 → 30, 0.95 → 100
    score = ((mean_conf - 0.3) / 0.65) * 100
    return float(np.clip(score, 0.0, 100.0))


def _get_status(score: float) -> str:
    if score >= CORRECT_THRESHOLD:
        return "correct"
    elif score >= PARTIAL_THRESHOLD:
        return "partial"
    return "incorrect"


def compute_overall_score(word_scores: list[dict]) -> float:
    """
    Weighted overall score:
    - Correct words:   full weight
    - Partial words:   0.6 weight
    - Incorrect words: 0 weight
    """
    if not word_scores:
        return 0.0

    total   = len(word_scores)
    correct = sum(1 for w in word_scores if w["status"] == "correct")
    partial = sum(1 for w in word_scores if w["status"] == "partial")

    weighted = correct + (partial * 0.6)
    return round((weighted / total) * 100, 2)