from pydantic import BaseModel
from typing import Any


class VAPIMessage(BaseModel):
    role: str           # "user" | "assistant" | "system" | "tool"
    content: str | None = None
    time: float | None = None
    endTime: float | None = None
    secondsFromStart: float | None = None


class VAPIArtifact(BaseModel):
    messages: list[VAPIMessage] = []
    transcript: str | None = None


class VAPICall(BaseModel):
    id: str
    orgId: str | None = None
    createdAt: str | None = None
    updatedAt: str | None = None
    type: str | None = None
    status: str | None = None
    assistantId: str | None = None
    webCallUrl: str | None = None


class VAPIWebhookPayload(BaseModel):
    """
    Root payload VAPI sends to /vapi/webhook for every event.
    message.type drives routing.
    """
    message: dict[str, Any]     # raw — we parse type first then cast


class VAPICallStartedEvent(BaseModel):
    type: str = "call-start"
    call: VAPICall


class VAPICallEndedEvent(BaseModel):
    type: str = "call-end"
    call: VAPICall
    artifact: VAPIArtifact | None = None
    endedReason: str | None = None


class VAPITranscriptEvent(BaseModel):
    """
    Fired on every user/assistant utterance (real-time transcript).
    """
    type: str = "transcript"
    role: str               # "user" | "assistant"
    transcriptType: str     # "partial" | "final"
    transcript: str
    call: VAPICall


class VAPIUserTurnPayload(BaseModel):
    """
    Internal model we build from a final user transcript event.
    Passed into turn ingestion pipeline.
    """
    session_id: str
    user_id: str
    vapi_call_id: str
    transcript: str
    turn_index: int
    start_time_ms: int | None = None
    end_time_ms: int | None = None
    audio_url: str | None = None    # populated post-session by Inngest


class VAPIResponsePayload(BaseModel):
    """
    What we return to VAPI after processing a user turn.
    VAPI speaks this correction/response back to user.
    """
    assistant_message: str
    correction: str | None = None
    explanation: str | None = None


class VAPIEndCallSummaryPayload(BaseModel):
    """Payload for POST /vapi/functions/end-call-summary."""
    call_id: str
    summary: Any
    metadata: dict[str, Any] | None = None


class VAPIEndCallSummaryResponse(BaseModel):
    status: str
    call_id: str
    session_id: str | None = None
    summary_len: int = 0
    report_requeue: str | None = None