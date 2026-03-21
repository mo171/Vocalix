import json
from langchain_core.messages import SystemMessage, HumanMessage
from src.lib.openai import get_llm_json, llm_invoke
from src.prompt.scoring_grammar import GRAMMAR_SCORE_PROMPT, CORRECTION_PROMPT
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def score_grammar(transcript: str) -> dict:
    """
    LLM-based grammar scoring.
    Returns:
    {
        "score": float (0-100),
        "errors": [{"type": str, "original": str, "corrected": str}]
    }
    """
    messages = [
        SystemMessage(content=GRAMMAR_SCORE_PROMPT),
        HumanMessage(content=f"Transcript: {transcript}"),
    ]

    try:
        raw = await llm_invoke(messages, temperature=0.1, json_mode=True)
        data = json.loads(raw)
        return {
            "score": float(data.get("score", 70.0)),
            "errors": data.get("errors", []),
        }
    except Exception as e:
        logger.error("Grammar scoring failed", extra={"error": str(e)})
        return {"score": 70.0, "errors": []}


async def generate_correction(
    original: str,
    grammar_errors: list[dict],
    vocabulary_suggestions: list[dict],
) -> dict:
    """
    Generate a corrected version of the sentence with explanation.
    Returns:
    {
        "corrected": str,
        "explanation": str
    }
    """
    errors_str = json.dumps(grammar_errors) if grammar_errors else "none"
    vocab_str = json.dumps(vocabulary_suggestions) if vocabulary_suggestions else "none"

    messages = [
        SystemMessage(content=CORRECTION_PROMPT),
        HumanMessage(content=(
            f"Original: {original}\n"
            f"Grammar errors: {errors_str}\n"
            f"Vocabulary suggestions: {vocab_str}"
        )),
    ]

    try:
        raw = await llm_invoke(messages, temperature=0.2, json_mode=True)
        data = json.loads(raw)
        return {
            "corrected": data.get("corrected", original),
            "explanation": data.get("explanation", ""),
        }
    except Exception as e:
        logger.error("Correction generation failed", extra={"error": str(e)})
        return {"corrected": original, "explanation": ""}