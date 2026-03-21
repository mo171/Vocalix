from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def log_agent_action(
    agent_name: str,
    action: str,
    input_data: dict,
    output_data: dict,
    session_id: str | None = None,
    turn_id: str | None = None,
    latency_ms: int | None = None,
    success: bool = True,
    error_message: str | None = None,
) -> None:
    """
    Write an entry to agent_logs table.
    Called inside LangGraph nodes for full pipeline observability.
    agent_logs has no FK constraints — safe to call anywhere.
    """
    db = get_service_client()
    try:
        db.table("agent_logs").insert({
            "session_id": session_id,
            "turn_id": turn_id,
            "agent_name": agent_name,
            "action": action,
            "input": input_data,
            "output": output_data,
            "latency_ms": latency_ms,
            "success": success,
            "error_message": error_message,
        }).execute()
    except Exception as e:
        # Never let logging failure break the pipeline
        logger.error("Agent log write failed", extra={"error": str(e)})