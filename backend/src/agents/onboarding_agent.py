from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from src.services.asr.deepgram import transcribe_audio
from src.services.scoring.pronunciation import score_pronunciation
from src.services.scoring.fluency import score_fluency
from src.lib.logger import get_logger

logger = get_logger(__name__)


# ── LangGraph State ──

class OnboardingState(TypedDict):
    user_id: str

    # Inputs
    speaking_audio_url: str | None
    speaking_duration_ms: int | None
    grammar_score: float
    listening_correct: bool

    # Computed by nodes
    transcript: str | None
    pronunciation_score: float | None
    fluency_score: float | None

    # Final output
    proficiency_level: str | None
    scoring_breakdown: dict[str, Any]
    error: str | None


# ── Node: Transcribe speaking audio ──

async def node_transcribe(state: OnboardingState) -> OnboardingState:
    if not state.get("speaking_audio_url"):
        logger.warning("No speaking audio URL", extra={"user_id": state["user_id"]})
        return {**state, "transcript": None}

    try:
        transcript = await transcribe_audio(state["speaking_audio_url"])
        logger.info(
            "Speaking audio transcribed",
            extra={"user_id": state["user_id"], "length": len(transcript)},
        )
        return {**state, "transcript": transcript}
    except Exception as e:
        logger.error("Transcription failed", extra={"error": str(e)})
        return {**state, "transcript": None, "error": str(e)}


# ── Node: Score pronunciation ──

async def node_score_pronunciation(state: OnboardingState) -> OnboardingState:
    if not state.get("speaking_audio_url"):
        return {**state, "pronunciation_score": 50.0}  # neutral default

    try:
        score = await score_pronunciation(
            audio_url=state["speaking_audio_url"],
            transcript=state.get("transcript"),
        )
        logger.info(
            "Pronunciation scored",
            extra={"user_id": state["user_id"], "score": score},
        )
        return {**state, "pronunciation_score": score}
    except Exception as e:
        logger.error("Pronunciation scoring failed", extra={"error": str(e)})
        return {**state, "pronunciation_score": 50.0}


# ── Node: Score fluency ──

async def node_score_fluency(state: OnboardingState) -> OnboardingState:
    if not state.get("speaking_audio_url"):
        return {**state, "fluency_score": 50.0}

    try:
        score = await score_fluency(
            audio_url=state["speaking_audio_url"],
            duration_ms=state.get("speaking_duration_ms"),
            transcript=state.get("transcript"),
        )
        logger.info(
            "Fluency scored",
            extra={"user_id": state["user_id"], "score": score},
        )
        return {**state, "fluency_score": score}
    except Exception as e:
        logger.error("Fluency scoring failed", extra={"error": str(e)})
        return {**state, "fluency_score": 50.0}


# ── Node: Assign proficiency ──

async def node_assign_proficiency(state: OnboardingState) -> OnboardingState:
    """
    Weighted scoring formula:
        pronunciation : 35%
        fluency       : 25%
        grammar       : 30%
        listening     : 10%

    Thresholds:
        >= 70  → professional
        >= 45  → novice
        <  45  → beginner
    """
    pronunciation = state.get("pronunciation_score") or 50.0
    fluency = state.get("fluency_score") or 50.0
    grammar = state.get("grammar_score") or 0.0
    listening = 100.0 if state.get("listening_correct") else 0.0

    composite = (
        pronunciation * 0.35
        + fluency * 0.25
        + grammar * 0.30
        + listening * 0.10
    )
    composite = round(composite, 2)

    if composite >= 70:
        proficiency = "professional"
    elif composite >= 45:
        proficiency = "novice"
    else:
        proficiency = "beginner"

    scoring_breakdown = {
        "pronunciation": round(pronunciation, 2),
        "fluency": round(fluency, 2),
        "grammar": round(grammar, 2),
        "listening": round(listening, 2),
        "composite": composite,
    }

    logger.info(
        "Proficiency assigned",
        extra={
            "user_id": state["user_id"],
            "proficiency": proficiency,
            "composite": composite,
        },
    )

    return {
        **state,
        "proficiency_level": proficiency,
        "scoring_breakdown": scoring_breakdown,
    }


# ── Build LangGraph ──

def build_onboarding_graph() -> StateGraph:
    graph = StateGraph(OnboardingState)

    graph.add_node("transcribe",          node_transcribe)
    graph.add_node("score_pronunciation", node_score_pronunciation)
    graph.add_node("score_fluency",       node_score_fluency)
    graph.add_node("assign_proficiency",  node_assign_proficiency)

    graph.set_entry_point("transcribe")
    graph.add_edge("transcribe",          "score_pronunciation")
    graph.add_edge("score_pronunciation", "score_fluency")
    graph.add_edge("score_fluency",       "assign_proficiency")
    graph.add_edge("assign_proficiency",  END)

    return graph.compile()


# Compiled graph — module-level singleton
_onboarding_graph = build_onboarding_graph()


# ── Public entry point (called by route) ──

async def run_onboarding_scoring(
    user_id: str,
    speaking_audio_url: str | None,
    speaking_duration_ms: int | None,
    grammar_score: float,
    listening_correct: bool,
) -> dict:
    """
    Runs the full LangGraph onboarding pipeline.
    Returns: {"proficiency_level": str, "scoring_breakdown": dict}
    """
    initial_state: OnboardingState = {
        "user_id": user_id,
        "speaking_audio_url": speaking_audio_url,
        "speaking_duration_ms": speaking_duration_ms,
        "grammar_score": grammar_score,
        "listening_correct": listening_correct,
        "transcript": None,
        "pronunciation_score": None,
        "fluency_score": None,
        "proficiency_level": None,
        "scoring_breakdown": {},
        "error": None,
    }

    final_state = await _onboarding_graph.ainvoke(initial_state)

    return {
        "proficiency_level": final_state["proficiency_level"],
        "scoring_breakdown": final_state["scoring_breakdown"],
    }
