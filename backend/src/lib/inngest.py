import os
from inngest import Inngest, Event
from src.lib.logger import get_logger

logger = get_logger(__name__)

inngest_client = Inngest(
    app_id="vocalyx-backend",
    event_key=os.environ.get("INNGEST_EVENT_KEY", ""),
    is_production=os.environ.get("ENV", "development") == "production",
)


async def send_event(name: str, data: dict) -> None:
    """
    Fire an Inngest event.

    Events:
        session.ended        → post_session_pipeline
        task.completed       → xp_award_pipeline
    """
    await inngest_client.send(Event(name=name, data=data))
    logger.info("Inngest event fired", extra={"event": name})