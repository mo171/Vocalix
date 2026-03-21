import re
from src.lib.logger import get_logger

logger = get_logger(__name__)

FILLER_WORDS = {
    "um", "uh", "er", "ah", "like", "you know",
    "basically", "literally", "actually", "so", "right",
}


async def score_fluency(
    audio_url: str,
    duration_ms: int | None,
    transcript: str | None,
) -> float:
    """
    Score fluency based on:
    - Speech rate (words per minute)     : 40%
    - Filler word frequency              : 35%
    - Estimated pause ratio              : 25%

    Returns score 0–100.
    """
    if not transcript or not duration_ms or duration_ms == 0:
        return 50.0

    duration_seconds = duration_ms / 1000
    words = transcript.strip().split()
    word_count = len(words)

    # ── Speech rate ──
    wpm = (word_count / duration_seconds) * 60
    # Ideal range: 120–160 WPM
    rate_score = _score_speech_rate(wpm)

    # ── Filler words ──
    filler_count = _count_fillers(transcript)
    filler_ratio = filler_count / max(word_count, 1)
    filler_score = max(0.0, 100.0 - (filler_ratio * 300))  # penalize heavily

    # ── Pause estimation (proxy via short word bursts) ──
    # Real pause detection needs audio analysis — here we approximate
    # from transcript density and duration
    expected_duration = (word_count / 130) * 60   # expected at 130 WPM
    actual_duration = duration_seconds
    pause_ratio = max(0, (actual_duration - expected_duration) / actual_duration)
    pause_score = max(0.0, 100.0 - (pause_ratio * 150))

    # ── Weighted composite ──
    composite = (
        rate_score   * 0.40
        + filler_score * 0.35
        + pause_score  * 0.25
    )
    composite = round(min(max(composite, 0.0), 100.0), 2)

    logger.info(
        "Fluency scored",
        extra={
            "wpm": round(wpm, 1),
            "filler_count": filler_count,
            "rate_score": round(rate_score, 2),
            "filler_score": round(filler_score, 2),
            "pause_score": round(pause_score, 2),
            "composite": composite,
        },
    )
    return composite


def _score_speech_rate(wpm: float) -> float:
    """
    Penalise too slow (< 80) or too fast (> 180).
    Peak score at 120–160 WPM.
    """
    if 120 <= wpm <= 160:
        return 100.0
    elif 80 <= wpm < 120:
        return 60.0 + ((wpm - 80) / 40) * 40
    elif 160 < wpm <= 200:
        return 100.0 - ((wpm - 160) / 40) * 40
    elif wpm < 80:
        return max(0.0, (wpm / 80) * 60)
    else:
        return max(0.0, 60.0 - ((wpm - 200) / 50) * 60)


def _count_fillers(transcript: str) -> int:
    text = transcript.lower()
    count = 0
    for filler in FILLER_WORDS:
        count += len(re.findall(r'\b' + re.escape(filler) + r'\b', text))
    return count


def extract_fluency_signals(transcript: str) -> dict:
    """
    Returns granular fluency signals for turn_scores storage.
    Called by scoring_agent during live sessions.
    """
    words = transcript.strip().split()
    filler_count = _count_fillers(transcript)
    found_fillers = [
        w for w in words if w.lower() in FILLER_WORDS
    ]
    return {
        "word_count": len(words),
        "filler_word_count": filler_count,
        "filler_words": list(set(found_fillers)),
    }