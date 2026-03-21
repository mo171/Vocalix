import os
import json
from typing import Any
import redis.asyncio as aioredis
from src.lib.logger import get_logger

logger = get_logger(__name__)

_redis: aioredis.Redis | None = None


async def init_redis() -> None:
    global _redis
    url = os.environ["REDIS_URL"]
    _redis = aioredis.from_url(url, decode_responses=True)
    await _redis.ping()
    logger.info("Redis connected")


async def close_redis() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        logger.info("Redis connection closed")


def get_redis() -> aioredis.Redis:
    if _redis is None:
        raise RuntimeError("Redis not initialised. Call init_redis() first.")
    return _redis


# ── Session cache helpers ──

async def cache_session(session_id: str, data: dict, ttl: int = 3600) -> None:
    """Cache session state during an active voice session."""
    r = get_redis()
    await r.setex(f"session:{session_id}", ttl, json.dumps(data))


async def get_cached_session(session_id: str) -> dict | None:
    r = get_redis()
    raw = await r.get(f"session:{session_id}")
    if raw:
        return json.loads(raw)
    return None


async def delete_cached_session(session_id: str) -> None:
    r = get_redis()
    await r.delete(f"session:{session_id}")


async def cache_set(key: str, value: Any, ttl: int = 600) -> None:
    r = get_redis()
    await r.setex(key, ttl, json.dumps(value))


async def cache_get(key: str) -> Any | None:
    r = get_redis()
    raw = await r.get(key)
    if raw:
        return json.loads(raw)
    return None


async def cache_delete(key: str) -> None:
    r = get_redis()
    await r.delete(key)