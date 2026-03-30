from difflib import SequenceMatcher
import os
import re
import shutil
import time

import numpy as np

from src.lib.audio import download_audio_to_wav_numpy
from src.lib.logger import get_logger

logger = get_logger(__name__)

CORRECT_THRESHOLD = 75.0
PARTIAL_THRESHOLD = 50.0
LOW_CONFIDENCE_THRESHOLD = 0.35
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
        try:
            from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        except Exception as exc:
            raise RuntimeError(
                "Wav2Vec dependencies missing. Install: pip install -r requirements.txt -r requirements-acoustic.txt"
            ) from exc

        model_name = get_acoustic_model_name()
        logger.info("Loading workbench acoustic model", extra={"acoustic_model": model_name})
        _acoustic_processor = Wav2Vec2Processor.from_pretrained(model_name)
        _acoustic_model = Wav2Vec2ForCTC.from_pretrained(model_name)
        _acoustic_model.eval()
    return _acoustic_model, _acoustic_processor


def warmup_acoustic_backend() -> dict:
    started = time.perf_counter()
    try:
        _get_acoustic_model()
        return {
            "ready": True,
            "acoustic_model": get_acoustic_model_name(),
            "load_ms": int((time.perf_counter() - started) * 1000),
        }
    except Exception as exc:
        logger.warning(
            "Workbench acoustic warmup failed",
            extra={"error": str(exc), "acoustic_model": get_acoustic_model_name()},
        )
        return {
            "ready": False,
            "acoustic_model": get_acoustic_model_name(),
            "error": str(exc),
            "load_ms": int((time.perf_counter() - started) * 1000),
        }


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

    cleaned: list[str] = []
    for phone in phones[0].split():
        stripped = _strip_stress(phone)
        if stripped:
            cleaned.append(stripped)
    return cleaned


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


def _token_similarity_ratio(expected_word: str, heard_word: str) -> float:
    expected = _normalize_word(expected_word)
    heard = _normalize_word(heard_word)
    if not expected or not heard:
        return 0.0
    return SequenceMatcher(None, expected, heard).ratio()


