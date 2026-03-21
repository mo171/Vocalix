import json
from datetime import date, timedelta
from langchain_core.messages import SystemMessage, HumanMessage
from src.prompt.task_gen import build_task_prompt
from src.lib.openai import llm_invoke
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)

# Exactly 3 categories — enforced by prompt + validation
REQUIRED_CATEGORIES = {
    "pronunciation_practice",
    "confidence_building",
    "general_speaking_tips",
}


async def generate_daily_tasks(
    user_id: str,
    session_id: str,
    report_id: str,
    weakest_dimension: str,
) -> list[dict]:
    """
    Generate exactly 3 daily tasks — one per category.
    Persists to daily_tasks table.
    Returns list of created task dicts.
    """
    db = get_service_client()

    # Fetch speech profile for personalisation
    profile_result = (
        db.table("speech_profiles")
        .select("weak_phonemes, vocabulary_gaps, mti_patterns")
        .eq("user_id", user_id)
        .maybe_single()
        .execute()
    )
    profile = profile_result.data or {}

    # Fetch recent grammar errors for context
    corrections_result = (
        db.table("turn_corrections")
        .select("correction_type, original_text")
        .eq("session_id", session_id)
        .eq("correction_type", "grammar")
        .limit(5)
        .execute()
    )
    grammar_errors = [
        c["original_text"]
        for c in (corrections_result.data or [])
    ]

    # User proficiency
    user_result = (
        db.table("users")
        .select("proficiency_level")
        .eq("id", user_id)
        .single()
        .execute()
    )
    proficiency = user_result.data.get("proficiency_level", "novice")

    # Build prompt
    prompt = build_task_prompt(
        proficiency_level=proficiency,
        weakest_dimension=weakest_dimension,
        weak_phonemes=profile.get("weak_phonemes", []),
        grammar_errors=grammar_errors,
        vocabulary_gaps=profile.get("vocabulary_gaps", []),
    )

    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content="Generate the 3 daily tasks now."),
    ]

    raw = await llm_invoke(messages, temperature=0.4, json_mode=True)

    try:
        task_data = json.loads(raw)
        tasks = task_data.get("tasks", [])
    except json.JSONDecodeError as e:
        logger.error("Task JSON parse failed", extra={"error": str(e)})
        tasks = _fallback_tasks()

    # Validate — ensure exactly one of each category
    tasks = _validate_and_fix_tasks(tasks)

    # Due date = tomorrow
    due_date = (date.today() + timedelta(days=1)).isoformat()

    created_tasks = []
    for task in tasks:
        insert_result = (
            db.table("daily_tasks")
            .insert({
                "user_id":             user_id,
                "session_id":          session_id,
                "report_id":           report_id,
                "category":            task["category"],
                "title":               task["title"],
                "description":         task["description"],
                "workbench_sentence":  task.get("workbench_sentence"),
                "due_date":            due_date,
                "xp_reward":           task.get("xp_reward", 20),
            })
            .execute()
        )
        created_tasks.append(insert_result.data[0])

    logger.info(
        "Daily tasks generated",
        extra={
            "user_id":    user_id,
            "session_id": session_id,
            "task_count": len(created_tasks),
        },
    )
    return created_tasks


def _validate_and_fix_tasks(tasks: list[dict]) -> list[dict]:
    """
    Ensure exactly one task per required category.
    If LLM returns wrong structure, fill with fallbacks.
    """
    category_map = {t["category"]: t for t in tasks if "category" in t}
    fallbacks = {t["category"]: t for t in _fallback_tasks()}

    result = []
    for category in REQUIRED_CATEGORIES:
        result.append(category_map.get(category, fallbacks[category]))

    return result


def _fallback_tasks() -> list[dict]:
    return [
        {
            "category":           "pronunciation_practice",
            "title":              "Pronunciation Drill",
            "description":        "Practice the 'th' sound. Record yourself saying the workbench sentence.",
            "workbench_sentence": "The weather is very pleasant today.",
            "xp_reward":          30,
        },
        {
            "category":           "confidence_building",
            "title":              "Confidence Exercise",
            "description":        "Simulate ordering food at a restaurant. Speak for at least 30 seconds.",
            "workbench_sentence": None,
            "xp_reward":          20,
        },
        {
            "category":           "general_speaking_tips",
            "title":              "Speaking Tip: Pause with Purpose",
            "description":        "Replace filler words (um, uh) with a deliberate 1-second pause instead.",
            "workbench_sentence": None,
            "xp_reward":          20,
        },
    ]