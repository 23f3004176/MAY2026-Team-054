"""
Full feature audit — exercises every endpoint across every epic with the
appropriate role, and prints a clean PASS/FAIL/GAP report. Not a pytest
file (pytest already covers correctness in isolation) — this is an
end-to-end smoke pass simulating a real usage sequence, the way a reviewer
clicking through the whole app would.

Run from the backend/ root:
    python scripts/audit_features.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sys
from app import create_app
from app.extensions import db
from app.seed import run_seed

app = create_app("testing")
with app.app_context():
    db.create_all()
    run_seed()

client = app.test_client()
results = []


def check(label, condition, note=""):
    status = "PASS" if condition else "FAIL"
    results.append((status, label, note))
    print(f"[{status}] {label}" + (f"  ({note})" if note and status == "FAIL" else ""))


def login(email):
    r = client.post("/api/v1/auth/login", json={"email": email, "password": "Habitia@123"})
    if r.status_code != 200:
        return None
    return {"Authorization": f"Bearer {r.get_json()['data']['access_token']}"}

secretary = login("secretary@habitia.test")
treasurer = login("treasurer@habitia.test")
security = login("security@habitia.test")
resident = login("resident@habitia.test")
karan = login("karan.mehta@habitia.test")
committee = login("committee@habitia.test")

check("Auth: all 5 seeded demo accounts log in", all([secretary, treasurer, security, resident, committee]))

# ---------------- Epic 1: Finance ----------------
r = client.post("/api/v1/expenses", headers=treasurer, json={"category_id": 1, "amount": 999, "description": "Audit expense", "expense_date": "2026-07-26"})
check("Finance: treasurer creates expense", r.status_code == 201, r.get_json())

r = client.get("/api/v1/expenses", headers=secretary)
check("Finance: secretary lists expenses", r.status_code == 200 and r.get_json()["meta"]["total"] > 0)

r = client.get("/api/v1/finance/dashboard", headers=committee)
check("Finance: committee views dashboard", r.status_code == 200 and "total_expenses" in r.get_json()["data"])

r = client.get("/api/v1/bills/my", headers=resident)
bills = r.get_json()["data"] if r.status_code == 200 else []
check("Finance: resident lists own bills", r.status_code == 200 and len(bills) > 0)

pending_bill = next((b for b in bills if b["status"] == "pending"), None)
if pending_bill:
    r = client.post(f"/api/v1/bills/{pending_bill['bill_id']}/pay", headers=resident, json={"payment_method": "upi", "transaction_ref": "AUDIT-1"})
    check("Finance: resident pays maintenance bill", r.status_code == 201, r.get_json())
else:
    check("Finance: resident pays maintenance bill", False, "no pending bill found in seed data")

# ---------------- Epic 2: Security & Visitors ----------------
r = client.post("/api/v1/visitor-passes", headers=resident, json={"visitor_name": "Audit Guest", "purpose": "Test", "visit_date": "2026-07-27T10:00:00"})
pass_data = r.get_json()["data"] if r.status_code == 201 else {}
check("Security: resident creates single-visit pass with OTP", r.status_code == 201 and "otp_code" in pass_data)

if pass_data.get("pass_id"):
    r = client.post(f"/api/v1/visitor-passes/{pass_data['pass_id']}/verify-otp", headers=security, json={"otp_code": pass_data["otp_code"]})
    check("Security: guard verifies OTP", r.status_code == 200 and r.get_json()["data"]["status"] == "verified")
    r = client.patch(f"/api/v1/visitor-passes/{pass_data['pass_id']}/mark-inside", headers=security)
    check("Security: guard marks visitor inside", r.status_code == 200 and r.get_json()["data"]["status"] == "inside")

r = client.post("/api/v1/visitor-passes", headers=resident, json={"visitor_name": "Daily Help", "purpose": "Cleaning", "recurring": True, "valid_until": "2026-12-31"})
recurring_pass = r.get_json()["data"] if r.status_code == 201 else {}
check("Security: resident creates recurring pass with pass_code", r.status_code == 201 and "pass_code" in recurring_pass)

r = client.post("/api/v1/visitor-passes/walk-in", headers=security, json={"flat_number": "B-1204", "visitor_name": "Walk-in Guest", "purpose": "Delivery"})
check("Security: guard logs walk-in visitor (pre-verified)", r.status_code == 201 and r.get_json()["data"]["status"] == "verified")

r = client.post("/api/v1/couriers", headers=security, json={"flat_number": "B-1204", "courier_partner": "AuditCourier"})
courier = r.get_json()["data"] if r.status_code == 201 else {}
check("Security: guard logs courier", r.status_code == 201)
if courier.get("courier_id"):
    r = client.patch(f"/api/v1/couriers/{courier['courier_id']}/collect", headers=security)
    check("Security: courier marked collected", r.status_code == 200 and r.get_json()["data"]["status"] == "collected")

r = client.get("/api/v1/visitor-passes", headers=security)
check("Security: guard lists all passes without OTP leakage", r.status_code == 200 and all("otp_code" not in p for p in r.get_json()["data"]))

# ---------------- Epic 3: Complaints ----------------
r = client.post("/api/v1/complaints", headers=resident, json={"category_id": 1, "title": "Audit complaint plumbing"})
complaint = r.get_json()["data"] if r.status_code == 201 else {}
check("Complaints: resident raises complaint", r.status_code == 201)
check("Complaints: auto-routing assigns a vendor", complaint.get("assigned_vendor") is not None, complaint)

if complaint.get("complaint_id"):
    r = client.patch(f"/api/v1/complaints/{complaint['complaint_id']}", headers=secretary, json={"status": "resolved", "remarks": "Audit resolved"})
    check("Complaints: secretary resolves complaint", r.status_code == 200 and r.get_json()["data"]["status"] == "resolved")

r = client.get("/api/v1/complaints", headers=resident)
check("Complaints: resident sees only own complaints", r.status_code == 200 and all(c["flat_number"] == "B-1204" for c in r.get_json()["data"]))

# ---------------- Epic 4: Community ----------------
r = client.post("/api/v1/announcements", headers=secretary, json={"title": "Audit Announcement", "body": "Testing announcement creation end to end."})
check("Community: secretary posts announcement", r.status_code == 201)

r = client.get("/api/v1/announcements", headers=resident)
check("Community: resident views announcements", r.status_code == 200 and len(r.get_json()["data"]) > 0)

import io
data = {"category": "Legal", "file": (io.BytesIO(b"%PDF-1.4 audit"), "audit.pdf")}
r = client.post("/api/v1/documents", headers=secretary, data=data, content_type="multipart/form-data")
doc = r.get_json()["data"] if r.status_code == 201 else {}
check("Community: secretary uploads document", r.status_code == 201)
if doc.get("document_id"):
    r = client.get(f"/api/v1/documents/{doc['document_id']}/download", headers=resident)
    check("Community: resident downloads document", r.status_code == 200 and r.data.startswith(b"%PDF"))

r = client.post("/api/v1/polls", headers=committee, json={"question": "Audit poll question?", "closes_on": "2026-12-31", "options": ["Yes", "No"]})
poll = r.get_json()["data"] if r.status_code == 201 else {}
check("Community: committee creates poll", r.status_code == 201)
if poll.get("poll_id"):
    opt_id = poll["options"][0]["option_id"]
    r = client.post(f"/api/v1/polls/{poll['poll_id']}/vote", headers=resident, json={"option_id": opt_id})
    check("Community: resident votes on poll", r.status_code == 200 and r.get_json()["data"]["voted"] is True)
    r2 = client.get("/api/v1/polls", headers=karan)
    karan_view = next(p for p in r2.get_json()["data"] if p["poll_id"] == poll["poll_id"])
    check("Community: vote is per-user, not global", karan_view["voted"] is False)

# ---------------- Epic 5: Operations ----------------
r = client.post("/api/v1/staff", headers=secretary, json={"name": "Audit Staffer", "designation": "Gardener", "shift": "Morning"})
staff = r.get_json()["data"] if r.status_code == 201 else {}
check("Operations: secretary adds staff", r.status_code == 201)
if staff.get("staff_id"):
    r = client.patch(f"/api/v1/staff/{staff['staff_id']}/toggle-present", headers=secretary)
    check("Operations: secretary toggles staff attendance", r.status_code == 200 and r.get_json()["data"]["present"] is False)

r = client.post("/api/v1/utility-readings", headers=secretary, json={"block_name": "Audit Block", "meter_type": "water", "previous_reading": 100, "current_reading": 150, "reading_month": "2026-07"})
check("Operations: secretary logs meter reading", r.status_code == 201)

r = client.post("/api/v1/work-items", headers=secretary, json={"title": "Audit work item", "vendor_id": 1, "due_date": "2026-08-01"})
work = r.get_json()["data"] if r.status_code == 201 else {}
check("Operations: secretary creates work item", r.status_code == 201)
if work.get("work_item_id"):
    r = client.patch(f"/api/v1/work-items/{work['work_item_id']}/progress", headers=secretary, json={"progress_percent": 100})
    check("Operations: progress reaching 100 marks done", r.status_code == 200 and r.get_json()["data"]["status"] == "done")
    r = client.get("/api/v1/work-items", headers=committee)
    check("Operations: committee views work items (read-only)", r.status_code == 200)

# ---------------- Epic 6: AI ----------------
r = client.post("/api/v1/ai/chat", headers=resident, json={"message": "test"})
check("AI: chat endpoint reachable (expect 503 without key)", r.status_code == 503 and r.get_json()["error"]["code"] == "AI_SERVICE_UNAVAILABLE", r.get_json())

r = client.get("/api/v1/ai/finance/forecast", headers=treasurer)
check("AI: forecast works with ZERO api key (real stats)", r.status_code == 200 and "projected_expenses" in r.get_json()["data"])

r = client.post("/api/v1/ai/receipts/scan", headers=treasurer, data={}, content_type="multipart/form-data")
check("AI: receipt scan validates input before calling provider", r.status_code == 400)

r = client.post("/api/v1/ai/reports/financial-summary", headers=secretary)
check("AI: financial summary reachable (expect 503 without key)", r.status_code == 503)

r = client.post("/api/v1/ai/reports/mom", headers=secretary, json={"notes": "Audit meeting notes long enough to pass validation."})
check("AI: MoM generation reachable (expect 503 without key)", r.status_code == 503)

# ---------------- Meta ----------------
r = client.get("/api/v1/meta/expense-categories", headers=resident)
check("Meta: expense category lookup", r.status_code == 200 and len(r.get_json()["data"]) == 5)
r = client.get("/api/v1/meta/complaint-categories", headers=resident)
check("Meta: complaint category lookup", r.status_code == 200 and len(r.get_json()["data"]) == 6)

# ---------------- Cross-cutting RBAC spot checks ----------------
r = client.post("/api/v1/expenses", headers=resident, json={"category_id": 1, "amount": 1, "description": "should fail", "expense_date": "2026-07-26"})
check("RBAC: resident blocked from creating expense", r.status_code == 403)
r = client.get("/api/v1/staff", headers=resident)
check("RBAC: resident blocked from staff list", r.status_code == 403)
r = client.get("/api/v1/utility-readings", headers=resident)
check("RBAC: resident blocked from utility readings", r.status_code == 403)

# ---------------- Summary ----------------
passed = sum(1 for s, _, _ in results if s == "PASS")
failed = sum(1 for s, _, _ in results if s == "FAIL")
print(f"\n{'='*60}\nTOTAL: {passed} passed, {failed} failed out of {len(results)} checks\n{'='*60}")
if failed:
    print("\nFAILURES:")
    for s, label, note in results:
        if s == "FAIL":
            print(f"  - {label}: {note}")
sys.exit(1 if failed else 0)
