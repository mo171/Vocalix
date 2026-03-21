from src.models.rag import RAGMemoryCreate, MemoryType
from src.services.rag.embed import embed_memory
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)


async def store_memory(memory: RAGMemoryCreate) -> str:
    """
    Embed content and insert into rag_memories table.
    Returns the new memory UUID.

    Called after every user turn (via store_memory tool)
    and during post-session pipeline (via Inngest).
    """
    db = get_service_client()

    # Generate embedding
    vector = await embed_memory(memory.content)

    result = (
        db.table("rag_memories")
        .insert({
            "user_id":      memory.user_id,
            "session_id":   memory.session_id,
            "turn_id":      memory.turn_id,
            "content":      memory.content,
            "memory_type":  memory.memory_type.value,
            "metadata":     memory.metadata,
            "embedding":    vector,
        })
        .execute()
    )

    memory_id = result.data[0]["id"]

    logger.info(
        "RAG memory stored",
        extra={
            "memory_id":   memory_id,
            "user_id":     memory.user_id,
            "memory_type": memory.memory_type.value,
        },
    )
    return memory_id


async def store_turn_memories(
    user_id: str,
    session_id: str,
    turn_id: str,
    transcript: str,
    grammar_errors: list[dict],
    vocabulary_suggestions: list[dict],
    weak_phonemes: list[str],
    mti_flags: list[str],
) -> list[str]:
    """
    Derive and store all relevant memories from a single turn.
    Called by store_memory tool after every scored user turn.

    Memory derivation rules:
    - Grammar errors       → grammar_pattern memory
    - Vocabulary gaps      → vocabulary_gap memory
    - Weak phonemes        → pronunciation_error memory
    - MTI flags            → mti_pattern memory
    """
    memories_created = []

    # Grammar pattern memories
    for error in grammar_errors:
        content = (
            f"User said '{error.get('original')}' "
            f"— correct form is '{error.get('corrected')}' "
            f"(error type: {error.get('type', 'grammar')})"
        )
        mid = await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            turn_id=turn_id,
            content=content,
            memory_type=MemoryType.grammar_pattern,
            metadata={
                "error_type": error.get("type"),
                "original":   error.get("original"),
                "corrected":  error.get("corrected"),
            },
        ))
        memories_created.append(mid)

    # Vocabulary gap memories
    for suggestion in vocabulary_suggestions:
        content = (
            f"User used '{suggestion.get('used')}' — "
            f"elevated alternatives: {', '.join(suggestion.get('alternatives', []))}"
        )
        mid = await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            turn_id=turn_id,
            content=content,
            memory_type=MemoryType.vocabulary_gap,
            metadata={
                "used":         suggestion.get("used"),
                "alternatives": suggestion.get("alternatives", []),
            },
        ))
        memories_created.append(mid)

    # Pronunciation error memories
    for phoneme in weak_phonemes:
        content = f"User struggles with phoneme '{phoneme}' — needs targeted pronunciation practice"
        mid = await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            turn_id=turn_id,
            content=content,
            memory_type=MemoryType.pronunciation_error,
            metadata={"phoneme": phoneme},
        ))
        memories_created.append(mid)

    # MTI pattern memories
    for pattern in mti_flags:
        content = f"MTI pattern detected: '{pattern}' — accent influence from native language"
        mid = await store_memory(RAGMemoryCreate(
            user_id=user_id,
            session_id=session_id,
            turn_id=turn_id,
            content=content,
            memory_type=MemoryType.mti_pattern,
            metadata={"pattern": pattern},
        ))
        memories_created.append(mid)

    logger.info(
        "Turn memories stored",
        extra={
            "turn_id":          turn_id,
            "memories_created": len(memories_created),
        },
    )
    return memories_created