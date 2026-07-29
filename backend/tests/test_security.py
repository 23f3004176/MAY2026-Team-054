"""
Tests for Epic 2 (Security & Visitor Management) — Stories 2.1, 2.2, 2.3.
"""


# ---------------------------------------------------------------------------
# Story 2.2 — Visitor Approval (resident pre-approves, generating an OTP)
# ---------------------------------------------------------------------------
def test_resident_can_create_visitor_pass_and_receives_otp(client, resident_headers):
    resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={
            "visitor_name": "Suresh (Plumber)",
            "visitor_phone": "9900011122",
            "purpose": "Scheduled plumbing repair",
            "visit_date": "2026-07-25T10:00:00",
        },
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["status"] == "awaiting"
    assert body["data"]["visitor_name"] == "Suresh (Plumber)"
    assert len(body["data"]["otp_code"]) == 4
    assert body["data"]["otp_code"].isdigit()


def test_create_visitor_pass_missing_visit_date_returns_400(client, resident_headers):
    resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={"visitor_name": "Test Visitor", "purpose": "Delivery"},
    )
    body = resp.get_json()

    assert resp.status_code == 400
    assert "visit_date" in body["error"]["details"]


def test_security_can_list_visitor_passes_without_seeing_otp(client, resident_headers, security_headers):
    client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={"visitor_name": "Guest A", "purpose": "Social visit", "visit_date": "2026-07-25T18:00:00"},
    )

    resp = client.get("/api/v1/visitor-passes", headers=security_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert any(p["visitor_name"] == "Guest A" for p in body["data"])
    assert all("otp_code" not in p for p in body["data"])


# ---------------------------------------------------------------------------
# Story 2.1 — Visitor Entry Verification (security verifies the OTP)
# ---------------------------------------------------------------------------
def test_security_verifies_correct_otp_and_pass_becomes_verified(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={"visitor_name": "Guest B", "purpose": "Delivery", "visit_date": "2026-07-25T09:00:00"},
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]
    otp_code = create_resp.get_json()["data"]["otp_code"]

    resp = client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": otp_code})
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["status"] == "verified"


def test_security_rejects_incorrect_otp(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={"visitor_name": "Guest C", "purpose": "Delivery", "visit_date": "2026-07-25T09:00:00"},
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]

    resp = client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": "0000"})
    body = resp.get_json()

    assert resp.status_code == 400
    assert body["error"]["code"] == "VALIDATION_ERROR"


def test_verifying_already_verified_pass_returns_409(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={"visitor_name": "Guest D", "purpose": "Delivery", "visit_date": "2026-07-25T09:00:00"},
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]
    otp_code = create_resp.get_json()["data"]["otp_code"]

    client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": otp_code})
    resp = client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": otp_code})

    assert resp.status_code == 409
    assert resp.get_json()["error"]["code"] == "CONFLICT"


def test_verify_otp_on_nonexistent_pass_returns_404(client, security_headers):
    resp = client.post("/api/v1/visitor-passes/9999/verify-otp", headers=security_headers, json={"otp_code": "1234"})
    assert resp.status_code == 404


def test_resident_cannot_verify_otp(client, resident_headers):
    resp = client.post("/api/v1/visitor-passes/1/verify-otp", headers=resident_headers, json={"otp_code": "1234"})
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Story 2.3 — Courier Tracking (security logs and residents/security track)
# ---------------------------------------------------------------------------
def test_security_can_log_courier_for_known_flat(client, security_headers):
    resp = client.post(
        "/api/v1/couriers",
        headers=security_headers,
        json={"flat_number": "B-1204", "courier_partner": "Amazon", "tracking_number": "TRK-999"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["status"] == "at-gate"
    assert body["data"]["flat_number"] == "B-1204"


def test_log_courier_for_unknown_flat_returns_400(client, security_headers):
    resp = client.post(
        "/api/v1/couriers",
        headers=security_headers,
        json={"flat_number": "Z-9999", "courier_partner": "FedEx"},
    )
    body = resp.get_json()

    assert resp.status_code == 400
    assert body["error"]["code"] == "VALIDATION_ERROR"


def test_resident_only_sees_own_couriers(client, resident_headers, second_resident_headers, security_headers):
    client.post(
        "/api/v1/couriers", headers=security_headers,
        json={"flat_number": "B-1204", "courier_partner": "Amazon"},
    )
    client.post(
        "/api/v1/couriers", headers=security_headers,
        json={"flat_number": "A-0902", "courier_partner": "Flipkart"},
    )

    anita_couriers = client.get("/api/v1/couriers", headers=resident_headers).get_json()["data"]
    karan_couriers = client.get("/api/v1/couriers", headers=second_resident_headers).get_json()["data"]

    assert all(c["flat_number"] == "B-1204" for c in anita_couriers)
    assert all(c["flat_number"] == "A-0902" for c in karan_couriers)


def test_security_can_mark_courier_collected(client, security_headers):
    create_resp = client.post(
        "/api/v1/couriers", headers=security_headers,
        json={"flat_number": "B-1204", "courier_partner": "Amazon"},
    )
    courier_id = create_resp.get_json()["data"]["courier_id"]

    resp = client.patch(f"/api/v1/couriers/{courier_id}/collect", headers=security_headers)
    assert resp.status_code == 200
    assert resp.get_json()["data"]["status"] == "collected"


def test_collecting_already_collected_courier_returns_409(client, security_headers):
    create_resp = client.post(
        "/api/v1/couriers", headers=security_headers,
        json={"flat_number": "B-1204", "courier_partner": "Amazon"},
    )
    courier_id = create_resp.get_json()["data"]["courier_id"]

    client.patch(f"/api/v1/couriers/{courier_id}/collect", headers=security_headers)
    resp = client.patch(f"/api/v1/couriers/{courier_id}/collect", headers=security_headers)

    assert resp.status_code == 409


def test_collect_nonexistent_courier_returns_404(client, security_headers):
    resp = client.patch("/api/v1/couriers/9999/collect", headers=security_headers)
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Sprint 2 gap-fill — recurring passes (PreApproveView.vue richness)
# ---------------------------------------------------------------------------
def test_resident_can_create_recurring_pass_with_persistent_code(client, resident_headers):
    resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={
            "visitor_name": "Daily House Help",
            "purpose": "Daily housekeeping",
            "recurring": True,
            "valid_until": "2026-12-31",
        },
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["pass_code"].startswith("GV-")
    assert "otp_code" not in body["data"]


def test_recurring_pass_requires_valid_until(client, resident_headers):
    resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={"visitor_name": "Daily House Help", "purpose": "Daily housekeeping", "recurring": True},
    )
    assert resp.status_code == 400
    assert "valid_until" in resp.get_json()["error"]["details"]


def test_security_can_verify_recurring_pass_repeatedly(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={
            "visitor_name": "Daily House Help", "purpose": "Daily housekeeping",
            "recurring": True, "valid_until": "2026-12-31",
        },
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]
    pass_code = create_resp.get_json()["data"]["pass_code"]

    resp1 = client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": pass_code})
    resp2 = client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": pass_code})

    # Unlike single-visit passes, a recurring pass code works again — no 409.
    assert resp1.status_code == 200
    assert resp2.status_code == 200


def test_expired_recurring_pass_is_rejected(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes",
        headers=resident_headers,
        json={
            "visitor_name": "Daily House Help", "purpose": "Daily housekeeping",
            "recurring": True, "valid_until": "2020-01-01",  # already expired
        },
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]
    pass_code = create_resp.get_json()["data"]["pass_code"]

    resp = client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": pass_code})
    assert resp.status_code == 409


# ---------------------------------------------------------------------------
# Sprint 2 gap-fill — security-initiated walk-in visitors (VisitorsView.vue)
# ---------------------------------------------------------------------------
def test_security_can_log_walkin_visitor_already_verified(client, security_headers):
    resp = client.post(
        "/api/v1/visitor-passes/walk-in",
        headers=security_headers,
        json={"flat_number": "B-1204", "visitor_name": "Courier for signature", "purpose": "Delivery signature"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["status"] == "verified"
    assert body["data"]["flat_number"] == "B-1204"


def test_walkin_visitor_for_unknown_flat_returns_400(client, security_headers):
    resp = client.post(
        "/api/v1/visitor-passes/walk-in",
        headers=security_headers,
        json={"flat_number": "Z-9999", "visitor_name": "Someone", "purpose": "Visit"},
    )
    assert resp.status_code == 400


def test_resident_cannot_log_walkin_visitor(client, resident_headers):
    resp = client.post(
        "/api/v1/visitor-passes/walk-in",
        headers=resident_headers,
        json={"flat_number": "B-1204", "visitor_name": "Someone", "purpose": "Visit"},
    )
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Sprint 2 gap-fill — mark visitor as physically inside (verified -> inside)
# ---------------------------------------------------------------------------
def test_security_can_mark_verified_pass_as_inside(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes", headers=resident_headers,
        json={"visitor_name": "Guest E", "purpose": "Delivery", "visit_date": "2026-07-25T09:00:00"},
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]
    otp_code = create_resp.get_json()["data"]["otp_code"]
    client.post(f"/api/v1/visitor-passes/{pass_id}/verify-otp", headers=security_headers, json={"otp_code": otp_code})

    resp = client.patch(f"/api/v1/visitor-passes/{pass_id}/mark-inside", headers=security_headers)
    assert resp.status_code == 200
    assert resp.get_json()["data"]["status"] == "inside"


def test_marking_unverified_pass_as_inside_returns_409(client, resident_headers, security_headers):
    create_resp = client.post(
        "/api/v1/visitor-passes", headers=resident_headers,
        json={"visitor_name": "Guest F", "purpose": "Delivery", "visit_date": "2026-07-25T09:00:00"},
    )
    pass_id = create_resp.get_json()["data"]["pass_id"]

    resp = client.patch(f"/api/v1/visitor-passes/{pass_id}/mark-inside", headers=security_headers)
    assert resp.status_code == 409
