from __future__ import annotations

from redis.asyncio import Redis, from_url

from .settings import get_settings


_settings = get_settings()
_redis: Redis | None = None


def get_redis_client() -> Redis:
    global _redis
    if _redis is None:
        _redis = from_url(_settings.redis_url, encoding="utf-8", decode_responses=True)
    return _redis
