import math


def _normalize_word(word: str) -> str:
    return "".join(ch.lower() for ch in (word or "") if ch.isalnum())


def _normalized_tokens_from_sentence(sentence: str) -> list[str]:
    return [_normalize_word(token) for token in (sentence or "").split() if _normalize_word(token)]


def _normalized_tokens_from_alignments(alignments: list[dict]) -> list[str]:
    tokens: list[str] = []
    for item in alignments or []:
        token = _normalize_word(str(item.get("word", "")))
        if token:
            tokens.append(token)
    return tokens


def assess_asr_reliability(
    target_sentence: str,
    alignments: list[dict],
    minimum_ratio: float = 0.60,
    minimum_expected_words: int = 3,
) -> dict:
    """
    Determines if ASR output is sufficient for reliable scoring.
    """
    expected_tokens = _normalized_tokens_from_sentence(target_sentence)
    asr_tokens = _normalized_tokens_from_alignments(alignments)

    expected_count = len(expected_tokens)
    asr_count = len(asr_tokens)

    if expected_count == 0:
        return {
            "reliable": False,
            "reason": "empty_reference",
            "expected_word_count": 0,
            "asr_word_count": asr_count,
            "coverage_ratio": 0.0,
            "minimum_required_words": 0,
        }

    coverage_ratio = asr_count / max(expected_count, 1)

    if expected_count < minimum_expected_words:
        minimum_required_words = 1
        reliable = asr_count >= minimum_required_words
    else:
        minimum_required_words = max(1, math.ceil(expected_count * minimum_ratio))
        reliable = asr_count >= minimum_required_words

    reason = None if reliable else "too_few_asr_words"
    return {
        "reliable": reliable,
        "reason": reason,
        "expected_word_count": expected_count,
        "asr_word_count": asr_count,
        "coverage_ratio": round(coverage_ratio, 3),
        "minimum_required_words": minimum_required_words,
    }


def should_retry_after_scoring(
    word_scores: list[dict],
    expected_word_count: int,
    asr_word_count: int,
) -> bool:
    """
    Retry when scoring has no reliable matches and ASR coverage is still weak.
    """
    if expected_word_count < 3:
        return False

    matched_words = sum(1 for item in word_scores or [] if item.get("status") == "correct")
    minimum_words_for_confident_alignment = max(1, math.ceil(expected_word_count * 0.8))
    return matched_words == 0 and asr_word_count < minimum_words_for_confident_alignment
