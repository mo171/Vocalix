from fastapi import APIRouter, HTTPException

from src.agents.ielts_agent import generate_listening_practice, score_listening_practice
from src.lib.logger import get_logger
from src.lib.storage import get_ielts_audio_url
from src.models.ielts import (
    IELTSListeningAudioPlayRequest,
    IELTSListeningAudioPlayResponse,
    IELTSListeningAttemptRecord,
    IELTSListeningExerciseRecord,
    IELTSListeningGenerateRequest,
    IELTSListeningGenerateResponse,
    IELTSListeningHistoryResponse,
    IELTSListeningSubmitRequest,
    IELTSListeningSubmitResponse,
)
from src.services.ielts.storage import (
    get_listening_exercise,
    get_listening_history,
    increment_listening_audio_play,
)

logger = get_logger(__name__)
router = APIRouter()


@router.post("/listening/generate", response_model=IELTSListeningGenerateResponse)
async def generate_listening_exercise(payload: IELTSListeningGenerateRequest):
    try:
        return await generate_listening_practice(payload)
    except Exception as exc:
        logger.error("IELTS listening generation failed", extra={"error": str(exc)})
        raise HTTPException(status_code=500, detail="Failed to generate IELTS listening practice exercise")


@router.post("/listening/{exercise_id}/audio/play", response_model=IELTSListeningAudioPlayResponse)
async def play_listening_audio(exercise_id: str, payload: IELTSListeningAudioPlayRequest):
    try:
        audio_state = increment_listening_audio_play(payload.user_id, exercise_id)
        audio_url = get_ielts_audio_url(audio_state["audio_path"])
        plays_remaining = max(0, audio_state["audio_play_limit"] - audio_state["audio_play_count"])
        return IELTSListeningAudioPlayResponse(
            audio_url=audio_url,
            plays_used=audio_state["audio_play_count"],
            play_limit=audio_state["audio_play_limit"],
            plays_remaining=plays_remaining,
        )
    except ValueError as exc:
        detail = str(exc)
        if "not found" in detail.lower():
            status_code = 404
        elif "limit" in detail.lower():
            status_code = 429
        else:
            status_code = 400
        raise HTTPException(status_code=status_code, detail=detail)
    except Exception as exc:
        logger.error(
            "IELTS listening audio playback failed",
            extra={"error": str(exc), "exercise_id": exercise_id},
        )
        raise HTTPException(status_code=500, detail="Failed to play IELTS listening audio")


@router.post("/listening/submit", response_model=IELTSListeningSubmitResponse)
async def submit_listening_exercise(payload: IELTSListeningSubmitRequest):
    try:
        return await score_listening_practice(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error("IELTS listening scoring failed", extra={"error": str(exc)})
        raise HTTPException(status_code=500, detail="Failed to score IELTS listening practice exercise")


@router.get("/listening/{exercise_id}")
async def get_listening_exercise_by_id(exercise_id: str, user_id: str):
    try:
        exercise = get_listening_exercise(exercise_id=exercise_id, user_id=user_id)
        if not exercise:
            raise HTTPException(status_code=404, detail="Listening exercise not found")
        return exercise
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("IELTS listening fetch failed", extra={"error": str(exc), "exercise_id": exercise_id})
        raise HTTPException(status_code=500, detail="Failed to fetch IELTS listening exercise")


@router.get("/listening/history/{user_id}", response_model=IELTSListeningHistoryResponse)
async def get_listening_attempt_history(user_id: str, limit: int = 10):
    try:
        history = get_listening_history(user_id=user_id, limit=limit)
        return IELTSListeningHistoryResponse(
            exercises=[IELTSListeningAttemptRecord(**item) for item in history]
        )
    except Exception as exc:
        logger.error("IELTS listening history fetch failed", extra={"error": str(exc), "user_id": user_id})
        raise HTTPException(status_code=500, detail="Failed to fetch IELTS listening history")
