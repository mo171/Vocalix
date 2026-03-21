import time
from src.services.scoring.pronunciation import score_pronunciation
from src.services.scoring.fluency import score_fluency, extract_fluency_signals
from src.services.scoring.grammar import score_grammar
from src.services.scoring.vocabulary import score_vocabulary
from src.models.turn import TurnScoreResult
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def run_score_turn(
    turn_id: str,
    session_id: str,
    transcript: str,
    audio_url: str | None = None,
    duration_ms: int | None = None,
) -> TurnScoreResult:
    """
    Orchestrates all scoring services for a single user turn.
    Persists results to turn_scores table.
    Returns TurnScoreResult for immediate use by turn_processor.

    Scoring strategy for real-time (VAPI) turns:
    - Pronunciation: Wav2Vec2 fast approximation (audio if available, else skip)
    - Fluency: Pure Python (WPM + fillers) — instant
    - Grammar: LLM call — fast
    - Vocabulary: LLM call — fast

    MFA phoneme alignment deferred to Inngest post-session job.
    """
    db = get_service_client()
    start_time = time.time()

    # Run all scorers concurrently
    import asyncio

    pronunciation_task = score_pronunciation(audio_url, transcript) if audio_url else _default(65.0)
    fluency_task = score_fluency(audio_url, duration_ms, transcript)
    grammar_task = score_grammar(transcript)
    vocabulary_task = score_vocabulary(transcript)

    pronunciation, fluency, grammar_result, vocabulary_result = await asyncio.gather(
        pronunciation_task,
        fluency_task,
        grammar_task,
        vocabulary_task,
    )

    fluency_signals = extract_fluency_signals(transcript)
    processing_ms = int((time.time() - start_time) * 1000)

    result = TurnScoreResult(
        pronunciation=pronunciation,
        fluency=fluency,
        grammar=grammar_result["score"],
        vocabulary=vocabulary_result["score"],
        speech_rate_wpm=fluency_signals.get("wpm"),
        filler_word_count=fluency_signals["filler_word_count"],
        filler_words=fluency_signals["filler_words"],
        weak_phonemes_detected=[],   # filled by MFA post-session
        mti_flags=[],                # filled by MTI detector post-session
        grammar_errors=grammar_result["errors"],
        vocabulary_suggestions=vocabulary_result["suggestions"],
    )

    # Persist to turn_scores
    db.table("turn_scores").insert({
        "turn_id": turn_id,
        "session_id": session_id,
        "pronunciation": result.pronunciation,
        "fluency": result.fluency,
        "grammar": result.grammar,
        "vocabulary": result.vocabulary,
        "speech_rate_wpm": result.speech_rate_wpm,
        "filler_word_count": result.filler_word_count,
        "filler_words": result.filler_words,
        "weak_phonemes_detected": result.weak_phonemes_detected,
        "mti_flags": result.mti_flags,
        "grammar_errors": result.grammar_errors,
        "vocabulary_suggestions": result.vocabulary_suggestions,
        "processing_ms": processing_ms,
    }).execute()

    logger.info(
        "Turn scored and persisted",
        extra={
            "turn_id": turn_id,
            "pronunciation": result.pronunciation,
            "fluency": result.fluency,
            "grammar": result.grammar,
            "vocabulary": result.vocabulary,
            "processing_ms": processing_ms,
        },
    )

    return result


async def _default(value: float) -> float:
    return value