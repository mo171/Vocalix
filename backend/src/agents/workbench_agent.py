"""
Workbench Agent — single-sentence analysis pipeline.

LangGraph graph:
    transcribe → align → score_words → generate_tips → persist → END

No LLM needed for transcription/alignment/scoring.
LLM only used for generating word-level tips (batch call).
"""

import json
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage

from src.services.asr.whisper import transcribe_audio
from src.services.alignment.mfa import align_audio
from src.services.scoring.word_scorer import score_words, compute_overall_score
from src.prompt.workbench_analysis import build_batch_tips_prompt
from src.lib.openai import llm_invoke
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger
from src.tools.log_agent_action import log_agent_action

logger = get_logger(__name__)


# ── LangGraph State ──

class WorkbenchState(TypedDict):
    # Inputs
    recording_id:    str
    user_id:         str
    audio_url:       str
    target_sentence: str
    duration_ms:     int | None

    # Pipeline outputs
    transcript:      str | None
    alignments:      list[dict]
    word_scores:     list[dict]
    overall_score:   float | None

    # Final
    error:           str | None


# ── Node: Transcribe ──

async def node_transcribe(state: WorkbenchState) -> WorkbenchState:
    """
    Whisper transcription with word timestamps.
    Uses accurate model — workbench is not real-time.
    """
    try:
        transcript = await transcribe_audio(state["audio_url"])

        await log_agent_action(
            agent_name="workbench_agent",
            action="transcribe",
            input_data={"audio_url": state["audio_url"]},
            output_data={"transcript": transcript[:100]},
        )

        logger.info(
            "Workbench transcription complete",
            extra={"recording_id": state["recording_id"]},
        )
        return {**state, "transcript": transcript}

    except Exception as e:
        logger.error("Transcription failed", extra={"error": str(e)})
        return {
            **state,
            "transcript": state["target_sentence"],  # fallback to target
            "error": str(e),
        }


# ── Node: Align ──

async def node_align(state: WorkbenchState) -> WorkbenchState:
    """
    MFA word-to-phoneme alignment.
    Uses actual transcript (not target) for alignment accuracy.
    Falls back to Whisper timestamps if MFA unavailable.
    """
    try:
        alignments = await align_audio(
            audio_url=state["audio_url"],
            transcript=state.get("transcript") or state["target_sentence"],
        )

        await log_agent_action(
            agent_name="workbench_agent",
            action="align",
            input_data={"transcript": (state.get("transcript") or "")[:100]},
            output_data={"alignment_count": len(alignments)},
        )

        logger.info(
            "Alignment complete",
            extra={
                "recording_id": state["recording_id"],
                "words_aligned": len(alignments),
            },
        )
        return {**state, "alignments": alignments}

    except Exception as e:
        logger.error("Alignment failed", extra={"error": str(e)})
        return {**state, "alignments": [], "error": str(e)}


# ── Node: Score words ──

async def node_score_words(state: WorkbenchState) -> WorkbenchState:
    """
    Per-word pronunciation scoring using Wav2Vec2.
    Maps confidence scores to 0-100 per word.
    """
    try:
        alignments = state.get("alignments", [])

        if not alignments:
            # No alignment — score using target sentence words as fallback
            words = state["target_sentence"].strip().split()
            alignments = [
                {"word": w, "start_ms": i * 500, "end_ms": (i + 1) * 500, "phonemes": []}
                for i, w in enumerate(words)
            ]

        scored = await score_words(
            audio_url=state["audio_url"],
            alignments=alignments,
        )

        overall = compute_overall_score(scored)

        await log_agent_action(
            agent_name="workbench_agent",
            action="score_words",
            input_data={"word_count": len(alignments)},
            output_data={"overall_score": overall},
        )

        return {
            **state,
            "word_scores":   scored,
            "overall_score": overall,
        }

    except Exception as e:
        logger.error("Word scoring failed", extra={"error": str(e)})
        return {
            **state,
            "word_scores":   [],
            "overall_score": 0.0,
            "error": str(e),
        }


# ── Node: Generate tips ──

