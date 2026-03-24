import asyncio
import json
import re
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage

from src.prompt.tutor_system import build_tutor_system_prompt, build_agenda
from src.tools.retrieve_rag import run_retrieve_rag
from src.tools.store_memory import run_store_memory
from src.tools.score_turn import run_score_turn
from src.tools.correct_turn import run_correct_turn
from src.tools.log_agent_action import log_agent_action
from src.lib.openai import get_llm
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)

_post_turn_tasks: set[asyncio.Task] = set()


def _get_active_goal(state: dict) -> str:
    agenda_items = state.get("agenda_items") or []
    if not agenda_items:
        return "Grammar learning: tense accuracy and sentence structure"

    idx = int(state.get("current_agenda_index", 0) or 0)
    idx = max(0, min(idx, len(agenda_items) - 1))
    return agenda_items[idx]


def _is_stuck_utterance(text: str) -> bool:
    t = (text or "").strip().lower()
    if not t:
        return True
    if len(t.split()) <= 2:
        return True
    stuck_patterns = [
        "i don't know",
        "i dont know",
        "not sure",
        "can't say",
        "cant say",
        "stuck",
        "um",
        "uh",
        "...",
    ]
    return any(p in t for p in stuck_patterns)


def _safe_json_object(raw: str) -> dict:
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except Exception:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                return {}
        return {}


async def _analyze_learning_loop(
    *,
    transcript: str,
    current_goal: str,
    prior_retry_required: bool,
    prior_corrected_sentence: str | None,
) -> dict:
    # Keep analysis cheap and deterministic-ish; one compact evaluator call.
    evaluator = get_llm(temperature=0)
    prompt = (
        "Return STRICT JSON only with keys: "
        "requires_retry(boolean), retry_success(boolean), corrected_sentence(string), "
        "grammar_concept(string), explanation(string), major_errors(array of max 2 strings), "
        "is_stuck(boolean). "
        "Set requires_retry true only for major grammar mistakes impacting clarity. "
        "Prioritize tense, sentence structure, and word usage. "
        "If prior_retry_required is true, judge if current transcript successfully retries the correction. "
        f"Current goal: {current_goal}\n"
        f"Prior retry required: {prior_retry_required}\n"
        f"Prior corrected sentence: {prior_corrected_sentence or ''}\n"
        f"User transcript: {transcript}"
    )
    result = await evaluator.ainvoke([HumanMessage(content=prompt)])
    data = _safe_json_object((result.content or "").strip())

    return {
        "requires_retry": bool(data.get("requires_retry", False)),
        "retry_success": bool(data.get("retry_success", False)),
        "corrected_sentence": str(data.get("corrected_sentence", "") or "").strip(),
        "grammar_concept": str(data.get("grammar_concept", "") or "").strip(),
        "explanation": str(data.get("explanation", "") or "").strip(),
        "major_errors": data.get("major_errors", []) if isinstance(data.get("major_errors", []), list) else [],
        "is_stuck": bool(data.get("is_stuck", False)) or _is_stuck_utterance(transcript),
    }


# ── LangGraph State ──

class TutorState(TypedDict):
    # Session context
    session_id: str
    user_id: str
    proficiency_level: str
    session_number: int

    # Conversation
    messages: list[BaseMessage]         # full LangChain message history
    current_user_transcript: str        # latest user utterance
    current_turn_index: int
    current_turn_id: str | None

    # Agenda
    agenda_items: list[str]
    session_focus: str
    weak_areas: list[str]
    current_agenda_index: int
    current_goal: str
    retry_required: bool
    retry_attempt: int
    retry_success_count: int
    last_corrected_sentence: str | None

    # RAG
    rag_context: str

    # Scoring results (populated after score node)
    current_scores: dict[str, Any]
    current_grammar_errors: list[dict]
    current_vocabulary_suggestions: list[dict]
    current_weak_phonemes: list[str]
    current_mti_flags: list[str]

    # Correction (populated after correct node)
    current_correction: str | None
    current_explanation: str | None
    correction_severity: str | None

    # Output
    assistant_response: str
    error: str | None


# ── Node: Load session context ──

