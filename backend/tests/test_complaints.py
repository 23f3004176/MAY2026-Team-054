"""
Tests for Epic 3 (Complaint & Work Management) — Stories 3.1, 3.2, 3.3.
Also exercises the Story 6.7 rule-based routing prototype indirectly,
since it fires automatically on complaint creation.
"""


# ---------------------------------------------------------------------------
# Story 3.1 — Raise Complaint (resident), with automatic vendor routing
# ---------------------------------------------------------------------------
def test_resident_can_raise_complaint_and_it_is_auto_routed(client, resident_headers):
    resp = client.post(
        "/api/v1/complaints",
        headers=resident_headers,
        json={"category_id": 1, "title": "Kitchen tap leaking continuously", "priority": "high"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["status"] == "open"
    assert body["data"]["category_name"] == "Plumbing"
    assert body["data"]["assigned_vendor"] == "FixIt Plumbers"
    assert body["data"]["ai_routed"] is True


def test_complaint_with_no_mapped_vendor_is_left_unassigned(client, resident_headers):
    resp = client.post(
        "/api/v1/complaints",
        headers=resident_headers,
        json={"category_id": 6, "title": "General enquiry about parking rules"},  # category 6 = "Other"
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["assigned_vendor"] is None


def test_raise_complaint_with_unknown_category_returns_400(client, resident_headers):
    resp = client.post(
        "/api/v1/complaints", headers=resident_headers, json={"category_id": 9999, "title": "Something broken"}
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "VALIDATION_ERROR"


def test_raise_complaint_with_short_title_returns_400(client, resident_headers):
    resp = client.post("/api/v1/complaints", headers=resident_headers, json={"category_id": 1, "title": "Hi"})
    assert resp.status_code == 400
    assert "title" in resp.get_json()["error"]["details"]


def test_treasurer_cannot_raise_complaint(client, treasurer_headers):
    resp = client.post(
        "/api/v1/complaints", headers=treasurer_headers, json={"category_id": 1, "title": "Not my job"}
    )
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Story 3.3 — Complaint Tracking (resident sees own; secretary/committee see all)
# ---------------------------------------------------------------------------
def test_resident_sees_only_their_own_complaints(client, resident_headers, second_resident_headers):
    client.post("/api/v1/complaints", headers=resident_headers, json={"category_id": 2, "title": "Corridor light out"})
    client.post("/api/v1/complaints", headers=second_resident_headers, json={"category_id": 3, "title": "Lobby needs cleaning"})

    anita_complaints = client.get("/api/v1/complaints", headers=resident_headers).get_json()["data"]
    karan_complaints = client.get("/api/v1/complaints", headers=second_resident_headers).get_json()["data"]

    assert all(c["flat_number"] == "B-1204" for c in anita_complaints)
    assert all(c["flat_number"] == "A-0902" for c in karan_complaints)
    # Anita also has the demo seeded complaint, so she should have at least 2
    assert len(anita_complaints) >= 2
    assert len(karan_complaints) == 1


def test_secretary_sees_complaints_from_all_residents(client, resident_headers, second_resident_headers, secretary_headers):
    client.post("/api/v1/complaints", headers=resident_headers, json={"category_id": 2, "title": "Corridor light out"})
    client.post("/api/v1/complaints", headers=second_resident_headers, json={"category_id": 3, "title": "Lobby needs cleaning"})

    all_complaints = client.get("/api/v1/complaints", headers=secretary_headers).get_json()["data"]
    flats_represented = {c["flat_number"] for c in all_complaints}

    assert "B-1204" in flats_represented
    assert "A-0902" in flats_represented


def test_complaints_can_be_filtered_by_status(client, resident_headers):
    resp = client.get("/api/v1/complaints?status=open", headers=resident_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert all(c["status"] == "open" for c in body["data"])


def test_resident_cannot_view_another_residents_complaint_by_id(client, resident_headers, second_resident_headers):
    create_resp = client.post(
        "/api/v1/complaints", headers=second_resident_headers, json={"category_id": 3, "title": "Lobby needs cleaning"}
    )
    complaint_id = create_resp.get_json()["data"]["complaint_id"]

    resp = client.get(f"/api/v1/complaints/{complaint_id}", headers=resident_headers)
    assert resp.status_code == 404


def test_secretary_can_view_any_complaint_by_id(client, second_resident_headers, secretary_headers):
    create_resp = client.post(
        "/api/v1/complaints", headers=second_resident_headers, json={"category_id": 3, "title": "Lobby needs cleaning"}
    )
    complaint_id = create_resp.get_json()["data"]["complaint_id"]

    resp = client.get(f"/api/v1/complaints/{complaint_id}", headers=secretary_headers)
    assert resp.status_code == 200
    assert resp.get_json()["data"]["complaint_id"] == complaint_id


# ---------------------------------------------------------------------------
# Story 3.2 — Complaint Resolution (secretary updates status + remarks)
# ---------------------------------------------------------------------------
def test_secretary_can_update_complaint_status_with_remarks(client, resident_headers, secretary_headers):
    create_resp = client.post(
        "/api/v1/complaints", headers=resident_headers, json={"category_id": 1, "title": "Tap leaking in bathroom"}
    )
    complaint_id = create_resp.get_json()["data"]["complaint_id"]

    resp = client.patch(
        f"/api/v1/complaints/{complaint_id}",
        headers=secretary_headers,
        json={"status": "resolved", "remarks": "Plumber fixed the washer, tested, no more leak."},
    )
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["status"] == "resolved"
    assert body["data"]["latest_remarks"] == "Plumber fixed the washer, tested, no more leak."


def test_resident_cannot_update_complaint(client, resident_headers):
    resp = client.patch(
        "/api/v1/complaints/1", headers=resident_headers, json={"status": "resolved", "remarks": "Done"}
    )
    assert resp.status_code == 403


def test_update_complaint_with_invalid_status_returns_400(client, resident_headers, secretary_headers):
    create_resp = client.post(
        "/api/v1/complaints", headers=resident_headers, json={"category_id": 1, "title": "Tap leaking again"}
    )
    complaint_id = create_resp.get_json()["data"]["complaint_id"]

    resp = client.patch(
        f"/api/v1/complaints/{complaint_id}",
        headers=secretary_headers,
        json={"status": "closed-forever", "remarks": "Done"},
    )
    assert resp.status_code == 400
    assert "status" in resp.get_json()["error"]["details"]


def test_update_nonexistent_complaint_returns_404(client, secretary_headers):
    resp = client.patch(
        "/api/v1/complaints/9999", headers=secretary_headers, json={"status": "resolved", "remarks": "n/a"}
    )
    assert resp.status_code == 404
