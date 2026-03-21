from fastapi import APIRouter, HTTPException, Query
from src.lib.supabase import get_service_client
from src.lib.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/speech")
async def get_speech_profile(user_id: str = Query(...)):
    """
    Return full speech profile for a user.
    Used by: dashboard, progress page.
    """
    db = get_service_client()
    try:
        result = (
            db.table("speech_profiles")
            .select(
                "weak_phonemes, mti_patterns, fluency_trend, "
                "vocabulary_gaps, common_filler_words, "
                "avg_pronunciation, avg_fluency, avg_grammar, avg_vocabulary, "
                "total_sessions, total_tutor_sessions, last_updated"
            )
            .eq("user_id", user_id)
            .single()
            .execute()
        )
        return result.data
    except Exception as e:
        logger.error("Get speech profile failed", extra={"error": str(e)})
        raise HTTPException(status_code=404, detail="Speech profile not found")


@router.get("/rag-memories")
async def get_rag_memories(
    user_id: str = Query(...),
    memory_type: str | None = Query(default=None),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0),
):
    """
    Paginated list of a user's RAG memories.
    Used by: profile page, debug view.
    """
    db = get_service_client()
    try:
        query = (
            db.table("rag_memories")
            .select(
                "id, content, memory_type, metadata, created_at"
            )
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
        )
        if memory_type:
            query = query.eq("memory_type", memory_type)

        result = query.execute()
        return {
            "memories": result.data,
            "count": len(result.data),
            "offset": offset,
        }
    except Exception as e:
        logger.error("Get RAG memories failed", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to fetch memories")