"""
Tests for CRUD completion — PATCH/DELETE endpoints added so the app can
run entirely on real data without ever needing a database script to fix
or remove a record.
"""
import io


# ---------------------------------------------------------------------------
# Expenses
# ---------------------------------------------------------------------------
def test_treasurer_can_update_expense(client, treasurer_headers):
    create_resp = client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 100, "description": "Original description", "expense_date": "2026-07-20"},
    )
    expense_id = create_resp.get_json()["data"]["expense_id"]

    resp = client.patch(f"/api/v1/expenses/{expense_id}", headers=treasurer_headers, json={"amount": 150, "description": "Corrected description"})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["amount"] == 150.0
    assert body["data"]["description"] == "Corrected description"


def test_update_expense_with_unknown_category_returns_400(client, treasurer_headers):
    create_resp = client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 100, "description": "x test", "expense_date": "2026-07-20"},
    )
    expense_id = create_resp.get_json()["data"]["expense_id"]

    resp = client.patch(f"/api/v1/expenses/{expense_id}", headers=treasurer_headers, json={"category_id": 9999})
    assert resp.status_code == 400


def test_treasurer_can_delete_expense(client, treasurer_headers):
    create_resp = client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 100, "description": "To delete", "expense_date": "2026-07-20"},
    )
    expense_id = create_resp.get_json()["data"]["expense_id"]

    resp = client.delete(f"/api/v1/expenses/{expense_id}", headers=treasurer_headers)
    assert resp.status_code == 204

    list_resp = client.get("/api/v1/expenses", headers=treasurer_headers)
    assert all(e["expense_id"] != expense_id for e in list_resp.get_json()["data"])


def test_resident_cannot_update_or_delete_expense(client, resident_headers, treasurer_headers):
    create_resp = client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 100, "description": "RBAC test", "expense_date": "2026-07-20"},
    )
    expense_id = create_resp.get_json()["data"]["expense_id"]

    assert client.patch(f"/api/v1/expenses/{expense_id}", headers=resident_headers, json={"amount": 1}).status_code == 403
    assert client.delete(f"/api/v1/expenses/{expense_id}", headers=resident_headers).status_code == 403


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------
def test_secretary_can_update_staff_details(client, secretary_headers):
    create_resp = client.post("/api/v1/staff", headers=secretary_headers, json={"name": "Original Name", "designation": "Gardener", "shift": "Morning"})
    staff_id = create_resp.get_json()["data"]["staff_id"]

    resp = client.patch(f"/api/v1/staff/{staff_id}", headers=secretary_headers, json={"shift": "Night", "phone": "9811100022"})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["shift"] == "Night"
    assert body["data"]["phone"] == "9811100022"
    assert body["data"]["name"] == "Original Name"  # untouched field stays as-is


def test_secretary_can_delete_staff(client, secretary_headers):
    create_resp = client.post("/api/v1/staff", headers=secretary_headers, json={"name": "To Remove", "designation": "Gardener", "shift": "Morning"})
    staff_id = create_resp.get_json()["data"]["staff_id"]

    resp = client.delete(f"/api/v1/staff/{staff_id}", headers=secretary_headers)
    assert resp.status_code == 204

    list_resp = client.get("/api/v1/staff", headers=secretary_headers)
    assert all(s["staff_id"] != staff_id for s in list_resp.get_json()["data"])


def test_update_nonexistent_staff_returns_404(client, secretary_headers):
    resp = client.patch("/api/v1/staff/9999", headers=secretary_headers, json={"shift": "Night"})
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Utility readings
# ---------------------------------------------------------------------------
def test_secretary_can_delete_meter_reading(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/utility-readings", headers=secretary_headers,
        json={"block_name": "Delete Test Block", "meter_type": "water", "previous_reading": 10, "current_reading": 20, "reading_month": "2026-07"},
    )
    reading_id = create_resp.get_json()["data"]["reading_id"]

    resp = client.delete(f"/api/v1/utility-readings/{reading_id}", headers=secretary_headers)
    assert resp.status_code == 204

    list_resp = client.get("/api/v1/utility-readings", headers=secretary_headers)
    assert all(r["reading_id"] != reading_id for r in list_resp.get_json()["data"])


def test_delete_nonexistent_meter_reading_returns_404(client, secretary_headers):
    resp = client.delete("/api/v1/utility-readings/9999", headers=secretary_headers)
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Work items
# ---------------------------------------------------------------------------
def test_secretary_can_edit_work_item_details(client, secretary_headers):
    create_resp = client.post("/api/v1/work-items", headers=secretary_headers, json={"title": "Original title", "vendor_id": 1, "due_date": "2026-08-01"})
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    resp = client.patch(f"/api/v1/work-items/{work_item_id}", headers=secretary_headers, json={"title": "Updated title", "vendor_id": 2, "due_date": "2026-09-01"})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["title"] == "Updated title"
    assert body["data"]["due_date"] == "2026-09-01"


def test_edit_work_item_with_unknown_vendor_returns_400(client, secretary_headers):
    create_resp = client.post("/api/v1/work-items", headers=secretary_headers, json={"title": "x test", "vendor_id": 1, "due_date": "2026-08-01"})
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    resp = client.patch(f"/api/v1/work-items/{work_item_id}", headers=secretary_headers, json={"vendor_id": 9999})
    assert resp.status_code == 400


def test_secretary_can_delete_work_item(client, secretary_headers):
    create_resp = client.post("/api/v1/work-items", headers=secretary_headers, json={"title": "To delete", "vendor_id": 1, "due_date": "2026-08-01"})
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    resp = client.delete(f"/api/v1/work-items/{work_item_id}", headers=secretary_headers)
    assert resp.status_code == 204


