"""
Tests for real-data onboarding: society settings, flat management, user
creation, and password change. This is the path from seeded demo data to
a genuinely live society (see app/bootstrap.py for the very first account).
"""


# ---------------------------------------------------------------------------
# Society settings
# ---------------------------------------------------------------------------
def test_secretary_can_view_society(client, secretary_headers):
    resp = client.get("/api/v1/society", headers=secretary_headers)
    assert resp.status_code == 200
    assert resp.get_json()["data"]["name"] in ["Green Valley Heights", "Silver Oaks Residency"]  # from seed data in this test run


def test_secretary_can_update_society(client, secretary_headers):
    resp = client.patch(
        "/api/v1/society", headers=secretary_headers,
        json={"name": "Real Society Name", "address": "123 Real Street", "total_blocks": 3},
    )
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["name"] == "Real Society Name"
    assert body["data"]["total_blocks"] == 3


def test_resident_cannot_view_society(client, resident_headers):
    resp = client.get("/api/v1/society", headers=resident_headers)
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Flats
# ---------------------------------------------------------------------------
def test_secretary_can_create_flat(client, secretary_headers):
    resp = client.post(
        "/api/v1/flats", headers=secretary_headers,
        json={"flat_number": "C-0101", "block_name": "C", "floor_no": 1},
    )
    body = resp.get_json()
    assert resp.status_code == 201
    assert body["data"]["occupancy_status"] == "vacant"


def test_duplicate_flat_number_returns_409(client, secretary_headers):
    client.post("/api/v1/flats", headers=secretary_headers, json={"flat_number": "C-0202"})
    resp = client.post("/api/v1/flats", headers=secretary_headers, json={"flat_number": "C-0202"})
    assert resp.status_code == 409


def test_secretary_can_list_and_update_flat(client, secretary_headers):
    create_resp = client.post("/api/v1/flats", headers=secretary_headers, json={"flat_number": "C-0303"})
    flat_id = create_resp.get_json()["data"]["flat_id"]

    list_resp = client.get("/api/v1/flats", headers=secretary_headers)
    assert any(f["flat_id"] == flat_id for f in list_resp.get_json()["data"])

    update_resp = client.patch(f"/api/v1/flats/{flat_id}", headers=secretary_headers, json={"floor_no": 3})
    assert update_resp.get_json()["data"]["floor_no"] == 3


def test_secretary_can_delete_unassigned_flat(client, secretary_headers):
    create_resp = client.post("/api/v1/flats", headers=secretary_headers, json={"flat_number": "C-0404"})
    flat_id = create_resp.get_json()["data"]["flat_id"]

    resp = client.delete(f"/api/v1/flats/{flat_id}", headers=secretary_headers)
    assert resp.status_code == 204


def test_cannot_delete_flat_with_resident_assigned(client, secretary_headers):
    # B-1204 is Anita's flat in the seed data — has a resident assigned.
    flats = client.get("/api/v1/flats", headers=secretary_headers).get_json()["data"]
    occupied_flat = next(f for f in flats if f["flat_number"] == "A-101")

    resp = client.delete(f"/api/v1/flats/{occupied_flat['flat_id']}", headers=secretary_headers)
    assert resp.status_code == 409


def test_resident_cannot_manage_flats(client, resident_headers):
    resp = client.post("/api/v1/flats", headers=resident_headers, json={"flat_number": "X-0001"})
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Users — real account creation
# ---------------------------------------------------------------------------
def test_secretary_can_create_resident_user_with_flat(client, secretary_headers):
    flat_resp = client.post("/api/v1/flats", headers=secretary_headers, json={"flat_number": "D-0101"})
    flat_id = flat_resp.get_json()["data"]["flat_id"]

    resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "Real Resident", "email": "real.resident@example.com", "role": "resident", "flat_id": flat_id},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["must_change_password"] is True
    assert len(body["data"]["temporary_password"]) >= 12
    assert "password_hash" not in body["data"]


def test_creating_resident_without_flat_id_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "No Flat Resident", "email": "noflat@example.com", "role": "resident"},
    )
    assert resp.status_code == 400
    assert "flat_id" in resp.get_json()["error"]["details"]


def test_creating_resident_on_already_assigned_flat_returns_409(client, secretary_headers):
    # B-1204 already has Anita assigned in the seed data.
    flats = client.get("/api/v1/flats", headers=secretary_headers).get_json()["data"]
    occupied_flat = next(f for f in flats if f["flat_number"] == "A-101")

    resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "Second Resident", "email": "second@example.com", "role": "resident", "flat_id": occupied_flat["flat_id"]},
    )
    assert resp.status_code == 409


def test_creating_user_with_duplicate_email_returns_409(client, secretary_headers):
    resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "Duplicate", "email": "secretary@habitia.test", "role": "security"},
    )
    assert resp.status_code == 409


def test_secretary_can_create_non_resident_user_without_flat(client, secretary_headers):
    resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "Real Guard", "email": "real.guard@example.com", "role": "security"},
    )
    assert resp.status_code == 201


def test_secretary_can_list_users(client, secretary_headers):
    resp = client.get("/api/v1/users", headers=secretary_headers)
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]) >= 6  # 6 seeded demo accounts


