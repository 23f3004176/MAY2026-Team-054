"""
Celery application — background tasks for Habitia (Sprint 3).

Two real jobs justify this rather than doing everything synchronously in
the request/response cycle:
  1. Notifications (email) — slow, external, and nobody's waiting on the
     HTTP response for them to finish.
  2. Scheduled work (Celery Beat) — monthly maintenance bill generation,
     expiring stale visitor passes — genuinely time-driven, not triggered
     by any single request.

Redis is both the broker and the result backend — one moving part
instead of two, and it's free to run locally or in Docker.

Run the worker:  celery -A app.celery_app.celery worker --loglevel=info
Run the beat:    celery -A app.celery_app.celery beat --loglevel=info
(both need a real Redis reachable at CELERY_BROKER_URL — see docker-compose.yml)
"""
from celery import Celery
from celery.schedules import crontab

from app.config import get_config

_default_config = get_config()
_flask_app = None

celery = Celery(
    "habitia_backend",
    broker=_default_config.CELERY_BROKER_URL,
    backend=_default_config.CELERY_RESULT_BACKEND,
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_always_eager=_default_config.CELERY_TASK_ALWAYS_EAGER,
    beat_schedule={
        "generate-monthly-maintenance-bills": {
            "task": "app.tasks.scheduled_tasks.generate_monthly_maintenance_bills",
            "schedule": crontab(day_of_month=1, hour=6, minute=0),  # 06:00 UTC on the 1st of each month
        },
        "expire-stale-visitor-passes": {
            "task": "app.tasks.scheduled_tasks.expire_stale_visitor_passes",
            "schedule": crontab(minute="*/30"),  # every 30 minutes
        },
    },
)


def init_celery(app):
    """Bind Celery to the Flask app currently in use.

    The test suite creates an explicit testing app, so Celery must not keep
    using the development defaults captured at import time.
    """
    global _flask_app
    _flask_app = app
    celery.conf.update(
        broker_url=app.config["CELERY_BROKER_URL"],
        result_backend=app.config["CELERY_RESULT_BACKEND"],
        task_always_eager=app.config.get("CELERY_TASK_ALWAYS_EAGER", False),
    )
    return celery


def _get_flask_app():
    global _flask_app
    if _flask_app is None:
        from app import create_app

        _flask_app = create_app()
        init_celery(_flask_app)
    return _flask_app


class ContextTask(celery.Task):
    """Every task runs inside a real Flask app context, so it can use
    SQLAlchemy models, current_app.config, etc. exactly like a request
    handler would."""

    def __call__(self, *args, **kwargs):
        with _get_flask_app().app_context():
            return self.run(*args, **kwargs)


celery.Task = ContextTask

# Imported for their side effect (registering @celery.task-decorated
# functions) — not otherwise used in this module.
from app.tasks import email_tasks, scheduled_tasks  # noqa: E402,F401
