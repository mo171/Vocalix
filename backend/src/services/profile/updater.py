from src.lib.openai import get_embedding_vector
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)

# Rolling window for fluency trend
FLUENCY_TREND_MAX = 20


async def update_speech_profile(
    user_id: str,
    session_id: str,
) -> None:
    """
    Update speech_profiles after a completed session.

    Updates:
    - Rolling avg scores (pronunciation, fluency, grammar, vocabulary)
    - weak_phonemes (union of new + existing, deduped)
    - mti_patterns (same)
    - vocabulary_gaps (from vocabulary suggestions)
    - common_filler_words (from turn_scores)
    - fluency_trend (append new score, cap at 20)
    - total_sessions counter
    - Profile embedding (regenerated from profile summary)
    """
    db = get_service_client()

    # Fetch session scores
    session_result = (
        db.table("sessions")
        .select(
            "avg_pronunciation, avg_fluency, "
            "avg_grammar, avg_vocabulary"
        )
        .eq("id", session_id)
        .single()
        .execute()
    )
    session = session_result.data

    # Fetch current profile
    profile_result = (
        db.table("speech_profiles")
        .select("*")
        .eq("user_id", user_id)
        .single()
        .execute()
    )
    profile = profile_result.data

    # Fetch all turn scores for this session
    turn_scores_result = (
        db.table("turn_scores")
        .select(
            "weak_phonemes_detected, mti_flags, "
            "filler_words, vocabulary_suggestions"
        )
        .eq("session_id", session_id)
        .execute()
    )
    turn_scores = turn_scores_result.data or []

    # ── Aggregate new signals ──

    # Collect weak phonemes from all turns
    new_phonemes = []
    new_mti = []
    new_fillers = []
    new_vocab_gaps = []

    for ts in turn_scores:
        new_phonemes.extend(ts.get("weak_phonemes_detected") or [])
        new_mti.extend(ts.get("mti_flags") or [])
        new_fillers.extend(ts.get("filler_words") or [])
        for suggestion in (ts.get("vocabulary_suggestions") or []):
            used = suggestion.get("used")
            if used:
                new_vocab_gaps.append(used)

    # ── Merge with existing profile (deduped) ──
    existing_phonemes  = profile.get("weak_phonemes") or []
    existing_mti       = profile.get("mti_patterns") or []
    existing_fillers   = profile.get("common_filler_words") or []
    existing_vocab     = profile.get("vocabulary_gaps") or []
    existing_trend     = profile.get("fluency_trend") or []

    merged_phonemes = list(dict.fromkeys(existing_phonemes + new_phonemes))[:20]
    merged_mti      = list(dict.fromkeys(existing_mti + new_mti))[:10]
    merged_fillers  = list(dict.fromkeys(existing_fillers + new_fillers))[:10]
    merged_vocab    = list(dict.fromkeys(existing_vocab + new_vocab_gaps))[:20]

    # ── Rolling average scores ──
    current_sessions = profile.get("total_sessions") or 0
    n = current_sessions  # sessions before this one

    def rolling_avg(current: float | None, new_val: float | None) -> float | None:
        if new_val is None:
            return current
        if current is None:
            return round(new_val, 2)
        return round((current * n + new_val) / (n + 1), 2)

    new_avg_pronunciation = rolling_avg(
        profile.get("avg_pronunciation"),
        session.get("avg_pronunciation"),
    )
    new_avg_fluency = rolling_avg(
        profile.get("avg_fluency"),
        session.get("avg_fluency"),
    )
    new_avg_grammar = rolling_avg(
        profile.get("avg_grammar"),
        session.get("avg_grammar"),
    )
    new_avg_vocabulary = rolling_avg(
        profile.get("avg_vocabulary"),
        session.get("avg_vocabulary"),
    )

    # ── Fluency trend ──
    if session.get("avg_fluency") is not None:
        updated_trend = existing_trend + [round(session["avg_fluency"], 2)]
        updated_trend = updated_trend[-FLUENCY_TREND_MAX:]
    else:
        updated_trend = existing_trend

    # ── Regenerate profile embedding ──
    profile_summary = _build_profile_summary(
        weak_phonemes=merged_phonemes,
        mti_patterns=merged_mti,
        vocabulary_gaps=merged_vocab,
        avg_pronunciation=new_avg_pronunciation,
        avg_fluency=new_avg_fluency,
        avg_grammar=new_avg_grammar,
        avg_vocabulary=new_avg_vocabulary,
    )
    embedding = await get_embedding_vector(profile_summary)

    # ── Persist updated profile ──
    db.table("speech_profiles").update({
        "weak_phonemes":       merged_phonemes,
        "mti_patterns":        merged_mti,
        "common_filler_words": merged_fillers,
        "vocabulary_gaps":     merged_vocab,
        "fluency_trend":       updated_trend,
        "avg_pronunciation":   new_avg_pronunciation,
        "avg_fluency":         new_avg_fluency,
        "avg_grammar":         new_avg_grammar,
        "avg_vocabulary":      new_avg_vocabulary,
        "total_sessions":      current_sessions + 1,
        "embedding":           embedding,
        "last_updated":        "NOW()",
    }).eq("user_id", user_id).execute()

    logger.info(
        "Speech profile updated",
        extra={
            "user_id":    user_id,
            "session_id": session_id,
            "total_sessions": current_sessions + 1,
        },
    )


def _build_profile_summary(
    weak_phonemes: list[str],
    mti_patterns: list[str],
    vocabulary_gaps: list[str],
    avg_pronunciation: float | None,
    avg_fluency: float | None,
    avg_grammar: float | None,
    avg_vocabulary: float | None,
) -> str:
    """
    Build a human-readable profile summary for embedding.
    This vector represents the user's overall speech profile
    and is used for similarity-based personalization.
    """
    lines = ["English speech profile summary:"]

    if weak_phonemes:
        lines.append(f"Weak phonemes: {', '.join(weak_phonemes[:10])}")
    if mti_patterns:
        lines.append(f"MTI patterns: {', '.join(mti_patterns[:5])}")
    if vocabulary_gaps:
        lines.append(f"Vocabulary gaps: {', '.join(vocabulary_gaps[:10])}")
    if avg_pronunciation:
        lines.append(f"Average pronunciation score: {avg_pronunciation}")
    if avg_fluency:
        lines.append(f"Average fluency score: {avg_fluency}")
    if avg_grammar:
        lines.append(f"Average grammar score: {avg_grammar}")
    if avg_vocabulary:
        lines.append(f"Average vocabulary score: {avg_vocabulary}")

    return " | ".join(lines)