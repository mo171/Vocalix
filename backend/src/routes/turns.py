from fastapi import APIRouter, HTTPException
from src.models.turn import TurnIngestRequest, TurnIngestResponse
from src.services.vapi.turn_processor import process_user_turn
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/ingest", response_model=TurnIngestResponse)
async def ingest_turn(payload: TurnIngestRequest):
    """
    Direct turn ingestion endpoint.
    Used for:
    - Workbench (non-VAPI single sentence analysis)
    - Testing pipeline outside of VAPI flow
    VAPI live sessions go through /vapi/webhook → handler → turn_processor directly.
    """
    try:
        result = await process_user_turn(
            session_id=payload.session_id,
            user_id=payload.user_id,
            vapi_call_id="",
            transcript=payload.transcript,
            turn_index=payload.turn_index,
            audio_url=payload.audio_url,
        )

        return TurnIngestResponse(
            turn_id=result.get("turn_id", ""),
            session_id=payload.session_id,
            correction=result.get("correction"),
            explanation=result.get("explanation"),
            scores=result.get("scores"),
        )
    except Exception as e:
        logger.error("Turn ingest failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Turn processing failed")