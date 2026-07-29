"""
Smart Complaint Routing — Story 6.7 (Epic 6: AI-Powered Features), prototype.

Epic 6 as a whole is out of Sprint 1 scope (it needs real GenAI integration
work, planned for Sprint 2 / Milestone 4 per the sprint schedule). However,
complaint routing is cheap to prototype now with a deterministic, auditable
rule: category -> preferred vendor's service_type. This mirrors the
`routing` lookup table already used in the Milestone 2 frontend prototype
(src/stores/data.js::addComplaint), so Sprint 2 integration will see
consistent behaviour between the mock and the real API.

Upgrade path (Sprint 2): replace CATEGORY_TO_SERVICE_TYPE with a
classifier call (embedding similarity over historical resolutions, or an
LLM prompt) that also considers vendor workload/rating — the
ComplaintAssignment.assigned_by_user=None convention (meaning
"system/AI-assigned" rather than a human secretary) stays the same either
way, so no API contract change is needed.
"""
from app.extensions import db
from app.models import ComplaintAssignment, Vendor
from app.models.base import utcnow

CATEGORY_TO_SERVICE_TYPE = {
    "Plumbing": "Plumbing",
    "Electrical": "Electrical",
    "Lift": "Lift",
    "Housekeeping": "Housekeeping",
    "Security": "Security",
    "Other": None,
}


def auto_assign(complaint) -> ComplaintAssignment | None:
    """Best-effort rule-based vendor assignment. Returns None (and leaves the
    complaint unassigned) if the category has no mapped vendor, or no vendor
    of that service_type is on file yet — a human can still assign manually
    via the Story 3.2 update endpoint."""
    category_name = complaint.category.name if complaint.category else None
    service_type = CATEGORY_TO_SERVICE_TYPE.get(category_name)
    if not service_type:
        return None

    vendor = Vendor.query.filter_by(service_type=service_type).first()
    if not vendor:
        return None

    assignment = ComplaintAssignment(
        complaint_id=complaint.complaint_id,
        assigned_vendor_id=vendor.vendor_id,
        assigned_by_user=None,  # None == system/AI-routed, distinguishes from a manual secretary assignment
        assigned_at=utcnow(),
    )
    db.session.add(assignment)
    return assignment
