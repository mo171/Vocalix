from difflib import SequenceMatcher
import os
import re
import shutil

import numpy as np

from src.lib.audio import download_audio_to_wav
from src.lib.logger import get_logger

logger = get_logger(__name__)

CORRECT_THRESHOLD = 75.0
PARTIAL_THRESHOLD = 50.0
_acoustic_model = None
_acoustic_processor = None


def get_acoustic_model_name() -> str:
    return (
        (os.environ.get("WORKBENCH_ACOUSTIC_MODEL") or "").strip()
        or (os.environ.get("WAV2VEC_MODEL") or "").strip()
        or "facebook/wav2vec2-base-960h"
    )


def _get_acoustic_model():
    global _acoustic_model, _acoustic_processor
    if _acoustic_model is None or _acoustic_processor is None:
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

        model_name = get_acoustic_model_name()
        logger.info("Loading workbench acoustic model", extra={"acoustic_model": model_name})
        _acoustic_processor = Wav2Vec2Processor.from_pretrained(model_name)
        _acoustic_model = Wav2Vec2ForCTC.from_pretrained(model_name)
        _acoustic_model.eval()
    return _acoustic_model, _acoustic_processor


def _normalize_word(word: str) -> str:
    return "".join(ch.lower() for ch in (word or "") if ch.isalnum())


def _strip_stress(phone: str) -> str:
    return re.sub(r"\d+$", "", phone or "").strip().upper()


def _word_to_phones(word: str) -> list[str]:
    try:
        import pronouncing
    except Exception:
        return []

    normalized = _normalize_word(word)
    if not normalized:
        return []

    phones = pronouncing.phones_for_word(normalized)
    if not phones:
        return []

    return [_strip_stress(p) for p in phones[0].split() if _strip_stress(p)]


def _get_status(score: float) -> str:
    if score >= CORRECT_THRESHOLD:
        return "correct"
    if score >= PARTIAL_THRESHOLD:
        return "partial"
    return "incorrect"


def _score_from_phoneme_similarity(expected: list[str], actual: list[str], acoustic_conf: float) -> float:
    if expected and actual:
        ratio = SequenceMatcher(None, " ".join(expected), " ".join(actual)).ratio()
        phoneme_score = ratio * 100.0
    else:
        phoneme_score = 35.0

    conf_score = float(np.clip(acoustic_conf, 0.0, 1.0)) * 100.0
    return float(np.clip((phoneme_score * 0.75) + (conf_score * 0.25), 0.0, 100.0))


def _decode_segment_word(
    segment_waveform: np.ndarray,
    model,
    processor,
) -> tuple[str, float]:
    import torch

    if segment_waveform.size == 0:
        return "", 0.0

    input_values = processor(
        segment_waveform,
        sampling_rate=16000,
        return_tensors="pt",
    ).input_values

    with torch.no_grad():
        logits = model(input_values).logits

    predicted_ids = torch.argmax(logits, dim=-1)
    predicted_text = processor.batch_decode(predicted_ids)[0].strip().lower()
    predicted_word = _normalize_word(predicted_text.split()[0] if predicted_text.split() else "")

    probs = torch.softmax(logits, dim=-1)
    conf = float(probs.max(dim=-1).values.mean().item())
    return predicted_word, conf


async def score_words_acoustic(
    audio_url: str,
    alignments: list[dict],
    target_sentence: str,
) -> list[dict]:
    """
    True acoustic scoring pipeline:
    audio segment -> acoustic decode -> phoneme comparison -> per-word score.
    """
    import torchaudio

    if not alignments:
        raise RuntimeError("No alignments available for acoustic scoring")

    target_words = target_sentence.strip().split()
    if not target_words:
        return []

    waveform, sample_rate, tmp_dir = await download_audio_to_wav(audio_url)
    try:
        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform = resampler(waveform)

        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        waveform_np = waveform.squeeze().numpy()
        max_len = waveform_np.shape[0]

        model, processor = _get_acoustic_model()
        scored: list[dict] = []

        for index, target_word in enumerate(target_words):
            timing = alignments[index] if index < len(alignments) else {}
            start_ms = int(timing.get("start_ms", index * 500))
            end_ms = int(timing.get("end_ms", (index + 1) * 500))

            start_sample = max(0, int((start_ms / 1000.0) * 16000))
            end_sample = min(max_len, int((end_ms / 1000.0) * 16000))
            if end_sample <= start_sample:
                end_sample = min(max_len, start_sample + int(0.2 * 16000))

            segment = waveform_np[start_sample:end_sample]
            heard_word, acoustic_conf = _decode_segment_word(segment, model, processor)

            expected_phones = _word_to_phones(target_word)
            actual_phones = _word_to_phones(heard_word)
            score = _score_from_phoneme_similarity(expected_phones, actual_phones, acoustic_conf)

            phoneme_display = " ".join(f"/{p}/" for p in expected_phones[:6]) if expected_phones else None

            scored.append(
                {
                    "word": target_word,
                    "score": round(score, 2),
                    "status": _get_status(score),
                    "start_ms": start_ms,
                    "end_ms": end_ms,
                    "phonemes": phoneme_display,
                }
            )

        logger.info(
            "Acoustic word scoring complete",
            extra={
                "word_count": len(scored),
                "alignment_source": "word_timestamps",
                "acoustic_model": get_acoustic_model_name(),
            },
        )
        return scored
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
