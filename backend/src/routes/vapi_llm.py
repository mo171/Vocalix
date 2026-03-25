"""
Vapi Custom LLM routes.

Vapi may POST to either:
  - POST /vapi/llm
  - POST /vapi/llm/chat/completions   (OpenAI-style path when model.url is base .../vapi/llm)

Always keep both handlers in sync — they delegate to the same logic.
"""
import os
import json
import re
from datetime import datetime, timezone
from fastapi import APIRouter, Request, HTTPException, Header
from fastapi.responses import StreamingResponse

from src.agents.tutor_agent import run_tutor_turn
from src.agents.friendly_agent import run_friendly_turn
from src.services.vapi.session_state import get_session_state, set_session_state
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger
from src.lib.inngest import send_event

logger = get_logger(__name__)
router = APIRouter()

END_CALL_SUMMARY_FUNCTION_DESCRIPTION = {
    "name": "end-call-summary",
    "description": (
        "Stores VAPI end-of-call summary for a completed tutor/IELTS session. "
        "The backend saves this summary for report generation context and retries the "
        "Inngest report pipeline only when previous enqueue failed."
    ),
    "input_schema": {
        "type": "object",
        "required": ["call_id", "summary"],
        "properties": {
            "call_id": {"type": "string", "description": "VAPI call id"},
            "summary": {
                "description": "End-of-call summary text or JSON object",
                "oneOf": [{"type": "string"}, {"type": "object"}, {"type": "array"}],
            },
            "metadata": {
                "type": "object",
                "description": "Optional VAPI call metadata (user_id, session_type)",
            },
        },
    },
}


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


