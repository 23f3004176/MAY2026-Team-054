"""Tests for /api/v1/meta/* — category id/name lookups used by the
frontend adapter to resolve names to ids."""


def test_expense_categories_lookup(client, resident_headers):
    resp = client.get("/api/v1/meta/expense-categories", headers=resident_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    names = {c["name"] for c in body["data"]}
    assert "Maintenance" in names
    assert all("id" in c and "name" in c for c in body["data"])


def test_complaint_categories_lookup(client, security_headers):
    resp = client.get("/api/v1/meta/complaint-categories", headers=security_headers)
    body = resp.get_json()

    assert resp.status_code == 200
    names = {c["name"] for c in body["data"]}
    assert names == {"Plumbing", "Electrical", "Housekeeping", "Security", "Lift", "Other"}


def test_meta_endpoints_require_authentication(client):
    resp = client.get("/api/v1/meta/expense-categories")
    assert resp.status_code == 401
