"""
Tests for manual complaint reassignment
"""

def test_secretary_can_reassign_complaint(client, secretary_headers):
    # Reassign complaint 1 (which belongs to a resident)
    resp = client.patch(
        "/api/v1/complaints/1/reassign",
        headers=secretary_headers,
        json={"vendor_id": 2, "remarks": "Reassigned due to unavailability"},
    )
    body = resp.get_json()

    assert resp.status_code == 200
    assert body["data"]["assigned_vendor"] == "BrightSpark Electricals"
    assert body["data"]["ai_routed"] is False
    assert body["data"]["latest_remarks"] == "Reassigned due to unavailability"


def test_resident_cannot_reassign_complaint(client, resident_headers):
    resp = client.patch(
        "/api/v1/complaints/1/reassign",
        headers=resident_headers,
        json={"vendor_id": 2, "remarks": "I want someone else"},
    )
    assert resp.status_code == 403


def test_reassign_to_unknown_vendor_returns_400(client, secretary_headers):
    resp = client.patch(
        "/api/v1/complaints/1/reassign",
        headers=secretary_headers,
        json={"vendor_id": 999},
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "VALIDATION_ERROR"
