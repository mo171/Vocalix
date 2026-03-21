from pydantic import BaseModel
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
    duration_ms:     int | None = None


class WorkbenchResultResponse(BaseModel):
    recording_id:    str
    user_id:         str
    target_sentence: str
    transcript:      str
    word_scores:     list[WordScore]
    time_alignments: list[dict]
    overall_score:   float
    status:          str
    created_at:      str