import os
from openai import AsyncOpenAI
from src.lib.logger import get_logger

logger = get_logger(__name__)

_client: AsyncOpenAI | None = None


def get_openai_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
        logger.info("OpenAI client initialised")
    return _client


async def chat_completion(
    messages: list[dict],
    model: str = "gpt-4o",
    temperature: float = 0.3,
    max_tokens: int = 1000,
    response_format: dict | None = None,
) -> str:
    """
    Single LLM call wrapper.
    Returns content string of first choice.
    Pass response_format={"type": "json_object"} for structured output.
    """
    client = get_openai_client()

    kwargs: dict = dict(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if response_format:
        kwargs["response_format"] = response_format

    response = await client.chat.completions.create(**kwargs)
    return response.choices[0].message.content


async def get_embedding(
    text: str,
    model: str = "text-embedding-3-large",
) -> list[float]:
    """
    Generate 1536-dim embedding for RAG store/retrieval.
    """
    client = get_openai_client()
    text = text.replace("\n", " ").strip()
    response = await client.embeddings.create(input=[text], model=model)
    return response.data[0].embedding