from fastapi import APIRouter, HTTPException, Query
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger
from datetime import date

logger = get_logger(__name__)
router = APIRouter()


@router.get("/summary")
async def get_dashboard_summary(user_id: str = Query(...)):
    """
    Aggregated dashboard data for frontend.
    Single endpoint — avoids multiple round-trips.

    Returns:
    - proficiency_level
    - total_xp
    - speech_profile scores
    - today's tasks
    - recent sessions (last 5)
    - weekly performance (last 7 days of session scores)
    """
    db = get_service_client()

    try:
        # User + proficiency
        user_result = (
            db.table("users")
            .select("proficiency_level, subscription_status, full_name")
            .eq("id", user_id)
            .single()
            .execute()
        )
        user = user_result.data

        # Speech profile scores
        profile_result = (
            db.table("speech_profiles")
            .select(
                "avg_pronunciation, avg_fluency, avg_grammar, "
                "avg_vocabulary, total_sessions, fluency_trend, "
                "weak_phonemes, vocabulary_gaps"
            )
            .eq("user_id", user_id)
            .maybe_single()
            .execute()
        )
        profile = profile_result.data or {}

        # Total XP
        xp_result = (
            db.rpc("get_user_total_xp", {"p_user_id": user_id})
            .execute()
        )
        total_xp = xp_result.data or 0

        # Today's tasks
        today = date.today().isoformat()
        tasks_result = (
            db.table("daily_tasks")
            .select("id, category, title, description, xp_reward, completed")
            .eq("user_id", user_id)
            .eq("due_date", today)
            .order("created_at")
            .execute()
        )
        tasks = tasks_result.data or []

        # Recent sessions (last 5 completed)
        sessions_result = (
            db.table("sessions")
            .select(
                "id, type, status, avg_pronunciation, avg_fluency, "
                "avg_grammar, avg_vocabulary, duration_seconds, started_at"
            )
            .eq("user_id", user_id)
            .eq("status", "completed")
            .order("started_at", desc=True)
            .limit(5)
            .execute()
        )
        recent_sessions = sessions_result.data or []

        # Weekly performance (last 7 sessions for chart)
        weekly_result = (
            db.table("sessions")
            .select(
                "avg_fluency, avg_pronunciation, started_at"
            )
            .eq("user_id", user_id)
            .eq("status", "completed")
            .order("started_at", desc=True)
            .limit(7)
            .execute()
        )
        weekly = list(reversed(weekly_result.data or []))

        return {
            "user": {
                "full_name":          user.get("full_name"),
                "proficiency_level":  user.get("proficiency_level"),
                "subscription_status": user.get("subscription_status"),
            },
            "total_xp":       total_xp,
            "profile":        profile,
            "tasks":          tasks,
            "recent_sessions": recent_sessions,
            "weekly_performance": weekly,
        }

    except Exception as e:
        logger.error(
            "Dashboard summary failed",
            extra={"user_id": user_id, "error": str(e)},
        )
        raise HTTPException(status_code=500, detail="Failed to load dashboard")