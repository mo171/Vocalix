from src.services.scoring.word_scorer import (
    _confidence_to_score,
    _duration_sanity_score,
    extract_weak_phonemes,
    score_words_from_transcript,
)


def test_confidence_to_score_defaults_and_bounds():
    assert round(_confidence_to_score(None), 2) == 68.0
    assert 0.0 <= _confidence_to_score(0.35) <= 1.0
    assert _confidence_to_score(0.99) > 90.0


def test_duration_sanity_score_penalizes_extremes():
    assert _duration_sanity_score(0, 250) > _duration_sanity_score(0, 40)
    assert _duration_sanity_score(0, 250) > _duration_sanity_score(0, 1500)


def test_transcript_scoring_is_deterministic():
    alignments = [
        {"word": "hello", "start_ms": 0, "end_ms": 300, "confidence": 0.92},
        {"word": "world", "start_ms": 320, "end_ms": 620, "confidence": 0.9},
    ]
    first = score_words_from_transcript("hello world", "hello world", alignments)
    second = score_words_from_transcript("hello world", "hello world", alignments)

    assert first == second
    assert len(first) == 2
    assert all(0.0 <= item["score"] <= 100.0 for item in first)


def test_transcript_scoring_uses_sequence_alignment_for_missing_tokens():
    alignments = [
        {"word": "i", "start_ms": 0, "end_ms": 200, "confidence": 0.95},
        {"word": "green", "start_ms": 250, "end_ms": 520, "confidence": 0.91},
        {"word": "apple", "start_ms": 540, "end_ms": 800, "confidence": 0.9},
    ]
    scored = score_words_from_transcript("i like green apple", "i green apple", alignments)

    assert len(scored) == 4
    by_word = {item["word"]: item for item in scored}
    assert by_word["i"]["status"] == "correct"
    assert by_word["green"]["status"] in {"correct", "partial"}
    assert by_word["apple"]["status"] in {"correct", "partial"}
    assert by_word["like"]["status"] in {"incorrect", "partial"}


def test_transcript_scoring_fuzzy_match_handles_small_spelling_variation():
    alignments = [
        {"word": "colour", "start_ms": 0, "end_ms": 300, "confidence": 0.9},
    ]
    scored = score_words_from_transcript("color", "colour", alignments)

    assert len(scored) == 1
    assert scored[0]["status"] in {"correct", "partial"}


def test_extract_weak_phonemes_handles_missing_words():
    word_scores = [{"word": "zzzzzz", "score": 20.0, "status": "incorrect"}]
    result = extract_weak_phonemes(word_scores)
    assert isinstance(result, list)
