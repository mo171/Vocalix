from pydantic import BaseModel


class ScoreBreakdown(BaseModel):
    pronunciation: float
    fluency: float
    grammar: float
    vocabulary: float


class AggregateScore(BaseModel):
    session_id: str
    avg_pronunciation: float
    avg_fluency: float
    avg_grammar: float
    avg_vocabulary: float
    turn_count: int


class TurnScoreRecord(BaseModel):
    turn_id: str
    session_id: str
    pronunciation: float
    fluency: float
    grammar: float
    vocabulary: float
    speech_rate_wpm: float | None = None
    filler_word_count: int | None = None
    filler_words: list[str] = []
    weak_phonemes_detected: list[str] = []
    grammar_errors: list[dict] = []
    vocabulary_suggestions: list[dict] = []