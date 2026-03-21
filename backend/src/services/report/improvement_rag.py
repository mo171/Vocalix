"""
Post-session RAG memory generation.
Stores session-level insights (not turn-level).
Called as final step in post_session_pipeline.
"""

from src.models.rag import RAGMemoryCreate, MemoryType
from src.services.rag.store import store_memory
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def store_session_memories(
    user_id: str,
    session_id: str,
    report: dict,
) -> None:
    """
    Derive and store session-level RAG memories.
    These complement turn-level memories stored during the session.

    Memory types stored here:
    - improvement: what went well
    - grammar_pattern: from improvement_phrases
    - vocabulary_gap: from vocabulary_suggestions
    """
    memories_stored = 0

    # Store improvement memory
    if report.get("agent_feedback"):
        await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            content=f"Session feedback: {report['agent_feedback']}",
            memory_type=MemoryType.improvement,
            metadata={
                "confidence_score": report.get("confidence_score"),
                "summary":          report.get("summary"),
            },
        ))
        memories_stored += 1

    # Store improvement phrases as vocabulary memories
    for phrase in report.get("improvement_phrases", []):
        await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            content=f"Phrase to practice: '{phrase}'",
            memory_type=MemoryType.vocabulary_gap,
            metadata={"source": "improvement_phrases"},
        ))
        memories_stored += 1

    # Store improvement plan focus
    plan = report.get("improvement_plan", {})
    if plan.get("focus"):
        await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            content=(
                f"Improvement focus: {plan['focus']}. "
                f"Reason: {plan.get('reason', '')}"
            ),
            memory_type=MemoryType.improvement,
            metadata={"improvement_plan": plan},
        ))
        memories_stored += 1

    logger.info(
        "Session memories stored",
        extra={
            "user_id":          user_id,
            "session_id":       session_id,
            "memories_stored":  memories_stored,
        },
    )