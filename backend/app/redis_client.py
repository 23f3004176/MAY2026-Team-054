"""
Shared Redis client access — used by cache_service.py and
rate_limit_service.py (Celery gets its own connection directly via
CELERY_BROKER_URL/CELERY_RESULT_BACKEND, see celery_app.py).

In TESTING mode this transparently uses fakeredis (in-memory, no server
required) instead of a real Redis connection, so the whole test suite
exercises genuine cache/rate-limit logic without needing Redis installed
in CI or this sandbox. Everywhere else, a real Redis client built from
REDIS_URL.
"""
from flask import current_app

_clients = {}  # keyed by id(app) — one client per Flask app instance, since tests build several


def get_redis_client():
    app = current_app._get_current_object()
    key = id(app)
    if key not in _clients:
        if app.config.get("TESTING"):
            import fakeredis

            _clients[key] = fakeredis.FakeStrictRedis(decode_responses=True)
        else:
            import redis

            _clients[key] = redis.from_url(
                app.config["REDIS_URL"],
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
    return _clients[key]
