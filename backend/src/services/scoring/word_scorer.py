"""
Per-word pronunciation scoring for AudioWorkbench.

Default strategy:
- pip-only deterministic heuristics from ASR output
- optional legacy acoustic scorer behind feature flag
"""

from difflib import SequenceMatcher
import shutil

import numpy as np

from src.lib.audio import download_audio_to_wav
from src.lib.logger import get_logger
from src.services.scoring.backend_selector import (
    LEGACY_ACOUSTIC_BACKEND,
    get_pronunciation_backend,
    should_use_legacy_acoustic,
)

logger = get_logger(__name__)

CORRECT_THRESHOLD = 75.0
PARTIAL_THRESHOLD = 50.0


def score_words_from_transcript(
    target_sentence: str,
    transcript: str,
    alignments: list[dict],
) -> list[dict]:
    """
    Backward-compatible transcript-only scoring.
    """
    return _score_words_heuristic(
        target_sentence=target_sentence,
        transcript=transcript,
        alignments=alignments,
    )


async def score_words(
    audio_url: str,
    alignments: list[dict],
    target_sentence: str,
    transcript: str,
) -> list[dict]:
    """
    Score each target word using configurable backend.

    Returns:
    [
        {
            "word": str,
            "score": float,
            "status": "correct"|"incorrect"|"partial",
            "start_ms": int,
            "end_ms": int,
            "phonemes": str | None,
        }
    ]
    """
    backend = get_pronunciation_backend()

    if backend == LEGACY_ACOUSTIC_BACKEND and should_use_legacy_acoustic():
        try:
            scored = await _score_words_legacy_acoustic(audio_url=audio_url, alignments=alignments)
            logger.info("Word scoring complete (legacy acoustic)", extra={"word_count": len(scored)})
            return scored
        except Exception as exc:
            logger.warning(
                "Legacy acoustic word scoring failed, using heuristic",
                extra={"error": str(exc), "backend": backend},
            )

    scored = _score_words_heuristic(
        target_sentence=target_sentence,
        transcript=transcript,
        alignments=alignments,
    )
    logger.info("Word scoring complete (heuristic)", extra={"word_count": len(scored), "backend": "heuristic_cloud"})
    return scored


async def _score_words_legacy_acoustic(
    audio_url: str,
    alignments: list[dict],
) -> list[dict]:
    """
    Previous wav2vec confidence-based segment scorer.
    """
    import torch
    import torchaudio

    if not alignments:
        return []

    tmp_dir = None

    try:
        waveform, sample_rate, tmp_dir = await download_audio_to_wav(audio_url)

        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform = resampler(waveform)

        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        waveform_np = waveform.squeeze().numpy()
        total_duration = len(waveform_np) / 16000

        from src.services.scoring.pronunciation import _get_wav2vec

        model, processor = _get_wav2vec()

        input_values = processor(
            waveform_np,
            sampling_rate=16000,
            return_tensors="pt",
        ).input_values

        with torch.no_grad():
            logits = model(input_values).logits

        probs = torch.softmax(logits, dim=-1)

        scored_words = []
        for alignment in alignments:
            word_score = _score_word_segment(
                probs=probs,
                start_ms=alignment.get("start_ms", 0),
                end_ms=alignment.get("end_ms", 500),
                total_duration_sec=total_duration,
            )

            phonemes_list = alignment.get("phonemes", [])
            phoneme_str = " ".join(f"/{p}/" for p in phonemes_list) if phonemes_list else None

            scored_words.append(
                {
                    "word": alignment.get("word", ""),
                    "score": round(word_score, 2),
                    "status": _get_status(word_score),
                    "start_ms": alignment.get("start_ms"),
                    "end_ms": alignment.get("end_ms"),
                    "phonemes": phoneme_str,
                }
            )

        return scored_words

    finally:
        if tmp_dir:
            shutil.rmtree(tmp_dir, ignore_errors=True)


