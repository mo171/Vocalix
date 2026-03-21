from src.tools.score_turn import run_score_turn
from src.tools.correct_turn import run_correct_turn
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def process_user_turn(
    session_id: str,
    user_id: str,
    vapi_call_id: str,
    transcript: str,
    turn_index: int,
    audio_url: str | None = None,
) -> dict:
    """
    Core turn processing pipeline called on every final user utterance.

    Pipeline:
    1. Persist user turn to session_turns
    2. Run scoring (pronunciation, fluency, grammar, vocabulary)
    3. Generate correction
    4. Persist scores + correction
    5. Build VAPI response

    Designed for low latency:
    - Grammar + vocabulary scoring run via LLM (fastest path)
    - Pronunciation scoring uses Wav2Vec2 (fast approximation)
    - MFA alignment deferred to Inngest post-session job
    """
    db = get_service_client()

    # 1. Persist user turn
    turn_result = (
        db.table("session_turns")
        .insert({
            "session_id": session_id,
            "speaker": "user",
            "turn_index": turn_index,
            "text": transcript,
            "audio_url": audio_url,
            "transcript_source": "deepgram",
        })
        .execute()
    )
    turn_id = turn_result.data[0]["id"]

    logger.info(
        "User turn persisted",
        extra={
            "turn_id": turn_id,
            "session_id": session_id,
            "turn_index": turn_index,
        },
    )

    # 2. Score the turn
    scores = await run_score_turn(
        turn_id=turn_id,
        session_id=session_id,
        transcript=transcript,
        audio_url=audio_url,
    )

    # 3. Generate correction
    correction = await run_correct_turn(
        turn_id=turn_id,
        session_id=session_id,
        transcript=transcript,
        grammar_errors=scores.grammar_errors,
        vocabulary_suggestions=scores.vocabulary_suggestions,
    )

    logger.info(
        "Turn processed",
        extra={
            "turn_id": turn_id,
            "pronunciation": scores.pronunciation,
            "fluency": scores.fluency,
            "grammar": scores.grammar,
            "vocabulary": scores.vocabulary,
        },
    )

    # 4. Build VAPI response
    # Only inject correction if meaningful error found
    should_correct = (
        correction.corrected_text != transcript
        and correction.severity in ("moderate", "major")
    )

    response_text = correction.corrected_text if should_correct else None

    return {
        "type": "correction" if should_correct else "acknowledgement",
        "correction": correction.corrected_text if should_correct else None,
        "explanation": correction.explanation if should_correct else None,
        "scores": {
            "pronunciation": scores.pronunciation,
            "fluency": scores.fluency,
            "grammar": scores.grammar,
            "vocabulary": scores.vocabulary,
        },
    }