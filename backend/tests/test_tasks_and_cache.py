"""
Tests for the Sprint 3 infra: Celery task dispatch (run eagerly in
TestingConfig — see app/config.py), the console email backend, Redis
caching (fakeredis under TESTING — see app/redis_client.py), rate
limiting, and the two Celery Beat scheduled jobs (tested as plain
functions — see app/services/scheduled_task_service.py's docstring for why).
"""
import logging
from datetime import date, datetime, timedelta

from app.extensions import db
from app.models import MaintenanceBill, ResidentProfile, VisitorPass
from app.services import cache_service, scheduled_task_service


# ---------------------------------------------------------------------------
# Email notifications (dispatched via Celery, executed eagerly in tests)
# ---------------------------------------------------------------------------
def test_creating_user_sends_welcome_email(client, secretary_headers, caplog):
    caplog.set_level(logging.INFO, logger="habitia.email")

    resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "Email Test User", "email": "email.test@example.com", "role": "security"},
    )
    assert resp.status_code == 201
    assert "email.test@example.com" in caplog.text
    assert "Temporary password" in caplog.text


def test_creating_routed_complaint_notifies_vendor(client, resident_headers, caplog):
    caplog.set_level(logging.INFO, logger="habitia.email")

    resp = client.post(
        "/api/v1/complaints", headers=resident_headers,
        json={"category_id": 1, "title": "Email test - plumbing leak"},  # category 1 = Plumbing, auto-routes
    )
    assert resp.status_code == 201
    assert resp.get_json()["data"]["assigned_vendor"] == "FixIt Plumbers"
    assert "fixit.plumbers@gmail.com" in caplog.text


def test_creating_announcement_notifies_all_residents(client, secretary_headers, caplog):
    caplog.set_level(logging.INFO, logger="habitia.email")

    resp = client.post(
        "/api/v1/announcements", headers=secretary_headers,
        json={"title": "Email test announcement", "body": "Testing the notification fan-out."},
    )
    assert resp.status_code == 201
    # Both seeded residents should be notified
    assert "resident@habitia.test" in caplog.text
    assert "karan.mehta@habitia.test" in caplog.text


# ---------------------------------------------------------------------------
# Redis cache (fakeredis under TESTING)
# ---------------------------------------------------------------------------
def test_finance_dashboard_populates_cache(client, secretary_headers, app):
    with app.app_context():
        assert cache_service.get_json("finance:dashboard") is None  # nothing cached yet

    resp = client.get("/api/v1/finance/dashboard", headers=secretary_headers)
    assert resp.status_code == 200

    with app.app_context():
        cached = cache_service.get_json("finance:dashboard")
        assert cached is not None
        assert cached["total_expenses"] == resp.get_json()["data"]["total_expenses"]


def test_creating_expense_invalidates_dashboard_cache(client, treasurer_headers, app):
    client.get("/api/v1/finance/dashboard", headers=treasurer_headers)
    with app.app_context():
        assert cache_service.get_json("finance:dashboard") is not None  # now cached

    client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 555, "description": "Cache invalidation test", "expense_date": "2026-07-27"},
    )

    with app.app_context():
        assert cache_service.get_json("finance:dashboard") is None  # invalidated by the write


def test_paying_a_bill_invalidates_dashboard_cache(client, resident_headers, secretary_headers, app):
    client.get("/api/v1/finance/dashboard", headers=secretary_headers)
    with app.app_context():
        assert cache_service.get_json("finance:dashboard") is not None

    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    pending = next((b for b in bills if b["status"] == "pending"), bills[0])
    client.post(f"/api/v1/bills/{pending['bill_id']}/pay", headers=resident_headers, json={"payment_method": "upi", "transaction_ref": "CACHE-TEST"})

    with app.app_context():
        assert cache_service.get_json("finance:dashboard") is None


