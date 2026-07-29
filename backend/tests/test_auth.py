"""
Tests for /api/v1/auth/* — the RBAC foundation every other module depends on.

Each test name maps to a row in docs/test_case_matrix.md.
"""


def test_login_success_returns_token_and_role(client):
    resp = client.post(
        "/api/v1/auth/login", json={"email": "resident@habitia.test", "password": "Habitia@123"}
    )
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["success"] is True
    assert "access_token" in body["data"]
    assert body["data"]["user"]["role"] == "resident"
    assert body["data"]["user"]["email"] == "resident@habitia.test"
    assert "password" not in body["data"]["user"]
    assert "password_hash" not in body["data"]["user"]


def test_login_wrong_password_returns_401_generic_message(client):
    resp = client.post(
        "/api/v1/auth/login", json={"email": "resident@habitia.test", "password": "WrongPassword!"}
    )
    body = resp.get_json()

    assert resp.status_code == 401
    assert body["success"] is False
    assert body["error"]["code"] == "AUTHENTICATION_ERROR"
    assert "Invalid email or password" in body["error"]["message"]


def test_login_unknown_email_returns_same_generic_401(client):
    """Anti-enumeration: an unknown email must return the exact same message
    as a wrong password, not a different one that reveals the email doesn't exist."""
    resp = client.post(
        "/api/v1/auth/login", json={"email": "nobody@habitia.test", "password": "Habitia@123"}
    )
    body = resp.get_json()

    assert resp.status_code == 401
    assert body["error"]["message"] == "Invalid email or password."


def test_login_missing_fields_returns_400_with_field_details(client):
    resp = client.post("/api/v1/auth/login", json={"email": "resident@habitia.test"})
    body = resp.get_json()

    assert resp.status_code == 400
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert "password" in body["error"]["details"]


def test_login_malformed_email_returns_400(client):
    resp = client.post(
        "/api/v1/auth/login", json={"email": "not-an-email", "password": "Habitia@123"}
    )
    body = resp.get_json()

    assert resp.status_code == 400
    assert "email" in body["error"]["details"]


def test_me_without_token_returns_401(client):
    resp = client.get("/api/v1/auth/me")
    body = resp.get_json()

    assert resp.status_code == 401
    assert body["success"] is False


def test_me_with_valid_token_returns_own_profile(client, resident_headers):
    resp = client.get("/api/v1/auth/me", headers=resident_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["name"] == "Anita Sharma"
    assert body["data"]["role"] == "resident"


def test_me_with_garbage_token_returns_401(client):
    resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    body = resp.get_json()

    assert resp.status_code == 401
    assert body["error"]["code"] == "AUTHENTICATION_ERROR"
