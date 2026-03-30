"""
Workbench Agent - single-sentence analysis pipeline.

LangGraph graph:
    transcribe -> align -> score_words -> score_dimensions -> generate_tips -> persist -> END

Transcription + alignment + scoring all run server-side.
LLM is used for grammar/vocabulary scoring and per-word tips.
"""

import asyncio
import json
import time
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from src.lib.logger import get_logger
from src.lib.openai import llm_invoke
from src.lib.supabase import get_service_client
from src.prompt.workbench_analysis import build_batch_tips_prompt
from src.services.alignment.mfa import align_audio
from src.services.asr.workbench_asr import transcribe_with_timestamps_workbench
from src.services.scoring.acoustic_word_scorer import score_words_acoustic
from src.services.scoring.backend_selector import (
    get_workbench_asr_provider,
    is_workbench_acoustic_fallback_enabled,
    is_workbench_strict_acoustic,
)
from src.services.scoring.asr_reliability import assess_asr_reliability, should_retry_after_scoring
from src.services.scoring.fluency import score_fluency
from src.services.scoring.grammar import score_grammar
from src.services.scoring.pronunciation import score_pronunciation
from src.services.scoring.vocabulary import score_vocabulary
from src.services.scoring.word_scorer import (
    apply_pronunciation_dictionary_flags,
    compute_overall_score,
    extract_weak_phonemes,
    score_words,
    score_words_from_transcript,
)
from src.tools.log_agent_action import log_agent_action

logger = get_logger(__name__)


class WorkbenchState(TypedDict):
    # Inputs
    recording_id: str
    user_id: str
    audio_url: str
    target_sentence: str
    duration_ms: int | None
    asr_provider: str | None
    asr_model: str | None

    # Pipeline outputs
    transcript: str | None
    alignments: list[dict]
    word_scores: list[dict]
    overall_score: float | None
    word_accuracy_score: float | None
    pronunciation_score: float | None
    fluency_score: float | None
    grammar_score: float | None
    vocabulary_score: float | None
    weak_phonemes_detected: list[str]
    mti_flags: list[str]

    # Final
    error: str | None


def _is_system_dependency_error(exc: Exception) -> bool:
    text = str(exc).lower()
    patterns = (
        "[winerror 2]",
        "cannot find the file specified",
        "no such file or directory",
        "wav2vec dependencies missing",
        "pytorch is required for acoustic scoring",
        "pip install av",
    )
    return any(p in text for p in patterns)


async def node_transcribe(state: WorkbenchState) -> WorkbenchState:
    stage_start = time.perf_counter()
    try:
        result = await transcribe_with_timestamps_workbench(state["audio_url"])
        transcript = result.get("text", "").strip()
        if not transcript:
            raise RuntimeError("Empty transcript returned by ASR")

        alignments = [
            {
                "word": word.get("word", ""),
                "start_ms": int(float(word.get("start", 0.0)) * 1000),
                "end_ms": int(float(word.get("end", 0.0)) * 1000),
                "phonemes": [],
                "confidence": word.get("confidence"),
            }
            for word in (result.get("words") or [])
            if str(word.get("word", "")).strip()
        ]

        await log_agent_action(
            agent_name="workbench_agent",
            action="transcribe",
            input_data={"audio_url": state["audio_url"]},
            output_data={
                "transcript": transcript[:100],
                "alignment_count": len(alignments),
                "asr_provider": result.get("provider"),
                "asr_model": result.get("model"),
            },
        )

        logger.info(
            "Workbench transcription complete",
            extra={
                "recording_id": state["recording_id"],
                "alignment_count": len(alignments),
                "asr_provider": result.get("provider"),
                "asr_model": result.get("model"),
                "stage": "transcribe",
                "duration_ms": int((time.perf_counter() - stage_start) * 1000),
            },
        )

        return {
            **state,
            "transcript": transcript,
            "alignments": alignments,
            "asr_provider": result.get("provider"),
            "asr_model": result.get("model"),
        }

    except Exception as exc:
        logger.error(
            "Transcription failed",
            extra={
                "error": str(exc),
                "recording_id": state["recording_id"],
                "stage": "transcribe",
                "failure_stage": "transcribe",
            },
        )
        return {
            **state,
            "transcript": None,
            "alignments": [],
            "error": str(exc),
        }


