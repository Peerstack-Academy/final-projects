import logging
from typing import Optional

import redis

from app.config import settings

logger = logging.getLogger("app.redis")

_client: redis.Redis | None = None


def _get_client() -> redis.Redis | None:
    """Return the optional Redis client without making Redis a runtime dependency."""
    global _client
    if not settings.REDIS_URL:
        return None
    if _client is None:
        _client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
    return _client


def get_redis() -> redis.Redis | None:
    return _get_client()


def safe_get(key: str) -> Optional[str]:
    """Read a key from Redis. Returns None (and logs a warning) on any failure."""
    try:
        client = _get_client()
        return client.get(key) if client is not None else None
    except redis.RedisError as exc:
        logger.warning("Redis GET failed for key=%s: %s", key, exc)
        return None


def safe_set(key: str, value: str, ttl_seconds: Optional[int] = None) -> bool:
    """Write a key to Redis. Returns False (and logs a warning) on any failure."""
    try:
        client = _get_client()
        if client is None:
            return False
        if ttl_seconds is not None:
            client.set(key, value, ex=ttl_seconds)
        else:
            client.set(key, value)
        return True
    except redis.RedisError as exc:
        logger.warning("Redis SET failed for key=%s: %s", key, exc)
        return False


def safe_delete(*keys: str) -> bool:
    """Delete one or more keys from Redis. Returns False (and logs a warning) on any failure."""
    if not keys:
        return True
    try:
        client = _get_client()
        if client is None:
            return False
        client.delete(*keys)
        return True
    except redis.RedisError as exc:
        logger.warning("Redis DELETE failed for keys=%s: %s", keys, exc)
        return False


def safe_scan_delete(pattern: str) -> bool:
    """Delete all keys matching a glob pattern (e.g. 'courses:*'). Never raises."""
    try:
        client = _get_client()
        if client is None:
            return False
        keys = list(client.scan_iter(match=pattern))
        if keys:
            client.delete(*keys)
        return True
    except redis.RedisError as exc:
        logger.warning("Redis SCAN/DELETE failed for pattern=%s: %s", pattern, exc)
        return False
