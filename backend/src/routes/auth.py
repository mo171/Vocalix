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
    """
    Called by frontend immediately after Supabase login/signup.

    Actions:
    1. Upsert user row (safe on re-login)
    2. Create speech_profile if first time
    3. Return current state for frontend routing decisions
       (onboarding_completed drives frontend redirect logic)
    """
    db = get_service_client()

    try:
        # 1. Upsert user
        db.table("users").upsert(
            {
                "id": payload.user_id,
                "email": payload.email,
                "full_name": payload.full_name,
                "avatar_url": payload.avatar_url,
            },
            on_conflict="id",
        ).execute()

        # 2. Create speech_profile only if missing
        existing = (
            db.table("speech_profiles")
            .select("id")
            .eq("user_id", payload.user_id)
            .maybe_single()
            .execute()
        )
        if not existing.data:
            db.table("speech_profiles").insert(
                {"user_id": payload.user_id}
            ).execute()
            logger.info(
                "Speech profile created",
                extra={"user_id": payload.user_id},
            )

        # 3. Fetch current user state
        result = (
            db.table("users")
            .select(
                "id, onboarding_completed, onboarding_step, "
                "proficiency_level, subscription_status"
            )
            .eq("id", payload.user_id)
            .single()
            .execute()
        )
        data = result.data

        logger.info("User synced", extra={"user_id": payload.user_id})

        return AuthSyncResponse(
            user_id=data["id"],
            onboarding_completed=data["onboarding_completed"],
            onboarding_step=data["onboarding_step"],
            proficiency_level=data["proficiency_level"],
            subscription_status=data["subscription_status"],
        )

    except Exception as e:
        logger.error(
            "Auth sync failed",
            extra={"user_id": payload.user_id, "error": str(e)},
        )
        raise HTTPException(status_code=500, detail="Auth sync failed")