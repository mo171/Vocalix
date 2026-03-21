from pydantic import BaseModel
from enum import Enum


class MemoryType(str, Enum):
    pronunciation_error = "pronunciation_error"
    grammar_pattern     = "grammar_pattern"
    vocabulary_gap      = "vocabulary_gap"
    mti_pattern         = "mti_pattern"
    improvement         = "improvement"


class RAGMemoryCreate(BaseModel):
    user_id: str
    session_id: str | None = None
    turn_id: str | None = None
    content: str
    memory_type: MemoryType
    metadata: dict = {}


class RAGMemoryRecord(BaseModel):
    id: str
    user_id: str
    session_id: str | None = None
    turn_id: str | None = None
    content: str
    memory_type: MemoryType
    metadata: dict
    created_at: str


class RAGQuery(BaseModel):
    user_id: str
    query_text: str
    memory_type: MemoryType | None = None   # optional filter by type
    top_k: int = 5
    similarity_threshold: float = 0.75


class RAGResult(BaseModel):
    memories: list[RAGMemoryRecord]
    context_string: str                     # formatted for LLM prompt injection