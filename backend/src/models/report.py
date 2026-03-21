from pydantic import BaseModel
from enum import Enum


class WeakDimension(str, Enum):
    pronunciation = "pronunciation"
    fluency       = "fluency"
    grammar       = "grammar"
    vocabulary    = "vocabulary"


class DailyTaskCreate(BaseModel):
    user_id:            str
    session_id:         str
    report_id:          str
    category:           str     # task_category enum value
    title:              str
    description:        str
    workbench_sentence: str | None = None
    due_date:           str     # ISO date string
    xp_reward:          int = 20


class IELTSDimensionScores(BaseModel):
    fluency:       float
    pronunciation: float
    grammar:       float
    vocabulary:    float


class SessionReportCreate(BaseModel):
    session_id:              str
    user_id:                 str
    improvement_phrases:     list[str]
    vocabulary_suggestions:  list[str]
    agent_feedback:          str
    confidence_score:        float
    weakest_dimension:       WeakDimension
    improvement_plan:        dict
    summary:                 str
    # IE