"""
Workbench Agent — single-sentence analysis pipeline.

LangGraph graph:
    transcribe → align → score_words → score_dimensions → generate_tips → persist → END

Transcription + alignment + scoring all run server-side.
LLM is used for grammar/vocabulary scoring and per-word tips.
"""

import asyncio
import json
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage

from src.services.asr.deepgram import transcribe_with_timestamps
from src.services.alignment.mfa import align_audio
from src.services.scoring.pronunciation import score_pronunciation
from src.services.scoring.fluency import score_fluency
from src.services.scoring.grammar import score_grammar
from src.services.scoring.vocabulary import score_vocabulary
from src.services.scoring.word_scorer import (
    score_words,
    score_words_from_transcript,
    compute_overall_score,
    extract_weak_phonemes,
)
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
    word_accuracy_score: float | None
    pronunciation_score: float | None
    fluency_score:   float | None
    grammar_score:   float | None
    vocabulary_score: float | None
    weak_phonemes_detected: list[str]
    mti_flags:       list[str]

    # Final
    error:           str | None


# ── Node: Transcribe ──

async def node_transcribe(state: WorkbenchState) -> WorkbenchState:
    """
    Cloud ASR transcription with word timestamps.
    """
    try:
        result = await transcribe_with_timestamps(state["audio_url"])
        transcript = result.get("text", "").strip()
        if not transcript:
            raise RuntimeError("Empty transcript returned by ASR")

        alignments = [
            {
                "word": word["word"],
                "start_ms": int(word["start"] * 1000),
                "end_ms": int(word["end"] * 1000),
                "phonemes": [],
                "confidence": word.get("confidence"),
            }
            for word in (result.get("words") or [])
        ]

        await log_agent_action(
            agent_name="workbench_agent",
            action="transcribe",
            input_data={"audio_url": state["audio_url"]},
            output_data={
                "transcript": transcript[:100],
                "alignment_count": len(alignments),
            },
        )

        logger.info(
            "Workbench transcription complete",
            extra={
                "recording_id": state["recording_id"],
                "alignment_count": len(alignments),
            },
        )
        return {**state, "transcript": transcript, "alignments": alignments}

    except Exception as e:
        logger.error("Transcription failed", extra={"error": str(e)})
        return {
            **state,
            "transcript": None,
            "alignments": [],
            "error": str(e),
        }


# ── Node: Align ──

