from src.lib.logger import get_logger
from src.models.ielts import (
    IELTSListeningAudioRecord,
    IELTSListeningGenerateRequest,
    IELTSListeningGenerateResponse,
    IELTSListeningSubmitRequest,
    IELTSListeningSubmitResponse,
)
from src.lib.storage import upload_ielts_audio
from src.services.ielts.listening_audio import (
    LISTENING_AUDIO_PLAY_LIMIT,
    generate_listening_audio,
)
from src.services.ielts.listening_generator import generate_listening_exercise
from src.services.ielts.listening_scorer import create_answer_token, score_listening_submission
from src.services.ielts.storage import get_listening_exercise, save_listening_attempt, save_listening_exercise

logger = get_logger(__name__)


async def generate_listening_practice(
    request: IELTSListeningGenerateRequest,
) -> IELTSListeningGenerateResponse:
    exercise = await generate_listening_exercise(request.preferences)
    audio_bytes = await generate_listening_audio(exercise)
    audio_path = None
    audio_play_limit = 0
    if audio_bytes:
        try:
            audio_path = upload_ielts_audio(audio_bytes, request.user_id, exercise.id)
            audio_play_limit = LISTENING_AUDIO_PLAY_LIMIT
            exercise.audio = IELTSListeningAudioRecord(
                path=audio_path,
                plays_used=0,
                play_limit=audio_play_limit,
            )
        except Exception as exc:
            logger.warning(
                "Failed to upload IELTS listening audio",
                extra={"exercise_id": exercise.id, "user_id": request.user_id, "error": str(exc)},
            )
    try:
        save_listening_exercise(
            request.user_id,
            exercise,
            audio_path=audio_path,
            audio_play_limit=audio_play_limit,
        )
    except Exception as exc:
        exercise.audio = None
        logger.warning(
            "Failed to persist IELTS listening exercise",
            extra={"exercise_id": exercise.id, "user_id": request.user_id, "error": str(exc)},
        )
    answer_token = create_answer_token(exercise)
    logger.info(
        "IELTS listening practice payload prepared",
        extra={"exercise_id": exercise.id, "topic": exercise.topic, "user_id": request.user_id},
    )
    return IELTSListeningGenerateResponse(
        exercise=exercise.to_public(),
        answer_token=answer_token,
    )


async def score_listening_practice(
    request: IELTSListeningSubmitRequest,
) -> IELTSListeningSubmitResponse:
    stored_exercise = get_listening_exercise(
        exercise_id=request.exercise_id,
        user_id=request.user_id,
    )

    if stored_exercise:
        answer_token = create_answer_token(
            exercise=await _exercise_from_row(stored_exercise)
        )
    elif request.answer_token:
        answer_token = request.answer_token
    else:
        raise ValueError("Exercise not found and no answer token provided")

    score = score_listening_submission(
        exercise_id=request.exercise_id,
        answer_token=answer_token,
        answers=request.answers,
    )
    attempt = save_listening_attempt(
        user_id=request.user_id,
        exercise_id=request.exercise_id,
        answers=[item.model_dump(mode="json") for item in request.answers],
        score=score,
    )
    return IELTSListeningSubmitResponse(
        attempt_id=attempt.get("id"),
        **score.model_dump(mode="json"),
    )


async def _exercise_from_row(row: dict):
    from src.models.ielts import (
        IELTSAccent,
        IELTSConversationSpeed,
        IELTSDifficulty,
        IELTSListeningExercise,
        IELTSListeningQuestion,
        IELTSListeningQuestionType,
        IELTSListeningScriptTurn,
        IELTSListeningSpeaker,
        IELTSListeningAudioRecord,
        IELTSVocabularyLevel,
    )

    return IELTSListeningExercise(
        id=row["id"],
        title=row["title"],
        topic=row["topic"],
        difficulty=IELTSDifficulty(row["difficulty"]),
        accent=IELTSAccent(row["accent"]),
        speed=IELTSConversationSpeed(row["speed"]),
        vocabulary_level=IELTSVocabularyLevel(row["vocabulary_level"]),
        duration_target_sec=row["duration_target_sec"],
        setting=row["setting"],
        speakers=[IELTSListeningSpeaker(**speaker) for speaker in (row.get("speakers") or [])],
        script=[IELTSListeningScriptTurn(**turn) for turn in (row.get("script") or [])],
        key_facts=row.get("key_facts") or [],
        questions=[
            IELTSListeningQuestion(
                id=question["id"],
                type=IELTSListeningQuestionType(question["type"]),
                question=question["question"],
                options=question.get("options") or [],
                answer=question["answer"],
                explanation=question["explanation"],
            )
            for question in (row.get("questions") or [])
        ],
        generated_by=row.get("generated_by") or "persisted",
        audio=IELTSListeningAudioRecord(
            path=row.get("audio_path"),
            plays_used=row.get("audio_play_count") or 0,
            play_limit=row.get("audio_play_limit") or 0,
        ),
    )
