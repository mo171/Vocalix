from src.models.rag import RAGQuery, RAGResult, RAGMemoryRecord
from src.services.rag.embed import embed_query
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def retrieve_memories(query: RAGQuery) -> RAGResult:
    """
    Retrieve top-k most relevant memories for a user
    using cosine similarity search on pgvector.

    Used by:
    - Tutor agent (inject context before generating response)
    - IELTS agent (inject past patterns)
    - Report agent (summarise recurring issues)
    """
    db = get_service_client()

    query_vector = await embed_query(query.query_text)

    # Build pgvector RPC call
    # Uses the match_rag_memories Postgres function (defined below)
    rpc_params = {
        "query_embedding": query_vector,
        "match_user_id":   query.user_id,
        "match_count":     query.top_k,
        "match_threshold": query.similarity_threshold,
    }

    if query.memory_type:
        rpc_params["filter_memory_type"] = query.memory_type.value

    result = db.rpc(
        "match_rag_memories",
        rpc_params,
    ).execute()

    memories = []
    for row in (result.data or []):
        memories.append(RAGMemoryRecord(
            id=row["id"],
            user_id=row["user_id"],
            session_id=row.get("session_id"),
            turn_id=row.get("turn_id"),
            content=row["content"],
            memory_type=row["memory_type"],
            metadata=row.get("metadata", {}),
            created_at=row["created_at"],
        ))

    context_string = _format_context(memories)

    logger.info(
        "RAG memories retrieved",
        extra={
            "user_id":    query.user_id,
            "query":      query.query_text[:60],
            "retrieved":  len(memories),
        },
    )

    return RAGResult(
        memories=memories,
        context_string=context_string,
    )


async def retrieve_recent_patterns(
    user_id: str,
    top_k: int = 8,
) -> RAGResult:
    """
    Retrieve a broad set of recent errors and patterns for a user.
    Used at session start to build full context for agents.
    No similarity filtering — just recency + diversity.
    """
    db = get_service_client()

    result = (
        db.table("rag_memories")
        .select(
            "id, user_id, session_id, turn_id, "
            "content, memory_type, metadata, created_at"
        )
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(top_k)
        .execute()
    )

    memories = []
    for row in (result.data or []):
        memories.append(RAGMemoryRecord(
            id=row["id"],
            user_id=row["user_id"],
            session_id=row.get("session_id"),
            turn_id=row.get("turn_id"),
            content=row["content"],
            memory_type=row["memory_type"],
            metadata=row.get("metadata", {}),
            created_at=row["created_at"],
        ))

    return RAGResult(
        memories=memories,
        context_string=_format_context(memories),
    )


def _format_context(memories: list[RAGMemoryRecord]) -> str:
    """
    Format retrieved memories into a clean string
    ready for injection into an LLM system prompt.
    """
    if not memories:
        return ""

    lines = ["## User's Past Errors & Patterns (from memory):"]

    grouped: dict[str, list[str]] = {}
    for m in memories:
        mtype = m.memory_type.value if hasattr(m.memory_type, "value") else m.memory_type
        if mtype not in grouped:
            grouped[mtype] = []
        grouped[mtype].append(f"- {m.content}")

    type_labels = {
        "pronunciation_error": "Pronunciation Issues",
        "grammar_pattern":     "Grammar Patterns",
        "vocabulary_gap":      "Vocabulary Gaps",
        "mti_pattern":         "Accent Patterns (MTI)",
        "improvement":         "Recent Improvements",
    }

    for mtype, items in grouped.items():
        label = type_labels.get(mtype, mtype.replace("_", " ").title())
        lines.append(f"\n### {label}")
        lines.extend(items)

    return "\n".join(lines)