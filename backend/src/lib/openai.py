import os
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import BaseMessage
from src.lib.logger import get_logger

logger = get_logger(__name__)


def get_llm(
    temperature: float = 0.3,
    model: str = "gpt-4o",
    max_tokens: int = 1000,
) -> ChatOpenAI:
    """
    Standard LLM instance for all agent nodes and tool calls.
    LangGraph nodes call: await llm.ainvoke(messages)
    """
    return ChatOpenAI(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=os.environ["OPENAI_API_KEY"],
    )


def get_llm_json(
    temperature: float = 0.1,
    model: str = "gpt-4o-mini",
    max_tokens: int = 2000,
) -> ChatOpenAI:
    """
    LLM instance with JSON mode enforced.
    Use for: scoring, report generation, task generation —
    anywhere structured output is required.
    """
    return ChatOpenAI(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=os.environ["OPENAI_API_KEY"],
        model_kwargs={"response_format": {"type": "json_object"}},
    )


def get_embeddings() -> OpenAIEmbeddings:
    """
    Embedding model for RAG store and retrieval.
    Produces 1536-dim vectors — matches pgvector VECTOR(1536) column.
    """
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=os.environ["OPENAI_API_KEY"],
    )


async def get_embedding_vector(text: str) -> list[float]:
    """
    Convenience function: embed a single string and return the vector.
    Used by: rag/embed.py, profile/updater.py
    """
    embeddings = get_embeddings()
    text = text.replace("\n", " ").strip()
    vector = await embeddings.aembed_query(text)
    logger.info("Embedding generated", extra={"text_length": len(text)})
    return vector


async def llm_invoke(
    messages: list[BaseMessage],
    temperature: float = 0.3,
    json_mode: bool = False,
) -> str:
    """
    Single LLM call outside of a LangGraph agent.
    Use for: report gen, task gen, correction gen —
    one-shot calls that don't need a full graph.
    Returns content string.
    """
    llm = get_llm_json(temperature=temperature) if json_mode else get_llm(temperature=temperature)
    response = await llm.ainvoke(messages)
    return response.content