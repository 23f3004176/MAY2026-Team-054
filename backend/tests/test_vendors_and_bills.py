"""Tests for vendor management, custom category creation, and the
society-wide bills endpoints."""


# ---------------------------------------------------------------------------
# Vendors
# ---------------------------------------------------------------------------
def test_secretary_can_create_vendor(client, secretary_headers):
    resp = client.post(
        "/api/v1/vendors", headers=secretary_headers,
        json={"company_name": "PestAway Services", "service_type": "Pest Control", "phone": "9900011111", "email": "contact@pestaway.test"},
    )
    assert resp.status_code == 201
    assert resp.get_json()["data"]["service_type"] == "Pest Control"


def test_duplicate_vendor_name_returns_409(client, secretary_headers):
    client.post("/api/v1/vendors", headers=secretary_headers, json={"company_name": "DupeVendor"})
    resp = client.post("/api/v1/vendors", headers=secretary_headers, json={"company_name": "DupeVendor"})
    assert resp.status_code == 409


def test_secretary_can_list_and_update_vendor(client, secretary_headers):
    create_resp = client.post("/api/v1/vendors", headers=secretary_headers, json={"company_name": "ListMe Vendor"})
    vendor_id = create_resp.get_json()["data"]["vendor_id"]

    list_resp = client.get("/api/v1/vendors", headers=secretary_headers)
    assert any(v["vendor_id"] == vendor_id for v in list_resp.get_json()["data"])

    update_resp = client.patch(f"/api/v1/vendors/{vendor_id}", headers=secretary_headers, json={"phone": "9900022222"})
    assert update_resp.get_json()["data"]["phone"] == "9900022222"


def test_secretary_can_delete_unused_vendor(client, secretary_headers):
    create_resp = client.post("/api/v1/vendors", headers=secretary_headers, json={"company_name": "DeleteMe Vendor"})
    vendor_id = create_resp.get_json()["data"]["vendor_id"]

    resp = client.delete(f"/api/v1/vendors/{vendor_id}", headers=secretary_headers)
    assert resp.status_code == 204


def test_cannot_delete_vendor_in_use(client, secretary_headers):
    # Vendor #1 (FixIt Plumbers, seeded) is already assigned to the demo complaint.
    resp = client.delete("/api/v1/vendors/1", headers=secretary_headers)
    assert resp.status_code == 409


def test_resident_cannot_manage_vendors(client, resident_headers):
    resp = client.post("/api/v1/vendors", headers=resident_headers, json={"company_name": "x"})
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Custom categories
# ---------------------------------------------------------------------------
def test_secretary_can_create_expense_category(client, secretary_headers):
    resp = client.post("/api/v1/meta/expense-categories", headers=secretary_headers, json={"category_name": "Insurance"})
    assert resp.status_code == 201

    list_resp = client.get("/api/v1/meta/expense-categories", headers=secretary_headers)
    assert any(c["name"] == "Insurance" for c in list_resp.get_json()["data"])


def test_duplicate_expense_category_returns_409(client, secretary_headers):
    resp = client.post("/api/v1/meta/expense-categories", headers=secretary_headers, json={"category_name": "Maintenance"})
    assert resp.status_code == 409


def test_secretary_can_create_complaint_category(client, secretary_headers):
    resp = client.post("/api/v1/meta/complaint-categories", headers=secretary_headers, json={"name": "Pest Control"})
    assert resp.status_code == 201


def test_resident_cannot_create_categories(client, resident_headers):
    resp = client.post("/api/v1/meta/expense-categories", headers=resident_headers, json={"category_name": "x"})
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# Bills — society-wide view + on-demand generation
# ---------------------------------------------------------------------------
def test_treasurer_can_list_all_bills(client, treasurer_headers):
    resp = client.get("/api/v1/bills", headers=treasurer_headers)
    assert resp.status_code == 200
    assert len(resp.get_json()["data"]) >= 6  # seeded bills across both residents


def test_resident_cannot_list_all_bills(client, resident_headers):
    resp = client.get("/api/v1/bills", headers=resident_headers)
    assert resp.status_code == 403


def test_bills_can_be_filtered_by_status(client, treasurer_headers):
    resp = client.get("/api/v1/bills?status=paid", headers=treasurer_headers)
    assert resp.status_code == 200
    assert all(b["status"] == "paid" for b in resp.get_json()["data"])


def test_treasurer_can_generate_this_months_bills(client, treasurer_headers):
    resp = client.post("/api/v1/bills/generate", headers=treasurer_headers)
    assert resp.status_code == 201
    body = resp.get_json()["data"]
    assert body["bills_created"] >= 2  # Anita + Karan, neither billed for the current real month yet


def test_generating_bills_twice_is_idempotent(client, treasurer_headers):
    client.post("/api/v1/bills/generate", headers=treasurer_headers)
    resp = client.post("/api/v1/bills/generate", headers=treasurer_headers)
    assert resp.get_json()["data"]["bills_created"] == 0


def test_resident_cannot_generate_bills(client, resident_headers):
    resp = client.post("/api/v1/bills/generate", headers=resident_headers)
    assert resp.status_code == 403
