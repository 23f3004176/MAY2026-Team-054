"""
Application configuration.

Three profiles are supported via APP_ENV / FLASK_ENV:
  - development (default): local SQLite file, verbose errors
  - testing: in-memory SQLite, CSRF/JWT relaxed for the pytest suite
  - production: expects DATABASE_URL + a real SECRET_KEY from the environment

Habitia (Team-054 / CosTan) — Milestone 3, Sprint 1.
"""
import os
import tempfile
from datetime import timedelta

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class BaseConfig:
    """Shared defaults. Never used directly — subclassed below."""

    APP_ENV = os.environ.get("APP_ENV", "development")
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me-please-32bytes-min")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret-change-me-please-32bytes-min")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_TYPE = "Bearer"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Simple app-level pagination defaults used by list endpoints.
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

    # Epic 4 — Document Repository (Story 4.2)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "instance", "uploads", "documents")
    MAX_DOCUMENT_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
    ALLOWED_DOCUMENT_EXTENSIONS = {"pdf", "doc", "docx", "xls", "xlsx", "png", "jpg", "jpeg"}
    MAX_CONTENT_LENGTH = 12 * 1024 * 1024  # hard request-body cap (a little over the doc limit for multipart overhead)

    # Epic 6 — AI-Powered Features. Free-tier Google Gemini (generous no-card
    # free tier as of 2026: Flash/Flash-Lite models). Get a key at
    # https://aistudio.google.com -> "Get API key". Leave unset to run
    # everything else with the AI endpoints returning a clean 503 instead of
    # crashing.
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_API_KEY_CHAT = os.environ.get("GEMINI_API_KEY_CHAT", "")
    GEMINI_API_KEY_RECEIPT = os.environ.get("GEMINI_API_KEY_RECEIPT", "")
    GEMINI_API_KEY_ROUTING = os.environ.get("GEMINI_API_KEY_ROUTING", "")
    GEMINI_API_KEY_REPORTS = os.environ.get("GEMINI_API_KEY_REPORTS", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
    DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
    GEMINI_TIMEOUT_SECONDS = int(os.environ.get("GEMINI_TIMEOUT_SECONDS", "30"))
    MAX_RECEIPT_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
    ALLOWED_RECEIPT_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}

    # Redis — Celery's broker/result backend AND the app's own cache/rate-limit store.
    # Three logical DBs on one Redis instance (0/1/2) — no need for three containers.
    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
    REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/2")
    CELERY_TASK_ALWAYS_EAGER = False  # True in TestingConfig — no broker needed to run the test suite

    # AI chat rate limit — protects the free Gemini quota from one user
    # exhausting it. Redis-backed; fails OPEN (allows the request) if Redis
    # is unreachable, since a cache outage shouldn't take down a feature.
    AI_CHAT_RATE_LIMIT_PER_HOUR = int(os.environ.get("AI_CHAT_RATE_LIMIT_PER_HOUR", "30"))

    # Email — defaults to a 'console' backend (logs instead of sending),
    # zero config needed. Set EMAIL_BACKEND=smtp + SMTP_* to send real
    # email through any provider (a free Gmail app password works fine).
    EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND", "console")
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "no-reply@habitia.test")

    JSON_SORT_KEYS = False

    # Observability — error tracking (Issue #41).
    # Set to a Sentry project DSN to enable SDK-level exception reporting.
    # Leave empty (the default) for no-op; the logging_config module checks
    # before importing the SDK so there is zero cost when unset.
    SENTRY_DSN = os.environ.get("SENTRY_DSN", "")


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'habitia_dev.db')}"
    )


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = False
    APP_ENV = "testing"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    # Isolated per-test-run temp folder so pytest never writes into the real
    # instance/uploads/documents directory used by local dev.
    UPLOAD_FOLDER = tempfile.mkdtemp(prefix="habitia_test_uploads_")
    # Tasks run synchronously, in-process — no Redis/broker needed for tests.
    CELERY_TASK_ALWAYS_EAGER = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    APP_ENV = "production"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'habitia.db')}"
    )

    def __init__(self):
        if not os.environ.get("SECRET_KEY") or not os.environ.get("JWT_SECRET_KEY"):
            raise RuntimeError(
                "SECRET_KEY and JWT_SECRET_KEY must be set via environment in production."
            )


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(env_name: str | None = None):
    env_name = env_name or os.environ.get("APP_ENV", "development")
    return CONFIG_MAP.get(env_name, DevelopmentConfig)
