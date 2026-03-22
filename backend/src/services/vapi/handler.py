from datetime import datetime, timezone
import os
from src.lib.supabase import get_service_client
from src.lib.inngest import send_event
from src.services.vapi.session_state import (
    get_session_state,
    set_session_state,
    clear_session_state,
)
from src.lib.logger import get_logger
from src.agents.tutor_agent import run_tutor_turn
from src.agents.friendly_agent import run_friendly_turn

logger = get_logger(__name__)


def _get_vapi_call_id(message: dict) -> str | None:
    call = message.get("call", {})
    return call.get("id") or message.get("callId")


def _parse_iso_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


async def handle_vapi_event(event_type: str, message: dict) -> dict | None:
    handlers = {
        "call-start":         _handle_call_start,
        "call-end":           _handle_call_end,
        "transcript":         _handle_transcript,
        "status-update":      _handle_status_update,
        "end-of-call-report": _handle_end_of_call_report,
        "speech-update":      _handle_status_update,
        "hang":               _handle_status_update,
    }
    handler = handlers.get(event_type)
    if not handler:
        logger.warning("Unhandled VAPI event", extra={"type": event_type})
        return {"status": "ignored"}
    return await handler(message)


async def _handle_call_start(message: dict) -> dict:
    db = get_service_client()
    call         = message.get("call", {})
    vapi_call_id = _get_vapi_call_id(message)
    assistant_id = call.get("assistantId", "")
    metadata     = call.get("metadata", {})
    user_id      = metadata.get("user_id")

    if not vapi_call_id:
        logger.error(
            "Missing VAPI call id in call-start",
            extra={"user_id": user_id, "assistant_id": assistant_id},
        )
        return {"status": "error", "reason": "missing vapi_call_id"}

    if not user_id:
        logger.error(
            "No user_id in VAPI metadata",
            extra={"vapi_call_id": vapi_call_id},
        )
        return {"status": "error", "reason": "missing user_id"}

    session_type = metadata.get("session_type") or _resolve_session_type(assistant_id)

    try:
        result = (
            db.table("sessions")
            .insert({
                "user_id":        user_id,
                "type":           session_type,
                "agent_type":     f"{session_type}_agent",
                "vapi_call_id":   vapi_call_id,
                "vapi_call_data": call,
                "status":         "active",
            })
            .execute()
        )
    except Exception as e:
        logger.error(
            "Session insert failed",
            extra={
                "vapi_call_id": vapi_call_id,
                "user_id": user_id,
                "error": str(e),
            },
        )
        return {"status": "error", "reason": "session_insert_failed"}
    if not result.data:
        logger.error(
            "Session insert returned no data",
            extra={"vapi_call_id": vapi_call_id, "user_id": user_id},
        )
        return {"status": "error", "reason": "session_insert_failed"}

    session_id = result.data[0]["id"]

    # Fetch proficiency
    proficiency = "beginner"
    try:
        user_result = (
            db.table("users")
            .select("proficiency_level")
            .eq("id", user_id)
            .single()
            .execute()
        )
        proficiency = (user_result.data or {}).get("proficiency_level", "beginner")
    except Exception as e:
        logger.warning(
            "Falling back to default proficiency",
            extra={"user_id": user_id, "error": str(e)},
        )

    await set_session_state(session_id, {
        "session_id":        session_id,
        "user_id":           user_id,
        "session_type":      session_type,
        "proficiency_level": proficiency,
        "turn_index":        0,
        "message_history":   [],
    })

    logger.info(
        "Session created",
        extra={
            "session_id":   session_id,
            "user_id":      user_id,
            "session_type": session_type,
        },
    )
    return {"status": "ok", "session_id": session_id}


async def _handle_call_end(message: dict) -> dict:
    db = get_service_client()
    call         = message.get("call", {})
    metadata     = call.get("metadata", {})
    vapi_call_id = _get_vapi_call_id(message)
    ended_reason = message.get("endedReason", "unknown")

    if not vapi_call_id:
        logger.warning(
            "Call-end missing vapi_call_id",
            extra={"ended_reason": ended_reason},
        )
        return {"status": "ok"}

    result = (
        db.table("sessions")
        .select("id, user_id, started_at, type")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )
    session = result.data

    # Fallback lookup if VAPI sends a different call id on close.
    if not session:
        fallback_user_id = metadata.get("user_id")
        if fallback_user_id:
            fallback_result = (
                db.table("sessions")
                .select("id, user_id, started_at, type, vapi_call_id")
                .eq("user_id", fallback_user_id)
                .eq("status", "active")
                .order("started_at", desc=True)
                .limit(1)
                .execute()
            )
            rows = fallback_result.data or []
            session = rows[0] if rows else None

            if session:
                logger.warning(
                    "Call-end resolved via active-session fallback",
                    extra={
                        "incoming_vapi_call_id": vapi_call_id,
                        "resolved_vapi_call_id": session.get("vapi_call_id"),
                        "user_id": fallback_user_id,
                    },
                )

    if not session:
        logger.warning(
            "Call-end session lookup failed",
            extra={"vapi_call_id": vapi_call_id},
        )
        return {"status": "ok"}

    session_id   = session["id"]
    ended_at     = datetime.now(timezone.utc)
    started_at   = _parse_iso_datetime(session.get("started_at"))
    duration_sec = int((ended_at - started_at).total_seconds())

    # Aggregate scores (only for tutor/ielts — friendly has none)
    scores_result = (
        db.table("turn_scores")
        .select("pronunciation, fluency, grammar, vocabulary")
        .eq("session_id", session_id)
        .execute()
    )
    agg = _compute_aggregate_scores(scores_result.data or [])

    db.table("sessions").update({
        "status":           "processing",
        "ended_at":         ended_at.isoformat(),
        "duration_seconds": duration_sec,
        **agg,
    }).eq("id", session_id).execute()

    # Clean up session state
    await clear_session_state(session_id)

    # Fire post-processing pipeline
    try:
        await send_event("session.ended", {
            "session_id":       session_id,
            "user_id":          session["user_id"],
            "session_type":     session["type"],
            "ended_reason":     ended_reason,
            "duration_seconds": duration_sec,
            "vapi_call_id":     session.get("vapi_call_id") or vapi_call_id,
        })
    except Exception as e:
        logger.error(
            "Failed to enqueue session.ended",
            extra={"session_id": session_id, "error": str(e)},
        )

    logger.info(
        "Session closed",
        extra={
            "session_id":    session_id,
            "duration_sec":  duration_sec,
            "type":          session["type"],
            "vapi_call_id":  session.get("vapi_call_id") or vapi_call_id,
            "ended_reason":  ended_reason,
        },
    )
    return {"status": "ok", "session_id": session_id}