# ---------------------------------------------------------------------------
# AI chat rate limiting (Redis-backed)
# ---------------------------------------------------------------------------
def test_ai_chat_rate_limit_blocks_after_threshold(client, resident_headers, app):
    app.config["AI_CHAT_RATE_LIMIT_PER_HOUR"] = 2

    r1 = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "one"})
    r2 = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "two"})
    r3 = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "three"})

    # First two pass the rate limiter (and then 503 — no GEMINI_API_KEY in tests,
    # which is a different, later failure than being rate-limited).
    assert r1.status_code == 503
    assert r2.status_code == 503
    # Third is blocked by the limiter itself, before any AI call is attempted.
    assert r3.status_code == 429
    assert r3.get_json()["error"]["code"] == "RATE_LIMITED"


def test_ai_chat_rate_limit_is_per_user(client, resident_headers, second_resident_headers, app):
    app.config["AI_CHAT_RATE_LIMIT_PER_HOUR"] = 1

    client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "hi"})
    r = client.post("/api/v1/ai/chat", headers=resident_headers, json={"message": "hi again"})
    assert r.status_code == 429

    # A different user's own quota is untouched.
    r_other = client.post("/api/v1/ai/chat", headers=second_resident_headers, json={"message": "hi"})
    assert r_other.status_code == 503  # allowed through the limiter, just no API key configured


# ---------------------------------------------------------------------------
# Scheduled tasks (Celery Beat jobs, tested as plain functions)
# ---------------------------------------------------------------------------
def test_generate_monthly_bills_creates_one_per_resident(app):
    with app.app_context():
        result = scheduled_task_service.generate_monthly_maintenance_bills()

        this_month = date.today().strftime("%Y-%m")
        assert result["month"] == this_month
        assert result["bills_created"] >= 2  # Anita + Karan, seeded residents

        anita = ResidentProfile.query.join(ResidentProfile.user).filter_by(email="resident@habitia.test").first()
        bill = MaintenanceBill.query.filter_by(resident_id=anita.resident_id, bill_month=this_month).first()
        assert bill is not None
        assert bill.status == "pending"


def test_generate_monthly_bills_is_idempotent(app):
    with app.app_context():
        first = scheduled_task_service.generate_monthly_maintenance_bills()
        second = scheduled_task_service.generate_monthly_maintenance_bills()

        assert first["bills_created"] >= 2
        assert second["bills_created"] == 0  # already billed this month — no duplicates


def test_expire_stale_visitor_passes_marks_old_awaiting_passes(app):
    with app.app_context():
        anita = ResidentProfile.query.join(ResidentProfile.user).filter_by(email="resident@habitia.test").first()

        from app.models import Visitor, VisitorOTP

        stale_visitor = Visitor(name="Stale Guest", phone="9800000000")
        db.session.add(stale_visitor)
        db.session.flush()
        stale_pass = VisitorPass(
            resident_id=anita.resident_id, visitor_id=stale_visitor.visitor_id,
            visit_date=datetime.utcnow() - timedelta(days=3), purpose="Old visit",
            status="awaiting", pass_type="single_visit",
        )
        db.session.add(stale_pass)
        db.session.flush()
        db.session.add(VisitorOTP(pass_id=stale_pass.pass_id, otp_code="1234", status="pending"))
        db.session.commit()
        stale_pass_id = stale_pass.pass_id

        result = scheduled_task_service.expire_stale_visitor_passes()
        assert result["expired_count"] >= 1

        refreshed = VisitorPass.query.get(stale_pass_id)
        assert refreshed.status == "expired"


def test_expire_stale_visitor_passes_leaves_recent_passes_alone(app, client, resident_headers):
    resp = client.post(
        "/api/v1/visitor-passes", headers=resident_headers,
        json={"visitor_name": "Fresh Guest", "purpose": "Today", "visit_date": datetime.utcnow().isoformat()},
    )
    pass_id = resp.get_json()["data"]["pass_id"]

    with app.app_context():
        scheduled_task_service.expire_stale_visitor_passes()
        refreshed = VisitorPass.query.get(pass_id)
        assert refreshed.status == "awaiting"  # untouched — well within the 1-day cutoff
