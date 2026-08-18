"""
Unit tests for app/services/email_service.py and app/services/cache_service.py.

Issue #42: these services were at 50% and 70% coverage respectively.  This
file closes the remaining gaps:
  - email_service: the _send_smtp path (mocked smtplib so no real server needed)
  - cache_service: all three public functions (get_json / set_json / delete)
    plus the fail-open path when Redis raises an exception.
"""
import json
import logging
import smtplib
from unittest.mock import MagicMock, patch


# ---------------------------------------------------------------------------
# email_service — console backend (already covered in test_tasks_and_cache.py
# via the Celery task path; we add direct unit tests here for full branch
# coverage including _send_smtp).
# ---------------------------------------------------------------------------

def test_send_email_console_backend_logs(app, caplog):
    """Console backend logs instead of sending — verify the log line format."""
    with app.app_context():
        caplog.set_level(logging.INFO, logger="habitia.email")
        from app.services.email_service import send_email
        send_email("target@example.com", "Hello", "Body text")

    assert "target@example.com" in caplog.text
    assert "Hello" in caplog.text


def test_send_email_smtp_backend_calls_smtplib(app):
    """SMTP backend must open a connection, call starttls, login, and sendmail."""
    # Override the config to use the smtp backend for this test only.
    app.config.update({
        "EMAIL_BACKEND": "smtp",
        "SMTP_HOST": "smtp.example.com",
        "SMTP_PORT": 587,
        "SMTP_USER": "user@example.com",
        "SMTP_PASSWORD": "secret",
        "SMTP_FROM": "no-reply@example.com",
    })

    mock_server = MagicMock()
    mock_smtp_cls = MagicMock(return_value=mock_server)
    mock_server.__enter__ = MagicMock(return_value=mock_server)
    mock_server.__exit__ = MagicMock(return_value=False)

    with app.app_context():
        with patch("smtplib.SMTP", mock_smtp_cls):
            from app.services.email_service import _send_smtp
            _send_smtp("dest@example.com", "Subject", "Body")

    mock_smtp_cls.assert_called_once_with("smtp.example.com", 587, timeout=10)
    mock_server.starttls.assert_called_once()
    mock_server.login.assert_called_once_with("user@example.com", "secret")
    mock_server.sendmail.assert_called_once()
    # Verify the recipient is in the sendmail call
    _args = mock_server.sendmail.call_args[0]
    assert "dest@example.com" in _args[1]


def test_send_email_smtp_backend_dispatches_via_send_email(app):
    """send_email() routes to _send_smtp when EMAIL_BACKEND=smtp."""
    app.config["EMAIL_BACKEND"] = "smtp"

    with app.app_context():
        with patch("app.services.email_service._send_smtp") as mock_smtp:
            from app.services.email_service import send_email
            send_email("a@b.com", "Subj", "Body")
            mock_smtp.assert_called_once_with("a@b.com", "Subj", "Body")


# ---------------------------------------------------------------------------
# cache_service — all branches including the fail-open / Redis-down path.
# ---------------------------------------------------------------------------

def _make_redis_that_raises():
    """Returns a Redis mock that raises ConnectionError on every call."""
    m = MagicMock()
    m.get.side_effect = ConnectionError("Redis is down")
    m.set.side_effect = ConnectionError("Redis is down")
    m.delete.side_effect = ConnectionError("Redis is down")
    return m


def test_cache_get_json_returns_value(app):
    """get_json() deserialises a JSON string stored in Redis."""
    with app.app_context():
        # The test config wires fakeredis; write via set_json then read back.
        from app.services import cache_service
        cache_service.set_json("test:key", {"hello": "world"}, ttl_seconds=60)
        result = cache_service.get_json("test:key")
    assert result == {"hello": "world"}


def test_cache_get_json_returns_none_for_missing_key(app):
    """get_json() returns None when the key doesn't exist."""
    with app.app_context():
        from app.services import cache_service
        result = cache_service.get_json("test:nonexistent")
    assert result is None


def test_cache_set_json_overwrites_existing_key(app):
    """set_json() overwrites an existing key with new data."""
    with app.app_context():
        from app.services import cache_service
        cache_service.set_json("test:overwrite", {"v": 1})
        cache_service.set_json("test:overwrite", {"v": 2})
        assert cache_service.get_json("test:overwrite") == {"v": 2}


def test_cache_delete_removes_key(app):
    """delete() makes the key unreachable."""
    with app.app_context():
        from app.services import cache_service
        cache_service.set_json("test:to_delete", {"x": 1})
        cache_service.delete("test:to_delete")
        assert cache_service.get_json("test:to_delete") is None


def test_cache_get_json_fails_open_when_redis_down(app, caplog):
    """When Redis is unreachable, get_json() returns None (fail-open) and logs a warning."""
    caplog.set_level(logging.WARNING, logger="habitia.cache")
    with app.app_context():
        with patch("app.redis_client.get_redis_client", return_value=_make_redis_that_raises()):
            from app.services import cache_service
            result = cache_service.get_json("test:fail_open")
    assert result is None
    assert "Cache read failed" in caplog.text


def test_cache_set_json_fails_open_when_redis_down(app, caplog):
    """When Redis is unreachable, set_json() silently continues and logs a warning."""
    caplog.set_level(logging.WARNING, logger="habitia.cache")
    with app.app_context():
        with patch("app.redis_client.get_redis_client", return_value=_make_redis_that_raises()):
            from app.services import cache_service
            # Should not raise
            cache_service.set_json("test:fail_write", {"ok": True})
    assert "Cache write failed" in caplog.text


def test_cache_delete_fails_open_when_redis_down(app, caplog):
    """When Redis is unreachable, delete() silently continues and logs a warning."""
    caplog.set_level(logging.WARNING, logger="habitia.cache")
    with app.app_context():
        with patch("app.redis_client.get_redis_client", return_value=_make_redis_that_raises()):
            from app.services import cache_service
            # Should not raise
            cache_service.delete("test:fail_delete")
    assert "Cache delete failed" in caplog.text
