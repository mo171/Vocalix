from src.services.scoring.asr_reliability import assess_asr_reliability, should_retry_after_scoring


def test_asr_reliability_marks_too_short_transcript_unreliable():
    result = assess_asr_reliability(
        target_sentence="I want to improve my speaking skills today",
        alignments=[{"word": "improve"}, {"word": "today"}],
    )
    assert result["reliable"] is False
    assert result["reason"] == "too_few_asr_words"


def test_asr_reliability_accepts_reasonable_coverage():
    result = assess_asr_reliability(
        target_sentence="I want to improve my speaking skills today",
        alignments=[
            {"word": "i"},
            {"word": "want"},
            {"word": "improve"},
            {"word": "speaking"},
            {"word": "today"},
        ],
    )
    assert result["reliable"] is True


def test_retry_after_scoring_when_no_matches_and_low_coverage():
    retry = should_retry_after_scoring(
        word_scores=[{"status": "incorrect"} for _ in range(6)],
        expected_word_count=6,
        asr_word_count=2,
    )
    assert retry is True


def test_no_retry_when_alignment_coverage_is_strong():
    retry = should_retry_after_scoring(
        word_scores=[{"status": "incorrect"} for _ in range(6)],
        expected_word_count=6,
        asr_word_count=6,
    )
    assert retry is False
