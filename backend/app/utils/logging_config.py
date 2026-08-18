"""
Structured logging configuration for Habitia.

In production (APP_ENV=production) every log line is emitted as a single
JSON object so log-aggregation tools (CloudWatch, Loki, Datadog, etc.) can
query and filter individual fields without regex-parsing raw text.

In development/testing the familiar coloured text format is used instead —
JSON logs are hard to read in a terminal.

Usage:
    from app.utils.logging_config import configure_logging
    configure_logging(app)   # called once, inside create_app()

Sentry (error tracking) is also initialised here when SENTRY_DSN is set.
Leave it unset and this module is a no-op for the SDK portion — no SDK is
imported, so there is no import-time cost for projects that never configure it.
"""
import json
import logging
import sys
import time

from flask import Flask, g, request


class JsonFormatter(logging.Formatter):
    """Formats every log record as a single-line JSON object."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(app: Flask) -> None:
    """Wire up structured JSON logging and optional Sentry error tracking."""
    import os
    app_env = app.config.get("APP_ENV") or os.environ.get("APP_ENV", "development")
    is_prod = app_env == "production"
    is_testing = app.config.get("TESTING", False)

    # ------------------------------------------------------------------
    # Root logger — skip during testing so pytest's caplog fixture works
    # ------------------------------------------------------------------
    if not is_testing:
        root = logging.getLogger()
        root.setLevel(logging.INFO)

        if root.handlers:
            root.handlers.clear()

        handler = logging.StreamHandler(sys.stdout)
        if is_prod:
            handler.setFormatter(JsonFormatter())
        else:
            handler.setFormatter(logging.Formatter(
                "[%(asctime)s] %(levelname)s %(name)s: %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            ))
        root.addHandler(handler)

    # ------------------------------------------------------------------
    # Per-request access log
    # ------------------------------------------------------------------
    @app.before_request
    def _start_timer():
        g._request_start = time.monotonic()

    @app.after_request
    def _log_request(response):
        duration_ms = round((time.monotonic() - g.get("_request_start", time.monotonic())) * 1000, 1)
        logging.getLogger("habitia.access").info(
            "%s %s %s %dms",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
        )
        return response

    # ------------------------------------------------------------------
    # Sentry — only if SENTRY_DSN is provided
    # ------------------------------------------------------------------
    sentry_dsn = app.config.get("SENTRY_DSN", "")
    if sentry_dsn:
        try:
            import sentry_sdk
            from sentry_sdk.integrations.flask import FlaskIntegration

            sentry_sdk.init(
                dsn=sentry_dsn,
                integrations=[FlaskIntegration()],
                traces_sample_rate=0.1,
                send_default_pii=False,
            )
            logging.getLogger("habitia").info("Sentry error tracking initialised (DSN: %s...)", sentry_dsn[:20])
        except ImportError:
            logging.getLogger("habitia").warning(
                "SENTRY_DSN is set but the sentry-sdk package is not installed. "
                "Run: pip install sentry-sdk[flask]"
            )

    # ------------------------------------------------------------------
    # Startup banner — confirms the resolved config so misconfiguration is
    # visible in docker compose logs backend rather than only at first request.
    # ------------------------------------------------------------------
    if not is_testing:
        logging.getLogger("habitia").info(
            "Habitia backend starting | env=%s | model=%s | db=%s",
            app.config.get("APP_ENV", "?"),
            app.config.get("GEMINI_MODEL", "unset"),
            # Mask the password from the DB URL for safety
            str(app.config.get("SQLALCHEMY_DATABASE_URI", "?")).split("@")[-1],
        )
