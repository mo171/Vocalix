import asyncio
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

PAST_VERB_FIXES = {
    "go": "went",
    "come": "came",
    "eat": "ate",
    "do": "did",
    "make": "made",
    "have": "had",
    "is": "was",
}

STOPWORDS = {
    "a", "an", "the", "to", "in", "on", "at", "of", "and", "or", "for", "with", "is", "are",
    "was", "were", "i", "you", "he", "she", "it", "we", "they",
}

PHASE_WARMUP = "warmup"
PHASE_TEACH_1 = "teach_1"
PHASE_TEACH_2 = "teach_2"
PHASE_PRACTICE = "practice"
PHASE_REINFORCE = "reinforce"


def _build_concept_plan(selected_topics: list[str]) -> list[dict[str, str]]:
    topics = [t.strip().lower() for t in (selected_topics or []) if t and t.strip()]
    if "tenses" in topics or "tense" in topics or "grammar" in topics:
        return [
            {
                "id": "tense.present_simple",
                "title": "Present Simple for routine and habit",
                "reason_template": "This is present tense because it describes a routine or repeated action.",
            },
            {
                "id": "tense.past_simple",
                "title": "Past Simple for completed actions",
                "reason_template": "This is past tense because it describes a completed action in the past.",
            },
        ]

    return [
        {
            "id": "grammar.sentence_structure",
            "title": "Sentence structure and clarity",
            "reason_template": "This structure is used to keep the meaning clear and complete.",
        },
        {
            "id": "grammar.verb_agreement",
            "title": "Verb agreement in complete sentences",
            "reason_template": "The verb form must match the subject for grammatical accuracy.",
        },
    ]


def _compute_session_phase(turn_index: int, strict_agenda: bool) -> str:
    idx = max(0, int(turn_index or 0))
    if not strict_agenda and idx <= 1:
        return PHASE_WARMUP
    if idx <= 10:
        return PHASE_TEACH_1
    if idx <= 20:
        return PHASE_TEACH_2
    if idx <= 34:
        return PHASE_PRACTICE
    return PHASE_REINFORCE


def _phase_turn_budget(phase: str) -> int:
    return {
        PHASE_WARMUP: 2,
        PHASE_TEACH_1: 10,
        PHASE_TEACH_2: 10,
        PHASE_PRACTICE: 14,
        PHASE_REINFORCE: 12,
    }.get(phase, 8)


def _pick_phase_goal(phase: str, concept_plan: list[dict[str, str]], fallback_goal: str) -> str:
    if not concept_plan:
        return fallback_goal
    if phase == PHASE_TEACH_1:
        return f"Teach concept: {concept_plan[0]['title']}"
    if phase == PHASE_TEACH_2 and len(concept_plan) > 1:
        return f"Teach concept: {concept_plan[1]['title']}"
    if phase == PHASE_PRACTICE:
        return f"Guided practice using: {concept_plan[0]['title']} and {concept_plan[min(1, len(concept_plan)-1)]['title']}"
    if phase == PHASE_REINFORCE:
        return "Reinforcement and advanced sentence transfer using both concepts"
    return fallback_goal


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


def _is_confusion_utterance(text: str) -> bool:
    t = (text or "").strip().lower()
    confusion_markers = [
        "what?",
        "what",
        "can you repeat",
        "repeat please",
        "i don't understand",
        "i dont understand",
        "sorry?",
        "pardon",
    ]
    return any(marker in t for marker in confusion_markers)


