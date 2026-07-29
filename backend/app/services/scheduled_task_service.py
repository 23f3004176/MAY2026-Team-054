"""
Business logic behind the two Celery Beat jobs — kept as plain functions
(no @celery.task decoration) precisely so tests can call them directly
inside the test's own Flask app context, the same way any other service
function is tested. app/tasks/scheduled_tasks.py's @celery.task-decorated
functions are thin wrappers around these.

(Celery's ContextTask always pushes celery_app.py's OWN Flask app
instance's context — necessary for a real worker process, but that's a
different app instance than pytest's test fixture builds, with its own
separate in-memory database. Calling these plain functions directly in a
test sidesteps that entirely and exercises the real logic against the
test's real data.)
"""
from datetime import date, datetime, timedelta

from app.extensions import db
from app.models import MaintenanceBill, ResidentProfile, VisitorPass

# Placeholder flat rate — a real deployment would price per flat size/area
# (there's no such field modeled yet); documented here rather than buried.
MONTHLY_MAINTENANCE_AMOUNT_DEFAULT = 4500


def generate_monthly_maintenance_bills() -> dict:
    """Creates one pending bill per resident for the current month — safe
    to run more than once in the same month, since it skips any resident
    who already has one."""
    today = date.today()
    month_key = today.strftime("%Y-%m")
    due_date = today.replace(day=1) + timedelta(days=9)  # due the 10th — simple fixed policy

    # Lazy import — see app/services/onboarding_service.py's comment on why
    # any path that can reach app.celery_app needs a call-time import.
    from app.tasks.email_tasks import notify_bill_generated

    created = 0
    for profile in ResidentProfile.query.all():
        already_billed = MaintenanceBill.query.filter_by(
            resident_id=profile.resident_id, bill_month=month_key
        ).first()
        if already_billed:
            continue

        bill = MaintenanceBill(
            resident_id=profile.resident_id,
            bill_month=month_key,
            amount=MONTHLY_MAINTENANCE_AMOUNT_DEFAULT,
            due_date=due_date,
            status="pending",
        )
        db.session.add(bill)
        created += 1

        if profile.user and profile.user.email:
            notify_bill_generated.delay(profile.user.email, month_key, MONTHLY_MAINTENANCE_AMOUNT_DEFAULT)

    db.session.commit()

    if created:
        from app.services import cache_service

        cache_service.delete("finance:dashboard")

    return {"month": month_key, "bills_created": created}


def expire_stale_visitor_passes() -> dict:
    """A single-visit pass still 'awaiting' a full day after its scheduled
    visit_date is stale — mark it expired so it stops showing up as an
    active pending pass at the gate."""
    cutoff = datetime.utcnow() - timedelta(days=1)
    stale_passes = VisitorPass.query.filter(
        VisitorPass.pass_type == "single_visit",
        VisitorPass.status == "awaiting",
        VisitorPass.visit_date < cutoff,
    ).all()

    for visitor_pass in stale_passes:
        visitor_pass.status = "expired"
    db.session.commit()

    return {"expired_count": len(stale_passes)}