async def process_vapi_llm_body(body: dict):
    """
    Run one assistant turn: load session by vapi_call_id, branch tutor vs friendly, persist state.
    """
    messages = body.get("messages", [])
    stream = bool(body.get("stream", False))
    call = _extract_call_object(body)
    metadata = (call.get("metadata") or {}) if isinstance(call, dict) else {}
    user_id = metadata.get("user_id")
    vapi_call_id = _extract_vapi_call_id(body)

    if not vapi_call_id:
        logger.warning("VAPI LLM request missing call id", extra={"keys": list(body.keys())[:20]})
        return _openai_chat_response("Let's continue. Could you repeat that?", stream=stream)

    user_messages = [m for m in messages if m.get("role") == "user"]
    if not user_messages:
        return _openai_chat_response("Hello! How are you feeling today?", stream=stream)

    last_user_msg = _normalize_openai_content(user_messages[-1].get("content", ""))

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
        return _openai_chat_response("I'm having trouble loading your session. Please try again.", stream=stream)

    session = session_result.data
    if not session:
        session = await _create_session_from_llm_call(
            db=db,
            vapi_call_id=vapi_call_id,
            call=call,
            metadata=metadata,
            fallback_user_id=user_id,
        )
    if not session:
        # call-start webhook may not have run yet, or metadata is incomplete.
        return _openai_chat_response("Hi! I'm Aria, your English tutor. How are you feeling today?", stream=stream)

    session_id = session["id"]
    session_type = session.get("type") or metadata.get("session_type") or "friendly"

    state = await get_session_state(session_id)
    if not state:
        selected_topics = _extract_selected_topics(metadata)
        state = {
            "session_id": session_id,
            "user_id": session.get("user_id") or user_id,
            "session_type": session_type,
            "proficiency_level": "beginner",
            "turn_index": 0,
            "message_history": [],
            "agenda_items": [],
            "session_focus": "",
            "weak_areas": [],
            "current_agenda_index": 0,
            "current_goal": "",
            "retry_required": False,
            "retry_attempt": 0,
            "retry_success_count": 0,
            "last_corrected_sentence": None,
            "last_error_type": None,
            "retry_targets": [],
            "last_explained_rules": [],
            "confusion_level": 0,
            "selected_topics": selected_topics,
            "agenda_override_source": "user" if selected_topics else "auto",
            "session_phase": "warmup",
            "phase_turn_budget": 0,
            "concept_plan": [],
            "concept_progress": {},
            "retry_block_active": False,
            "practice_queue": [],
            "reinforcement_log": [],
        }
    if not state.get("user_id"):
        logger.warning("VAPI session state missing user_id", extra={"session_id": session_id})
        return _openai_chat_response("I couldn't identify your session user. Please restart the call.", stream=stream)

    turn_index = state.get("turn_index", 0)
    history = state.get("message_history", [])
    selected_topics = state.get("selected_topics") or _extract_selected_topics(metadata)
    agenda_override_source = state.get("agenda_override_source") or ("user" if selected_topics else "auto")

    if selected_topics and not state.get("selected_topics"):
        state["selected_topics"] = selected_topics
        state["agenda_override_source"] = agenda_override_source

    if session_type == "tutor":
        result = await run_tutor_turn(
            session_id=session_id,
            user_id=state["user_id"],
            proficiency_level=state.get("proficiency_level", "beginner"),
            user_transcript=last_user_msg,
            turn_index=turn_index,
            message_history=history,
            agenda_items=state.get("agenda_items", []),
            session_focus=state.get("session_focus", ""),
            weak_areas=state.get("weak_areas", []),
            current_agenda_index=state.get("current_agenda_index", 0),
            current_goal=state.get("current_goal", ""),
            retry_required=state.get("retry_required", False),
            retry_attempt=state.get("retry_attempt", 0),
            retry_success_count=state.get("retry_success_count", 0),
            last_corrected_sentence=state.get("last_corrected_sentence"),
            last_error_type=state.get("last_error_type"),
            retry_targets=state.get("retry_targets", []),
            last_explained_rules=state.get("last_explained_rules", []),
            confusion_level=state.get("confusion_level", 0),
            selected_topics=selected_topics,
            agenda_override_source=agenda_override_source,
            session_phase=state.get("session_phase", "warmup"),
            phase_turn_budget=state.get("phase_turn_budget", 0),
            concept_plan=state.get("concept_plan", []),
            concept_progress=state.get("concept_progress", {}),
            retry_block_active=state.get("retry_block_active", False),
            practice_queue=state.get("practice_queue", []),
            reinforcement_log=state.get("reinforcement_log", []),
            defer_post_processing=True,
        )
        logger.info(
            "VAPI LLM tutor pipeline completed",
            extra={"session_id": session_id, "turn_index": turn_index},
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
            "agenda_items": result.get("agenda_items", state.get("agenda_items", [])),
            "session_focus": result.get("session_focus", state.get("session_focus", "")),
            "weak_areas": result.get("weak_areas", state.get("weak_areas", [])),
            "current_agenda_index": result.get("current_agenda_index", state.get("current_agenda_index", 0)),
            "current_goal": result.get("current_goal", state.get("current_goal", "")),
            "retry_required": result.get("retry_required", state.get("retry_required", False)),
            "retry_attempt": result.get("retry_attempt", state.get("retry_attempt", 0)),
            "retry_success_count": result.get("retry_success_count", state.get("retry_success_count", 0)),
            "last_corrected_sentence": result.get("last_corrected_sentence", state.get("last_corrected_sentence")),
            "last_error_type": result.get("last_error_type", state.get("last_error_type")),
            "retry_targets": result.get("retry_targets", state.get("retry_targets", [])),
            "last_explained_rules": result.get("last_explained_rules", state.get("last_explained_rules", [])),
            "confusion_level": result.get("confusion_level", state.get("confusion_level", 0)),
            "selected_topics": result.get("selected_topics", selected_topics),
            "agenda_override_source": result.get("agenda_override_source", agenda_override_source),
            "session_phase": result.get("session_phase", state.get("session_phase", "warmup")),
            "phase_turn_budget": result.get("phase_turn_budget", state.get("phase_turn_budget", 0)),
            "concept_plan": result.get("concept_plan", state.get("concept_plan", [])),
            "concept_progress": result.get("concept_progress", state.get("concept_progress", {})),
            "retry_block_active": result.get("retry_block_active", state.get("retry_block_active", False)),
            "practice_queue": result.get("practice_queue", state.get("practice_queue", [])),
            "reinforcement_log": result.get("reinforcement_log", state.get("reinforcement_log", [])),
        },
    )

    response_text = result.get("assistant_response", "Tell me more!")
    return _openai_chat_response(response_text, stream=stream)


