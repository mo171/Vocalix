from pydantic import BaseModel
from enum import Enum


class OnboardingStepEnum(str, Enum):
    speaking = "speaking"
    grammar = "grammar"
    listening = "listening"
    complete = "complete"


# ── Request Models ──

class OnboardingStartRequest(BaseModel):
    user_id: str


class SpeakingStepRequest(BaseModel):
    user_id: str
    audio_url: str          # Supabase Storage URL (uploaded by frontend)
    duration_ms: int


class GrammarStepRequest(BaseModel):
    user_id: str
    answers: dict[str, str]
    # format: {"q1": "went", "q2": "had", "q3": "has"}


class ListeningStepRequest(BaseModel):
    user_id: str
    answer: str             # selected option text


class OnboardingCompleteRequest(BaseModel):
    user_id: str


# ── Response Models ──

class OnboardingStartResponse(BaseModel):
    user_id: str
    current_step: OnboardingStepEnum
    already_completed: bool


class StepSubmitResponse(BaseModel):
    user_id: str
    step: OnboardingStepEnum
    next_step: OnboardingStepEnum
    step_score: float | None = None


class OnboardingCompleteResponse(BaseModel):
    user_id: str
    proficiency_level: str
    scoring_breakdown: dict
    message: str


# ── Internal: what the agent works with ──

class OnboardingContext(BaseModel):
    user_id: str
    speaking_audio_url: str | None = None
    speaking_duration_ms: int | None = None
    grammar_answers: dict[str, str] = {}
    listening_answer: str | None = None

    # Scores (filled by agent nodes)
    speaking_pronunciation: float | None = None
    speaking_fluency: float | None = None
    grammar_score: float | None = None
    listening_correct: bool | None = None

    # Final
    assigned_proficiency: str | None = None
    scoring_breakdown: dict = {}