async def _handle_transcript(message: dict) -> dict | None:
    if os.getenv("VAPI_REALTIME_MODE", "custom_llm") == "custom_llm":
        return None

    role            = message.get("role")
    transcript_type = message.get("transcriptType")
    transcript      = message.get("transcript", "").strip()

    if role != "user" or transcript_type != "final" or not transcript:
        return None

    vapi_call_id = _get_vapi_call_id(message)
    if not vapi_call_id:
        logger.warning("Transcript missing vapi_call_id")
        return None

    db = get_service_client()
    session_result = (
        db.table("sessions")
        .select("id, user_id")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )
    if not session_result.data:
        logger.warning(
            "Transcript session lookup failed",
            extra={"vapi_call_id": vapi_call_id},
        )
        return None

    session    = session_result.data
    session_id = session["id"]

    state = await get_session_state(session_id)
    if not state:
        logger.warning(
            "Session state not found",
            extra={"session_id": session_id},
        )
        return None

    session_type = state.get("session_type", "friendly")
    turn_index   = state.get("turn_index", 0)
    history      = state.get("message_history", [])

    # ── Route to correct agent ──
    if session_type == "tutor":
        
        result = await run_tutor_turn(
            session_id=session_id,
            user_id=state["user_id"],
            proficiency_level=state["proficiency_level"],
            user_transcript=transcript,
            turn_index=turn_index,
            message_history=history,
        )

    elif session_type == "friendly":
       
        result = await run_friendly_turn(
            session_id=session_id,
            user_id=state["user_id"],
            user_transcript=transcript,
            turn_index=turn_index,
            message_history=history,
        )

    elif session_type == "ielts":
        # Phase 8
        result = {
            "assistant_response": "IELTS agent — coming in Phase 8.",
            "messages": history,
        }

    else:
        result = {
            "assistant_response": "",
            "messages": history,
        }

    # Update session state
    await set_session_state(session_id, {
        **state,
        "turn_index":      turn_index + 1,
        "message_history": result.get("messages", history),
    })

    return {
        "type":        "correction" if result.get("correction") else "response",
        "response":    result.get("assistant_response", ""),
        "correction":  result.get("correction"),
        "explanation": result.get("explanation"),
        "scores":      result.get("scores", {}),
    }


async def _handle_status_update(message: dict) -> dict:
    logger.info(
        "VAPI status update",
        extra={
            "status": message.get("status"),
            "event_type": message.get("type"),
            "vapi_call_id": _get_vapi_call_id(message),
        },
    )
    return {"status": "ok"}


async def _handle_end_of_call_report(message: dict) -> dict:
    vapi_call_id = _get_vapi_call_id(message)
    logger.info(
        "End of call report received",
        extra={"vapi_call_id": vapi_call_id},
    )
    return {"status": "ok"}


def _resolve_session_type(assistant_id: str) -> str:
    aid = assistant_id.lower()
    if "tutor"   in aid: return "tutor"
    if "ielts"   in aid: return "ielts"
    if "friendly" in aid or "chat" in aid or "buddy" in aid: return "friendly"
    logger.warning(
        "Unknown assistant id, defaulting to friendly",
        extra={"assistant_id": assistant_id},
    )
    return "friendly"


def _compute_aggregate_scores(scores: list[dict]) -> dict:
    if not scores:
        return {}

    def avg(key: str) -> float | None:
        vals = [s[key] for s in scores if s.get(key) is not None]
        return round(sum(vals) / len(vals), 2) if vals else None

    return {
        "avg_pronunciation": avg("pronunciation"),
        "avg_fluency":       avg("fluency"),
        "avg_grammar":       avg("grammar"),
        "avg_vocabulary":    avg("vocabulary"),
    }