def _normalize_tokens(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z']+", (text or "").lower())
    return [t for t in tokens if t and t not in STOPWORDS]


def _retry_similarity_score(target: str, transcript: str) -> float:
    target_tokens = set(_normalize_tokens(target))
    if not target_tokens:
        return 0.0
    got_tokens = set(_normalize_tokens(transcript))
    if not got_tokens:
        return 0.0
    overlap = len(target_tokens & got_tokens)
    return overlap / max(1, len(target_tokens))


def _evaluate_retry_success(transcript: str, retry_targets: list[str]) -> bool:
    if not retry_targets:
        return False
    return max(_retry_similarity_score(t, transcript) for t in retry_targets) >= 0.72


def _detect_major_issues(transcript: str) -> list[dict[str, str]]:
    text = (transcript or "").strip()
    lowered = text.lower()
    issues: list[dict[str, str]] = []

    if "to sales calls" in lowered:
        issues.append({
            "type": "preposition",
            "concept": "preposition choice with noun phrases",
            "wrong": "to sales calls",
            "correct": "sales calls",
            "why": "After verbs like make or handle, 'sales calls' is the direct object, so 'to' is unnecessary.",
            "example": "I had to make many sales calls today.",
        })

    if "i like the words in english" in lowered or "i like words in english" in lowered:
        issues.append({
            "type": "vocabulary_precision",
            "concept": "expressing vocabulary gaps clearly",
            "wrong": "I like the words in English",
            "correct": "I don't have enough vocabulary in English",
            "why": "The original sentence expresses preference, not a vocabulary shortage. Use a lexical-gap expression.",
            "example": "I lack words in English when I talk about business topics.",
        })

    tense_match = re.search(r"\b(yesterday|last night|last week|ago)\b.*\b(i|we|they|he|she)\s+(go|come|eat|do|make|have|is)\b", lowered)
    if tense_match:
        base = tense_match.group(3)
        fixed = PAST_VERB_FIXES.get(base, f"{base}ed")
        issues.append({
            "type": "tense",
            "concept": "past tense consistency",
            "wrong": f"... {base} ...",
            "correct": fixed,
            "why": "A past-time marker requires past tense in the main verb.",
            "example": f"Yesterday I {fixed} to the client office.",
        })

    sva_match = re.search(r"\b(he|she|it)\s+(go|have|make|do|work|need)\b", lowered)
    if sva_match:
        subject = sva_match.group(1)
        verb = sva_match.group(2)
        fixed = f"{verb}s" if not verb.endswith("s") else verb
        if verb == "have":
            fixed = "has"
        issues.append({
            "type": "subject_verb_agreement",
            "concept": "third-person singular verb form",
            "wrong": f"{subject} {verb}",
            "correct": f"{subject} {fixed}",
            "why": "With he, she, and it in present simple, the verb usually takes -s or uses has.",
            "example": f"{subject.capitalize()} {fixed} a call every morning.",
        })

    issues.sort(key=lambda x: {
        "tense": 1,
        "subject_verb_agreement": 2,
        "preposition": 3,
        "vocabulary_precision": 4,
    }.get(x["type"], 99))
    return issues[:2]


async def _analyze_learning_loop(
    *,
    transcript: str,
    current_goal: str,
    prior_retry_required: bool,
    prior_corrected_sentence: str | None,
    prior_retry_targets: list[str],
) -> dict:
    text = (transcript or "").strip()
    lowered = text.lower()
    is_confusion = _is_confusion_utterance(text)
    is_stuck = _is_stuck_utterance(text)

    issues = _detect_major_issues(text)
    error_type = issues[0]["type"] if issues else ""
    grammar_concept = issues[0]["concept"] if issues else ""
    corrected_sentence = issues[0]["correct"] if issues else ""
    explanation = issues[0]["why"] if issues else ""
    major_errors = [f"{i['wrong']} -> {i['correct']}" for i in issues]

    if prior_retry_required and (prior_retry_targets or prior_corrected_sentence):
        targets = prior_retry_targets or ([prior_corrected_sentence] if prior_corrected_sentence else [])
        retry_success = _evaluate_retry_success(text, targets)
    else:
        retry_success = False

    requires_retry = bool(major_errors) and not is_confusion
    if requires_retry:
        corrected_sentence = text
        explanation = "Use the corrected structure once and repeat it clearly."

    return {
        "requires_retry": requires_retry,
        "retry_success": retry_success,
        "corrected_sentence": corrected_sentence,
        "grammar_concept": grammar_concept,
        "explanation": explanation,
        "major_errors": major_errors,
        "error_type": error_type,
        "is_confusion": is_confusion,
        "is_stuck": is_stuck,
        "issues": issues,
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
    last_error_type: str | None
    retry_targets: list[str]
    last_explained_rules: list[str]
    confusion_level: int
    selected_topics: list[str]
    agenda_override_source: str
    session_phase: str
    phase_turn_budget: int
    concept_plan: list[dict[str, str]]
    concept_progress: dict[str, Any]
    retry_block_active: bool
    practice_queue: list[str]
    reinforcement_log: list[str]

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
                "concept_plan": state.get("concept_plan") or _build_concept_plan(state.get("selected_topics", [])),
            }

        agenda = build_agenda(
            proficiency_level=state["proficiency_level"],
            weak_areas=state.get("weak_areas", []),
            session_number=state.get("session_number", 1),
            selected_topics=state.get("selected_topics", []),
        )
        patched = {
            **state,
            "agenda_items": agenda["items"],
            "session_focus": agenda["focus"],
        }
        return {
            **patched,
            "current_goal": state.get("current_goal") or _get_active_goal(patched),
            "concept_plan": state.get("concept_plan") or _build_concept_plan(state.get("selected_topics", [])),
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
            selected_topics=state.get("selected_topics", []),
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
            "concept_plan": state.get("concept_plan") or _build_concept_plan(state.get("selected_topics", [])),
            "concept_progress": state.get("concept_progress") or {},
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
        context = await asyncio.wait_for(
            run_retrieve_rag(
                user_id=state["user_id"],
                query_text=state.get("current_user_transcript") or state["user_id"],
                top_k=4 if state["current_turn_index"] == 0 else 3,
            ),
            timeout=0.6,
        )

        await log_agent_action(
            agent_name="rag_agent",
            action="retrieve",
            input_data={"query": state.get("current_user_transcript", "")[:100]},
            output_data={"context_length": len(context)},
            session_id=state["session_id"],
        )

        return {**state, "rag_context": context}

    except TimeoutError:
        logger.warning("RAG retrieval timed out", extra={"session_id": state["session_id"]})
        return {**state, "rag_context": ""}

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
        concept_plan = state.get("concept_plan") or _build_concept_plan(state.get("selected_topics", []))
        strict_agenda = bool(state.get("selected_topics")) and state.get("agenda_override_source") == "user"
        session_phase = _compute_session_phase(state.get("current_turn_index", 0), strict_agenda)
        phase_turn_budget = _phase_turn_budget(session_phase)
        current_goal = _pick_phase_goal(session_phase, concept_plan, current_goal)
        prior_retry_required = bool(state.get("retry_required", False))
        prior_corrected_sentence = state.get("last_corrected_sentence")

        analysis = await _analyze_learning_loop(
            transcript=state.get("current_user_transcript", ""),
            current_goal=current_goal,
            prior_retry_required=prior_retry_required,
            prior_corrected_sentence=prior_corrected_sentence,
            prior_retry_targets=state.get("retry_targets", []),
        )

        current_index = int(state.get("current_agenda_index", 0) or 0)
        retry_attempt = int(state.get("retry_attempt", 0) or 0)
        retry_success_count = int(state.get("retry_success_count", 0) or 0)
        last_error_type = state.get("last_error_type")
        last_corrected = state.get("last_corrected_sentence")
        retry_targets = list(state.get("retry_targets", []))
        last_explained_rules = list(state.get("last_explained_rules", []))
        confusion_level = int(state.get("confusion_level", 0) or 0)
        retry_block_active = bool(state.get("retry_block_active", False))
        practice_queue = list(state.get("practice_queue", []))
        reinforcement_log = list(state.get("reinforcement_log", []))
        concept_progress = dict(state.get("concept_progress", {}))
        retry_required = prior_retry_required
        issues = analysis.get("issues", [])
        recap_on_move = False

        if analysis.get("error_type"):
            last_error_type = analysis["error_type"]

        if analysis.get("is_confusion"):
            # Confusion route: repeat clearly before introducing new correction.
            confusion_level += 1
            retry_required = prior_retry_required
            retry_block_active = prior_retry_required
        elif prior_retry_required:
            if analysis["retry_success"]:
                retry_required = False
                retry_attempt = 0
                retry_success_count += 1
                retry_targets = []
                retry_block_active = False
                confusion_level = 0
                if session_phase == PHASE_REINFORCE:
                    reinforcement_log.append(f"retry_success@turn_{state.get('current_turn_index', 0)}")
            else:
                retry_attempt += 1
                if retry_attempt >= 2:
                    # After 2 failed retries, recap now and re-queue concept for later reinforcement.
                    retry_required = False
                    retry_block_active = False
                    recap_on_move = True
                    retry_attempt = 0
                    retry_targets = []
                    if concept_plan:
                        practice_queue.append(concept_plan[0]["id"])
                else:
                    retry_required = True
                    retry_block_active = True
        else:
            if analysis["requires_retry"]:
                retry_required = True
                retry_attempt = 0
                retry_block_active = True
                if analysis["corrected_sentence"]:
                    last_corrected = analysis["corrected_sentence"]
                retry_targets = [i.get("example", i.get("correct", "")) for i in issues if i.get("correct")]
                last_explained_rules = [i.get("concept", "") for i in issues if i.get("concept")]
            else:
                retry_required = False
                retry_attempt = 0
                retry_block_active = False
                retry_targets = []
                confusion_level = 0

        system_prompt = build_tutor_system_prompt(
            proficiency_level=state["proficiency_level"],
            session_focus=state.get("session_focus", "General Fluency"),
            active_agenda_item=current_goal,
            weak_areas=state.get("weak_areas", []),
            rag_context=state.get("rag_context", ""),
            retry_required=retry_required,
            retry_attempt=retry_attempt,
            selected_topics=state.get("selected_topics", []),
            agenda_override_source=state.get("agenda_override_source", "auto"),
            session_phase=session_phase,
            focus_exclusive=strict_agenda and session_phase in (PHASE_TEACH_1, PHASE_TEACH_2),
        )

        # Inject correction into message history if needed
        messages: list[BaseMessage] = list(state.get("messages", []))

        correction = state.get("current_correction")
        severity = state.get("correction_severity", "minor")
        original = state.get("current_user_transcript", "")

        if analysis.get("is_confusion"):
            if confusion_level <= 1:
                confusion_instruction = (
                    f"[CONFUSION STEP A: Active goal: {current_goal}. "
                    "Repeat your previous instruction clearly and slower. "
                    "Use nearly the same words. Do not correct grammar in this turn. "
                    "Then ask: 'Did that make sense?']"
                )
            elif confusion_level == 2:
                confusion_instruction = (
                    f"[CONFUSION STEP B: Active goal: {current_goal}. "
                    "Break the instruction into two short steps and give a 2-6 word scaffold. "
                    "Still avoid grammar correction in this turn. Ask one yes/no check question.]"
                )
            else:
                confusion_instruction = (
                    f"[CONFUSION STEP C: Active goal: {current_goal}. "
                    "Give one model answer, then ask learner to adapt it with one changed detail. "
                    "Avoid introducing a new topic.]"
                )
            messages.append(HumanMessage(content=confusion_instruction))
        elif retry_required:
            correction_target = last_corrected or analysis.get("corrected_sentence") or original
            grammar_concept = analysis.get("grammar_concept") or "grammar accuracy"
            explanation = analysis.get("explanation") or "Use the corrected structure and try again."
            scaffold = ""
            if analysis.get("is_stuck") or retry_attempt >= 2:
                scaffold = (
                    " If they seem stuck, provide a 2-6 word scaffold and ask them to complete the sentence."
                )

            issue_lines = []
            for idx, issue in enumerate(issues, start=1):
                issue_lines.append(
                    f"Issue {idx}: '{issue.get('wrong')}' -> '{issue.get('correct')}'. "
                    f"Why: {issue.get('why')}. Example: {issue.get('example')}"
                )

            retry_instruction = (
                f"[LEARNING LOOP ENFORCEMENT: Active goal: {current_goal}. "
                f"Grammar focus: {grammar_concept}. "
                f"Correct form to practice: '{correction_target}'. "
                f"Explain briefly: {explanation}. "
                f"Address top mistakes now: {' | '.join(issue_lines) if issue_lines else 'N/A'}. "
                f"Do not switch topic. Ask the learner to retry this exact sentence now." 
                f"{scaffold}]"
            )
            messages.append(HumanMessage(content=retry_instruction))
        elif issues:
            teach_instruction = (
                f"[TEACHING MOMENT: Active goal: {current_goal}. "
                "You must correct up to 2 major mistakes from learner input, explain WHY each is wrong, "
                "and give one smarter vocabulary alternative if lexical choice is weak. "
                "Then ask learner to implement the correction in one sentence.]"
            )
            messages.append(HumanMessage(content=teach_instruction))
        elif session_phase in (PHASE_TEACH_1, PHASE_TEACH_2):
            concept_note = concept_plan[0] if session_phase == PHASE_TEACH_1 and concept_plan else (concept_plan[1] if len(concept_plan) > 1 else (concept_plan[0] if concept_plan else None))
            if concept_note:
                teaching_instruction = (
                    f"[PHASE TEACHING: You are in {session_phase}. Teach concept '{concept_note['title']}'. "
                    f"Include this reason sentence naturally: '{concept_note['reason_template']}'. "
                    "Give one example and ask learner to apply it in their own sentence.]"
                )
                messages.append(HumanMessage(content=teaching_instruction))

        if recap_on_move:
            messages.append(HumanMessage(content="[RECAP: Learner could not complete retry after two attempts. Give a short recap of the rule and move to next agenda item.]"))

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

        # Hard guard: if retry is required but model forgot to request retry, append deterministic retry request.
        if retry_required:
            retry_markers = ("retry", "repeat", "try again", "say")
            if not any(marker in assistant_text.lower() for marker in retry_markers):
                target = (retry_targets[0] if retry_targets else last_corrected or original or "the corrected sentence").strip()
                assistant_text = f"{assistant_text}\nNow please repeat this exact corrected sentence: '{target}'."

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
            "session_phase": session_phase,
            "phase_turn_budget": phase_turn_budget,
            "concept_plan": concept_plan,
            "concept_progress": concept_progress,
            "retry_required": retry_required,
            "retry_block_active": retry_block_active,
            "retry_attempt": retry_attempt,
            "retry_success_count": retry_success_count,
            "last_corrected_sentence": last_corrected,
            "last_error_type": last_error_type,
            "retry_targets": retry_targets,
            "last_explained_rules": last_explained_rules,
            "confusion_level": confusion_level,
            "practice_queue": practice_queue,
            "reinforcement_log": reinforcement_log,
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
    last_error_type: str | None = None,
    retry_targets: list[str] | None = None,
    last_explained_rules: list[str] | None = None,
    confusion_level: int = 0,
    selected_topics: list[str] | None = None,
    agenda_override_source: str = "auto",
    session_phase: str = PHASE_WARMUP,
    phase_turn_budget: int = 0,
    concept_plan: list[dict[str, str]] | None = None,
    concept_progress: dict[str, Any] | None = None,
    retry_block_active: bool = False,
    practice_queue: list[str] | None = None,
    reinforcement_log: list[str] | None = None,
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
        "last_error_type": last_error_type,
        "retry_targets": retry_targets or [],
        "last_explained_rules": last_explained_rules or [],
        "confusion_level": confusion_level,
        "selected_topics": selected_topics or [],
        "agenda_override_source": agenda_override_source,
        "session_phase": session_phase,
        "phase_turn_budget": phase_turn_budget,
        "concept_plan": concept_plan or _build_concept_plan(selected_topics or []),
        "concept_progress": concept_progress or {},
        "retry_block_active": retry_block_active,
        "practice_queue": practice_queue or [],
        "reinforcement_log": reinforcement_log or [],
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
        "last_error_type": final.get("last_error_type", last_error_type),
        "retry_targets": final.get("retry_targets", retry_targets or []),
        "last_explained_rules": final.get("last_explained_rules", last_explained_rules or []),
        "confusion_level": final.get("confusion_level", confusion_level),
        "selected_topics": final.get("selected_topics", selected_topics or []),
        "agenda_override_source": final.get("agenda_override_source", agenda_override_source),
        "session_phase": final.get("session_phase", session_phase),
        "phase_turn_budget": final.get("phase_turn_budget", phase_turn_budget),
        "concept_plan": final.get("concept_plan", concept_plan or []),
        "concept_progress": final.get("concept_progress", concept_progress or {}),
        "retry_block_active": final.get("retry_block_active", retry_block_active),
        "practice_queue": final.get("practice_queue", practice_queue or []),
        "reinforcement_log": final.get("reinforcement_log", reinforcement_log or []),
    }