def build_correction_response(
    original: str,
    corrected: str,
    explanation: str,
    severity: str,
) -> dict:
    """
    Build a VAPI-compatible spoken response payload.
    VAPI reads assistant_message aloud to user.

    Correction style: post-response, non-interruptive.
    Only spoken if severity is moderate or major.
    """
    if severity == "minor" or corrected == original:
        return {
            "assistant_message": "Good. Keep going.",
            "correction": None,
        }

    spoken = (
        f"Just a quick note — instead of '{original}', "
        f"try saying: '{corrected}'. {explanation}"
    )

    return {
        "assistant_message": spoken,
        "correction": corrected,
        "explanation": explanation,
    }


def build_acknowledgement_response() -> dict:
    """Neutral acknowledgement when no correction needed."""
    return {
        "assistant_message": "",
        "correction": None,
        "explanation": None,
    }