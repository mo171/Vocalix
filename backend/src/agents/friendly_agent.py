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
        messages.