async def _create_session_from_llm_call(
    db,
    vapi_call_id: str,
    call: dict,
    metadata: dict,
    fallback_user_id: str | None,
) -> dict | None:
    """
    Create a session lazily from Custom LLM payload when call-start webhook was missed.
    Idempotent: on duplicate insert, fetches the existing row by vapi_call_id.
    """
    user_id = metadata.get("user_id") or metadata.get("userId") or fallback_user_id
    if not user_id:
        logger.warning(
            "Cannot bootstrap session from LLM payload without user_id",
            extra={"vapi_call_id": vapi_call_id},
        )
        return None

    session_type = metadata.get("session_type") or _resolve_session_type_from_call(call)
    if session_type not in {"tutor", "friendly", "ielts", "workbench"}:
        session_type = "friendly"

    payload = {
        "user_id": user_id,
        "type": session_type,
        "agent_type": f"{session_type}_agent",
        "vapi_call_id": vapi_call_id,
        "vapi_call_data": call,
        "status": "active",
    }

    try:
        inserted = (
            db.table("sessions")
            .insert(payload)
            .execute()
        )
        rows = inserted.data or []
        if rows:
            logger.info(
                "Session bootstrapped from LLM payload",
                extra={"session_id": rows[0].get("id"), "vapi_call_id": vapi_call_id},
            )
            return {
                "id": rows[0]["id"],
                "user_id": rows[0]["user_id"],
                "type": rows[0]["type"],
            }
    except Exception as e:
        logger.warning(
            "Session bootstrap insert failed, attempting lookup",
            extra={"vapi_call_id": vapi_call_id, "error": str(e)},
        )

    existing = (
        db.table("sessions")
        .select("id, user_id, type")
        .eq("vapi_call_id", vapi_call_id)
        .maybe_single()
        .execute()
    )
    return existing.data


def _resolve_session_type_from_call(call: dict) -> str:
    assistant_id = str((call or {}).get("assistantId") or "").lower()
    if "tutor" in assistant_id:
        return "tutor"
    if "ielts" in assistant_id:
        return "ielts"
    if "friendly" in assistant_id or "chat" in assistant_id or "buddy" in assistant_id:
        return "friendly"
    return "friendly"


@router.get("/functions/end-call-summary/description")
async def get_end_call_summary_function_description():
    """VAPI Custom Function description payload for dashboard configuration."""
    return END_CALL_SUMMARY_FUNCTION_DESCRIPTION


@router.post("/functions/end-call-summary")
async def vapi_end_call_summary(
    request: Request,
    x_vapi_secret: str | None = Header(default=None),
):
    """
    VAPI Custom Function endpoint.

    Expected payload:
    {
      "call_id": "<vapi-call-id>",
      "summary": "..." | {...},
      "metadata": {"user_id": "...", "session_type": "tutor|ielts|friendly"}
    }
    """
    raw_body = await request.body()
    if not _verify_vapi_signature(raw_body, x_vapi_secret):
        raise HTTPException(status_code=401, detail="Invalid signature")

    body = await request.json()
    call_id = _extract_vapi_call_id(body) or body.get("call_id") or body.get("callId")
    summary_value = (
        body.get("summary")
        or body.get("summaryText")
        or (body.get("input") or {}).get("summary")
    )

    if not call_id:
        raise HTTPException(status_code=400, detail="Missing call_id")
    if summary_value is None:
        raise HTTPException(status_code=400, detail="Missing summary")

    summary = _normalize_summary(summary_value)
    db = get_service_client()
    session_result = (
        db.table("sessions")
        .select("id, user_id, type, status, ended_at, duration_seconds, vapi_call_id, vapi_call_data")
        .eq("vapi_call_id", call_id)
        .maybe_single()
        .execute()
    )
    session = session_result.data
    if not session:
        logger.warning("VAPI summary endpoint session not found", extra={"call_id": call_id})
        return {
            "status": "ignored",
            "reason": "session_not_found",
            "call_id": call_id,
        }

    call_data = session.get("vapi_call_data") or {}
    if not isinstance(call_data, dict):
        call_data = {"raw": str(call_data)}
    call_data["end_of_call_report"] = {
        "summary": summary,
        "received_at": datetime.now(timezone.utc).isoformat(),
        "source": "vapi_function",
    }

    db.table("sessions").update({
        "vapi_call_data": call_data,
    }).eq("id", session["id"]).execute()

    requeue_status = "not_needed"
    if session.get("status") == "error" and session.get("type") in ("tutor", "ielts"):
        report_exists = (
            db.table("session_reports")
            .select("id")
            .eq("session_id", session["id"])
            .maybe_single()
            .execute()
        ).data

        if not report_exists:
            try:
                await send_event("session.ended", {
                    "session_id": session["id"],
                    "user_id": session["user_id"],
                    "session_type": session.get("type"),
                    "ended_reason": "summary_retry",
                    "duration_seconds": session.get("duration_seconds") or 0,
                    "vapi_call_id": session.get("vapi_call_id") or call_id,
                })
                db.table("sessions").update({"status": "processing"}).eq("id", session["id"]).execute()
                requeue_status = "queued"
            except Exception as exc:
                logger.error(
                    "Failed to requeue session.ended after summary ingestion",
                    extra={"session_id": session["id"], "error": str(exc)},
                )
                requeue_status = "failed"

    return {
        "status": "ok",
        "call_id": call_id,
        "session_id": session["id"],
        "summary_len": len(summary),
        "report_requeue": requeue_status,
    }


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


