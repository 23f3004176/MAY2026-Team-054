"""
Shared pytest fixtures.

Every test gets a *fresh* in-memory SQLite database seeded with the same
demo data used for local development (app/seed.py::run_seed) — so test
inputs/expected-outputs are deterministic and match docs/test_case_matrix.md
exactly, which is also what's referenced in the Milestone 3 report.
"""
import pytest

from app import create_app
from app.extensions import db
from app.seed import run_seed


def _patch_celery_eager():
    """Force the Celery instance (created at import time by celery_app.py
    with the *development* config) to run tasks synchronously in-process.
    Without this, any service calling `some_task.delay(...)` tries to
    connect to Redis, which may not be running — especially on Windows
    or in CI without docker-compose."""
    try:
        from app.celery_app import celery
        celery.conf.update(
            task_always_eager=True,
            task_eager_propagates=True,
            broker_url="memory://",
            result_backend="cache+memory://",
        )
    except Exception:
        pass  # celery_app hasn't been imported yet — no-op


_patch_celery_eager()


@pytest.fixture(autouse=True)
def _reset_resolved_gemini_model():
    """ai_client caches the model that last answered, at module level.

    That's correct in production (resolve once per worker) but would leak
    between tests, so each test starts from an unresolved client.
    """
    from app.services import ai_client

    ai_client._resolved_model = None
    yield
    ai_client._resolved_model = None


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        run_seed()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def _login(client, email, password="Habitia@123"):
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, f"seed login failed for {email}: {resp.get_json()}"
    token = resp.get_json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def resident_headers(client):
    """Anita Sharma — resident of B-1204."""
    return _login(client, "resident@habitia.test")


@pytest.fixture()
def second_resident_headers(client):
    """Karan Mehta — resident of A-0902, used to test cross-resident isolation."""
    return _login(client, "karan.mehta@habitia.test")


@pytest.fixture()
def treasurer_headers(client):
    return _login(client, "treasurer@habitia.test")


@pytest.fixture()
def secretary_headers(client):
    return _login(client, "secretary@habitia.test")


@pytest.fixture()
def security_headers(client):
    return _login(client, "security@habitia.test")


@pytest.fixture()
def committee_headers(client):
    return _login(client, "committee@habitia.test")
