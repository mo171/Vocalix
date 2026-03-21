from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import (
    SystemMessage, HumanMessage, AIMessage, BaseMessage
)

from src.prompt.friendly_system import build_friendly_system_prompt
from src.tools.retrieve_rag import run_retrieve_rag
from src.tools.log_agent_action import log_agent_action
from src.lib.openai import get_llm
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


# ── LangGraph State ──

class FriendlyState(TypedDict):
    # Session context
    session_id:              str
    user_id:                 str

    # Conversation
    messages:                list[BaseMessage]
    current_user_transcript: str
    current_turn_index:      int

    # RAG (continuity only — not error-based)
    rag_context:             str

    # Output
    assistant_response:      str
    error:                   str | None


# ── Node: Retrieve RAG context ──

async def node_retrieve_rag(state: FriendlyState) -> FriendlyState:
    """
    Retrieve past conversation topics for continuity.
    Only fetches improvement memories — not error patterns.
    Friendly bot uses RAG for context continuity, not correction.
    """
    try:
        context = await run_retrieve_rag(
            user_id=state["user_id"],
            query_text=state.get("current_user_transcript"),
            top_k=3,        # smaller context — friendly bot needs less
        )
        return {**state, "rag_context": context}
    except Exception as e:
        logger.error("RAG retrieval failed", extra={"error": str(e)})
        return {**state, "rag_context": ""}


# ── Node: Persist user turn ──

async def node_persist_turn(state: FriendlyState) -> FriendlyState:
    """
    Save user utterance to session_turns.
    No scoring — friendly bot does not run the scoring pipeline.
    """
    if not state.get("current_user_transcript"):
        return state

    db = get_service_client()
    try:
        db.table("session_turns").insert({
            "session_id":        state["session_id"],
            "speaker":           "user",
            "turn_index":        state["current_turn_index"],
            "text":              state["current_user_transcript"],
            "transcript_source": "deepgram",
        }).execute()

        logger.info(
            "Friendly turn persisted",
            extra={
                "session_id": state["session_id"],
                "turn_index": state["current_turn_index"],
            },
        )
        return state
    except Exception as e:
        logger.error("Turn persist failed", extra={"error": str(e)})
        return {**state, "error": str(e)}


# ── Node: Generate response ──

async def node_generate_response(state: FriendlyState) -> FriendlyState:
    """
    Core LLM node.
    Builds system prompt with RAG continuity context.
    Generates Buddy's casual conversational response.
    No correction injection — pure conversation.
    """
    try:
        system_prompt = build_friendly_system_prompt(
            rag_context=state.get("rag_context", ""),
        )

        messages: list[BaseMessage] = list(state.get("messages", []))

        # Add current user message if not already added
        if (
            not messages
            or not isinstance(messages[-1], HumanMessage)
            or messages[-1].content != state["current_user_transcript"]
        ):
            messages.append(
                HumanMessage(content=state["current_user_transcript"])
            )

        llm = get_llm(temperature=0.8)     # higher temp for natural conversation
        full_messages = [SystemMessage(content=system_prompt)] + messages

        response = await llm.ainvoke(full_messages)
        assistant_text = response.content.strip()

        # Add AI response to history
        messages.append(AIMessage(content=assistant_text))

        # Persist AI turn
        db = get_service_client()
        db.table("session_turns").insert({
            "session_id":  state["session_id"],
            "speaker":     "ai",
            "turn_index":  state["current_turn_index"] + 1,
            "text":        assistant_text,
        }).execute()

        await log_agent_action(
            agent_name="friendly_agent",
            action="generate_response",
            input_data={
                "turn_index": state["current_turn_index"],
                "transcript": state["current_user_transcript"][:100],
            },
            output_data={"response_length": len(assistant_text)},
            session_id=state["session_id"],
        )

        return {
            **state,
            "messages":           messages,
            "assistant_response": assistant_text,
        }

    except Exception as e:
        logger.error(
            "Friendly response generation failed",
            extra={"error": str(e)},
        )
        return {
            **state,
            "assistant_response": "That sounds interesting! Tell me more about that.",
            "error": str(e),
        }


# ── Build graph ──

def build_friendly_graph() -> StateGraph:
    graph = StateGraph(FriendlyState)

    graph.add_node("retrieve_rag",       node_retrieve_rag)
    graph.add_node("persist_turn",       node_persist_turn)
    graph.add_node("generate_response",  node_generate_response)

    graph.set_entry_point("retrieve_rag")
    graph.add_edge("retrieve_rag",      "persist_turn")
    graph.add_edge("persist_turn",      "generate_response")
    graph.add_edge("generate_response", END)

    return graph.compile()


_friendly_graph = build_friendly_graph()


# ── Public entry point ──

async def run_friendly_turn(
    session_id: str,
    user_id: str,
    user_transcript: str,
    turn_index: int,
    message_history: list[dict],
) -> dict:
    """
    Process a single user turn through the friendly bot pipeline.
    Called by VAPI webhook handler for every final user utterance
    when session_type == 'friendly'.

    Returns:
    {
        "assistant_response": str,
        "messages": list[dict]   (updated history)
    }
    """
    # Reconstruct LangChain messages from history
    messages: list[BaseMessage] = []
    for m in message_history:
        if m["role"] == "user":
            messages.append(HumanMessage(content=m["content"]))
        elif m["role"] == "assistant":
            messages.append(AIMessage(content=m["content"]))

    messages.append(HumanMessage(content=user_transcript))

    initial: FriendlyState = {
        "session_id":              session_id,
        "user_id":                 user_id,
        "messages":                messages,
        "current_user_transcript": user_transcript,
        "current_turn_index":      turn_index,
        "rag_context":             "",
        "assistant_response":      "",
        "error":                   None,
    }

    final = await _friendly_graph.ainvoke(initial)

    # Serialize messages back to dicts
    serialized: list[dict] = []
    for m in final["messages"]:
        if isinstance(m, HumanMessage):
            serialized.append({"role": "user",      "content": m.content})
        elif isinstance(m, AIMessage):
            serialized.append({"role": "assistant", "content": m.content})

    return {
        "assistant_response": final["assistant_response"],
        "messages":           serialized,
    }