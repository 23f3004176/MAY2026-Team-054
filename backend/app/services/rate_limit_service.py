"""
Simple fixed-window rate limiter, Redis-backed (INCR + EXPIRE — the
standard minimal pattern for this). Used to protect the free-tier Gemini
quota from one user's chat usage exhausting it for everyone.

Fails OPEN: if Redis is unreachable, the request is allowed rather than
blocked — a cache/limiter outage should degrade gracefully, not take down
a real feature.
"""
import logging

logger = logging.getLogger("habitia.rate_limit")


def check_and_increment(key: str, limit: int, window_seconds: int) -> bool:
    """Returns True if this call is within the limit (and counts it),
    False if the limit is already reached for the current window."""
    try:
        from app.redis_client import get_redis_client

        client = get_redis_client()
        count = client.incr(key)
        if count == 1:
            client.expire(key, window_seconds)
        return count <= limit
    except Exception as exc:  # noqa: BLE001 — a limiter failure must never block a real request
        logger.warning("Rate limit check failed for %s: %s", key, exc)
        return True
