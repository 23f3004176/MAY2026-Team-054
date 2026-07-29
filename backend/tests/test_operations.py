"""
Tests for Epic 5 (Society Operations) — Stories 5.1, 5.2, 5.3.
"""


# ---------------------------------------------------------------------------
# Story 5.1 — Staff Management
# ---------------------------------------------------------------------------
def test_secretary_can_add_staff_member(client, secretary_headers):
    resp = client.post(
        "/api/v1/staff", headers=secretary_headers,
        json={"name": "Lakshmi Devi", "designation": "Housekeeping", "shift": "Morning", "phone": "9800001023"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["present"] is True  # new staff default to present


def test_resident_cannot_add_staff_member(client, resident_headers):
    resp = client.post(
        "/api/v1/staff", headers=resident_headers,
        json={"name": "x", "designation": "y", "shift": "Morning"},
    )
    assert resp.status_code == 403


def test_add_staff_with_invalid_shift_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/staff", headers=secretary_headers,
        json={"name": "x", "designation": "y", "shift": "Midnight-special"},
    )
    assert resp.status_code == 400
    assert "shift" in resp.get_json()["error"]["details"]


def test_secretary_can_toggle_staff_presence(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/staff", headers=secretary_headers,
        json={"name": "Ganesh Rao", "designation": "Gardener", "shift": "Morning"},
    )
    staff_id = create_resp.get_json()["data"]["staff_id"]

    resp1 = client.patch(f"/api/v1/staff/{staff_id}/toggle-present", headers=secretary_headers)
    resp2 = client.patch(f"/api/v1/staff/{staff_id}/toggle-present", headers=secretary_headers)

    assert resp1.get_json()["data"]["present"] is False
    assert resp2.get_json()["data"]["present"] is True


def test_toggle_nonexistent_staff_returns_404(client, secretary_headers):
    resp = client.patch("/api/v1/staff/9999/toggle-present", headers=secretary_headers)
    assert resp.status_code == 404


def test_secretary_can_list_staff(client, secretary_headers):
    client.post("/api/v1/staff", headers=secretary_headers, json={"name": "Extra Staffer", "designation": "Plumber", "shift": "Day"})
    resp = client.get("/api/v1/staff", headers=secretary_headers)
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]) >= 1


# ---------------------------------------------------------------------------
# Story 5.2 — Utility Meter Readings
# ---------------------------------------------------------------------------
def test_secretary_can_log_meter_reading_with_derived_unit_and_consumption(client, secretary_headers):
    resp = client.post(
        "/api/v1/utility-readings", headers=secretary_headers,
        json={"block_name": "Block A", "meter_type": "water", "previous_reading": 1420, "current_reading": 1512, "reading_month": "2026-06"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["unit"] == "kL"
    assert body["data"]["consumption"] == 92.0
    assert body["data"]["block_label"] == "Block A — Water"


def test_electricity_reading_derives_kwh_unit(client, secretary_headers):
    resp = client.post(
        "/api/v1/utility-readings", headers=secretary_headers,
        json={"block_name": "Block A", "meter_type": "electricity", "previous_reading": 28400, "current_reading": 30210, "reading_month": "2026-06"},
    )
    assert resp.get_json()["data"]["unit"] == "kWh"


def test_duplicate_reading_for_same_block_type_month_returns_409(client, secretary_headers):
    payload = {"block_name": "Block B", "meter_type": "water", "previous_reading": 1180, "current_reading": 1265, "reading_month": "2026-06"}
    client.post("/api/v1/utility-readings", headers=secretary_headers, json=payload)
    resp = client.post("/api/v1/utility-readings", headers=secretary_headers, json=payload)

    assert resp.status_code == 409


def test_current_reading_below_previous_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/utility-readings", headers=secretary_headers,
        json={"block_name": "Block C", "meter_type": "water", "previous_reading": 1000, "current_reading": 900, "reading_month": "2026-06"},
    )
    assert resp.status_code == 400


def test_resident_cannot_view_meter_readings(client, resident_headers):
    resp = client.get("/api/v1/utility-readings", headers=resident_headers)
    assert resp.status_code == 403


def test_secretary_can_update_current_reading(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/utility-readings", headers=secretary_headers,
        json={"block_name": "Block D", "meter_type": "water", "previous_reading": 100, "current_reading": 150, "reading_month": "2026-06"},
    )
    reading_id = create_resp.get_json()["data"]["reading_id"]

    resp = client.patch(f"/api/v1/utility-readings/{reading_id}", headers=secretary_headers, json={"current_reading": 175})
    assert resp.status_code == 200
    assert resp.get_json()["data"]["current_reading"] == 175.0
    assert resp.get_json()["data"]["consumption"] == 75.0


# ---------------------------------------------------------------------------
# Story 5.3 — Work Progress Tracking
# ---------------------------------------------------------------------------
def test_secretary_can_create_work_item_against_existing_vendor(client, secretary_headers):
    resp = client.post(
        "/api/v1/work-items", headers=secretary_headers,
        json={"title": "Repaint Block C exterior", "vendor_id": 1, "due_date": "2026-07-15"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["progress_percent"] == 0
    assert body["data"]["status"] == "in-progress"
    assert body["data"]["vendor_name"] is not None


def test_create_work_item_with_unknown_vendor_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/work-items", headers=secretary_headers,
        json={"title": "x", "vendor_id": 9999, "due_date": "2026-07-15"},
    )
    assert resp.status_code == 400


def test_committee_can_view_but_not_update_work_items(client, secretary_headers, committee_headers):
    create_resp = client.post(
        "/api/v1/work-items", headers=secretary_headers,
        json={"title": "Lift modernization", "vendor_id": 3, "due_date": "2026-08-30"},
    )
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    list_resp = client.get("/api/v1/work-items", headers=committee_headers)
    assert list_resp.status_code == 200

    update_resp = client.patch(
        f"/api/v1/work-items/{work_item_id}/progress", headers=committee_headers, json={"progress_percent": 50}
    )
    assert update_resp.status_code == 403


def test_resident_cannot_view_work_items(client, resident_headers):
    resp = client.get("/api/v1/work-items", headers=resident_headers)
    assert resp.status_code == 403


def test_progress_reaching_100_marks_status_done(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/work-items", headers=secretary_headers,
        json={"title": "Garden landscaping", "vendor_id": 4, "due_date": "2026-06-10"},
    )
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    resp = client.patch(
        f"/api/v1/work-items/{work_item_id}/progress", headers=secretary_headers, json={"progress_percent": 100}
    )
    assert resp.get_json()["data"]["status"] == "done"


def test_progress_update_out_of_range_returns_400(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/work-items", headers=secretary_headers,
        json={"title": "Some work item", "vendor_id": 1, "due_date": "2026-07-15"},
    )
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    resp = client.patch(
        f"/api/v1/work-items/{work_item_id}/progress", headers=secretary_headers, json={"progress_percent": 150}
    )
    assert resp.status_code == 400


def test_update_progress_on_nonexistent_work_item_returns_404(client, secretary_headers):
    resp = client.patch(
        "/api/v1/work-items/9999/progress", headers=secretary_headers, json={"progress_percent": 50}
    )
    assert resp.status_code == 404
