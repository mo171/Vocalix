from src.lib.openai import get_embedding_vector
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def embed_memory(content: str) -> list[float]:
    """
    Generate 1536-dim embedding for a memory string.
    Cleans text before embedding.
    """
    cleaned = content.replace("\n", " ").strip()
    if not cleaned:
        raise ValueError("Cannot embed empty content")

    vector = await get_embedding_vector(cleaned)

    logger.info(
        "Memory embedded",
        extra={"content_length": len(cleaned)},
    )
    return vector


async def embed_query(query_text: str) -> list[float]:
    """
    Generate embedding for a retrieval query.
    Same model as embed_memory — vectors are comparable.
    """
    cleaned = query_text.replace("\n", " ").strip()
    vector = await get_embedding_vector(cleaned)
    return vector