def test_secretary_can_suspend_user(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/users", headers=secretary_headers,
        json={"name": "To Suspend", "email": "suspend.me@example.com", "role": "security"},
    )
    user_id = create_resp.get_json()["data"]["user_id"]

    resp = client.patch(f"/api/v1/users/{user_id}", headers=secretary_headers, json={"status": "suspended"})
    assert resp.get_json()["data"]["status"] == "suspended"


def test_resident_cannot_create_users(client, resident_headers):
    resp = client.post(
        "/api/v1/users", headers=resident_headers,
        json={"name": "x", "email": "x@example.com", "role": "resident"},
    )
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Password change
# ---------------------------------------------------------------------------
def test_change_password_wrong_current_returns_400(client, resident_headers):
    resp = client.post(
        "/api/v1/auth/change-password", headers=resident_headers,
        json={"current_password": "WrongPassword!", "new_password": "NewPassword123!"},
    )
    assert resp.status_code == 400


def test_change_password_success_and_new_password_works(client, resident_headers):
    resp = client.post(
        "/api/v1/auth/change-password", headers=resident_headers,
        json={"current_password": "Habitia@123", "new_password": "MyNewRealPassword1!"},
    )
    assert resp.status_code == 200
    assert resp.get_json()["data"]["must_change_password"] is False

    # Old password should no longer work
    old_login = client.post("/api/v1/auth/login", json={"email": "resident@habitia.test", "password": "Habitia@123"})
    assert old_login.status_code == 401

    # New password should work
    new_login = client.post("/api/v1/auth/login", json={"email": "resident@habitia.test", "password": "MyNewRealPassword1!"})
    assert new_login.status_code == 200


def test_change_password_too_short_returns_400(client, resident_headers):
    resp = client.post(
        "/api/v1/auth/change-password", headers=resident_headers,
        json={"current_password": "Habitia@123", "new_password": "short"},
    )
    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Self profile edit
# ---------------------------------------------------------------------------
def test_user_can_update_own_name_and_phone(client, resident_headers):
    resp = client.patch("/api/v1/auth/me", headers=resident_headers, json={"name": "Anita S. Sharma", "phone": "9999900000"})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["name"] == "Anita S. Sharma"
    assert body["data"]["phone"] == "9999900000"
    assert body["data"]["email"] == "resident@habitia.test"  # unchanged — not editable here


def test_profile_update_does_not_touch_unspecified_fields(client, resident_headers):
    before = client.get("/api/v1/auth/me", headers=resident_headers).get_json()["data"]
    resp = client.patch("/api/v1/auth/me", headers=resident_headers, json={"phone": "9888800000"})
    after = resp.get_json()["data"]
    assert after["name"] == before["name"]
    assert after["phone"] == "9888800000"


# ---------------------------------------------------------------------------
# Forgot / reset password
# ---------------------------------------------------------------------------
def test_forgot_password_returns_generic_message_for_real_email(client, caplog):
    import logging

    caplog.set_level(logging.INFO, logger="habitia.email")
    resp = client.post("/api/v1/auth/forgot-password", json={"email": "resident@habitia.test"})
    assert resp.status_code == 200
    assert "reset link has been sent" in resp.get_json()["data"]["message"]
    assert "resident@habitia.test" in caplog.text
    assert "Reset token" in caplog.text


def test_forgot_password_returns_same_generic_message_for_unknown_email(client, caplog):
    """Anti-enumeration: identical response whether or not the email exists."""
    import logging

    caplog.set_level(logging.INFO, logger="habitia.email")
    resp = client.post("/api/v1/auth/forgot-password", json={"email": "nobody@habitia.test"})
    assert resp.status_code == 200
    assert "reset link has been sent" in resp.get_json()["data"]["message"]
    assert "nobody@habitia.test" not in caplog.text  # no email actually sent


def test_reset_password_with_valid_token_works(client, caplog):
    import logging
    import re

    caplog.set_level(logging.INFO, logger="habitia.email")
    client.post("/api/v1/auth/forgot-password", json={"email": "resident@habitia.test"})
    match = re.search(r"Reset token \(valid for 1 hour\): (\S+)", caplog.text)
    token = match.group(1)

    resp = client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "BrandNewPassword1!"})
    assert resp.status_code == 200

    old_login = client.post("/api/v1/auth/login", json={"email": "resident@habitia.test", "password": "Habitia@123"})
    assert old_login.status_code == 401
    new_login = client.post("/api/v1/auth/login", json={"email": "resident@habitia.test", "password": "BrandNewPassword1!"})
    assert new_login.status_code == 200


def test_reset_password_token_is_one_time_use(client, caplog):
    import logging
    import re

    caplog.set_level(logging.INFO, logger="habitia.email")
    client.post("/api/v1/auth/forgot-password", json={"email": "resident@habitia.test"})
    match = re.search(r"Reset token \(valid for 1 hour\): (\S+)", caplog.text)
    token = match.group(1)

    first = client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "FirstNewPassword1!"})
    second = client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "SecondNewPassword1!"})

    assert first.status_code == 200
    assert second.status_code == 400


def test_reset_password_with_invalid_token_returns_400(client):
    resp = client.post("/api/v1/auth/reset-password", json={"token": "not-a-real-token-xyz", "new_password": "SomePassword1!"})
    assert resp.status_code == 400