async def node_align(state: WorkbenchState) -> WorkbenchState:
    """
    Primary alignment path uses ASR word timestamps (pip-only).
    Fallback alignment service can optionally use legacy MFA.
    """
    if state.get("error"):
        return state
    transcript = (state.get("transcript") or "").strip()
    if not transcript:
        return {**state, "error": "Cannot align without transcript"}

    try:
        if state.get("alignments"):
            # Primary path: use ASR word timestamps directly (pip-only).
            return state

        alignments = await align_audio(
            audio_url=state["audio_url"],
            transcript=transcript,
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
    Word-level pronunciation scoring.
    Uses configured backend and falls back to transcript-similarity scoring.
    """
    if state.get("error"):
        return state
    try:
        alignments = state.get("alignments", [])

        if not alignments:
            # No alignment — score using target sentence words as fallback
            words = state["target_sentence"].strip().split()
            alignments = [
                {"word": w, "start_ms": i * 500, "end_ms": (i + 1) * 500, "phonemes": []}
                for i, w in enumerate(words)
            ]

        try:
            scored = await score_words(
                audio_url=state["audio_url"],
                alignments=alignments,
                target_sentence=state["target_sentence"],
                transcript=state.get("transcript") or state["target_sentence"],
            )
        except Exception as e:
            logger.warning(
                "Primary word scoring failed, using transcript fallback",
                extra={"error": str(e), "recording_id": state["recording_id"]},
            )
            scored = score_words_from_transcript(
                target_sentence=state["target_sentence"],
                transcript=state.get("transcript") or state["target_sentence"],
                alignments=alignments,
            )

        weak_phonemes = extract_weak_phonemes(scored, max_items=10)

        word_accuracy = compute_overall_score(scored)

        await log_agent_action(
            agent_name="workbench_agent",
            action="score_words",
            input_data={"word_count": len(alignments)},
            output_data={"word_accuracy_score": word_accuracy},
        )

        return {
            **state,
            "word_scores":   scored,
            "word_accuracy_score": word_accuracy,
            "weak_phonemes_detected": weak_phonemes,
        }

    except Exception as e:
        logger.error("Word scoring failed", extra={"error": str(e)})
        return {
            **state,
            "word_scores":   [],
            "word_accuracy_score": 0.0,
            "error": str(e),
        }


def _detect_mti_flags(transcript: str) -> list[str]:
    text = (transcript or "").lower()
    flags = []

    # Lightweight heuristic cues often seen in L1 transfer.
    if " only " in f" {text} ":
        flags.append("discourse_marker_only")
    if "isn't it" in text or "na?" in text:
        flags.append("tag_question_transfer")
    if "today morning" in text or "yesterday night" in text:
        flags.append("time_phrase_transfer")
    if text.count("the ") > 8:
        flags.append("article_overuse")
    if "no?" in text or "what to do" in text:
        flags.append("direct_translation_pattern")

    return flags[:5]


def _average_alignment_confidence(alignments: list[dict]) -> float | None:
    values: list[float] = []
    for item in alignments or []:
        conf = item.get("confidence")
        if conf is None:
            continue
        try:
            values.append(float(conf))
        except (TypeError, ValueError):
            continue
    if not values:
        return None
    return sum(values) / len(values)


async def node_score_dimensions(state: WorkbenchState) -> WorkbenchState:
    """
    Full sentence-level scoring: pronunciation, fluency, grammar, vocabulary.
    """
    if state.get("error"):
        return state

    transcript = (state.get("transcript") or "").strip()
    if not transcript:
        return {**state, "error": "Cannot score without transcript"}

    try:
        transcript_confidence = _average_alignment_confidence(state.get("alignments", []))
        fluency_task = score_fluency(state["audio_url"], state.get("duration_ms"), transcript)
        grammar_task = score_grammar(transcript)
        vocabulary_task = score_vocabulary(transcript)

        fluency, grammar_result, vocabulary_result = await asyncio.gather(
            fluency_task,
            grammar_task,
            vocabulary_task,
            return_exceptions=True,
        )

        if isinstance(fluency, Exception):
            logger.warning("Fluency scorer failed; using default", extra={"error": str(fluency)})
            fluency = 65.0
        if isinstance(grammar_result, Exception):
            logger.warning("Grammar scorer failed; using default", extra={"error": str(grammar_result)})
            grammar_result = {"score": 70.0}
        if isinstance(vocabulary_result, Exception):
            logger.warning("Vocabulary scorer failed; using default", extra={"error": str(vocabulary_result)})
            vocabulary_result = {"score": 70.0}

        grammar_score = float((grammar_result or {}).get("score", 70.0))
        vocabulary_score = float((vocabulary_result or {}).get("score", 70.0))
        mti_flags = _detect_mti_flags(transcript)
        word_accuracy = float(state.get("word_accuracy_score") or 0.0)
        pronunciation = await score_pronunciation(
            audio_url=state["audio_url"],
            transcript=transcript,
            word_scores=state.get("word_scores", []),
            transcript_confidence=transcript_confidence,
        )

        # Blend sentence-level and word-level scores.
        overall = round(
            (pronunciation * 0.30)
            + (fluency * 0.20)
            + (grammar_score * 0.20)
            + (vocabulary_score * 0.20)
            + (word_accuracy * 0.10),
            2,
        )

        return {
            **state,
            "pronunciation_score": round(float(pronunciation), 2),
            "fluency_score": round(float(fluency), 2),
            "grammar_score": round(grammar_score, 2),
            "vocabulary_score": round(vocabulary_score, 2),
            "mti_flags": mti_flags,
            "overall_score": overall,
        }
    except Exception as e:
        logger.error("Dimension scoring failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Node: Generate tips ──

async def node_generate_tips(state: WorkbenchState) -> WorkbenchState:
    """
    LLM batch tip generation for incorrect/partial words only.
    Single LLM call for all bad words — efficient.
    """
    if state.get("error"):
        return state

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
        status = "error" if state.get("error") else "processed"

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

        base_payload = {
            "transcript":      state.get("transcript"),
            "word_scores":     word_scores_json,
            "time_alignments": time_alignments,
            "overall_score":   state.get("overall_score"),
            "status":          status,
        }
        extended_payload = {
            **base_payload,
            "word_accuracy_score": state.get("word_accuracy_score"),
            "pronunciation_score": state.get("pronunciation_score"),
            "fluency_score": state.get("fluency_score"),
            "grammar_score": state.get("grammar_score"),
            "vocabulary_score": state.get("vocabulary_score"),
            "weak_phonemes_detected": state.get("weak_phonemes_detected", []),
            "mti_flags": state.get("mti_flags", []),
        }

        try:
            db.table("workbench_recordings").update(extended_payload).eq("id", state["recording_id"]).execute()
        except Exception as column_error:
            # Backward compatibility when DB migration is not applied yet.
            logger.warning(
                "Workbench extended columns unavailable; falling back to base payload",
                extra={"error": str(column_error), "recording_id": state["recording_id"]},
            )
            db.table("workbench_recordings").update(base_payload).eq("id", state["recording_id"]).execute()

        await log_agent_action(
            agent_name="workbench_agent",
            action="persist",
            input_data={"recording_id": state["recording_id"]},
            output_data={
                "overall_score": state.get("overall_score"),
                "word_count":    len(word_scores_json),
                "status":        status,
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
    graph.add_node("score_dimensions", node_score_dimensions)
    graph.add_node("generate_tips",  node_generate_tips)
    graph.add_node("persist",        node_persist)

    graph.set_entry_point("transcribe")
    graph.add_edge("transcribe",    "align")
    graph.add_edge("align",         "score_words")
    graph.add_edge("score_words",   "score_dimensions")
    graph.add_edge("score_dimensions", "generate_tips")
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
        "word_accuracy_score": None,
        "pronunciation_score": None,
        "fluency_score": None,
        "grammar_score": None,
        "vocabulary_score": None,
        "weak_phonemes_detected": [],
        "mti_flags": [],
        "error":          None,
    }

    final = await _workbench_graph.ainvoke(initial)

    return {
        "recording_id":   recording_id,
        "transcript":     final.get("transcript"),
        "word_scores":    final.get("word_scores", []),
        "overall_score":  final.get("overall_score", 0.0),
        "word_accuracy_score": final.get("word_accuracy_score", 0.0),
        "pronunciation_score": final.get("pronunciation_score"),
        "fluency_score": final.get("fluency_score"),
        "grammar_score": final.get("grammar_score"),
        "vocabulary_score": final.get("vocabulary_score"),
        "weak_phonemes_detected": final.get("weak_phonemes_detected", []),
        "mti_flags": final.get("mti_flags", []),
        "error":          final.get("error"),
    }


