"""
Thin Redis cache wrapper. A cache is a performance optimization, not a
correctness requirement — every function here fails safe: if Redis is
unreachable, reads report a miss and writes are silently skipped, so a
down/misconfigured cache degrades performance, never breaks the API.
"""
import json
import logging

logger = logging.getLogger("habitia.cache")


def get_json(key: str):
    try:
        from app.redis_client import get_redis_client

        raw = get_redis_client().get(key)
        return json.loads(raw) if raw else None
    except Exception as exc:  # noqa: BLE001 — deliberately broad: any cache failure is a miss, not an error
        logger.warning("Cache read failed for %s: %s", key, exc)
        return None


def set_json(key: str, value, ttl_seconds: int = 300):
    try:
        from app.redis_client import get_redis_client

        get_redis_client().set(key, json.dumps(value), ex=ttl_seconds)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Cache write failed for %s: %s", key, exc)


def delete(key: str):
    try:
        from app.redis_client import get_redis_client

        get_redis_client().delete(key)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Cache delete failed for %s: %s", key, exc)
