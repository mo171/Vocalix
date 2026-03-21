import os
from inngest import Inngest
from src.lib.logger import get_logger

logger = get_logger(__name__)

inngest_client = Inngest(
    app_id="vocalyx-backend",
    api_key=os.environ.get("INNGEST_EVENT_KEY", ""),
    is_production=os.environ.get("ENV", "development") == "production",
)


async def send_event(name: str, data: dict) -> None:
    """
    Fire an Inngest event to trigger a background pipeline.

    Events:
        session.ended           → post_session_pipeline
                                  (report + tasks + profile update + RAG store)
        onboarding.completed    → onboarding_scoring_pipeline
        task.completed          → xp_award_pipeline
    """
    await inngest_client.send({"name": name, "data": data})
    logger.info("Inngest event fired", extra={"event": name})