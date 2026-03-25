from pydantic import BaseModel
from enum import Enum


class SessionTypeEnum(str, Enum):
    tutor = "tutor"
    friendly = "friendly"
    ielts = "ielts"
    workbench = "workbench"


class SessionStatusEnum(str, Enum):
    active = "active"
    processing = "processing"
    completed = "completed"
    error = "error"


class SessionStartRequest(BaseModel):
    user_id: str
    type: SessionTypeEnum
    vapi_call_id: str | None = None


class SessionStartResponse(BaseModel):
    session_id: str
    user_id: str
    type: SessionTypeEnum
    status: SessionStatusEnum
    started_at: str


class SessionCloseRequest(BaseModel):
    session_id: str
    vapi_call_id: str | None = None
    ended_reason: str | None = None


class SessionCloseResponse(BaseModel):
    session_id: str
    status: SessionStatusEnum
    duration_seconds: int | None = None
    message: str


class SessionResponse(BaseModel):
    session_id: str
    user_id: str
    type: SessionTypeEnum
    status: SessionStatusEnum
    avg_pronunciation: float | None = None
    avg_fluency: float | None = None
    avg_grammar: float | None = None
    avg_vocabulary: float | None = None
    started_at: str
    ended_at: str | None = None
    duration_seconds: int | None = None


class SessionAgendaRequest(BaseModel):
    user_id: str
    selected_topics: list[str]
    vapi_call_id: str | None = None


class SessionAgendaResponse(BaseModel):
    user_id: str
    selected_topics: list[str]
    agenda_override_source: str
    attached_to_session: bool