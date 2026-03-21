from datetime import datetime, timezone
from src.lib.supabase import get_service_client
from src.lib.inngest import send_event
from src.services.vapi.response_builder import build_correction_response
from src.services.vapi.turn_processor import process_user_turn
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def handle_vapi_event(event_type: str, message: dict) -> dict | None:
    """
    Route VAPI events to correct handler.
    Returns dict that FastAPI sends back to VAPI.
    """
    handlers = {
        "call-start":     _handle_call_start,
        "call-end":       _handle_call_end,
        "transcript":     _handle_transcript,
        "status-update":  _handle_status_update,
    }

    handler = handlers.get(event_type)
    if not handler:
        logger.warning("Unhandled VAPI event type", extra={"type": event_type})
        return {"status": "ignored"}

    return await handler(message)


async def _handle_call_start(message: dict) -> dict:
    """
    VAPI call started.
    1. Extract call metadata
    2. Determine session type from assistant metadata
    3. Create sessions row
    4. Store vapi_call_id for all future turn lookups
    """
    db = get_service_client()
    call = message.get("call", {})
    vapi_call_id = call.get("id")
    assistant_id = call.get("assistantId", "")

    # Determine session type from assistant ID prefix convention
    # e.g. assistantId starts with "tutor_", "friendly_", "ielts_"
    session_type = _resolve_session_type(assistant_id)

    # user_id injected via VAPI call metadata by frontend
    metadata = call.get("metadata", {})
    user_id = metadata.get("user_id")

    if not user_id:
        logger.error("No user_id in VAPI call metadata", extra={"vapi_call_id": vapi_call_id})
        return {"status": "error", "reason": "missing user_id"}

    result = (
        db.table("sessions")
        .insert({
            "user_id": user_id,
            "type": session_type,
            "agent_type": f"{session_type}_agent",
            "vapi_call_id": vapi_call_id,
            "vapi_call_data": call,
            "status": "active",
        })
        .execute()
    )

    session_id = result.data[0]["id"]

    logger.info(
        "Session created via VAPI call-start",
        extra={
            "session_id": session_id,
            "user_id": user_id,
            "vapi_call_id": vapi_call_id,
            "session_type": session_type,
        },
    )

    return {"status": "ok", "session_id": session_id}


async def _handle_call_end(message: dict) -> dict:
    """
    VAPI call ended.
    1. Look up session by vapi_call_id
    2. Close session (status → processing, set ended_at, duration)
    3. Fire Inngest session.ended event for post-processing pipeline
    """
    db = get_service_client()
    call = message.get("call", {})
    vapi_call_id = call.get("id")
    ended_reason = message.get("endedReason", "unknown")

    # Lookup session
    result = (
        db.table("sessions")
        .select("id, user_id, started_at")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )

    if not result.data:
        logger.warning("Session not found for call-end", extra={"vapi_call_id": vapi_call_id})
        return {"status": "ok"}

    session = result.data
    session_id = session["id"]
    user_id = session["user_id"]

    # Compute duration
    ended_at = datetime.now(timezone.utc)
    started_at = datetime.fromisoformat(session["started_at"])
    duration_seconds = int((ended_at - started_at).total_seconds())

    # Compute session-level aggregate scores from turn_scores
    scores_result = (
        db.table("turn_scores")
        .select("pronunciation, fluency, grammar, vocabulary")
        .eq("session_id", session_id)
        .execute()
    )
    scores = scores_result.data or []
    agg = _compute_aggregate_scores(scores)

    # Close session
    db.table("sessions").update({
        "status": "processing",
        "ended_at": ended_at.isoformat(),
        "duration_seconds": duration_seconds,
        **agg,
    }).eq("id", session_id).execute()

    # Fire post-session pipeline
    await send_event("session.ended", {
        "session_id": session_id,
        "user_id": user_id,
        "ended_reason": ended_reason,
        "duration_seconds": duration_seconds,
    })

    logger.info(
        "Session closed",
        extra={
            "session_id": session_id,
            "duration_seconds": duration_seconds,
            "ended_reason": ended_reason,
        },
    )

    return {"status": "ok", "session_id": session_id}


async def _handle_transcript(message: dict) -> dict | None:
    """
    VAPI transcript event (user or assistant utterance).
    Only process: role=user AND transcriptType=final.
    Partial transcripts and AI turns are ignored.
    """
    role = message.get("role")
    transcript_type = message.get("transcriptType")
    transcript = message.get("transcript", "").strip()

    # Only act on final user turns
    if role != "user" or transcript_type != "final":
        return None

    if not transcript:
        return None

    call = message.get("call", {})
    vapi_call_id = call.get("id")

    # Look up session
    db = get_service_client()
    result = (
        db.table("sessions")
        .select("id, user_id")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )

    if not result.data:
        logger.warning("Session not found for transcript", extra={"vapi_call_id": vapi_call_id})
        return None

    session = result.data

    # Count existing turns for index
    turn_count_result = (
        db.table("session_turns")
        .select("id", count="exact")
        .eq("session_id", session["id"])
        .eq("speaker", "user")
        .execute()
    )
    turn_index = turn_count_result.count or 0

    # Process turn — score + correct + generate response
    response = await process_user_turn(
        session_id=session["id"],
        user_id=session["user_id"],
        vapi_call_id=vapi_call_id,
        transcript=transcript,
        turn_index=turn_index,
    )

    return response


async def _handle_status_update(message: dict) -> dict:
    """Log only — no action needed."""
    logger.info(
        "VAPI status update",
        extra={"status": message.get("status"), "call_id": message.get("call", {}).get("id")},
    )
    return {"status": "ok"}


def _resolve_session_type(assistant_id: str) -> str:
    """
    Map VAPI assistant ID to session type.
    Convention: set assistant metadata with type field in VAPI dashboard.
    Fallback: prefix matching.
    """
    aid = assistant_id.lower()
    if "tutor" in aid:
        return "tutor"
    elif "ielts" in aid:
        return "ielts"
    elif "friendly" in aid or "chat" in aid:
        return "friendly"
    return "friendly"


def _compute_aggregate_scores(scores: list[dict]) -> dict:
    if not scores:
        return {}

    def avg(key):
        vals = [s[key] for s in scores if s.get(key) is not None]
        return round(sum(vals) / len(vals), 2) if vals else None

    return {
        "avg_pronunciation": avg("pronunciation"),
        "avg_fluency": avg("fluency"),
        "avg_grammar": avg("grammar"),
        "avg_vocabulary": avg("vocabulary"),
    }