async def node_generate_tips(state: WorkbenchState) -> WorkbenchState:
    """
    LLM batch tip generation for incorrect/partial words only.
    Single LLM call for all bad words — efficient.
    """
    word_scores = state.get("word_scores", [])

    # Only generate tips for incorrect/partial words
    bad_words = [
        {"word": w["word"], "phonemes": w.get("phonemes", "")}
        for w in word_scores
        if w["status"] in ("incorrect", "partial")
    ]

    if not bad_words:
        return state

    try:
        prompt = build_batch_tips_prompt(bad_words)
        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content="Generate tips for these mispronounced words."),
        ]

        raw  = await llm_invoke(messages, temperature=0.2, json_mode=True)
        data = json.loads(raw)
        tips = data.get("tips", {})

        # Inject tips into word_scores
        updated_scores = []
        for w in word_scores:
            tip = tips.get(w["word"]) if w["status"] in ("incorrect", "partial") else None
            updated_scores.append({**w, "tip": tip})

        logger.info(
            "Tips generated",
            extra={
                "recording_id": state["recording_id"],
                "tips_count":   len(tips),
            },
        )
        return {**state, "word_scores": updated_scores}

    except Exception as e:
        logger.error("Tip generation failed", extra={"error": str(e)})
        return state


# ── Node: Persist ──

async def node_persist(state: WorkbenchState) -> WorkbenchState:
    """
    Persist final results to workbench_recordings table.
    Update status from 'pending' to 'processed'.
    """
    db = get_service_client()

    try:
        # Build time_alignments for storage
        time_alignments = [
            {
                "word":     w["word"],
                "start_ms": w.get("start_ms"),
                "end_ms":   w.get("end_ms"),
            }
            for w in state.get("word_scores", [])
        ]

        # Build word_scores for storage
        word_scores_json = [
            {
                "word":     w["word"],
                "score":    w["score"],
                "status":   w["status"],
                "phonemes": w.get("phonemes"),
                "tip":      w.get("tip"),
            }
            for w in state.get("word_scores", [])
        ]

        db.table("workbench_recordings").update({
            "transcript":      state.get("transcript"),
            "word_scores":     word_scores_json,
            "time_alignments": time_alignments,
            "overall_score":   state.get("overall_score"),
            "status":          "processed",
        }).eq("id", state["recording_id"]).execute()

        await log_agent_action(
            agent_name="workbench_agent",
            action="persist",
            input_data={"recording_id": state["recording_id"]},
            output_data={
                "overall_score": state.get("overall_score"),
                "word_count":    len(word_scores_json),
            },
        )

        logger.info(
            "Workbench result persisted",
            extra={
                "recording_id": state["recording_id"],
                "overall_score": state.get("overall_score"),
            },
        )
        return state

    except Exception as e:
        logger.error("Persist failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Build graph ──

def build_workbench_graph() -> StateGraph:
    graph = StateGraph(WorkbenchState)

    graph.add_node("transcribe",     node_transcribe)
    graph.add_node("align",          node_align)
    graph.add_node("score_words",    node_score_words)
    graph.add_node("generate_tips",  node_generate_tips)
    graph.add_node("persist",        node_persist)

    graph.set_entry_point("transcribe")
    graph.add_edge("transcribe",    "align")
    graph.add_edge("align",         "score_words")
    graph.add_edge("score_words",   "generate_tips")
    graph.add_edge("generate_tips", "persist")
    graph.add_edge("persist",       END)

    return graph.compile()


_workbench_graph = build_workbench_graph()


# ── Public entry point ──

async def run_workbench_pipeline(
    recording_id: str,
    user_id: str,
    audio_url: str,
    target_sentence: str,
    duration_ms: int | None = None,
) -> dict:
    """
    Run full workbench analysis pipeline.
    Called by /workbench/analyze endpoint.

    Returns complete result dict for frontend.
    """
    initial: WorkbenchState = {
        "recording_id":   recording_id,
        "user_id":        user_id,
        "audio_url":      audio_url,
        "target_sentence": target_sentence,
        "duration_ms":    duration_ms,
        "transcript":     None,
        "alignments":     [],
        "word_scores":    [],
        "overall_score":  None,
        "error":          None,
    }

    final = await _workbench_graph.ainvoke(initial)

    return {
        "recording_id":   recording_id,
        "transcript":     final.get("transcript"),
        "word_scores":    final.get("word_scores", []),
        "overall_score":  final.get("overall_score", 0.0),
        "error":          final.get("error"),
    }