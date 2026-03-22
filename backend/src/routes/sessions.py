from fastapi import APIRouter, HTTPException, Query
from src.models.session import (
    SessionStartRequest,
    SessionStartResponse,
    SessionCloseRequest,
    SessionCloseResponse,
    SessionResponse,
    SessionStatusEnum,
)
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger
from datetime import datetime, timezone

logger = get_logger(__name__)
router = APIRouter()


@router.get("/resolve")
async def resolve_session(
    route_session_id: str | None = Query(default=None),
    vapi_call_id: str | None = Query(default=None),
):
    """
    Resolve frontend/local route id (and optional vapi_call_id) to canonical DB session id.
    """
    db = get_service_client()

    resolved_session_id = None

    # 1) Prefer direct resolution by VAPI call id when available.
    if vapi_call_id:
        by_call = (
            db.table("sessions")
            .select("id")
            .eq("vapi_call_id", vapi_call_id)
            .order("started_at", desc=True)
            .limit(1)
            .execute()
        )
        rows = by_call.data if by_call and by_call.data else []
        if rows:
            resolved_session_id = rows[0].get("id")

    # 2) Route id may already be canonical session id.
    if not resolved_session_id and route_session_id:
        direct = (
            db.table("sessions")
            .select("id")
            .eq("id", route_session_id)
            .maybe_single()
            .execute()
        )
        if direct and direct.data:
            resolved_session_id = direct.data.get("id")

    # 3) Fallback: route id stored in VAPI metadata.
    if not resolved_session_id and route_session_id:
        by_route = (
            db.table("sessions")
            .select("id")
            .contains("vapi_call_data", {"metadata": {"route_session_id": route_session_id}})
            .order("started_at", desc=True)
            .limit(1)
            .execute()
        )
        route_rows = by_route.data if by_route and by_route.data else []
        if route_rows:
            resolved_session_id = route_rows[0].get("id")

    logger.info(
        "[SESSION_RESOLVE] resolve request processed",
        extra={
            "route_session_id": route_session_id,
            "vapi_call_id": vapi_call_id,
            "resolved_session_id": resolved_session_id,
        },
    )

    return {
        "route_session_id": route_session_id,
        "vapi_call_id": vapi_call_id,
        "resolved_session_id": resolved_session_id,
    }


@router.post("/start", response_model=SessionStartResponse)
async def start_session(payload: SessionStartRequest):
    """
    Manually start a session (non-VAPI flow e.g. workbench).
    For VAPI sessions this is handled automatically via call-start webhook.
    """
    db = get_service_client()
    try:
        result = (
            db.table("sessions")
            .insert({
                "user_id": payload.user_id,
                "type": payload.type.value,
                "agent_type": f"{payload.type.value}_agent",
                "vapi_call_id": payload.vapi_call_id,
                "status": "active",
            })
            .execute()
        )
        data = result.data[0]
        logger.info(
            "Session started",
            extra={"session_id": data["id"], "type": payload.type.value},
        )
        return SessionStartResponse(
            session_id=data["id"],
            user_id=data["user_id"],
            type=data["type"],
            status=data["status"],
            started_at=data["started_at"],
        )
    except Exception as e:
        logger.error("Session start failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to start session")


@router.post("/end", response_model=SessionCloseResponse)
async def end_session(payload: SessionCloseRequest):
    """
    Manually close a session (non-VAPI flow).
    For VAPI sessions this is handled via call-end webhook.
    """
    db = get_service_client()
    try:
        session = (
            db.table("sessions")
            .select("id, started_at")
            .eq("id", payload.session_id)
            .single()
            .execute()
        )
        data = session.data
        ended_at = datetime.now(timezone.utc)
        started_at = datetime.fromisoformat(data["started_at"])
        duration = int((ended_at - started_at).total_seconds())

        db.table("sessions").update({
            "status": "completed",
            "ended_at": ended_at.isoformat(),
            "duration_seconds": duration,
        }).eq("id", payload.session_id).execute()

        logger.info(
            "Session ended",
            extra={"session_id": payload.session_id, "duration": duration},
        )
        return SessionCloseResponse(
            session_id=payload.session_id,
            status=SessionStatusEnum.completed,
            duration_seconds=duration,
            message="Session closed successfully",
        )
    except Exception as e:
        logger.error("Session end failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to end session")

# check who is calling it
@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    db = get_service_client()
    try:
        result = (
            db.table("sessions")
            .select("*")
            .eq("id", session_id)
            .single()
            .execute()
        )
        data = result.data
        return SessionResponse(
            session_id=data["id"],
            user_id=data["user_id"],
            type=data["type"],
            status=data["status"],
            avg_pronunciation=data.get("avg_pronunciation"),
            avg_fluency=data.get("avg_fluency"),
            avg_grammar=data.get("avg_grammar"),
            avg_vocabulary=data.get("avg_vocabulary"),
            started_at=data["started_at"],
            ended_at=data.get("ended_at"),
            duration_seconds=data.get("duration_seconds"),
        )
    except Exception as e:
        logger.error("Get session failed", extra={"error": str(e)})
        raise HTTPException(status_code=404, detail="Session not found")