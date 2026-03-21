from fastapi import APIRouter, HTTPException, Query
from src.lib.supabase import get_service_client
from src.lib.inngest import send_event
from src.lib.logger import get_logger
from datetime import date

logger = get_logger(__name__)
router = APIRouter()


@router.get("/today")
async def get_today_tasks(user_id: str = Query(...)):
    """
    Return today's incomplete tasks for dashboard.
    """
    db = get_service_client()
    try:
        today = date.today().isoformat()
        result = (
            db.table("daily_tasks")
            .select("*")
            .eq("user_id", user_id)
            .eq("due_date", today)
            .eq("completed", False)
            .order("created_at")
            .execute()
        )
        return {"tasks": result.data, "date": today}
    except Exception as e:
        logger.error("Get tasks failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@router.patch("/{task_id}/complete")
async def complete_task(task_id: str):
    """
    Mark a task as complete.
    Fires Inngest task.completed event for XP award.
    """
    db = get_service_client()
    try:
        from datetime import datetime, timezone
        result = (
            db.table("daily_tasks")
            .update({
                "completed":    True,
                "completed_at": datetime.now(timezone.utc).isoformat(),
            })
            .eq("id", task_id)
            .select("user_id, xp_reward")
            .execute()
        )
        if not result.data:
            raise HTTPException(status_code=404, detail="Task not found")

        task = result.data[0]

        # Fire XP award
        await send_event("task.completed", {
            "task_id":   task_id,
            "user_id":   task["user_id"],
            "xp_reward": task["xp_reward"],
        })

        logger.info("Task completed", extra={"task_id": task_id})
        return {"task_id": task_id, "completed": True, "xp_reward": task["xp_reward"]}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Complete task failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to complete task")
