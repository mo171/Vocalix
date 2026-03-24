"""
Session state store using Supabase.
Replaces Redis for transient session state (message history, turn index).
Stored in sessions.vapi_call_data JSONB column under a 'state' key.
"""

from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def set_session_state(session_id: str, state: dict) -> None:
    """
    Persist session state to sessions table.
    Uses vapi_call_data JSONB — merges under 'runtime_state' key.
    """
    db = get_service_client()

    # Fetch existing vapi_call_data
    try:
        result = (
            db.table("sessions")
            .select("vapi_call_data")
            .eq("id", session_id)
            .maybe_single()
            .execute()
        )
    except Exception as e:
        logger.error(
            "Failed reading session before state save",
            extra={"session_id": session_id, "error": str(e)},
        )
        return
    if not result.data:
        logger.warning(
            "Cannot save session state: session not found",
            extra={"session_id": session_id},
        )
        return

    existing = result.data.get("vapi_call_data") or {}

    # Keep only a bounded message window to avoid unbounded JSON growth.
    normalized_state = dict(state)
    history = normalized_state.get("message_history")
    if isinstance(history, list) and len(history) > 30:
        normalized_state["message_history"] = history[-30:]

    # Merge runtime state
    existing["runtime_state"] = normalized_state

    try:
        db.table("sessions").update(
            {"vapi_call_data": existing}
        ).eq("id", session_id).execute()
    except Exception as e:
        logger.error(
            "Failed writing session runtime state",
            extra={"session_id": session_id, "error": str(e)},
        )
        return

    logger.info(
        "Session state saved",
        extra={"session_id": session_id, "turn_index": state.get("turn_index")},
    )


async def get_session_state(session_id: str) -> dict | None:
    """
    Retrieve runtime session state from Supabase.
    Returns None if not found.
    """
    db = get_service_client()

    try:
        result = (
            db.table("sessions")
            .select("vapi_call_data")
            .eq("id", session_id)
            .maybe_single()
            .execute()
        )
    except Exception as e:
        logger.error(
            "Failed reading session runtime state",
            extra={"session_id": session_id, "error": str(e)},
        )
        return None

    if not result.data:
        return None

    vapi_data = result.data.get("vapi_call_data") or {}
    return vapi_data.get("runtime_state")


async def clear_session_state(session_id: str) -> None:
    """
    Remove runtime state after session ends.
    Called from call-end handler.
    """
    db = get_service_client()

    try:
        result = (
            db.table("sessions")
            .select("vapi_call_data")
            .eq("id", session_id)
            .maybe_single()
            .execute()
        )
    except Exception as e:
        logger.error(
            "Failed reading session before state clear",
            extra={"session_id": session_id, "error": str(e)},
        )
        return
    if not result.data:
        logger.warning(
            "Cannot clear session state: session not found",
            extra={"session_id": session_id},
        )
        return

    existing = result.data.get("vapi_call_data") or {}
    existing.pop("runtime_state", None)

    try:
        db.table("sessions").update(
            {"vapi_call_data": existing}
        ).eq("id", session_id).execute()
    except Exception as e:
        logger.error(
            "Failed clearing session runtime state",
            extra={"session_id": session_id, "error": str(e)},
        )