def _extract_selected_topics(metadata: dict) -> list[str]:
    if not isinstance(metadata, dict):
        return []

    raw = (
        metadata.get("selected_topics")
        or metadata.get("agenda_topics")
        or metadata.get("agenda")
    )

    if isinstance(raw, str):
        parts = [p.strip() for p in re.split(r"[,|]", raw) if p and p.strip()]
        return parts

    if isinstance(raw, list):
        return [str(p).strip() for p in raw if str(p).strip()]

    return []


def _normalize_openai_content(content: object) -> str:
    """
    Normalize OpenAI message content to plain text.
    Supports plain strings and content-part arrays.
    """
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text" and isinstance(item.get("text"), str):
                    parts.append(item["text"])
                elif isinstance(item.get("content"), str):
                    parts.append(item["content"])
            elif isinstance(item, str):
                parts.append(item)
        return " ".join([p.strip() for p in parts if p and p.strip()]).strip()

    if content is None:
        return ""
    return str(content)


def _build_chat_completion_response(text: str) -> dict:
    completion_id = f"vocalyx-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    return {
        "id": completion_id,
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


def _chunk_text(text: str) -> list[str]:
    cleaned = (text or "").strip()
    if not cleaned:
        return []

    sentence_chunks = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    chunks: list[str] = []

    for sentence in sentence_chunks:
        if len(sentence) <= 120:
            chunks.append(sentence)
            continue

        words = sentence.split()
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) > 120 and current:
                chunks.append(current)
                current = word
            else:
                current = candidate
        if current:
            chunks.append(current)

    return chunks or [cleaned]


def _openai_chat_response(text: str, stream: bool):
    if not stream:
        return _build_chat_completion_response(text)

    completion_id = f"vocalyx-{int(datetime.now(timezone.utc).timestamp() * 1000)}"

    def event(payload: dict) -> str:
        return f"data: {json.dumps(payload, ensure_ascii=True)}\n\n"

    async def sse_generator():
        yield event({
            "id": completion_id,
            "object": "chat.completion.chunk",
            "choices": [{"index": 0, "delta": {"role": "assistant"}, "finish_reason": None}],
        })

        for chunk in _chunk_text(text):
            yield event({
                "id": completion_id,
                "object": "chat.completion.chunk",
                "choices": [{"index": 0, "delta": {"content": f"{chunk} "}, "finish_reason": None}],
            })

        yield event({
            "id": completion_id,
            "object": "chat.completion.chunk",
            "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
        })
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _verify_vapi_signature(_payload: bytes, secret: str | None) -> bool:
    if os.environ.get("ENV", "development") == "development":
        return True
    expected = os.environ.get("VAPI_WEBHOOK_SECRET")
    if not expected or not secret:
        return True
    return expected == secret


def _normalize_summary(summary: object) -> str:
    if isinstance(summary, str):
        return summary.strip()
    try:
        return json.dumps(summary, ensure_ascii=True)
    except Exception:
        return str(summary)
