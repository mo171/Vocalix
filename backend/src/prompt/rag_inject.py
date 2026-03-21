def build_rag_system_prompt(
    base_prompt: str,
    rag_context: str,
) -> str:
    """
    Inject RAG context into any agent's system prompt.
    Called by tutor_agent, ielts_agent before LLM invocation.

    If no context available, returns base_prompt unchanged.
    This keeps agents working correctly for brand new users
    with no memory yet.
    """
    if not rag_context or not rag_context.strip():
        return base_prompt

    injected = f"""{base_prompt}

---

{rag_context}

Use the above patterns to:
1. Proactively address recurring errors before they happen
2. Reference specific past mistakes when relevant (e.g. "Last time you used 'very good' — try 'excellent' here")
3. Adjust difficulty and focus areas based on demonstrated weaknesses
4. Celebrate improvements when the user corrects a previously flagged error
"""
    return injected