"""
Per-word pronunciation scoring for AudioWorkbench.

Default strategy:
- pip-only deterministic heuristics from ASR output
- optional legacy acoustic scorer behind feature flag
"""

from difflib import SequenceMatcher
import re
import shutil

import numpy as np
try:
    from rapidfuzz import fuzz
except Exception:
    fuzz = None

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
FUZZY_MATCH_THRESHOLD = 0.70
_logged_pronouncing_unavailable = False
_logged_cmudict_unavailable = False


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
    heard_words = [str(a.get("word", "")) for a in (alignments or [])]
    target_tokens = [_normalize_word(word) for word in target_words]
    heard_tokens = [_normalize_word(word) for word in heard_words]
    token_mapping = _align_expected_to_heard(target_tokens, heard_tokens)

    scored_words = []
    matched_words = 0
    for index, target_word in enumerate(target_words):
        heard_index = token_mapping[index] if index < len(token_mapping) else None
        heard_word = heard_words[heard_index] if heard_index is not None and heard_index < len(heard_words) else ""
        timing = alignments[heard_index] if heard_index is not None and heard_index < len(alignments) else {}

        expected = target_tokens[index]
        actual = heard_tokens[heard_index] if heard_index is not None and heard_index < len(heard_tokens) else ""

        similarity = _token_similarity_ratio(expected, actual) if expected else 0.0
        similarity_score = similarity * 100.0

        if heard_index is None:
            confidence_score = 25.0
        else:
            confidence = timing.get("confidence")
            confidence_score = _confidence_to_score(confidence)

        start_ms = int(timing.get("start_ms", index * 500))
        end_ms = int(timing.get("end_ms", (index + 1) * 500))
        duration_score = _duration_sanity_score(start_ms=start_ms, end_ms=end_ms) if heard_index is not None else 20.0

        # Blend lexical match, ASR confidence, and timing sanity.
        score = (similarity_score * 0.55) + (confidence_score * 0.35) + (duration_score * 0.10)
        if similarity >= FUZZY_MATCH_THRESHOLD:
            matched_words += 1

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
            "matched_words": matched_words,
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


def _token_similarity_ratio(expected: str, actual: str) -> float:
    if not expected or not actual:
        return 0.0
    if fuzz is not None:
        try:
            return float(fuzz.ratio(expected, actual)) / 100.0
        except Exception:
            pass
    return SequenceMatcher(None, expected, actual).ratio()


def _align_expected_to_heard(expected_tokens: list[str], heard_tokens: list[str]) -> list[int | None]:
    """
    Align expected words to ASR words with sequence alignment.
    Returns one mapping index per expected token (or None when missing).
    """
    n = len(expected_tokens)
    m = len(heard_tokens)
    if n == 0:
        return []
    if m == 0:
        return [None] * n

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
            # Center match scores around zero so weak matches can be skipped.
            sim = _token_similarity_ratio(expected_tokens[i - 1], heard_tokens[j - 1]) - 0.40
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


def _strip_stress(phone: str) -> str:
    return re.sub(r"\d+$", "", phone or "").strip().upper()


def _lookup_word_phones(word: str) -> list[str]:
    """
    Resolve dictionary phonemes for a word using pip-friendly libs.
    Tries `pronouncing` first, then `cmudict` as fallback.
    """
    global _logged_pronouncing_unavailable, _logged_cmudict_unavailable

    normalized = _normalize_word(word)
    if not normalized:
        return []

    try:
        import pronouncing

        phones_list = pronouncing.phones_for_word(normalized)
        if phones_list:
            cleaned: list[str] = []
            for phone in phones_list[0].split():
                stripped = _strip_stress(phone)
                if stripped:
                    cleaned.append(stripped)
            return cleaned
    except Exception as exc:
        if not _logged_pronouncing_unavailable:
            logger.warning(
                "pronouncing unavailable for phoneme lookup; trying cmudict fallback",
                extra={"error": str(exc)},
            )
            _logged_pronouncing_unavailable = True

    try:
        import cmudict

        entries = cmudict.dict()
        phones_list = entries.get(normalized) or []
        if phones_list:
            cleaned: list[str] = []
            for phone in phones_list[0]:
                stripped = _strip_stress(phone)
                if stripped:
                    cleaned.append(stripped)
            return cleaned
    except Exception as exc:
        if not _logged_cmudict_unavailable:
            logger.warning(
                "cmudict unavailable for phoneme lookup",
                extra={"error": str(exc)},
            )
            _logged_cmudict_unavailable = True

    return []


