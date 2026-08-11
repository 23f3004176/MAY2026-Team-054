"""
Tests for finance pagination and forecast ledger balance
"""

def test_bills_pagination(client, secretary_headers):
    resp = client.get("/api/v1/bills?page=1&per_page=1", headers=secretary_headers)
    body = resp.get_json()
    assert resp.status_code == 200
    assert "meta" in body
    assert body["meta"]["page"] == 1
    assert body["meta"]["per_page"] == 1
    assert isinstance(body["data"], list)
    assert len(body["data"]) <= 1

def test_my_bills_pagination(client, resident_headers):
    resp = client.get("/api/v1/bills/my?page=1&per_page=1", headers=resident_headers)
    body = resp.get_json()
    assert resp.status_code == 200
    assert "meta" in body
    assert body["meta"]["page"] == 1
    assert body["meta"]["per_page"] == 1
    assert isinstance(body["data"], list)
    assert len(body["data"]) <= 1

def test_finance_forecast_includes_ledger_balance(client, secretary_headers):
    resp = client.get("/api/v1/ai/finance/forecast", headers=secretary_headers)
    body = resp.get_json()
    assert resp.status_code == 200
    assert "opening_balance" in body["data"]
    assert "projected_balances" in body["data"]
    assert isinstance(body["data"]["opening_balance"], float)
    assert isinstance(body["data"]["projected_balances"], list)
