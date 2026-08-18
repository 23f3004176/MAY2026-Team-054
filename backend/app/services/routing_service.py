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


import json

from app.services import ai_client


def auto_assign(complaint) -> ComplaintAssignment | None:
    """Uses an LLM to select the best vendor, falling back to rule-based
    routing if the AI service is unavailable or errors out."""
    category_name = complaint.category.name if complaint.category else None
    
    vendors = Vendor.query.all()
    if not vendors:
        return None

    vendor_list = [
        {"vendor_id": v.vendor_id, "company_name": v.company_name, "service_type": v.service_type}
        for v in vendors
    ]

    prompt = (
        f"A new resident complaint has been filed.\n"
        f"Category: {category_name}\n"
        f"Title: {complaint.title}\n"
        f"Description: {complaint.description or 'None'}\n\n"
        f"Here are the available vendors:\n{json.dumps(vendor_list)}\n\n"
        f"Select the best vendor for this complaint based on the service_type. "
        f"Respond ONLY with a valid JSON object of the form: {{\"vendor_id\": int_or_null}}. "
        f"If no vendor is suitable, return {{\"vendor_id\": null}}."
    )

    vendor_id = None
    try:
        raw_response = ai_client.generate_text(prompt=prompt, max_output_tokens=100, feature="routing")
        import re
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_response.strip(), flags=re.MULTILINE).strip()
        result = json.loads(cleaned)
        vendor_id = result.get("vendor_id")
    except Exception:
        pass  # Fallback to rule-based

    if not vendor_id:
        service_type = CATEGORY_TO_SERVICE_TYPE.get(category_name)
        if service_type:
            v = Vendor.query.filter_by(service_type=service_type).first()
            vendor_id = v.vendor_id if v else None

    if not vendor_id:
        return None

    assignment = ComplaintAssignment(
        complaint_id=complaint.complaint_id,
        assigned_vendor_id=vendor_id,
        assigned_by_user=None,  # None == system/AI-routed, distinguishes from a manual secretary assignment
        assigned_at=utcnow(),
    )
    db.session.add(assignment)
    return assignment