async def node_load_context(state: TutorState) -> TutorState:
    """
    Load user profile, speech profile, session history.
    Runs once at session start (turn_index == 0).
    Skipped on subsequent turns (context already loaded).
    """
    if state["current_turn_index"] > 0:
        if state.get("agenda_items"):
            return {
                **state,
                "current_goal": state.get("current_goal") or _get_active_goal(state),
            }

        agenda = build_agenda(
            proficiency_level=state["proficiency_level"],
            weak_areas=state.get("weak_areas", []),
            session_number=state.get("session_number", 1),
        )
        patched = {
            **state,
            "agenda_items": agenda["items"],
            "session_focus": agenda["focus"],
        }
        return {
            **patched,
            "current_goal": state.get("current_goal") or _get_active_goal(patched),
        }

    db = get_service_client()

    try:
        # Fetch speech profile for weak areas
        profile_result = (
            db.table("speech_profiles")
            .select(
                "weak_phonemes, vocabulary_gaps, "
                "mti_patterns, avg_pronunciation, avg_fluency"
            )
            .eq("user_id", state["user_id"])
            .maybe_single()
            .execute()
        )
        profile = profile_result.data or {}

        # Build weak areas list for agenda
        weak_areas = []
        if profile.get("weak_phonemes"):
            weak_areas.append(f"Phoneme errors: {', '.join(profile['weak_phonemes'][:3])}")
        if profile.get("mti_patterns"):
            weak_areas.append(f"MTI patterns: {', '.join(profile['mti_patterns'][:2])}")
        if profile.get("vocabulary_gaps"):
            weak_areas.append(f"Vocabulary gaps: {', '.join(profile['vocabulary_gaps'][:3])}")

        # Count past tutor sessions for agenda progression
        session_count_result = (
            db.table("sessions")
            .select("id", count="exact")
            .eq("user_id", state["user_id"])
            .eq("type", "tutor")
            .eq("status", "completed")
            .execute()
        )
        session_number = (session_count_result.count or 0) + 1

        # Build agenda
        agenda = build_agenda(
            proficiency_level=state["proficiency_level"],
            weak_areas=weak_areas,
            session_number=session_number,
        )

        await log_agent_action(
            agent_name="tutor_agent",
            action="load_context",
            input_data={"user_id": state["user_id"]},
            output_data={"weak_areas": weak_areas, "session_number": session_number},
            session_id=state["session_id"],
        )

        return {
            **state,
            "weak_areas":     weak_areas,
            "agenda_items":   agenda["items"],
            "session_focus":  agenda["focus"],
            "session_number": session_number,
            "current_goal": _get_active_goal({**state, "agenda_items": agenda["items"]}),
        }

    except Exception as e:
        logger.error("Load context failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Node: Retrieve RAG context ──

async def node_retrieve_rag(state: TutorState) -> TutorState:
    """
    Retrieve relevant past memories for this user.
    Query is the current user transcript for similarity matching.
    """
    try:
        context = await run_retrieve_rag(
            user_id=state["user_id"],
            query_text=state.get("current_user_transcript") or state["user_id"],
            top_k=8 if state["current_turn_index"] == 0 else 5,
        )

        await log_agent_action(
            agent_name="rag_agent",
            action="retrieve",
            input_data={"query": state.get("current_user_transcript", "")[:100]},
            output_data={"context_length": len(context)},
            session_id=state["session_id"],
        )

        return {**state, "rag_context": context}

    except Exception as e:
        logger.error("RAG retrieval failed", extra={"error": str(e)})
        return {**state, "rag_context": ""}


# ── Node: Persist user turn ──

async def node_persist_turn(state: TutorState) -> TutorState:
    """
    Save user utterance to session_turns table.
    Returns turn_id for downstream scoring nodes.
    """
    if not state.get("current_user_transcript"):
        return state

    db = get_service_client()

    try:
        result = (
            db.table("session_turns")
            .insert({
                "session_id":        state["session_id"],
                "speaker":           "user",
                "turn_index":        state["current_turn_index"],
                "text":              state["current_user_transcript"],
                "transcript_source": "deepgram",
            })
            .execute()
        )
        turn_id = result.data[0]["id"]

        logger.info(
            "User turn persisted",
            extra={
                "turn_id":    turn_id,
                "session_id": state["session_id"],
                "turn_index": state["current_turn_index"],
            },
        )
        return {**state, "current_turn_id": turn_id}

    except Exception as e:
        logger.error("Turn persist failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Node: Score turn ──

async def node_score_turn(state: TutorState) -> TutorState:
    """
    Run full scoring pipeline on current user turn.
    Pronunciation + fluency + grammar + vocabulary scored concurrently.
    """
    if not state.get("current_turn_id"):
        return state

    try:
        scores = await run_score_turn(
            turn_id=state["current_turn_id"],
            session_id=state["session_id"],
            transcript=state["current_user_transcript"],
            audio_url=None,     # audio_url passed when available from VAPI
        )

        await log_agent_action(
            agent_name="scoring_agent",
            action="score_turn",
            input_data={"transcript": state["current_user_transcript"][:100]},
            output_data={
                "pronunciation": scores.pronunciation,
                "fluency":       scores.fluency,
                "grammar":       scores.grammar,
                "vocabulary":    scores.vocabulary,
            },
            session_id=state["session_id"],
            turn_id=state["current_turn_id"],
        )

        return {
            **state,
            "current_scores": {
                "pronunciation": scores.pronunciation,
                "fluency":       scores.fluency,
                "grammar":       scores.grammar,
                "vocabulary":    scores.vocabulary,
            },
            "current_grammar_errors":          scores.grammar_errors,
            "current_vocabulary_suggestions":  scores.vocabulary_suggestions,
            "current_weak_phonemes":           scores.weak_phonemes_detected,
            "current_mti_flags":               scores.mti_flags,
        }

    except Exception as e:
        logger.error("Score turn failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Node: Generate correction ──

async def node_generate_correction(state: TutorState) -> TutorState:
    """
    Generate correction for current user turn.
    Only produces output if grammar/vocab errors found.
    """
    if not state.get("current_turn_id"):
        return state

    try:
        correction = await run_correct_turn(
            turn_id=state["current_turn_id"],
            session_id=state["session_id"],
            transcript=state["current_user_transcript"],
            grammar_errors=state.get("current_grammar_errors", []),
            vocabulary_suggestions=state.get("current_vocabulary_suggestions", []),
        )

        return {
            **state,
            "current_correction":  correction.corrected_text,
            "current_explanation": correction.explanation,
            "correction_severity": correction.severity.value,
        }

    except Exception as e:
        logger.error("Correction generation failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Node: Store memories ──

async def node_store_memories(state: TutorState) -> TutorState:
    """
    Store turn errors as RAG memories.
    Update rag_context with fresh retrieval.
    """
    if not state.get("current_turn_id"):
        return state

    try:
        updated_context = await run_store_memory(
            user_id=state["user_id"],
            session_id=state["session_id"],
            turn_id=state["current_turn_id"],
            transcript=state["current_user_transcript"],
            grammar_errors=state.get("current_grammar_errors", []),
            vocabulary_suggestions=state.get("current_vocabulary_suggestions", []),
            weak_phonemes=state.get("current_weak_phonemes", []),
            mti_flags=state.get("current_mti_flags", []),
        )
        return {**state, "rag_context": updated_context}

    except Exception as e:
        logger.error("Store memories failed", extra={"error": str(e)})
        return state


# ── Node: Generate AI response ──

async def node_generate_response(state: TutorState) -> TutorState:
    """
    Core LLM node.
    Builds system prompt with agenda + RAG context.
    Injects correction if severity warrants it.
    Generates Aria's next conversational response.
    """
    try:
        current_goal = state.get("current_goal") or _get_active_goal(state)
        prior_retry_required = bool(state.get("retry_required", False))
        prior_corrected_sentence = state.get("last_corrected_sentence")

        analysis = await _analyze_learning_loop(
            transcript=state.get("current_user_transcript", ""),
            current_goal=current_goal,
            prior_retry_required=prior_retry_required,
            prior_corrected_sentence=prior_corrected_sentence,
        )

        current_index = int(state.get("current_agenda_index", 0) or 0)
        retry_attempt = int(state.get("retry_attempt", 0) or 0)
        retry_success_count = int(state.get("retry_success_count", 0) or 0)
        last_corrected = state.get("last_corrected_sentence")
        retry_required = prior_retry_required

        if prior_retry_required:
            if analysis["retry_success"]:
                retry_required = False
                retry_attempt = 0
                retry_success_count += 1
                if current_index < max(0, len(state.get("agenda_items", [])) - 1):
                    current_index += 1
                    current_goal = state.get("agenda_items", [current_goal])[current_index]
            else:
                retry_required = True
                retry_attempt += 1
        else:
            if analysis["requires_retry"]:
                retry_required = True
                retry_attempt = 1
                if analysis["corrected_sentence"]:
                    last_corrected = analysis["corrected_sentence"]
            else:
                retry_required = False
                retry_attempt = 0

        system_prompt = build_tutor_system_prompt(
            proficiency_level=state["proficiency_level"],
            session_focus=state.get("session_focus", "General Fluency"),
            active_agenda_item=current_goal,
            weak_areas=state.get("weak_areas", []),
            rag_context=state.get("rag_context", ""),
            retry_required=retry_required,
            retry_attempt=retry_attempt,
        )

        # Inject correction into message history if needed
        messages: list[BaseMessage] = list(state.get("messages", []))

        correction = state.get("current_correction")
        severity = state.get("correction_severity", "minor")
        original = state.get("current_user_transcript", "")

        if retry_required:
            correction_target = last_corrected or analysis.get("corrected_sentence") or original
            grammar_concept = analysis.get("grammar_concept") or "grammar accuracy"
            explanation = analysis.get("explanation") or "Use the corrected structure and try again."
            scaffold = ""
            if analysis.get("is_stuck") or retry_attempt >= 2:
                scaffold = (
                    " If they seem stuck, provide a 2-6 word scaffold and ask them to complete the sentence."
                )

            retry_instruction = (
                f"[LEARNING LOOP ENFORCEMENT: Active goal: {current_goal}. "
                f"Grammar focus: {grammar_concept}. "
                f"Correct form to practice: '{correction_target}'. "
                f"Explain briefly: {explanation}. "
                f"Do not switch topic. Ask the learner to retry now." 
                f"{scaffold}]"
            )
            messages.append(HumanMessage(content=retry_instruction))

        if (
            correction
            and correction != original
            and severity in ("moderate", "major")
        ):
            explanation = state.get("current_explanation", "")
            correction_note = (
                f"[CORRECTION FOR THIS TURN: "
                f"User said '{original}' → correct form: '{correction}'. "
                f"Reason: {explanation}. "
                f"Deliver this correction naturally in your response, "
                f"then continue the conversation.]"
            )
            messages.append(HumanMessage(content=correction_note))

        llm = get_llm(temperature=0.7)
        full_messages = [SystemMessage(content=system_prompt)] + messages

        response = await llm.ainvoke(full_messages)
        assistant_text = response.content.strip()

        # Add to message history
        messages.append(AIMessage(content=assistant_text))

        # Persist AI turn to session_turns
        db = get_service_client()
        db.table("session_turns").insert({
            "session_id":  state["session_id"],
            "speaker":     "ai",
            "turn_index":  state["current_turn_index"] + 1,
            "text":        assistant_text,
        }).execute()

        await log_agent_action(
            agent_name="tutor_agent",
            action="generate_response",
            input_data={"turn_index": state["current_turn_index"]},
            output_data={"response_length": len(assistant_text)},
            session_id=state["session_id"],
            turn_id=state.get("current_turn_id"),
        )

        return {
            **state,
            "messages":           messages,
            "assistant_response": assistant_text,
            "current_goal": current_goal,
            "current_agenda_index": current_index,
            "retry_required": retry_required,
            "retry_attempt": retry_attempt,
            "retry_success_count": retry_success_count,
            "last_corrected_sentence": last_corrected,
        }

    except Exception as e:
        logger.error("Response generation failed", extra={"error": str(e)})
        return {
            **state,
            "assistant_response": "Let's continue practicing. Tell me more.",
            "error": str(e),
        }


# ── Build graph ──

def build_tutor_graph(live_mode: bool = False) -> StateGraph:
    graph = StateGraph(TutorState)

    graph.add_node("load_context",         node_load_context)
    graph.add_node("retrieve_rag",         node_retrieve_rag)
    graph.add_node("persist_turn",         node_persist_turn)
    graph.add_node("generate_response",    node_generate_response)

    if not live_mode:
        graph.add_node("score_turn",           node_score_turn)
        graph.add_node("generate_correction",  node_generate_correction)
        graph.add_node("store_memories",       node_store_memories)

    graph.set_entry_point("load_context")
    graph.add_edge("load_context",        "retrieve_rag")
    graph.add_edge("retrieve_rag",        "persist_turn")
    if live_mode:
        graph.add_edge("persist_turn",        "generate_response")
    else:
        graph.add_edge("persist_turn",        "score_turn")
        graph.add_edge("score_turn",          "generate_correction")
        graph.add_edge("generate_correction", "store_memories")
        graph.add_edge("store_memories",      "generate_response")
    graph.add_edge("generate_response",   END)

    return graph.compile()


_tutor_graph_full = build_tutor_graph(live_mode=False)
_tutor_graph_live = build_tutor_graph(live_mode=True)


def _track_background_task(task: asyncio.Task) -> None:
    _post_turn_tasks.add(task)

    def _cleanup(done_task: asyncio.Task) -> None:
        _post_turn_tasks.discard(done_task)
        try:
            done_task.result()
        except Exception as exc:
            logger.error("Background tutor post-processing failed", extra={"error": str(exc)})

    task.add_done_callback(_cleanup)


async def _run_post_response_pipeline(
    *,
    session_id: str,
    user_id: str,
    turn_id: str,
    transcript: str,
) -> None:
    """
    Run scoring, correction, and memory updates after the first live reply.
    This keeps turn latency low while preserving analytics and personalization.
    """
    scores = await run_score_turn(
        turn_id=turn_id,
        session_id=session_id,
        transcript=transcript,
        audio_url=None,
    )

    await log_agent_action(
        agent_name="scoring_agent",
        action="score_turn",
        input_data={"transcript": transcript[:100]},
        output_data={
            "pronunciation": scores.pronunciation,
            "fluency": scores.fluency,
            "grammar": scores.grammar,
            "vocabulary": scores.vocabulary,
        },
        session_id=session_id,
        turn_id=turn_id,
    )

    await run_correct_turn(
        turn_id=turn_id,
        session_id=session_id,
        transcript=transcript,
        grammar_errors=scores.grammar_errors,
        vocabulary_suggestions=scores.vocabulary_suggestions,
    )

    await run_store_memory(
        user_id=user_id,
        session_id=session_id,
        turn_id=turn_id,
        transcript=transcript,
        grammar_errors=scores.grammar_errors,
        vocabulary_suggestions=scores.vocabulary_suggestions,
        weak_phonemes=scores.weak_phonemes_detected,
        mti_flags=scores.mti_flags,
    )


# ── Public entry point ──

async def run_tutor_turn(
    session_id: str,
    user_id: str,
    proficiency_level: str,
    user_transcript: str,
    turn_index: int,
    message_history: list[dict],
    agenda_items: list[str] | None = None,
    session_focus: str | None = None,
    weak_areas: list[str] | None = None,
    current_agenda_index: int = 0,
    current_goal: str | None = None,
    retry_required: bool = False,
    retry_attempt: int = 0,
    retry_success_count: int = 0,
    last_corrected_sentence: str | None = None,
    defer_post_processing: bool = False,
) -> dict:
    """
    Process a single user turn through the tutor pipeline.
    Returns assistant response, optional correction payload, and updated messages.
    """
    messages: list[BaseMessage] = []
    for m in message_history:
        if m["role"] == "user":
            messages.append(HumanMessage(content=m["content"]))
        elif m["role"] == "assistant":
            messages.append(AIMessage(content=m["content"]))

    messages.append(HumanMessage(content=user_transcript))

    initial: TutorState = {
        "session_id": session_id,
        "user_id": user_id,
        "proficiency_level": proficiency_level,
        "session_number": 1,
        "messages": messages,
        "current_user_transcript": user_transcript,
        "current_turn_index": turn_index,
        "current_turn_id": None,
        "agenda_items": agenda_items or [],
        "session_focus": session_focus or "",
        "weak_areas": weak_areas or [],
        "current_agenda_index": current_agenda_index,
        "current_goal": current_goal or "",
        "retry_required": retry_required,
        "retry_attempt": retry_attempt,
        "retry_success_count": retry_success_count,
        "last_corrected_sentence": last_corrected_sentence,
        "rag_context": "",
        "current_scores": {},
        "current_grammar_errors": [],
        "current_vocabulary_suggestions": [],
        "current_weak_phonemes": [],
        "current_mti_flags": [],
        "current_correction": None,
        "current_explanation": None,
        "correction_severity": None,
        "assistant_response": "",
        "error": None,
    }

    graph = _tutor_graph_live if defer_post_processing else _tutor_graph_full
    final = await graph.ainvoke(initial)

    turn_id = final.get("current_turn_id")
    if defer_post_processing and turn_id:
        background_task = asyncio.create_task(
            _run_post_response_pipeline(
                session_id=session_id,
                user_id=user_id,
                turn_id=turn_id,
                transcript=user_transcript,
            )
        )
        _track_background_task(background_task)

    serialized: list[dict] = []
    for m in final["messages"]:
        if isinstance(m, HumanMessage):
            serialized.append({"role": "user", "content": m.content})
        elif isinstance(m, AIMessage):
            serialized.append({"role": "assistant", "content": m.content})

    return {
        "assistant_response": final.get("assistant_response", ""),
        "messages": serialized,
        "correction": final.get("current_correction"),
        "explanation": final.get("current_explanation"),
        "scores": final.get("current_scores", {}),
        "agenda_items": final.get("agenda_items", []),
        "session_focus": final.get("session_focus", ""),
        "weak_areas": final.get("weak_areas", []),
        "current_agenda_index": final.get("current_agenda_index", current_agenda_index),
        "current_goal": final.get("current_goal", current_goal or ""),
        "retry_required": final.get("retry_required", False),
        "retry_attempt": final.get("retry_attempt", 0),
        "retry_success_count": final.get("retry_success_count", retry_success_count),
        "last_corrected_sentence": final.get("last_corrected_sentence", last_corrected_sentence),
    }