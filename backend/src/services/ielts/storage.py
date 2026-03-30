from __future__ import annotations

from src.lib.logger import get_logger
from src.lib.supabase import get_service_client
from src.models.ielts import IELTSListeningExercise, IELTSListeningSubmitResponse

logger = get_logger(__name__)


def save_listening_exercise(
    user_id: str,
    exercise: IELTSListeningExercise,
    audio_path: str | None = None,
    audio_play_limit: int = 0,
) -> dict:
    db = get_service_client()
    payload = {
        "id": exercise.id,
        "user_id": user_id,
        "title": exercise.title,
        "topic": exercise.topic,
        "difficulty": exercise.difficulty.value,
        "accent": exercise.accent.value,
        "speed": exercise.speed.value,
        "vocabulary_level": exercise.vocabulary_level.value,
        "duration_target_sec": exercise.duration_target_sec,
        "setting": exercise.setting,
        "speakers": [speaker.model_dump(mode="json") for speaker in exercise.speakers],
        "script": [turn.model_dump(mode="json") for turn in exercise.script],
        "key_facts": exercise.key_facts,
        "questions": [question.model_dump(mode="json") for question in exercise.questions],
        "generated_by": exercise.generated_by,
        "audio_path": audio_path,
        "audio_play_count": 0,
        "audio_play_limit": audio_play_limit,
    }
    try:
        result = db.table("ielts_listening_exercises").insert(payload).execute()
    except Exception as exc:
        # Support older DBs that were created before the audio columns existed.
        text = str(exc).lower()
        missing_audio_columns = any(
            key in text
            for key in ("audio_path", "audio_play_count", "audio_play_limit")
        )
        if not missing_audio_columns:
            raise

        logger.warning(
            "IELTS exercise table is missing audio columns; saving exercise without audio metadata",
            extra={"user_id": user_id, "exercise_id": exercise.id, "error": str(exc)},
        )
        legacy_payload = {
            key: value
            for key, value in payload.items()
            if key not in {"audio_path", "audio_play_count", "audio_play_limit"}
        }
        result = db.table("ielts_listening_exercises").insert(legacy_payload).execute()

    row = result.data[0]
    logger.info("IELTS listening exercise persisted", extra={"exercise_id": exercise.id, "user_id": user_id})
    return row


def get_listening_exercise(exercise_id: str, user_id: str | None = None) -> dict | None:
    db = get_service_client()
    query = db.table("ielts_listening_exercises").select("*").eq("id", exercise_id)
    if user_id:
        query = query.eq("user_id", user_id)
    result = query.maybe_single().execute()
    return result.data if result else None


def save_listening_attempt(
    user_id: str,
    exercise_id: str,
    answers: list[dict],
    score: IELTSListeningSubmitResponse,
) -> dict:
    db = get_service_client()
    result = (
        db.table("ielts_listening_attempts")
        .insert(
            {
                "user_id": user_id,
                "exercise_id": exercise_id,
                "answers": answers,
                "results": [item.model_dump(mode="json") for item in score.results],
                "score_percent": score.score_percent,
                "correct_answers": score.correct_answers,
                "total_questions": score.total_questions,
                "feedback_summary": score.feedback_summary,
            }
        )
        .execute()
    )
    row = result.data[0]
    logger.info(
        "IELTS listening attempt persisted",
        extra={"attempt_id": row.get("id"), "exercise_id": exercise_id, "user_id": user_id},
    )
    return row


def get_listening_history(user_id: str, limit: int = 10) -> list[dict]:
    db = get_service_client()
    result = (
        db.table("ielts_listening_attempts")
        .select("id, exercise_id, user_id, score_percent, correct_answers, total_questions, feedback_summary, completed_at")
        .eq("user_id", user_id)
        .order("completed_at", desc=True)
        .limit(limit)
        .execute()
    )
    return result.data or []


def increment_listening_audio_play(user_id: str, exercise_id: str) -> dict:
    exercise = get_listening_exercise(exercise_id=exercise_id, user_id=user_id)
    if not exercise:
        raise ValueError("Listening exercise not found")

    audio_path = exercise.get("audio_path")
    play_limit = exercise.get("audio_play_limit") or 0
    play_count = exercise.get("audio_play_count") or 0

    if not audio_path or play_limit <= 0:
        raise ValueError("Listening audio not available")
    if play_count >= play_limit:
        raise ValueError("Audio play limit reached")

    new_count = play_count + 1
    db = get_service_client()
    update_result = (
        db.table("ielts_listening_exercises")
        .update({"audio_play_count": new_count})
        .eq("id", exercise_id)
        .eq("user_id", user_id)
        .eq("audio_play_count", play_count)
        .execute()
    )

    if not (update_result.data or []):
        latest = get_listening_exercise(exercise_id=exercise_id, user_id=user_id) or {}
        latest_count = latest.get("audio_play_count") or 0
        latest_limit = latest.get("audio_play_limit") or 0
        if latest_limit > 0 and latest_count >= latest_limit:
            raise ValueError("Audio play limit reached")
        raise ValueError("Could not record audio playback")

    logger.info(
        "Listening audio play recorded",
        extra={
            "exercise_id": exercise_id,
            "user_id": user_id,
            "plays": new_count,
        },
    )
    return {
        "audio_path": audio_path,
        "audio_play_count": new_count,
        "audio_play_limit": play_limit,
    }