async def node_align(state: WorkbenchState) -> WorkbenchState:
    """
    Use ASR-provided word timestamps when available.
    Alignment service is fallback only.
    """
    if state.get("error"):
        return state

    stage_start = time.perf_counter()
    transcript = (state.get("transcript") or "").strip()
    if not transcript:
        return {**state, "error": "Cannot align without transcript"}

    try:
        if state.get("alignments"):
            logger.info(
                "Alignment skipped - ASR word timestamps already present",
                extra={
                    "recording_id": state["recording_id"],
                    "alignment_source": "asr_word_timestamps",
                    "stage": "align",
                    "duration_ms": int((time.perf_counter() - stage_start) * 1000),
                },
            )
            return state

        alignments = await align_audio(audio_url=state["audio_url"], transcript=transcript)

        await log_agent_action(
            agent_name="workbench_agent",
            action="align",
            input_data={"transcript": transcript[:100]},
            output_data={"alignment_count": len(alignments)},
        )

        logger.info(
            "Alignment complete",
            extra={
                "recording_id": state["recording_id"],
                "words_aligned": len(alignments),
                "alignment_source": "alignment_service",
                "stage": "align",
                "duration_ms": int((time.perf_counter() - stage_start) * 1000),
            },
        )
        return {**state, "alignments": alignments}

    except Exception as exc:
        logger.error(
            "Alignment failed",
            extra={
                "error": str(exc),
                "recording_id": state["recording_id"],
                "stage": "align",
                "failure_stage": "align",
            },
        )
        return {**state, "alignments": [], "error": str(exc)}


async def node_score_words(state: WorkbenchState) -> WorkbenchState:
    """
    Workbench strict mode: true acoustic scorer (no heuristic fallback).
    Non-strict mode: existing backend + transcript fallback.
    """
    if state.get("error"):
        return state

    stage_start = time.perf_counter()
    strict_acoustic = is_workbench_strict_acoustic()
    allow_heuristic_fallback = is_workbench_acoustic_fallback_enabled()

    try:
        alignments = state.get("alignments", [])
        if not alignments:
            return {**state, "error": "No alignment available for word scoring"}

        reliability = assess_asr_reliability(state["target_sentence"], alignments)
        logger.info(
            "Workbench ASR reliability assessed",
            extra={
                "recording_id": state["recording_id"],
                "stage": "score_words",
                "asr_reliable": reliability["reliable"],
                "asr_reason": reliability.get("reason"),
                "asr_word_count": reliability["asr_word_count"],
                "expected_word_count": reliability["expected_word_count"],
                "coverage_ratio": reliability["coverage_ratio"],
            },
        )
        if not reliability["reliable"]:
            return {
                **state,
                "word_scores": [],
                "word_accuracy_score": 0.0,
                "weak_phonemes_detected": [],
                "error": (
                    f"ASR unreliable ({reliability['asr_word_count']}/{reliability['expected_word_count']} words). "
                    "Please repeat clearly."
                ),
            }

        if strict_acoustic:
            try:
                scored = await score_words_acoustic(
                    audio_url=state["audio_url"],
                    alignments=alignments,
                    target_sentence=state["target_sentence"],
                )
                fallback_used = False
            except Exception as exc:
                if allow_heuristic_fallback and _is_system_dependency_error(exc):
                    logger.warning(
                        "System dependency missing for acoustic scoring; using heuristic fallback",
                        extra={
                            "error": str(exc),
                            "recording_id": state["recording_id"],
                            "strict_acoustic": strict_acoustic,
                            "allow_heuristic_fallback": allow_heuristic_fallback,
                            "fallback_used": True,
                            "failure_stage": "score_words",
                        },
                    )
                    scored = score_words_from_transcript(
                        target_sentence=state["target_sentence"],
                        transcript=state.get("transcript") or state["target_sentence"],
                        alignments=alignments,
                    )
                    fallback_used = True
                else:
                    raise
        else:
            try:
                scored = await score_words(
                    audio_url=state["audio_url"],
                    alignments=alignments,
                    target_sentence=state["target_sentence"],
                    transcript=state.get("transcript") or state["target_sentence"],
                )
                fallback_used = False
            except Exception as exc:
                logger.warning(
                    "Primary word scoring failed, using transcript fallback",
                    extra={"error": str(exc), "recording_id": state["recording_id"]},
                )
                scored = score_words_from_transcript(
                    target_sentence=state["target_sentence"],
                    transcript=state.get("transcript") or state["target_sentence"],
                    alignments=alignments,
                )
                fallback_used = True

        # Force dictionary-based mismatch detection so mispronounced substitutions
        # are always surfaced in Workbench word statuses.
        scored = apply_pronunciation_dictionary_flags(scored, alignments=alignments)

        weak_phonemes = extract_weak_phonemes(scored, max_items=10)
        word_accuracy = compute_overall_score(scored)
        mispronounced_count = sum(1 for item in scored if item.get("status") in {"partial", "incorrect"})
        if should_retry_after_scoring(
            word_scores=scored,
            expected_word_count=reliability["expected_word_count"],
            asr_word_count=reliability["asr_word_count"],
        ):
            logger.warning(
                "Workbench alignment failed despite scoring attempt; requesting retry",
                extra={
                    "recording_id": state["recording_id"],
                    "stage": "score_words",
                    "asr_word_count": reliability["asr_word_count"],
                    "expected_word_count": reliability["expected_word_count"],
                },
            )
            return {
                **state,
                "word_scores": [],
                "word_accuracy_score": 0.0,
                "weak_phonemes_detected": [],
                "error": "Speech not recognized properly. Please retry.",
            }

        logger.info(
            "Workbench word scoring complete",
            extra={
                "recording_id": state["recording_id"],
                "word_count": len(scored),
                "mispronounced_count": mispronounced_count,
                "strict_acoustic": strict_acoustic,
                "allow_heuristic_fallback": allow_heuristic_fallback,
                "fallback_used": fallback_used,
                "alignment_source": "word_timestamps",
                "stage": "score_words",
                "duration_ms": int((time.perf_counter() - stage_start) * 1000),
            },
        )

        await log_agent_action(
            agent_name="workbench_agent",
            action="score_words",
            input_data={"word_count": len(alignments)},
            output_data={"word_accuracy_score": word_accuracy},
        )

        return {
            **state,
            "word_scores": scored,
            "word_accuracy_score": word_accuracy,
            "weak_phonemes_detected": weak_phonemes,
        }

    except Exception as exc:
        logger.error(
            "Word scoring failed",
            extra={
                "error": str(exc),
                "recording_id": state["recording_id"],
                "strict_acoustic": strict_acoustic,
                "allow_heuristic_fallback": allow_heuristic_fallback,
                "fallback_used": False,
                "failure_stage": "score_words",
            },
        )

        if strict_acoustic:
            return {**state, "word_scores": [], "word_accuracy_score": 0.0, "error": f"Acoustic scoring failed: {exc}"}

        return {**state, "word_scores": [], "word_accuracy_score": 0.0, "error": str(exc)}


