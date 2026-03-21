from typing import TypedDict
from langgraph.graph import StateGraph, END
from src.models.rag import RAGQuery, MemoryType
from src.services.rag.retrieve import retrieve_memories, retrieve_recent_patterns
from src.services.rag.store import store_turn_memories
from src.lib.logger import get_logger

logger = get_logger(__name__)


# ── LangGraph State ──

class RAGState(TypedDict):
    user_id: str

    # Retrieval inputs
    query_text: str | None
    memory_type_filter: str | None
    top_k: int

    # Store inputs (populated when storing after a turn)
    session_id: str | None
    turn_id: str | None
    transcript: str | None
    grammar_errors: list[dict]
    vocabulary_suggestions: list[dict]
    weak_phonemes: list[str]
    mti_flags: list[str]

    # Outputs
    context_string: str
    memories_stored: list[str]
    error: str | None


# ── Node: Retrieve relevant memories ──

async def node_retrieve(state: RAGState) -> RAGState:
    """
    Vector similarity search for relevant past memories.
    Falls back to recent patterns if no query_text provided.
    """
    try:
        if state.get("query_text"):
            query = RAGQuery(
                user_id=state["user_id"],
                query_text=state["query_text"],
                memory_type=(
                    MemoryType(state["memory_type_filter"])
                    if state.get("memory_type_filter")
                    else None
                ),
                top_k=state.get("top_k", 5),
            )
            result = await retrieve_memories(query)
        else:
            result = await retrieve_recent_patterns(
                user_id=state["user_id"],
                top_k=state.get("top_k", 8),
            )

        logger.info(
            "RAG retrieval complete",
            extra={
                "user_id":   state["user_id"],
                "retrieved": len(result.memories),
            },
        )
        return {**state, "context_string": result.context_string}

    except Exception as e:
        logger.error("RAG retrieval failed", extra={"error": str(e)})
        return {**state, "context_string": "", "error": str(e)}


# ── Node: Store turn memories ──

async def node_store(state: RAGState) -> RAGState:
    """
    Derive and store memories from a processed turn.
    Only runs when turn_id and transcript are present.
    """
    if not state.get("turn_id") or not state.get("transcript"):
        return {**state, "memories_stored": []}

    try:
        stored = await store_turn_memories(
            user_id=state["user_id"],
            session_id=state.get("session_id", ""),
            turn_id=state["turn_id"],
            transcript=state["transcript"],
            grammar_errors=state.get("grammar_errors", []),
            vocabulary_suggestions=state.get("vocabulary_suggestions", []),
            weak_phonemes=state.get("weak_phonemes", []),
            mti_flags=state.get("mti_flags", []),
        )
        return {**state, "memories_stored": stored}

    except Exception as e:
        logger.error("RAG store failed", extra={"error": str(e)})
        return {**state, "memories_stored": [], "error": str(e)}


# ── Routing ──

def _route_after_entry(state: RAGState) -> str:
    """
    If turn data is present → store first, then retrieve.
    If only query → retrieve directly.
    """
    if state.get("turn_id") and state.get("transcript"):
        return "store"
    return "retrieve"


# ── Build graph ──

def build_rag_graph() -> StateGraph:
    graph = StateGraph(RAGState)

    graph.add_node("retrieve", node_retrieve)
    graph.add_node("store",    node_store)

    graph.set_conditional_entry_point(
        _route_after_entry,
        {"store": "store", "retrieve": "retrieve"},
    )

    # After storing → retrieve updated context
    graph.add_edge("store",    "retrieve")
    graph.add_edge("retrieve", END)

    return graph.compile()


_rag_graph = build_rag_graph()


# ── Public functions ──

async def retrieve_context_for_session(
    user_id: str,
    query_text: str | None = None,
    top_k: int = 8,
) -> str:
    """
    Called at session start or before each agent response.
    Returns formatted context string for LLM prompt injection.
    """
    initial: RAGState = {
        "user_id":               user_id,
        "query_text":            query_text,
        "memory_type_filter":    None,
        "top_k":                 top_k,
        "session_id":            None,
        "turn_id":               None,
        "transcript":            None,
        "grammar_errors":        [],
        "vocabulary_suggestions": [],
        "weak_phonemes":         [],
        "mti_flags":             [],
        "context_string":        "",
        "memories_stored":       [],
        "error":                 None,
    }
    final = await _rag_graph.ainvoke(initial)
    return final["context_string"]


async def store_and_retrieve(
    user_id: str,
    session_id: str,
    turn_id: str,
    transcript: str,
    grammar_errors: list[dict],
    vocabulary_suggestions: list[dict],
    weak_phonemes: list[str],
    mti_flags: list[str],
    query_text: str | None = None,
    top_k: int = 5,
) -> str:
    """
    Store turn memories then retrieve updated context.
    Called after every scored user turn.
    Returns fresh context string.
    """
    initial: RAGState = {
        "user_id":               user_id,
        "query_text":            query_text or transcript,
        "memory_type_filter":    None,
        "top_k":                 top_k,
        "session_id":            session_id,
        "turn_id":               turn_id,
        "transcript":            transcript,
        "grammar_errors":        grammar_errors,
        "vocabulary_suggestions": vocabulary_suggestions,
        "weak_phonemes":         weak_phonemes,
        "mti_flags":             mti_flags,
        "context_string":        "",
        "memories_stored":       [],
        "error":                 None,
    }
    final = await _rag_graph.ainvoke(initial)
    return final["context_string"]