from src.services.scoring.pronunciation import (
    _normalize_confidence,
    _score_pronunciation_heuristic,
    _transcript_quality_component,
)


def test_normalize_confidence_default_and_percent_input():
    assert round(_normalize_confidence(None), 2) == 0.68
    assert 0.35 <= _normalize_confidence(90.0) <= 0.98


def test_transcript_quality_empty_is_lower():
    assert _transcript_quality_component("") < _transcript_quality_component("I am speaking clearly today")


def test_heuristic_uses_word_scores_when_available():
    score = _score_pronunciation_heuristic(
        transcript="I am speaking clearly today",
        word_scores=[{"score": 80.0}, {"score": 70.0}, {"score": 75.0}],
        transcript_confidence=0.88,
    )
    assert 0.0 <= score <= 100.0
    assert score > 60.0