def test_committee_cannot_edit_or_delete_work_items(client, secretary_headers, committee_headers):
    create_resp = client.post("/api/v1/work-items", headers=secretary_headers, json={"title": "RBAC test", "vendor_id": 1, "due_date": "2026-08-01"})
    work_item_id = create_resp.get_json()["data"]["work_item_id"]

    assert client.patch(f"/api/v1/work-items/{work_item_id}", headers=committee_headers, json={"title": "x"}).status_code == 403
    assert client.delete(f"/api/v1/work-items/{work_item_id}", headers=committee_headers).status_code == 403


# ---------------------------------------------------------------------------
# Announcements
# ---------------------------------------------------------------------------
def test_secretary_can_edit_announcement(client, secretary_headers):
    create_resp = client.post("/api/v1/announcements", headers=secretary_headers, json={"title": "Original", "body": "Original body text."})
    announcement_id = create_resp.get_json()["data"]["announcement_id"]

    resp = client.patch(f"/api/v1/announcements/{announcement_id}", headers=secretary_headers, json={"title": "Edited title", "pinned": True})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["title"] == "Edited title"
    assert body["data"]["pinned"] is True


def test_secretary_can_delete_announcement(client, secretary_headers):
    create_resp = client.post("/api/v1/announcements", headers=secretary_headers, json={"title": "To delete", "body": "Body text here."})
    announcement_id = create_resp.get_json()["data"]["announcement_id"]

    resp = client.delete(f"/api/v1/announcements/{announcement_id}", headers=secretary_headers)
    assert resp.status_code == 204

    list_resp = client.get("/api/v1/announcements", headers=secretary_headers)
    assert all(a["announcement_id"] != announcement_id for a in list_resp.get_json()["data"])


def test_resident_cannot_edit_or_delete_announcements(client, secretary_headers, resident_headers):
    create_resp = client.post("/api/v1/announcements", headers=secretary_headers, json={"title": "RBAC test", "body": "Body text here."})
    announcement_id = create_resp.get_json()["data"]["announcement_id"]

    assert client.patch(f"/api/v1/announcements/{announcement_id}", headers=resident_headers, json={"title": "x"}).status_code == 403
    assert client.delete(f"/api/v1/announcements/{announcement_id}", headers=resident_headers).status_code == 403


# ---------------------------------------------------------------------------
# Polls
# ---------------------------------------------------------------------------
def test_secretary_can_close_poll_early(client, secretary_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Close early test poll", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]
    assert create_resp.get_json()["data"]["status"] == "open"

    resp = client.patch(f"/api/v1/polls/{poll_id}", headers=secretary_headers, json={"closes_on": "2020-01-01"})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["status"] == "closed"


def test_committee_can_delete_poll(client, committee_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=committee_headers,
        json={"question": "Delete test poll", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]

    resp = client.delete(f"/api/v1/polls/{poll_id}", headers=committee_headers)
    assert resp.status_code == 204

    list_resp = client.get("/api/v1/polls", headers=committee_headers)
    assert all(p["poll_id"] != poll_id for p in list_resp.get_json()["data"])


def test_deleting_poll_with_votes_cascades_cleanly(client, secretary_headers, resident_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Cascade delete test poll", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]
    option_id = create_resp.get_json()["data"]["options"][0]["option_id"]
    client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": option_id})

    resp = client.delete(f"/api/v1/polls/{poll_id}", headers=secretary_headers)
    assert resp.status_code == 204  # no FK/integrity error despite existing votes


def test_resident_cannot_edit_or_delete_polls(client, secretary_headers, resident_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "RBAC test poll", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]

    assert client.patch(f"/api/v1/polls/{poll_id}", headers=resident_headers, json={"question": "x"}).status_code == 403
    assert client.delete(f"/api/v1/polls/{poll_id}", headers=resident_headers).status_code == 403


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
def test_secretary_can_rename_and_recategorize_document(client, secretary_headers):
    data = {"category": "Legal", "file": (io.BytesIO(b"%PDF-1.4 test"), "Original.pdf")}
    create_resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    document_id = create_resp.get_json()["data"]["document_id"]

    resp = client.patch(f"/api/v1/documents/{document_id}", headers=secretary_headers, json={"name": "Renamed.pdf", "category": "Finance"})
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["data"]["name"] == "Renamed.pdf"
    assert body["data"]["category"] == "Finance"


def test_secretary_can_delete_document(client, secretary_headers):
    data = {"category": "Legal", "file": (io.BytesIO(b"%PDF-1.4 test"), "ToDelete.pdf")}
    create_resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    document_id = create_resp.get_json()["data"]["document_id"]

    resp = client.delete(f"/api/v1/documents/{document_id}", headers=secretary_headers)
    assert resp.status_code == 204

    # Confirmed gone from listing, and the file itself no longer downloadable
    list_resp = client.get("/api/v1/documents", headers=secretary_headers)
    assert all(d["document_id"] != document_id for d in list_resp.get_json()["data"])
    download_resp = client.get(f"/api/v1/documents/{document_id}/download", headers=secretary_headers)
    assert download_resp.status_code == 404


def test_resident_cannot_edit_or_delete_documents(client, secretary_headers, resident_headers):
    data = {"category": "Legal", "file": (io.BytesIO(b"%PDF-1.4 test"), "RBACTest.pdf")}
    create_resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    document_id = create_resp.get_json()["data"]["document_id"]

    assert client.patch(f"/api/v1/documents/{document_id}", headers=resident_headers, json={"name": "x"}).status_code == 403
    assert client.delete(f"/api/v1/documents/{document_id}", headers=resident_headers).status_code == 403