def _align_target_to_heard_indices(target_words: list[str], heard_words: list[str]) -> list[int | None]:
    """
    Needleman-Wunsch style alignment from expected token order to ASR token order.
    """
    n = len(target_words)
    m = len(heard_words)
    if n == 0:
        return []
    if m == 0:
        return [None] * n

    target_tokens = [_normalize_word(word) for word in target_words]
    heard_tokens = [_normalize_word(word) for word in heard_words]

    gap_penalty = -0.30
    dp = [[0.0 for _ in range(m + 1)] for _ in range(n + 1)]
    move = [["" for _ in range(m + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] + gap_penalty
        move[i][0] = "up"
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] + gap_penalty
        move[0][j] = "left"

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sim = _token_similarity_ratio(target_tokens[i - 1], heard_tokens[j - 1]) - 0.40
            diag = dp[i - 1][j - 1] + sim
            up = dp[i - 1][j] + gap_penalty
            left = dp[i][j - 1] + gap_penalty

            best = diag
            choice = "diag"
            if up > best:
                best = up
                choice = "up"
            if left > best:
                best = left
                choice = "left"
            dp[i][j] = best
            move[i][j] = choice

    mapping: list[int | None] = [None] * n
    i = n
    j = m
    while i > 0 or j > 0:
        choice = move[i][j] if i >= 0 and j >= 0 else ""
        if i > 0 and j > 0 and choice == "diag":
            mapping[i - 1] = j - 1
            i -= 1
            j -= 1
        elif i > 0 and (choice == "up" or j == 0):
            mapping[i - 1] = None
            i -= 1
        else:
            j = max(0, j - 1)

    return mapping


def _duration_quality_score(start_ms: int, end_ms: int) -> float:
    duration = max(1, end_ms - start_ms)
    if 90 <= duration <= 900:
        return 88.0
    if duration < 90:
        return max(20.0, 88.0 - ((90 - duration) * 0.70))
    return max(20.0, 88.0 - ((duration - 900) * 0.10))


def _decode_segment_word(
    segment_waveform: np.ndarray,
    expected_word: str,
    model,
    processor,
) -> tuple[str, float, str]:
    import torch

    if segment_waveform.size == 0:
        return "", 0.0, ""

    input_values = processor(
        segment_waveform,
        sampling_rate=16000,
        return_tensors="pt",
    ).input_values

    with torch.no_grad():
        logits = model(input_values).logits

    predicted_ids = torch.argmax(logits, dim=-1)
    predicted_text = processor.batch_decode(predicted_ids)[0].strip().lower()
    tokens = [_normalize_word(token) for token in predicted_text.split() if _normalize_word(token)]
    expected_norm = _normalize_word(expected_word)

    if not tokens:
        predicted_word = ""
    elif len(tokens) == 1 or not expected_norm:
        predicted_word = tokens[0]
    else:
        predicted_word = max(tokens, key=lambda token: _token_similarity_ratio(expected_norm, token))

    probs = torch.softmax(logits, dim=-1)
    conf = float(probs.max(dim=-1).values.mean().item())
    return predicted_word, conf, predicted_text


async def score_words_acoustic(
    audio_url: str,
    alignments: list[dict],
    target_sentence: str,
) -> list[dict]:
    """
    True acoustic scoring pipeline:
    audio segment -> acoustic decode -> phoneme comparison -> per-word score.
    """
    if not alignments:
        raise RuntimeError("No alignments available for acoustic scoring")

    target_words = target_sentence.strip().split()
    if not target_words:
        return []

    stage_start = time.perf_counter()
    waveform_np, sample_rate, tmp_dir = await download_audio_to_wav_numpy(audio_url, target_sample_rate=16000)
    try:
        if sample_rate != 16000:
            raise RuntimeError(f"Expected 16kHz audio for acoustic scorer, got {sample_rate}Hz")

        max_len = waveform_np.shape[0]
        heard_words = [str(item.get("word", "")) for item in (alignments or [])]
        target_to_heard = _align_target_to_heard_indices(target_words, heard_words)

        model, processor = _get_acoustic_model()
        scored: list[dict] = []
        low_confidence_count = 0
        unmapped_count = 0

        for index, target_word in enumerate(target_words):
            heard_index = target_to_heard[index] if index < len(target_to_heard) else None
            timing = alignments[heard_index] if heard_index is not None and heard_index < len(alignments) else {}
            heard_word_from_asr = heard_words[heard_index] if heard_index is not None and heard_index < len(heard_words) else ""

            start_ms = int(timing.get("start_ms", index * 500))
            end_ms = int(timing.get("end_ms", (index + 1) * 500))

            start_sample = max(0, int((start_ms / 1000.0) * 16000))
            end_sample = min(max_len, int((end_ms / 1000.0) * 16000))
            if end_sample <= start_sample:
                end_sample = min(max_len, start_sample + int(0.2 * 16000))

            segment = waveform_np[start_sample:end_sample]
            if heard_index is None:
                heard_word, acoustic_conf, _ = "", 0.0, ""
                unmapped_count += 1
            else:
                heard_word, acoustic_conf, _ = _decode_segment_word(
                    segment_waveform=segment,
                    expected_word=target_word,
                    model=model,
                    processor=processor,
                )

            expected_phones = _word_to_phones(target_word)
            actual_phones = _word_to_phones(heard_word or heard_word_from_asr)

            phoneme_component = _score_from_phoneme_similarity(expected_phones, actual_phones, acoustic_conf)
            token_component = _token_similarity_ratio(target_word, heard_word or heard_word_from_asr) * 100.0
            duration_component = _duration_quality_score(start_ms=start_ms, end_ms=end_ms)

            score = (phoneme_component * 0.60) + (token_component * 0.30) + (duration_component * 0.10)
            if heard_index is None:
                score = min(score, 25.0)
            if acoustic_conf < LOW_CONFIDENCE_THRESHOLD:
                low_confidence_count += 1
                if token_component < 60.0:
                    score = min(score, 48.0)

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
                "unmapped_count": unmapped_count,
                "low_confidence_count": low_confidence_count,
                "duration_ms": int((time.perf_counter() - stage_start) * 1000),
            },
        )
        return scored
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