def _score_words_heuristic(
    target_sentence: str,
    transcript: str,
    alignments: list[dict],
) -> list[dict]:
    target_words = target_sentence.strip().split()
    heard_words = [a.get("word", "") for a in (alignments or [])]

    scored_words = []
    for index, target_word in enumerate(target_words):
        heard_word = heard_words[index] if index < len(heard_words) else ""
        timing = alignments[index] if index < len(alignments) else {}

        expected = _normalize_word(target_word)
        actual = _normalize_word(heard_word)

        similarity = SequenceMatcher(None, expected, actual).ratio() if expected else 0.0
        similarity_score = similarity * 100.0

        confidence = timing.get("confidence")
        confidence_score = _confidence_to_score(confidence)

        start_ms = int(timing.get("start_ms", index * 500))
        end_ms = int(timing.get("end_ms", (index + 1) * 500))
        duration_score = _duration_sanity_score(start_ms=start_ms, end_ms=end_ms)

        # Blend lexical match, ASR confidence, and timing sanity.
        score = (similarity_score * 0.55) + (confidence_score * 0.35) + (duration_score * 0.10)

        scored_words.append(
            {
                "word": target_word,
                "score": round(float(np.clip(score, 0.0, 100.0)), 2),
                "status": _get_status(score),
                "start_ms": start_ms,
                "end_ms": end_ms,
                "phonemes": None,
            }
        )

    logger.info(
        "Heuristic word scoring complete",
        extra={
            "word_count": len(scored_words),
            "transcript_length": len(transcript or ""),
            "matched_words": sum(1 for item in scored_words if item["status"] == "correct"),
        },
    )
    return scored_words


def _score_word_segment(
    probs,
    start_ms: int,
    end_ms: int,
    total_duration_sec: float,
) -> float:
    total_steps = probs.shape[1]
    start_ratio = (start_ms / 1000) / max(total_duration_sec, 0.001)
    end_ratio = (end_ms / 1000) / max(total_duration_sec, 0.001)

    start_step = max(0, int(start_ratio * total_steps))
    end_step = min(total_steps, int(end_ratio * total_steps))

    if start_step >= end_step:
        end_step = min(total_steps, start_step + 1)

    segment_probs = probs[0, start_step:end_step, :]
    max_probs = segment_probs.max(dim=-1).values
    mean_conf = float(max_probs.mean().item()) if segment_probs.shape[0] else 0.5

    score = ((mean_conf - 0.3) / 0.65) * 100
    return float(np.clip(score, 0.0, 100.0))


def _confidence_to_score(confidence: float | None) -> float:
    if confidence is None:
        return 68.0
    try:
        value = float(confidence)
    except (TypeError, ValueError):
        return 68.0

    if value > 1.0:
        value /= 100.0

    value = float(np.clip(value, 0.35, 0.99))
    return ((value - 0.35) / 0.64) * 100.0


def _duration_sanity_score(start_ms: int, end_ms: int) -> float:
    duration = max(1, end_ms - start_ms)

    if 90 <= duration <= 800:
        return 90.0
    if duration < 90:
        return max(20.0, 90.0 - ((90 - duration) * 0.8))
    return max(20.0, 90.0 - ((duration - 800) * 0.12))


def _get_status(score: float) -> str:
    if score >= CORRECT_THRESHOLD:
        return "correct"
    if score >= PARTIAL_THRESHOLD:
        return "partial"
    return "incorrect"


def _normalize_word(word: str) -> str:
    return "".join(ch.lower() for ch in (word or "") if ch.isalnum())


def compute_overall_score(word_scores: list[dict]) -> float:
    """
    Weighted overall score:
    - Correct words: full weight
    - Partial words: 0.6 weight
    - Incorrect words: 0 weight
    """
    if not word_scores:
        return 0.0

    total = len(word_scores)
    correct = sum(1 for word in word_scores if word["status"] == "correct")
    partial = sum(1 for word in word_scores if word["status"] == "partial")

    weighted = correct + (partial * 0.6)
    return round((weighted / total) * 100, 2)


def extract_weak_phonemes(
    word_scores: list[dict],
    max_items: int = 10,
) -> list[str]:
    """
    Derive weak phonemes from low-scoring words using CMUdict via pronouncing.
    """
    try:
        import pronouncing
    except Exception as exc:
        logger.warning("pronouncing package unavailable for weak phoneme extraction", extra={"error": str(exc)})
        return []

    weak_phonemes: list[str] = []
    for item in word_scores:
        try:
            score = float(item.get("score", 0.0))
        except (TypeError, ValueError):
            continue

        if score >= 60.0:
            continue

        phones_list = pronouncing.phones_for_word(str(item.get("word", "")).lower())
        if not phones_list:
            continue

        phones = phones_list[0].split()
        if not phones:
            continue

        weak_phonemes.append(" ".join(f"/{phone}/" for phone in phones[:4]))
        if len(weak_phonemes) >= max_items:
            break

    # Preserve order while deduplicating.
    return list(dict.fromkeys(weak_phonemes))
