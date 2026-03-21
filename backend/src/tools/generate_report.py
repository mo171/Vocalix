from src.services.report.generator import generate_session_report
from src.services.report.task_generator import generate_daily_tasks
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def run_generate_report(
    session_id: str,
    user_id: str,
) -> dict:
    """
    LangGraph tool node + Inngest step wrapper.
    Generates report then immediately generates tasks from it.

    Returns:
    {
        "report_id": str,
        "weakest_dimension": str,
        "tasks": list[dict],
        ...report fields
    }
    """
    # Generate report
    report = await generate_session_report(
        session_id=session_id,
        user_id=user_id,
    )

    # Generate tasks from report
    tasks = await generate_daily_tasks(
        user_id=user_id,
        session_id=session_id,
        report_id=report["report_id"],
        weakest_dimension=report["weakest_dimension"],
    )

    logger.info(
        "Report and tasks generated",
        extra={
            "session_id": session_id,
            "report_id":  report["report_id"],
            "task_count": len(tasks),
        },
    )

    return {
        **report,
        "tasks": tasks,
    }