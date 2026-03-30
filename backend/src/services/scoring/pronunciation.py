import os
import shutil
from difflib import SequenceMatcher

import numpy as np

from src.lib.audio import download_audio_to_wav
from src.lib.logger import get_logger
from src.services.scoring.backend_selector import (
    HEURISTIC_CLOUD_BACKEND,
    LEGACY_ACOUSTIC_BACKEND,
    get_pronunciation_backend,
    should_use_legacy_acoustic,
)

logger = get_logger(__name__)

_wav2vec_model = None
_wav2vec_processor = None


def _get_wav2vec():
    global _wav2vec_model, _wav2vec_processor
    if _wav2vec_model is None:
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

        model_name = os.environ.get("WAV2VEC_MODEL", "facebook/wav2vec2-base-960h")
        logger.info("Loading Wav2Vec2 model", extra={"model": model_name})
        _wav2vec_processor = Wav2Vec2Processor.from_pretrained(model_name)
        _wav2vec_model = Wav2Vec2ForCTC.from_pretrained(model_name)
        _wav2vec_model.eval()
        logger.info("Wav2Vec2 model loaded")

    return _wav2vec_model, _wav2vec_processor


async def score_pronunciation(
    audio_url: str,
    transcript: str | None = None,
    word_scores: list[dict] | None = None,
    transcript_confidence: float | None = None,
) -> float:
    """
    Score pronunciation with backend strategy:
    - default: pip-only heuristic scoring
    - optional: legacy acoustic Wav2Vec2 scoring
    """
    backend = get_pronunciation_backend()

    if backend == LEGACY_ACOUSTIC_BACKEND and should_use_legacy_acoustic():
        try:
            score = await _score_pronunciation_legacy(audio_url=audio_url, transcript=transcript)
            logger.info("Pronunciation scored (legacy acoustic)", extra={"score": score, "backend": backend})
            return score
        except Exception as exc:
            logger.warning(
                "Legacy acoustic pronunciation failed, falling back to heuristic",
                extra={"error": str(exc), "backend": backend},
            )

    score = _score_pronunciation_heuristic(
        transcript=transcript,
        word_scores=word_scores or [],
        transcript_confidence=transcript_confidence,
    )
    logger.info("Pronunciation scored (heuristic)", extra={"score": score, "backend": HEURISTIC_CLOUD_BACKEND})
    return score


async def _score_pronunciation_legacy(
    audio_url: str,
    transcript: str | None = None,
) -> float:
    import torch
    import torchaudio

    tmp_dir = None

    try:
        model, processor = _get_wav2vec()

        waveform, sample_rate, tmp_dir = await download_audio_to_wav(audio_url)
        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform = resampler(waveform)

        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)

        input_values = processor(
            waveform.squeeze().numpy(),
            sampling_rate=16000,
            return_tensors="pt",
        ).input_values

        with torch.no_grad():
            logits = model(input_values).logits

        predicted_ids = torch.argmax(logits, dim=-1)
        predicted_text = processor.batch_decode(predicted_ids)[0].lower().strip()

        if transcript:
            score = _compute_similarity(predicted_text, transcript.lower().strip())
        else:
            probs = torch.softmax(logits, dim=-1)
            score = float(probs.max(dim=-1).values.mean().item()) * 100

        return round(float(np.clip(score, 0.0, 100.0)), 2)

    finally:
        if tmp_dir:
            shutil.rmtree(tmp_dir, ignore_errors=True)


def _score_pronunciation_heuristic(
    transcript: str | None,
    word_scores: list[dict],
    transcript_confidence: float | None,
) -> float:
    """
    Deterministic scoring based on transcript quality and optional word-level scores.
    """
    word_component = _aggregate_word_scores(word_scores)
    confidence_component = _normalize_confidence(transcript_confidence) * 100.0
    transcript_component = _transcript_quality_component(transcript)

    if word_component is not None:
        final = (word_component * 0.70) + (confidence_component * 0.20) + (transcript_component * 0.10)
    else:
        final = (confidence_component * 0.65) + (transcript_component * 0.35)

    return round(float(np.clip(final, 0.0, 100.0)), 2)


def _aggregate_word_scores(word_scores: list[dict]) -> float | None:
    if not word_scores:
        return None

    values: list[float] = []
    for item in word_scores:
        try:
            values.append(float(item.get("score", 0.0)))
        except (TypeError, ValueError):
            continue

    if not values:
        return None

    return float(np.mean(values))


def _normalize_confidence(confidence: float | None) -> float:
    if confidence is None:
        return 0.68

    try:
        value = float(confidence)
    except (TypeError, ValueError):
        return 0.68

    if value > 1.0:
        value /= 100.0

    return float(np.clip(value, 0.35, 0.98))


def _transcript_quality_component(transcript: str | None) -> float:
    """
    Lightweight quality proxy from transcript signal only.
    """
    text = (transcript or "").strip()
    if not text:
        return 45.0

    tokens = [tok for tok in text.split() if tok.strip()]
    token_count = len(tokens)
    unique_ratio = (len({tok.lower() for tok in tokens}) / token_count) if token_count else 0.0
    alpha_ratio = sum(ch.isalpha() for ch in text) / max(len(text), 1)

    score = (
        min(token_count / 12.0, 1.0) * 40.0
        + np.clip(unique_ratio, 0.2, 1.0) * 35.0
        + np.clip(alpha_ratio, 0.3, 1.0) * 25.0
    )
    return float(np.clip(score, 0.0, 100.0))


def _compute_similarity(predicted: str, reference: str) -> float:
    """
    Lexical similarity proxy between decoded and reference transcript.
    """
    pred_norm = _normalize_text(predicted)
    ref_norm = _normalize_text(reference)
    if not ref_norm:
        return 50.0

    ratio = SequenceMatcher(None, pred_norm, ref_norm).ratio()
    return ratio * 100.0


def _normalize_text(text: str) -> str:
    tokens = []
    for token in text.split():
        clean = "".join(ch.lower() for ch in token if ch.isalnum())
        if clean:
            tokens.append(clean)
    return " ".join(tokens)
