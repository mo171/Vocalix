from fastapi import APIRouter, HTTPException
from src.models.workbench import (
    WorkbenchSubmitRequest,
    WorkbenchResultResponse,
    WordScore,
    WordStatus,
)
from src.agents.workbench_agent import run_workbench_pipeline
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/analyze", response_model=WorkbenchResultResponse)
async def analyze_recording(payload: WorkbenchSubmitRequest):
    """
    Main workbench endpoint.

    Flow:
    1. Create workbench_recordings row (status=pending)
    2. Run workbench pipeline (transcribe → align → score → tips → persist)
    3. Return full result

    Frontend:
    - Uploads audio to Supabase Storage first
    - Sends signed URL here
    - Waits for synchronous response (pipeline ~5-15 seconds)
    """
    db = get_service_client()

    try:
        # 1. Create recording row
        insert_result = (
            db.table("workbench_recordings")
            .insert({
                "user_id":         payload.user_id,
                "target_sentence": payload.target_sentence,
                "audio_url":       payload.audio_url,
                "duration_ms":     payload.duration_ms,
                "status":          "pending",
            })
            .execute()
        )
        recording_id = insert_result.data[0]["id"]

        logger.info(
            "Workbench recording created",
            extra={
                "recording_id": recording_id,
                "user_id":      payload.user_id,
            },
        )

        # 2. Run pipeline
        result = await run_workbench_pipeline(
            recording_id=recording_id,
            user_id=payload.user_id,
            audio_url=payload.audio_url,
            target_sentence=payload.target_sentence,
            duration_ms=payload.duration_ms,
        )

        if result.get("error") and not result.get("word_scores"):
            raise HTTPException(
                status_code=500,
                detail=f"Pipeline failed: {result['error']}",
            )

        # 3. Fetch persisted result for full response
        recording = (
            db.table("workbench_recordings")
            .select("*")
            .eq("id", recording_id)
            .single()
            .execute()
        )
        data = recording.data

        # Build WordScore objects
        word_scores = [
            WordScore(
                word=w["word"],
                score=w["score"],
                status=WordStatus(w["status"]),
                phonemes=w.get("phonemes"),
                tip=w.get("tip"),
                start_ms=w.get("start_ms"),
                end_ms=w.get("end_ms"),
            )
            for w in (data.get("word_scores") or [])
        ]

        return WorkbenchResultResponse(
            recording_id=recording_id,
            user_id=payload.user_id,
            target_sentence=payload.target_sentence,
            transcript=data.get("transcript") or "",
            word_scores=word_scores,
            time_alignments=data.get("time_alignments") or [],
            overall_score=data.get("overall_score") or 0.0,
            status=data.get("status") or "processed",
            created_at=data["created_at"],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Workbench analyze failed",
            extra={"error": str(e), "user_id": payload.user_id},
        )
        raise HTTPException(status_code=500, detail="Workbench analysis failed")


@router.get("/{recording_id}", response_model=WorkbenchResultResponse)
async def get_recording(recording_id: str):
    """
    Fetch a previously analyzed workbench recording.
    Used by frontend result page on reload.
    """
    db = get_service_client()
    try:
        result = (
            db.table("workbench_recordings")
            .select("*")
            .eq("id", recording_id)
            .single()
            .execute()
        )
        data = result.data

        word_scores = [
            WordScore(
                word=w["word"],
                score=w["score"],
                status=WordStatus(w["status"]),
                phonemes=w.get("phonemes"),
                tip=w.get("tip"),
                start_ms=w.get("start_ms"),
                end_ms=w.get("end_ms"),
            )
            for w in (data.get("word_scores") or [])
        ]

        return WorkbenchResultResponse(
            recording_id=recording_id,
            user_id=data["user_id"],
            target_sentence=data["target_sentence"],
            transcript=data.get("transcript") or "",
            word_scores=word_scores,
            time_alignments=data.get("time_alignments") or [],
            overall_score=data.get("overall_score") or 0.0,
            status=data.get("status") or "processed",
            created_at=data["created_at"],
        )

    except Exception as e:
        logger.error(
            "Get recording failed",
            extra={"recording_id": recording_id, "error": str(e)},
        )
        raise HTTPException(status_code=404, detail="Recording not found")


@router.get("/history/{user_id}")
async def get_workbench_history(user_id: str, limit: int = 10):
    """
    User's workbench recording history.
    Used by /workbench/history page.
    """
    db = get_service_client()
    try:
        result = (
            db.table("workbench_recordings")
            .select(
                "id, target_sentence, overall_score, "
                "status, created_at"
            )
            .eq("user_id", user_id)
            .eq("status", "processed")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return {"recordings": result.data}

    except Exception as e:
        logger.error("Get history failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to fetch history")
