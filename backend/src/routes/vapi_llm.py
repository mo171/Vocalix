"""
Vapi Custom LLM routes.

Vapi may POST to either:
  - POST /vapi/llm
  - POST /vapi/llm/chat/completions   (OpenAI-style path when model.url is base .../vapi/llm)

Always keep both handlers in sync — they delegate to the same logic.
"""
from fastapi import APIRouter, Request

from src.agents.tutor_agent import run_tutor_turn
from src.agents.friendly_agent import run_friendly_turn
from src.services.vapi.session_state import get_session_state, set_session_state
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/llm")
async def vapi_custom_llm(request: Request):
    """Custom LLM entry (some Vapi configs POST here)."""
    body = await request.json()
    return await process_vapi_llm_body(body)


@router.post("/llm/chat/completions")
async def vapi_openai_chat_completions(request: Request):
    """
    OpenAI-compatible completions path.
    Vapi often appends /chat/completions to the model URL you configure
    (e.g. model.url = https://host/vapi/llm → POST https://host/vapi/llm/chat/completions).
    """
    body = await request.json()
    return await process_vapi_llm_body(body)


async def process_vapi_llm_body(body: dict) -> dict:
    """
    Run one assistant turn: load session by vapi_call_id, branch tutor vs friendly, persist state.
    """
    messages = body.get("messages", [])
    call = _extract_call_object(body)
    metadata = (call.get("metadata") or {}) if isinstance(call, dict) else {}
    user_id = metadata.get("user_id")
    vapi_call_id = _extract_vapi_call_id(body)

    if not vapi_call_id:
        logger.warning("VAPI LLM request missing call id", extra={"keys": list(body.keys())[:20]})
        return _stream_response("Let's continue. Could you repeat that?")

    user_messages = [m for m in messages if m.get("role") == "user"]
    if not user_messages:
        return _stream_response("Hello! How are you feeling today?")

    last_user_msg = user_messages[-1].get("content", "")
    if not isinstance(last_user_msg, str):
        last_user_msg = str(last_user_msg)

    db = get_service_client()
    try:
        session_result = (
            db.table("sessions")
            .select("id, user_id, type")
            .eq("vapi_call_id", vapi_call_id)
            .maybe_single()
            .execute()
        )
    except Exception as e:
        logger.error(
            "Failed loading VAPI session",
            extra={"error": str(e), "vapi_call_id": vapi_call_id},
        )
        return _stream_response("I'm having trouble loading your session. Please try again.")

    session = session_result.data
    if not session:
        # call-start webhook may not have run yet, or call id mismatch
        return _stream_response("Hi! I'm Aria, your English tutor. How are you feeling today?")

    session_id = session["id"]
    session_type = session.get("type") or metadata.get("session_type") or "friendly"

    state = await get_session_state(session_id)
    if not state:
        state = {
            "session_id": session_id,
            "user_id": session.get("user_id") or user_id,
            "session_type": session_type,
            "proficiency_level": "beginner",
            "turn_index": 0,
            "message_history": [],
        }
    if not state.get("user_id"):
        logger.warning("VAPI session state missing user_id", extra={"session_id": session_id})
        return _stream_response("I couldn't identify your session user. Please restart the call.")

    turn_index = state.get("turn_index", 0)
    history = state.get("message_history", [])

    if session_type == "tutor":
        result = await run_tutor_turn(
            session_id=session_id,
            user_id=state["user_id"],
            proficiency_level=state.get("proficiency_level", "beginner"),
            user_transcript=last_user_msg,
            turn_index=turn_index,
            message_history=history,
        )
    elif session_type == "friendly":
        result = await run_friendly_turn(
            session_id=session_id,
            user_id=state["user_id"],
            user_transcript=last_user_msg,
            turn_index=turn_index,
            message_history=history,
        )
    else:
        result = {
            "assistant_response": "Let's keep practicing. Tell me more.",
            "messages": history,
        }

    await set_session_state(
        session_id,
        {
            **state,
            "turn_index": turn_index + 1,
            "message_history": result.get("messages", history),
        },
    )

    response_text = result.get("assistant_response", "Tell me more!")
    return _stream_response(response_text)


def _extract_call_object(body: dict) -> dict:
    call = body.get("call")
    if isinstance(call, dict):
        return call
    # Some payloads nest under message
    msg = body.get("message") or {}
    if isinstance(msg, dict):
        c = msg.get("call")
        if isinstance(c, dict):
            return c
    return {}


def _extract_vapi_call_id(body: dict) -> str | None:
    call = _extract_call_object(body)
    message = body.get("message") or {}
    if not isinstance(message, dict):
        message = {}
    return (
        call.get("id")
        or message.get("callId")
        or body.get("callId")
    )


def _stream_response(text: str) -> dict:
    """OpenAI chat.completion-shaped JSON (non-streaming)."""
    return {
        "id": "vocalyx-response",
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": text,
                },
                "finish_reason": "stop",
            }
        ],
    }
