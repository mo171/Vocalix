from src.services.profile.updater import update_speech_profile
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def run_update_profile(
    user_id: str,
    session_id: str,
) -> None:
    """
    LangGraph tool node + Inngest step wrapper.
    Delegates to profile updater service.
    """
    await update_speech_profile(
        user_id=user_id,
        session_id=session_id,
    )
    logger.info(
        "Profile update complete",
        extra={"user_id": user_id, "session_id": session_id},
    )