def _detect_mti_flags(transcript: str) -> list[str]:
    text = (transcript or "").lower()
    flags = []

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


def _average_word_score(word_scores: list[dict]) -> float:
    if not word_scores:
        return 0.0
    values: list[float] = []
    for word in word_scores:
        try:
            values.append(float(word.get("score", 0.0)))
        except (TypeError, ValueError):
            continue
    if not values:
        return 0.0
    return float(sum(values) / len(values))


async def node_score_dimensions(state: WorkbenchState) -> WorkbenchState:
    """
    Sentence-level scoring: pronunciation, fluency, grammar, vocabulary.
    """
    if state.get("error"):
        return state

    stage_start = time.perf_counter()
    strict_acoustic = is_workbench_strict_acoustic()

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

        if strict_acoustic:
            pronunciation = round(_average_word_score(state.get("word_scores", [])), 2)
        else:
            pronunciation = await score_pronunciation(
                audio_url=state["audio_url"],
                transcript=transcript,
                word_scores=state.get("word_scores", []),
                transcript_confidence=transcript_confidence,
            )

        overall = round(
            (pronunciation * 0.30)
            + (float(fluency) * 0.20)
            + (grammar_score * 0.20)
            + (vocabulary_score * 0.20)
            + (word_accuracy * 0.10),
            2,
        )

        logger.info(
            "Workbench dimension scoring complete",
            extra={
                "recording_id": state["recording_id"],
                "strict_acoustic": strict_acoustic,
                "fallback_used": False,
                "stage": "score_dimensions",
                "duration_ms": int((time.perf_counter() - stage_start) * 1000),
            },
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

    except Exception as exc:
        logger.error("Dimension scoring failed", extra={"error": str(exc), "failure_stage": "score_dimensions"})
        return {**state, "error": str(exc)}


async def node_generate_tips(state: WorkbenchState) -> WorkbenchState:
    if state.get("error"):
        return state

    word_scores = state.get("word_scores", [])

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

        raw = await llm_invoke(messages, temperature=0.2, json_mode=True)
        data = json.loads(raw)
        tips = data.get("tips", {})

        updated_scores = []
        for word in word_scores:
            tip = tips.get(word["word"]) if word["status"] in ("incorrect", "partial") else None
            updated_scores.append({**word, "tip": tip})

        logger.info(
            "Tips generated",
            extra={
                "recording_id": state["recording_id"],
                "tips_count": len(tips),
            },
        )
        return {**state, "word_scores": updated_scores}

    except Exception as exc:
        logger.error("Tip generation failed", extra={"error": str(exc)})
        return state


async def node_persist(state: WorkbenchState) -> WorkbenchState:
    db = get_service_client()

    try:
        status = "error" if state.get("error") else "processed"

        time_alignments = [
            {
                "word": word["word"],
                "start_ms": word.get("start_ms"),
                "end_ms": word.get("end_ms"),
            }
            for word in state.get("word_scores", [])
        ]

        word_scores_json = [
            {
                "word": word["word"],
                "score": word["score"],
                "status": word["status"],
                "phonemes": word.get("phonemes"),
                "tip": word.get("tip"),
            }
            for word in state.get("word_scores", [])
        ]

        base_payload = {
            "transcript": state.get("transcript"),
            "word_scores": word_scores_json,
            "time_alignments": time_alignments,
            "overall_score": state.get("overall_score"),
            "status": status,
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
                "word_count": len(word_scores_json),
                "status": status,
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

    except Exception as exc:
        logger.error("Persist failed", extra={"error": str(exc)})
        return {**state, "error": str(exc)}


def build_workbench_graph() -> StateGraph:
    graph = StateGraph(WorkbenchState)

    graph.add_node("transcribe", node_transcribe)
    graph.add_node("align", node_align)
    graph.add_node("score_words", node_score_words)
    graph.add_node("score_dimensions", node_score_dimensions)
    graph.add_node("generate_tips", node_generate_tips)
    graph.add_node("persist", node_persist)

    graph.set_entry_point("transcribe")
    graph.add_edge("transcribe", "align")
    graph.add_edge("align", "score_words")
    graph.add_edge("score_words", "score_dimensions")
    graph.add_edge("score_dimensions", "generate_tips")
    graph.add_edge("generate_tips", "persist")
    graph.add_edge("persist", END)

    return graph.compile()


_workbench_graph = build_workbench_graph()


async def run_workbench_pipeline(
    recording_id: str,
    user_id: str,
    audio_url: str,
    target_sentence: str,
    duration_ms: int | None = None,
) -> dict:
    logger.info(
        "Workbench pipeline config resolved",
        extra={
            "recording_id": recording_id,
            "asr_provider": get_workbench_asr_provider(),
            "strict_acoustic": is_workbench_strict_acoustic(),
            "allow_heuristic_fallback": is_workbench_acoustic_fallback_enabled(),
        },
    )

    initial: WorkbenchState = {
        "recording_id": recording_id,
        "user_id": user_id,
        "audio_url": audio_url,
        "target_sentence": target_sentence,
        "duration_ms": duration_ms,
        "asr_provider": None,
        "asr_model": None,
        "transcript": None,
        "alignments": [],
        "word_scores": [],
        "overall_score": None,
        "word_accuracy_score": None,
        "pronunciation_score": None,
        "fluency_score": None,
        "grammar_score": None,
        "vocabulary_score": None,
        "weak_phonemes_detected": [],
        "mti_flags": [],
        "error": None,
    }

    final = await _workbench_graph.ainvoke(initial)

    return {
        "recording_id": recording_id,
        "transcript": final.get("transcript"),
        "word_scores": final.get("word_scores", []),
        "overall_score": final.get("overall_score", 0.0),
        "word_accuracy_score": final.get("word_accuracy_score", 0.0),
        "pronunciation_score": final.get("pronunciation_score"),
        "fluency_score": final.get("fluency_score"),
        "grammar_score": final.get("grammar_score"),
        "vocabulary_score": final.get("vocabulary_score"),
        "weak_phonemes_detected": final.get("weak_phonemes_detected", []),
        "mti_flags": final.get("mti_flags", []),
        "error": final.get("error"),
    }

