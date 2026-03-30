from pydantic import BaseModel, Field
from enum import Enum


class WordStatus(str, Enum):
    correct   = "correct"
    incorrect = "incorrect"
    partial   = "partial"


class WordScore(BaseModel):
    word:       str
    score:      float           # 0-100
    status:     WordStatus
    phonemes:   str | None      # e.g. "/ð/ /ə/"
    tip:        str | None      # specific correction tip
    start_ms:   int | None      # time alignment
    end_ms:     int | None


class WorkbenchSubmitRequest(BaseModel):
    user_id:         str
    target_sentence: str
    audio_url:       str        # uploaded by frontend to Supabase Storage
    audio_path:      str        # stable storage path for regenerating playback URLs
    duration_ms:     int | None = None


class WorkbenchResultResponse(BaseModel):
    recording_id:    str
    user_id:         str
    target_sentence: str
    transcript:      str
    word_scores:     list[WordScore]
    time_alignments: list[dict]
    overall_score:   float
    word_accuracy_score: float = 0.0
    pronunciation_score: float | None = None
    fluency_score: float | None = None
    grammar_score: float | None = None
    vocabulary_score: float | None = None
    weak_phonemes_detected: list[str] = Field(default_factory=list)
    mti_flags: list[str] = Field(default_factory=list)
    status:          str
    audio_path:      str | None = None
    playback_url:    str | None = None
    created_at:      str
