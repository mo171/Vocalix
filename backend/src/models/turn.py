from pydantic import BaseModel


class WordAlignment(BaseModel):
    word: str
    start_ms: int
    end_ms: int
    phonemes: list[str] = []


class TurnIngestRequest(BaseModel):
    """
    Posted to /turns/ingest from VAPI webhook handler
    or directly from frontend (workbench).
    """
    session_id: str
    user_id: str
    transcript: str
    turn_index: int
    audio_url: str | None = None
    start_time_ms: int | None = None
    end_time_ms: int | None = None
    duration_ms: int | None = None
    transcript_source: str = "deepgram"


class TurnIngestResponse(BaseModel):
    turn_id: str
    session_id: str
    correction: str | None = None
    explanation: str | None = None
    scores: dict | None = None
    assistant_response: str | None = None


class TurnScoreResult(BaseModel):
    pronunciation: float
    fluency: float
    grammar: float
    vocabulary: float
    speech_rate_wpm: float | None = None
    pause_count: int | None = None
    filler_word_count: int | None = None
    filler_words: list[str] = []
    weak_phonemes_detected: list[str] = []
    mti_flags: list[str] = []
    grammar_errors: list[dict] = []
    vocabulary_suggestions: list[dict] = []