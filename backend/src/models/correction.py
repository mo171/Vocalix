from pydantic import BaseModel
from enum import Enum


class CorrectionType(str, Enum):
    grammar = "grammar"
    pronunciation = "pronunciation"
    vocabulary = "vocabulary"
    fluency = "fluency"


class CorrectionSeverity(str, Enum):
    minor = "minor"
    moderate = "moderate"
    major = "major"


class TurnCorrectionRecord(BaseModel):
    turn_id: str
    session_id: str
    original_text: str
    corrected_text: str
    explanation: str
    correction_type: CorrectionType
    severity: CorrectionSeverity
    delivered: bool = False