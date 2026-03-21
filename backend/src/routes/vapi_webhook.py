import hmac
import hashlib
import os
from fastapi import APIRouter, Request, HTTPException, Header
from src.services.vapi.handler import handle_vapi_event
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


def _verify_vapi_signature(payload: bytes, secret: str | None) -> bool:
    expected = os.environ.get("VAPI_WEBHOOK_SECRET", "")

    # Dev mode — skip if no secret configured
    if not expected:
        return os.environ.get("ENV", "development") == "development"

    # Simple string match (VAPI sends header value directly)
    if secret == expected:
        return True

    # Fallback HMAC check
    try:
        mac = hmac.new(
            expected.encode(),
            payload,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(mac, secret or "")
    except Exception:
        return False

    
    
@router.post("/webhook")
async def vapi_webhook(
    request: Request,
    x_vapi_secret: str | None = Header(default=None),
):
    """
    Central VAPI webhook endpoint.
    All VAPI events arrive here — we route by message.type.

    Supported event types:
        call-start      → create session, cache state
        call-end        → close session, fire Inngest post-processing
        transcript      → ingest user turn, run scoring, return correction
        status-update   → log only
    """
    raw_body = await request.body()

    if not _verify_vapi_signature(raw_body, x_vapi_secret):
        logger.warning("VAPI signature verification failed")
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload = await request.json()
        message = payload.get("message", {})
        event_type = message.get("type", "unknown")

        logger.info("VAPI webhook received", extra={"event_type": event_type})

        response = await handle_vapi_event(event_type, message)
        return response or {"status": "ok"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("VAPI webhook processing failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Webhook processing failed")