def _phoneme_similarity(expected_phones: list[str], heard_phones: list[str]) -> float | None:
    if not expected_phones or not heard_phones:
        return None
    return SequenceMatcher(None, " ".join(expected_phones), " ".join(heard_phones)).ratio()


def _format_phoneme_display(phones: list[str], max_items: int = 6) -> str | None:
    if not phones:
        return None
    return " ".join(f"/{phone}/" for phone in phones[:max_items])


def apply_pronunciation_dictionary_flags(
    word_scores: list[dict],
    alignments: list[dict],
) -> list[dict]:
    """
    Enforce pronunciation mismatch flags using lexical+phoneme comparisons.

    This runs after primary scoring and ensures mispronounced substitutions
    are surfaced as `partial` / `incorrect` in Workbench.
    """
    if not word_scores:
        return []

    heard_words = [str(item.get("word", "")) for item in (alignments or [])]
    expected_words = [str(item.get("word", "")) for item in word_scores]
    expected_tokens = [_normalize_word(word) for word in expected_words]
    heard_tokens = [_normalize_word(word) for word in heard_words]
    token_mapping = _align_expected_to_heard(expected_tokens, heard_tokens)
    updated_scores: list[dict] = []
    mismatch_count = 0

    for index, item in enumerate(word_scores):
        updated = dict(item)
        expected_word = str(updated.get("word", ""))
        mapped_idx = token_mapping[index] if index < len(token_mapping) else None
        heard_word = str(updated.get("heard_word", "")).strip()
        if not heard_word:
            heard_word = heard_words[mapped_idx] if mapped_idx is not None and mapped_idx < len(heard_words) else expected_word

        expected_norm = _normalize_word(expected_word)
        heard_norm = _normalize_word(heard_word)
        lexical_ratio = _token_similarity_ratio(expected_norm, heard_norm)

        expected_phones = _lookup_word_phones(expected_word)
        heard_phones = _lookup_word_phones(heard_word)
        phone_ratio = _phoneme_similarity(expected_phones, heard_phones)

        if expected_phones and not updated.get("phonemes"):
            updated["phonemes"] = _format_phoneme_display(expected_phones)

        severity: str | None = None
        if expected_norm and expected_norm != heard_norm:
            if not heard_norm:
                severity = "incorrect"
            elif phone_ratio is not None:
                if phone_ratio < 0.75 or lexical_ratio < 0.72:
                    severity = "incorrect"
                elif phone_ratio < 0.90 or lexical_ratio < 0.92:
                    severity = "partial"
            else:
                if lexical_ratio < 0.75:
                    severity = "incorrect"
                elif lexical_ratio < 0.95:
                    severity = "partial"

        if severity is not None:
            mismatch_count += 1
            try:
                base_score = float(updated.get("score", 0.0))
            except (TypeError, ValueError):
                base_score = 0.0

            if severity == "incorrect":
                updated["status"] = "incorrect"
                updated["score"] = round(min(base_score, 49.0), 2)
            else:
                updated["status"] = "partial"
                updated["score"] = round(min(base_score, 74.0), 2)

        updated_scores.append(updated)

    if mismatch_count:
        logger.info(
            "Pronunciation dictionary mismatch flags applied",
            extra={"mismatch_count": mismatch_count, "word_count": len(updated_scores)},
        )

    return updated_scores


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
    Derive weak phonemes from low-scoring words using pronouncing/cmudict.
    """
    weak_phonemes: list[str] = []
    for item in word_scores:
        try:
            score = float(item.get("score", 0.0))
        except (TypeError, ValueError):
            continue

        if score >= 60.0 and item.get("status") not in {"incorrect", "partial"}:
            continue

        phones = _lookup_word_phones(str(item.get("word", "")))
        if not phones:
            continue

        weak_phonemes.append(" ".join(f"/{phone}/" for phone in phones[:4]))
        if len(weak_phonemes) >= max_items:
            break

    # Preserve order while deduplicating.
    return list(dict.fromkeys(weak_phonemes))
