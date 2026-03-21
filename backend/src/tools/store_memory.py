from src.agents.rag_agent import store_and_retrieve
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def run_store_memory(
    user_id: str,
    session_id: str,
    turn_id: str,
    transcript: str,
    grammar_errors: list[dict],
    vocabulary_suggestions: list[dict],
    weak_phonemes: list[str],
    mti_flags: list[str],
) -> str:
    """
    LangGraph tool node wrapper.
    Store turn memories + return fresh RAG context.
    Called after score_turn completes inside tutor/ielts agents.
    """
    context = await store_and_retrieve(
        user_id=user_id,
        session_id=session_id,
        turn_id=turn_id,
        transcript=transcript,
        grammar_errors=grammar_errors,
        vocabulary_suggestions=vocabulary_suggestions,
        weak_phonemes=weak_phonemes,
        mti_flags=mti_flags,
        query_text=transcript,
    )

    logger.info(
        "Memories stored and context refreshed",
        extra={"turn_id": turn_id, "user_id": user_id},
    )
    return context