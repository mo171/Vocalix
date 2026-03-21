from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


class AuthSyncRequest(BaseModel):
    user_id: str
    email: EmailStr
    full_name: str | None = None
    avatar_url: str | None = None


class AuthSyncResponse(BaseModel):
    user_id: str
    onboarding_completed: bool
    onboarding_step: str
    proficiency_level: str
    subscription_status: str


@router.post("/sync", response_model=AuthSyncResponse)
async def sync_user(payload: AuthSyncRequest):
    db = get_service_client()
    try:
        # Upsert user
        db.table("users").upsert(
            {
                "id":        payload.user_id,
                "email":     payload.email,
                "full_name": payload.full_name,
                "avatar_url": payload.avatar_url,
            },
            on_conflict="id",
        ).execute()

        # Create speech_profile if missing
        existing = (
            db.table("speech_profiles")
            .select("id")
            .eq("user_id", payload.user_id)
            .execute()          # ← use execute() not maybe_single()
        )
        if not existing.data:
            db.table("speech_profiles").insert(
                {"user_id": payload.user_id}
            ).execute()

        # Fetch user — use execute() not single()
        result = (
            db.table("users")
            .select(
                "id, onboarding_completed, onboarding_step, "
                "proficiency_level, subscription_status"
            )
            .eq("id", payload.user_id)
            .execute()
        )

        # Guard against empty result
        if not result.data:
            raise HTTPException(status_code=404, detail="User not found after upsert")

        data = result.data[0]   # ← take first row

        logger.info("User synced", extra={"user_id": payload.user_id})

        return AuthSyncResponse(
            user_id=data["id"],
            onboarding_completed=data["onboarding_completed"],
            onboarding_step=data["onboarding_step"],
            proficiency_level=data["proficiency_level"],
            subscription_status=data["subscription_status"],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "Auth sync failed",
            extra={"user_id": payload.user_id, "error": str(e)},
        )
        raise HTTPException(status_code=500, detail="Auth sync failed")