"""
Celery Beat scheduled tasks — see app/celery_app.py's beat_schedule for
timing. Thin wrappers only: the actual logic lives in
app/services/scheduled_task_service.py, specifically so it can be tested
directly (see that module's docstring for why).
"""
from app.celery_app import celery
from app.services import scheduled_task_service


@celery.task(name="app.tasks.scheduled_tasks.generate_monthly_maintenance_bills")
def generate_monthly_maintenance_bills():
    return scheduled_task_service.generate_monthly_maintenance_bills()


@celery.task(name="app.tasks.scheduled_tasks.expire_stale_visitor_passes")
def expire_stale_visitor_passes():
    return scheduled_task_service.expire_stale_visitor_passes()
