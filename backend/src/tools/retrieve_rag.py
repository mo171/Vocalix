from src.agents.rag_agent import retrieve_context_for_session
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def run_retrieve_rag(
    user_id: str,
    query_text: str | None = None,
    top_k: int = 8,
) -> str:
    """
    LangGraph tool node wrapper for RAG retrieval.
    Called inside tutor_agent, ielts_agent nodes
    before generating a response.

    Returns formatted context string ready
    for injection into LLM system prompt.
    """
    context = await retrieve_context_for_session(
        user_id=user_id,
        query_text=query_text,
        top_k=top_k,
    )

    logger.info(
        "RAG context retrieved for agent",
        extra={
            "user_id": user_id,
            "has_context": bool(context),
            "context_length": len(context),
        },
    )
    return context