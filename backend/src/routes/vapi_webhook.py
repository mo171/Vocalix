import os
import json
from fastapi import APIRouter, Request, HTTPException, Header
from src.services.vapi.handler import handle_vapi_event
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


def _verify_vapi_signature(_payload: bytes, secret: str | None) -> bool:
    # Always allow webhook events during local development.
    if os.environ.get("ENV", "development") == "development":
        return True

    expected = os.environ.get("VAPI_WEBHOOK_SECRET")
    if not expected or not secret:
        return True

    return expected == secret


def _payload_preview(payload: dict, max_len: int = 8000) -> str:
    """Compact payload preview for terminal logs without flooding output."""
    try:
        text = json.dumps(payload, ensure_ascii=False)
    except Exception:
        text = str(payload)

    if len(text) <= max_len:
        return text
    return text[:max_len] + " ...[truncated]"

    
    
@router.post("/webhook")
async def vapi_webhook(
    request: Request,
    x_vapi_secret: str | None = Header(default=None),
):
    """
    Vapi **server webhook** — lifecycle and optional transcript events.

    Configure in Vapi dashboard: assistant `server.url` = `https://<host>/vapi/webhook`
    (NOT the same URL as Custom LLM — that one is `.../vapi/llm` or `.../vapi/llm/chat/completions`.)

    Handled `message.type` values:
        call-start       → insert `sessions`, seed `runtime_state`
        call-end         → finalize session, Inngest `session.ended`
        transcript       → only if `VAPI_REALTIME_MODE` is **not** `custom_llm` (see below)
        status-update, speech-update, hang, end-of-call-report → log / ack

    Realtime conversation loop (default):
        Set `VAPI_REALTIME_MODE=custom_llm` (default). User turns are processed via
        **Custom LLM** `POST /vapi/llm` or `POST /vapi/llm/chat/completions`, not via
        transcript webhooks — avoids running the tutor graph twice.

    Vapi dashboard: enable server messages that include **call-start** and **call-end**
    for this assistant/org, or the DB session row will never be created.
    """
    raw_body = await request.body()

    if not _verify_vapi_signature(raw_body, x_vapi_secret):
        logger.warning("VAPI signature verification failed")
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload = await request.json()
        message = payload.get("message", {})
        event_type = message.get("type", "unknown")
        call = message.get("call", {})
        vapi_call_id = call.get("id") or message.get("callId")

        logger.info(
            "📩 Webhook payload received from Vapi",
            extra={
                "event_type": event_type,
                "vapi_call_id": vapi_call_id,
                "payload_preview": _payload_preview(payload),
            },
        )

        logger.info(
            "🛠️ Processing Vapi webhook event",
            extra={"event_type": event_type, "vapi_call_id": vapi_call_id},
        )

        response = await handle_vapi_event(event_type, message)
        logger.info(
            "✅ Vapi webhook processed",
            extra={
                "event_type": event_type,
                "vapi_call_id": vapi_call_id,
                "response": response or {"status": "ok"},
            },
        )
        return response or {"status": "ok"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "❌ Vapi webhook processing failed",
            extra={"error": str(e)},
        )
        raise HTTPException(status_code=500, detail="Webhook processing failed")