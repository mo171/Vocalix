import json
from langchain_core.messages import SystemMessage, HumanMessage
from src.lib.openai import llm_invoke
from src.prompt.scoring_vocabulary import VOCABULARY_SCORE_PROMPT
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def score_vocabulary(transcript: str) -> dict:
    """
    LLM-based vocabulary scoring.
    Returns:
    {
        "score": float (0-100),
        "suggestions": [{"used": str, "alternatives": [str]}]
    }
    """
    messages = [
        SystemMessage(content=VOCABULARY_SCORE_PROMPT),
        HumanMessage(content=f"Transcript: {transcript}"),
    ]

    try:
        raw = await llm_invoke(messages, temperature=0.1, json_mode=True)
        data = json.loads(raw)
        return {
            "score": float(data.get("score", 70.0)),
            "suggestions": data.get("suggestions", []),
        }
    except Exception as e:
        logger.error("Vocabulary scoring failed", extra={"error": str(e)})
        return {"score": 70.0, "suggestions": []}