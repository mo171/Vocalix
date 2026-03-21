from src.services.scoring.grammar import generate_correction
from src.models.correction import TurnCorrectionRecord, CorrectionType, CorrectionSeverity
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def run_correct_turn(
    turn_id: str,
    session_id: str,
    transcript: str,
    grammar_errors: list[dict],
    vocabulary_suggestions: list[dict],
) -> TurnCorrectionRecord:
    """
    Generate a correction for a user turn.
    Uses LLM to produce a corrected version of the sentence
    with a short, friendly explanation.
    Persists to turn_corrections table.
    """
    db = get_service_client()

    correction_data = await generate_correction(
        original=transcript,
        grammar_errors=grammar_errors,
        vocabulary_suggestions=vocabulary_suggestions,
    )

    # Determine severity from grammar errors
    if not grammar_errors and not vocabulary_suggestions:
        severity = CorrectionSeverity.minor
        correction_type = CorrectionType.fluency
    elif any(e.get("type") == "tense" for e in grammar_errors):
        severity = CorrectionSeverity.major
        correction_type = CorrectionType.grammar
    elif grammar_errors:
        severity = CorrectionSeverity.moderate
        correction_type = CorrectionType.grammar
    else:
        severity = CorrectionSeverity.minor
        correction_type = CorrectionType.vocabulary

    record = TurnCorrectionRecord(
        turn_id=turn_id,
        session_id=session_id,
        original_text=transcript,
        corrected_text=correction_data["corrected"],
        explanation=correction_data["explanation"],
        correction_type=correction_type,
        severity=severity,
        delivered=False,
    )

    db.table("turn_corrections").insert({
        "turn_id": turn_id,
        "session_id": session_id,
        "original_text": record.original_text,
        "corrected_text": record.corrected_text,
        "explanation": record.explanation,
        "correction_type": record.correction_type.value,
        "severity": record.severity.value,
        "delivered": False,
    }).execute()

    logger.info(
        "Correction generated and persisted",
        extra={
            "turn_id": turn_id,
            "severity": severity.value,
            "type": correction_type.value,
        },
    )

    return record