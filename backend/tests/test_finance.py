"""
Tests for Epic 1 (Financial Management) — Stories 1.1, 1.2, 1.3.
"""


# ---------------------------------------------------------------------------
# Story 1.1 — Record Society Expenses (treasurer)
# ---------------------------------------------------------------------------
def test_treasurer_can_create_expense(client, treasurer_headers):
    resp = client.post(
        "/api/v1/expenses",
        headers=treasurer_headers,
        json={
            "category_id": 1,
            "amount": 2500.75,
            "description": "Diwali decoration and event lighting",
            "vendor": "EventCo",
            "expense_date": "2026-07-20",
        },
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["amount"] == 2500.75
    assert body["data"]["category_name"] in ["Maintenance", "Utilities", "Plumbing", "Housekeeping"]
    assert body["data"]["recorded_by_name"] == "Neha Gupta"


def test_expense_defaults_to_not_ai_categorized(client, treasurer_headers):
    resp = client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 100, "description": "Manual entry test", "expense_date": "2026-07-20"},
    )
    assert resp.get_json()["data"]["ai_categorized"] is False


def test_expense_can_be_flagged_ai_categorized(client, treasurer_headers):
    resp = client.post(
        "/api/v1/expenses", headers=treasurer_headers,
        json={"category_id": 1, "amount": 100, "description": "Receipt-scanned test", "expense_date": "2026-07-20", "ai_categorized": True},
    )
    assert resp.get_json()["data"]["ai_categorized"] is True


def test_resident_cannot_create_expense(client, resident_headers):
    resp = client.post(
        "/api/v1/expenses",
        headers=resident_headers,
        json={"category_id": 1, "amount": 100, "description": "x", "expense_date": "2026-07-20"},
    )
    body = resp.get_json()

    assert resp.status_code == 403
    assert body["error"]["code"] == "AUTHORIZATION_ERROR"


def test_create_expense_with_unknown_category_returns_400(client, treasurer_headers):
    resp = client.post(
        "/api/v1/expenses",
        headers=treasurer_headers,
        json={"category_id": 9999, "amount": 100, "description": "test", "expense_date": "2026-07-20"},
    )
    body = resp.get_json()

    assert resp.status_code == 400
    assert body["error"]["code"] == "VALIDATION_ERROR"


def test_create_expense_with_negative_amount_returns_400(client, treasurer_headers):
    resp = client.post(
        "/api/v1/expenses",
        headers=treasurer_headers,
        json={"category_id": 1, "amount": -50, "description": "test", "expense_date": "2026-07-20"},
    )
    assert resp.status_code == 400
    assert "amount" in resp.get_json()["error"]["details"]


def test_secretary_can_list_expenses(client, secretary_headers):
    resp = client.get("/api/v1/expenses", headers=secretary_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["meta"]["total"] >= 2  # seeded with 2 demo expenses
    assert isinstance(body["data"], list)


# ---------------------------------------------------------------------------
# Story 1.2 — View Financial Dashboard (secretary / treasurer / committee)
# ---------------------------------------------------------------------------
def test_committee_member_can_view_dashboard(client, committee_headers):
    resp = client.get("/api/v1/finance/dashboard", headers=committee_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    data = body["data"]
    assert "total_expenses" in data
    assert "total_collected" in data
    assert "expense_by_category" in data
    assert data["total_expenses"] >= 26700  # 18500 + 8200 seeded


def test_resident_cannot_view_dashboard(client, resident_headers):
    resp = client.get("/api/v1/finance/dashboard", headers=resident_headers)
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Story 1.3 — Online Maintenance Payment (resident)
# ---------------------------------------------------------------------------
def test_resident_sees_only_their_own_bills(client, resident_headers, second_resident_headers):
    resp_anita = client.get("/api/v1/bills/my", headers=resident_headers)
    resp_karan = client.get("/api/v1/bills/my", headers=second_resident_headers)

    anita_bills = resp_anita.get_json()["data"]
    karan_bills = resp_karan.get_json()["data"]

    assert resp_anita.status_code == 200 and resp_karan.status_code == 200
    # Anita: Jun (pending) + May (paid) + Feb/Mar/Apr (historical, seeded for the AI forecast demo)
    assert len(anita_bills) >= 5
    assert len(karan_bills) >= 1  # seeded: Jun (pending)
    


def test_resident_can_pay_a_pending_bill(client, resident_headers):
    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    pending_bill = next((b for b in bills if b["status"] == "pending"), bills[0])
    resp = client.post(
        f"/api/v1/bills/{pending_bill['bill_id']}/pay",
        headers=resident_headers,
        json={"payment_method": "upi", "transaction_ref": "UPI-TEST-99887"},
    )
    body = resp.get_json()

    assert resp.status_code == 201
    assert body["data"]["amount_paid"] == pending_bill["amount_due"]
    assert body["data"]["transaction_ref"] == "UPI-TEST-99887"

    # bill should now show as paid, with payment details embedded directly
    # (so the frontend adapter doesn't need a second round-trip)
    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    paid_bill = next(b for b in bills if b["bill_id"] == pending_bill["bill_id"])
    assert paid_bill["status"] == "paid"
    assert paid_bill["payment_method"] == "upi"
    assert paid_bill["paid_on"] is not None


def test_unpaid_bill_has_null_payment_fields(client, resident_headers):
    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    pending_bill = next((b for b in bills if b["status"] == "pending"), bills[0])
    if pending_bill["status"] == "pending":
        assert pending_bill["paid_on"] is None
    if pending_bill["status"] == "pending":
        assert pending_bill["payment_method"] is None


def test_paying_an_already_paid_bill_returns_409(client, resident_headers):
    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    paid_bill = next(b for b in bills if b["status"] == "paid")
    resp = client.post(
        f"/api/v1/bills/{paid_bill['bill_id']}/pay",
        headers=resident_headers,
        json={"payment_method": "upi", "transaction_ref": "UPI-TEST-00000"},
    )
    body = resp.get_json()

    assert resp.status_code == 409
    assert body["error"]["code"] == "CONFLICT"


def test_resident_cannot_pay_another_residents_bill(client, resident_headers, second_resident_headers):
    """Bill #1 belongs to Anita (resident), not Karan (second_resident) — must 404, not 403,
    so the existence of another resident's bill ID is never confirmed."""
    resp = client.post(
        f"/api/v1/bills/{client.get('/api/v1/bills/my', headers=resident_headers).get_json()['data'][0]['bill_id']}/pay",
        headers=second_resident_headers,
        json={"payment_method": "card", "transaction_ref": "CARD-TEST-11111"},
    )
    body = resp.get_json()

    assert resp.status_code == 404
    assert body["error"]["code"] == "NOT_FOUND"


def test_pay_bill_with_invalid_payment_method_returns_400(client, resident_headers):
    bills = client.get("/api/v1/bills/my", headers=resident_headers).get_json()["data"]
    pending_bill = next((b for b in bills if b["status"] == "pending"), bills[0])
    resp = client.post(
        f"/api/v1/bills/{pending_bill['bill_id']}/pay",
        headers=resident_headers,
        json={"payment_method": "bitcoin", "transaction_ref": "TEST123"},
    )
    assert resp.status_code == 400
    assert "payment_method" in resp.get_json()["error"]["details"]
