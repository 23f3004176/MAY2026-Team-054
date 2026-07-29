"""
Tests for Epic 4 (Community Engagement) — Stories 4.1, 4.2, 4.3.
"""
import io


# ---------------------------------------------------------------------------
# Story 4.1 — Announcements
# ---------------------------------------------------------------------------
def test_secretary_can_create_announcement(client, secretary_headers):
    resp = client.post(
        "/api/v1/announcements", headers=secretary_headers,
        json={"title": "AGM scheduled", "body": "AGM on 14 July at 6 PM.", "pinned": True},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["author"] == "Society Secretary"
    assert body["data"]["pinned"] is True


def test_committee_can_create_announcement_with_committee_author_label(client, committee_headers):
    resp = client.post(
        "/api/v1/announcements", headers=committee_headers,
        json={"title": "New gym equipment", "body": "Treadmills installed."},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["author"] == "Committee"
    assert body["data"]["pinned"] is False  # defaulted


def test_resident_cannot_create_announcement(client, resident_headers):
    resp = client.post("/api/v1/announcements", headers=resident_headers, json={"title": "x", "body": "y"})
    assert resp.status_code == 403


def test_create_announcement_missing_body_returns_400(client, secretary_headers):
    resp = client.post("/api/v1/announcements", headers=secretary_headers, json={"title": "Only a title"})
    assert resp.status_code == 400
    assert "body" in resp.get_json()["error"]["details"]


def test_any_role_can_list_announcements_pinned_first(client, secretary_headers, resident_headers):
    client.post("/api/v1/announcements", headers=secretary_headers, json={"title": "Regular notice", "body": "Nothing urgent here."})
    client.post("/api/v1/announcements", headers=secretary_headers, json={"title": "Pinned notice", "body": "Please read this first.", "pinned": True})

    resp = client.get("/api/v1/announcements", headers=resident_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"][0]["pinned"] is True


# ---------------------------------------------------------------------------
# Story 4.2 — Document Repository
# ---------------------------------------------------------------------------
def test_secretary_can_upload_pdf_document(client, secretary_headers):
    data = {"category": "Legal", "file": (io.BytesIO(b"%PDF-1.4 fake content"), "Bye-laws.pdf")}
    resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["file_type"] == "PDF"
    assert body["data"]["category"] == "Legal"
    assert body["data"]["size_bytes"] > 0


def test_resident_cannot_upload_document(client, resident_headers):
    data = {"category": "Legal", "file": (io.BytesIO(b"content"), "test.pdf")}
    resp = client.post("/api/v1/documents", headers=resident_headers, data=data, content_type="multipart/form-data")
    assert resp.status_code == 403


def test_upload_disallowed_extension_returns_400(client, secretary_headers):
    data = {"category": "Legal", "file": (io.BytesIO(b"MZ fake exe"), "virus.exe")}
    resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    body = resp.get_json()

    assert resp.status_code == 400
    assert "file" in body["error"]["details"]


def test_upload_missing_file_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/documents", headers=secretary_headers, data={"category": "Legal"}, content_type="multipart/form-data"
    )
    assert resp.status_code == 400


def test_upload_missing_category_returns_400(client, secretary_headers):
    data = {"file": (io.BytesIO(b"%PDF-1.4"), "test.pdf")}
    resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert "category" in resp.get_json()["error"]["details"]


def test_any_role_can_list_and_download_documents(client, secretary_headers, resident_headers):
    data = {"category": "Finance", "file": (io.BytesIO(b"%PDF-1.4 report"), "May-2026-Report.pdf")}
    upload_resp = client.post("/api/v1/documents", headers=secretary_headers, data=data, content_type="multipart/form-data")
    doc_id = upload_resp.get_json()["data"]["document_id"]

    list_resp = client.get("/api/v1/documents", headers=resident_headers)
    assert list_resp.status_code == 200
    assert any(d["document_id"] == doc_id for d in list_resp.get_json()["data"])

    download_resp = client.get(f"/api/v1/documents/{doc_id}/download", headers=resident_headers)
    assert download_resp.status_code == 200
    assert download_resp.data == b"%PDF-1.4 report"


def test_download_nonexistent_document_returns_404(client, resident_headers):
    resp = client.get("/api/v1/documents/9999/download", headers=resident_headers)
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Story 4.3 — Polls & Voting
# ---------------------------------------------------------------------------
def test_committee_can_create_poll(client, committee_headers):
    resp = client.post(
        "/api/v1/polls", headers=committee_headers,
        json={"question": "EV charging points?", "closes_on": "2026-12-31", "options": ["Yes", "No"]},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["status"] == "open"
    assert len(body["data"]["options"]) == 2
    assert body["data"]["total_votes"] == 0


def test_resident_cannot_create_poll(client, resident_headers):
    resp = client.post(
        "/api/v1/polls", headers=resident_headers,
        json={"question": "x", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    assert resp.status_code == 403


def test_poll_with_duplicate_options_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Duplicate option poll", "closes_on": "2026-12-31", "options": ["Same", "Same"]},
    )
    assert resp.status_code == 400
    assert "options" in resp.get_json()["error"]["details"]


def test_poll_with_only_one_option_returns_400(client, secretary_headers):
    resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Single option poll", "closes_on": "2026-12-31", "options": ["OnlyOne"]},
    )
    assert resp.status_code == 400
    assert "options" in resp.get_json()["error"]["details"]


def test_resident_can_vote_once(client, secretary_headers, resident_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Vendor?", "closes_on": "2026-12-31", "options": ["ColorPro", "PaintMasters"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]
    option_id = create_resp.get_json()["data"]["options"][0]["option_id"]

    resp = client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": option_id})
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["voted"] is True
    assert body["data"]["options"][0]["votes"] == 1


def test_voting_twice_returns_409(client, secretary_headers, resident_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Vendor?", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]
    option_id = create_resp.get_json()["data"]["options"][0]["option_id"]

    client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": option_id})
    resp = client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": option_id})

    assert resp.status_code == 409


def test_voting_invalid_option_id_returns_400(client, secretary_headers, resident_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Vendor?", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]

    resp = client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": 99999})
    assert resp.status_code == 400


def test_voting_on_closed_poll_returns_409(client, secretary_headers, resident_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Already closed?", "closes_on": "2020-01-01", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]
    option_id = create_resp.get_json()["data"]["options"][0]["option_id"]

    resp = client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": option_id})
    assert resp.status_code == 409


def test_voted_flag_is_per_user_not_global(client, secretary_headers, resident_headers, committee_headers):
    create_resp = client.post(
        "/api/v1/polls", headers=secretary_headers,
        json={"question": "Per-user check?", "closes_on": "2026-12-31", "options": ["A", "B"]},
    )
    poll_id = create_resp.get_json()["data"]["poll_id"]
    option_id = create_resp.get_json()["data"]["options"][0]["option_id"]

    client.post(f"/api/v1/polls/{poll_id}/vote", headers=resident_headers, json={"option_id": option_id})

    committee_view = client.get("/api/v1/polls", headers=committee_headers).get_json()["data"]
    this_poll = next(p for p in committee_view if p["poll_id"] == poll_id)

    # Resident voted; Committee (a different user) must NOT see voted:true —
    # this is exactly the bug the mock's shared boolean couldn't avoid.
    assert this_poll["voted"] is False
