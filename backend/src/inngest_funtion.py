"""
Inngest background job definitions.
Registered with FastAPI via inngest.fast_api.serve().

All post-session processing happens here:
    session.ended →
        Step 1: Generate report + tasks
        Step 2: Update speech profile
        Step 3: Store session-level RAG memories
        Step 4: Mark session as completed

Each step is independently retried by Inngest on failure.
"""

import inngest
from src.lib.inngest import inngest_client
from src.tools.generate_report import run_generate_report
from src.tools.update_profile import run_update_profile
from src.services.report.improvement_rag import store_session_memories
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


@inngest_client.create_function(
    fn_id="post-session-pipeline",
    trigger=inngest.TriggerEvent(event="session.ended"),
    retries=3,
)
async def post_session_pipeline(
    ctx: inngest.Context,
    step: inngest.Step,
) -> dict:
    """
    Full post-session processing pipeline.
    Triggered when any voice session ends (tutor, ielts, friendly).

    Steps are individually retried — if step 2 fails,
    step 1 does not re-run.
    """
    session_id = ctx.event.data["session_id"]
    user_id = ctx.event.data["user_id"]
    session_type = ctx.event.data.get("session_type", "tutor")
    vapi_call_id = ctx.event.data.get("vapi_call_id")

    logger.info(
        "Post-session pipeline started",
        extra={
            "session_id": session_id,
            "user_id": user_id,
            "session_type": session_type,
            "vapi_call_id": vapi_call_id,
        },
    )

    # ── Step 1: Generate report + tasks ──
    # Only for tutor and ielts sessions
    report = None
    if session_type in ("tutor", "ielts"):
        logger.info("[PIPELINE_TRACE] step 1 start: generate report and tasks", extra={"session_id": session_id})
        report = await step.run(
            "generate-report-and-tasks",
            lambda: run_generate_report(
                session_id=session_id,
                user_id=user_id,
            ),
        )
        logger.info(
            "Step 1 complete: report generated",
            extra={
                "session_id": session_id,
                "report_id": report.get("report_id"),
            },
        )

    # ── Step 2: Update speech profile ──
    logger.info("[PIPELINE_TRACE] step 2 start: update speech profile", extra={"session_id": session_id})
    await step.run(
        "update-speech-profile",
        lambda: run_update_profile(
            user_id=user_id,
            session_id=session_id,
        ),
    )
    logger.info(
        "Step 2 complete: speech profile updated",
        extra={"session_id": session_id},
    )

    # ── Step 3: Store session-level RAG memories ──
    if report:
        logger.info("[PIPELINE_TRACE] step 3 start: store session memories", extra={"session_id": session_id})
        await step.run(
            "store-session-memories",
            lambda: store_session_memories(
                user_id=user_id,
                session_id=session_id,
                report=report,
            ),
        )
        logger.info(
            "Step 3 complete: session memories stored",
            extra={"session_id": session_id},
        )

    # ── Step 4: Mark session as completed ──
    logger.info("[PIPELINE_TRACE] step 4 start: mark session completed", extra={"session_id": session_id})
    await step.run(
        "mark-session-completed",
        lambda: _mark_session_completed(session_id),
    )
    logger.info(
        "Step 4 complete: session marked completed",
        extra={"session_id": session_id, "pipeline_status": "complete"},
    )

    return {
        "session_id": session_id,
        "report_id":  report.get("report_id") if report else None,
        "status":     "complete",
    }


@inngest_client.create_function(
    fn_id="xp-award-pipeline",
    trigger=inngest.TriggerEvent(event="task.completed"),
    retries=2,
)
async def xp_award_pipeline(
    ctx: inngest.Context,
    step: inngest.Step,
) -> dict:
    """
    Award XP when a daily task is completed.
    Triggered by PATCH /tasks/{id}/complete.
    """
    task_id  = ctx.event.data["task_id"]
    user_id  = ctx.event.data["user_id"]
    xp_reward = ctx.event.data.get("xp_reward", 20)

    await step.run(
        "insert-xp-record",
        lambda: _insert_xp(
            user_id=user_id,
            xp_earned=xp_reward,
            reason="task_completed",
            source_id=task_id,
        ),
    )

    logger.info(
        "XP awarded",
        extra={"user_id": user_id, "xp": xp_reward, "task_id": task_id},
    )
    return {"user_id": user_id, "xp_earned": xp_reward}


# ── Helper functions (called inside step.run) ──

def _mark_session_completed(session_id: str) -> None:
    db = get_service_client()
    db.table("sessions").update(
        {"status": "completed"}
    ).eq("id", session_id).execute()


def _insert_xp(
    user_id: str,
    xp_earned: int,
    reason: str,
    source_id: str,
) -> None:
    db = get_service_client()
    db.table("user_xp").insert({
        "user_id":   user_id,
        "xp_earned": xp_earned,
        "reason":    reason,
        "source_id": source_id,
    }).execute()
