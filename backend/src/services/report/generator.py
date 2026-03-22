import json
from datetime import date, timedelta
from langchain_core.messages import SystemMessage, HumanMessage
from src.prompt.report_gen import build_report_prompt
from src.lib.openai import llm_invoke
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def generate_session_report(
    session_id: str,
    user_id: str,
) -> dict:
    """
    Generate and persist a session report.

    Steps:
    1. Fetch session aggregate scores
    2. Fetch all user turns (transcript reconstruction)
    3. Fetch all corrections made during session
    4. Fetch user proficiency
    5. LLM generate report
    6. Persist to session_reports
    7. Return report dict with report_id
    """
    db = get_service_client()

    # 1. Session scores + metadata
    session_result = (
        db.table("sessions")
        .select(
            "avg_pronunciation, avg_fluency, avg_grammar, "
            "avg_vocabulary, duration_seconds, type, vapi_call_data"
        )
        .eq("id", session_id)
        .single()
        .execute()
    )
    session = session_result.data
    vapi_summary = _extract_vapi_summary(session.get("vapi_call_data"))
    vapi_transcript = _extract_vapi_transcript(session.get("vapi_call_data"))

    # 2. Reconstruct transcript from user turns
    turns_result = (
        db.table("session_turns")
        .select("turn_index, speaker, text")
        .eq("session_id", session_id)
        .eq("speaker", "user")
        .order("turn_index")
        .execute()
    )
    user_turns = turns_result.data or []
    transcript = "\n".join(
        f"Turn {t['turn_index']}: {t['text']}"
        for t in user_turns
        if t.get("text")
    )
    merged_transcript = transcript or vapi_transcript

    # 3. Fetch corrections
    corrections_result = (
        db.table("turn_corrections")
        .select("original_text, corrected_text, explanation, correction_type, severity")
        .eq("session_id", session_id)
        .execute()
    )
    corrections = corrections_result.data or []
    corrections_str = "\n".join(
        f"- [{c['correction_type']}|{c['severity']}] "
        f"'{c['original_text']}' → '{c['corrected_text']}' ({c['explanation']})"
        for c in corrections
    ) or "No corrections recorded"

    # 4. User proficiency
    user_result = (
        db.table("users")
        .select("proficiency_level")
        .eq("id", user_id)
        .single()
        .execute()
    )
    proficiency = user_result.data.get("proficiency_level", "novice")

    # 5. Build prompt and call LLM
    prompt = build_report_prompt(
        proficiency_level=proficiency,
        duration_seconds=session.get("duration_seconds") or 0,
        avg_pronunciation=session.get("avg_pronunciation") or 70.0,
        avg_fluency=session.get("avg_fluency") or 70.0,
        avg_grammar=session.get("avg_grammar") or 70.0,
        avg_vocabulary=session.get("avg_vocabulary") or 70.0,
        transcript=merged_transcript or "No transcript available",
        corrections=corrections_str,
        vapi_summary=vapi_summary,
    )

    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content="Generate the session report now."),
    ]

    raw = await llm_invoke(messages, temperature=0.3, json_mode=True)

    try:
        report_data = json.loads(raw)
    except json.JSONDecodeError as e:
        logger.error("Report JSON parse failed", extra={"error": str(e), "raw": raw[:200]})
        report_data = _fallback_report(session)

    # Determine weakest dimension
    scores = {
        "pronunciation": session.get("avg_pronunciation") or 0,
        "fluency":       session.get("avg_fluency") or 0,
        "grammar":       session.get("avg_grammar") or 0,
        "vocabulary":    session.get("avg_vocabulary") or 0,
    }
    weakest = min(scores, key=scores.get)

    # 6. Persist report
    insert_result = (
        db.table("session_reports")
        .insert({
            "session_id":             session_id,
            "user_id":                user_id,
            "improvement_phrases":    report_data.get("improvement_phrases", []),
            "vocabulary_suggestions": report_data.get("vocabulary_suggestions", []),
            "agent_feedback":         report_data.get("agent_feedback", ""),
            "confidence_score":       report_data.get("confidence_score", 70.0),
            "weakest_dimension":      weakest,
            "improvement_plan":       report_data.get("improvement_plan", {}),
            "summary":                report_data.get("summary", ""),
            "generated_by":           "report_agent",
        })
        .execute()
    )
    report_id = insert_result.data[0]["id"]

    logger.info(
        "Session report generated",
        extra={
            "report_id":         report_id,
            "session_id":        session_id,
            "weakest_dimension": weakest,
        },
    )

    return {
        "report_id":              report_id,
        "weakest_dimension":      weakest,
        "improvement_phrases":    report_data.get("improvement_phrases", []),
        "vocabulary_suggestions": report_data.get("vocabulary_suggestions", []),
        "agent_feedback":         report_data.get("agent_feedback", ""),
        "confidence_score":       report_data.get("confidence_score", 70.0),
        "improvement_plan":       report_data.get("improvement_plan", {}),
        "summary":                report_data.get("summary", ""),
        "scores":                 scores,
    }


def _fallback_report(session: dict) -> dict:
    """Fallback if LLM output fails to parse."""
    return {
        "improvement_phrases":    [
            "I would like to express my opinion...",
            "In my perspective, this is important because...",
            "One key reason for this is...",
        ],
        "vocabulary_suggestions": [],
        "agent_feedback":         "Great effort this session! Keep practicing consistently.",
        "confidence_score":       70.0,
        "weakest_dimension":      "fluency",
        "improvement_plan": {
            "focus":     "Consistent daily practice",
            "reason":    "Regular practice builds long-term fluency",
            "exercises": ["Read aloud for 5 minutes daily", "Record yourself speaking"],
        },
        "summary": "Session completed successfully.",
    }


def _extract_vapi_summary(vapi_call_data: object) -> str:
    if not isinstance(vapi_call_data, dict):
        return "No end-call summary provided"

    report = vapi_call_data.get("end_of_call_report")
    if not isinstance(report, dict):
        return "No end-call summary provided"

    summary = report.get("summary")
    if summary is None:
        return "No end-call summary provided"
    if isinstance(summary, str):
        cleaned = summary.strip()
        return cleaned or "No end-call summary provided"

    return str(summary)


def _extract_vapi_transcript(vapi_call_data: object) -> str:
    if not isinstance(vapi_call_data, dict):
        return ""

    report = vapi_call_data.get("end_of_call_report")
    if not isinstance(report, dict):
        return ""

    transcript = report.get("transcript")
    if transcript is None:
        return ""
    if isinstance(transcript, str):
        return transcript.strip()
    return str(transcript)