from pydantic import BaseModel, EmailStr
from enum import Enum


class ProficiencyLevel(str, Enum):
    beginner = "beginner"
    novice = "novice"
    professional = "professional"


class SubscriptionStatus(str, Enum):
    trial = "trial"
    active = "active"
    expired = "expired"
    cancelled = "cancelled"


class UserBase(BaseModel):
    user_id: str
    email: EmailStr
    full_name: str | None = None
    avatar_url: str | None = None


class UserProfile(BaseModel):
    user_id: str
    email: str
    full_name: str | None = None
    proficiency_level: ProficiencyLevel
    subscription_status: SubscriptionStatus
    onboarding_completed: bool
    onboarding_step: str
    created_at: str


class ProficiencyUpdateRequest(BaseModel):
    user_id: str
    proficiency_level: ProficiencyLevel


class ProficiencyUpdateResponse(BaseModel):
    user_id: str
    proficiency_level: ProficiencyLevel
    updated: bool