"""
Complaint & Work Management business logic — Epic 3.

Story 3.1 Raise Complaint        -> create_complaint()
Story 3.2 Complaint Resolution   -> update_complaint()
Story 3.3 Complaint Tracking     -> list_complaints(), get_complaint()
"""
from app.extensions import db
from app.models import (
    Complaint,
    ComplaintAssignment,
    ComplaintCategory,
    ComplaintUpdate,
    Vendor,
)
from app.services import routing_service
from app.utils.errors import NotFoundError, ValidationApiError


def create_complaint(resident_id: int, data: dict) -> Complaint:
    category = ComplaintCategory.query.get(data["category_id"])
    if not category:
        raise ValidationApiError(
            "Unknown complaint category.", details={"category_id": "No such category_id exists."}
        )

    complaint = Complaint(
        resident_id=resident_id,
        category_id=data["category_id"],
        title=data["title"],
        description=data.get("description"),
        priority=data.get("priority", "medium"),
        status="open",
    )
    db.session.add(complaint)
    db.session.flush()  # need complaint.complaint_id for the assignment

    assignment = routing_service.auto_assign(complaint)

    db.session.commit()

    if assignment and assignment.vendor:
        from app.tasks.email_tasks import (
            notify_complaint_assigned,  # lazy import — see onboarding_service for why
        )

        notify_complaint_assigned.delay(
            assignment.vendor.company_name, complaint.title, complaint.complaint_id, assignment.vendor.email
        )

    return complaint


def list_complaints(resident_id: int | None = None, status: str | None = None):
    query = Complaint.query.order_by(Complaint.created_at.desc())
    if resident_id is not None:
        query = query.filter(Complaint.resident_id == resident_id)
    if status is not None:
        query = query.filter(Complaint.status == status)
    return query


def get_complaint(complaint_id: int, resident_id: int | None = None) -> Complaint:
    complaint = Complaint.query.get(complaint_id)
    if not complaint:
        raise NotFoundError(f"No complaint with id {complaint_id}.")
    if resident_id is not None and complaint.resident_id != resident_id:
        raise NotFoundError(f"No complaint with id {complaint_id}.")
    return complaint


def update_complaint(complaint_id: int, updated_by_user_id: int, data: dict) -> Complaint:
    complaint = Complaint.query.get(complaint_id)
    if not complaint:
        raise NotFoundError(f"No complaint with id {complaint_id}.")

    complaint.status = data["status"]
    update_entry = ComplaintUpdate(
        complaint_id=complaint.complaint_id,
        updated_by=updated_by_user_id,
        remarks=data["remarks"],
        status_after_update=data["status"],
    )
    db.session.add(update_entry)
    db.session.commit()
    return complaint


def reassign_complaint(complaint_id: int, updated_by_user_id: int, data: dict) -> Complaint:
    complaint = Complaint.query.get(complaint_id)
    if not complaint:
        raise NotFoundError(f"No complaint with id {complaint_id}.")

    vendor_id = data["vendor_id"]
    vendor = Vendor.query.get(vendor_id)
    if not vendor:
        raise ValidationApiError(
            "Unknown vendor.", details={"vendor_id": f"No vendor with id {vendor_id}."}
        )

    # Update or create assignment
    if complaint.assignment:
        complaint.assignment.assigned_vendor_id = vendor_id
        complaint.assignment.assigned_by_user = updated_by_user_id
        complaint.assignment.assigned_at = db.func.now()
    else:
        assignment = ComplaintAssignment(
            complaint_id=complaint.complaint_id,
            assigned_vendor_id=vendor_id,
            assigned_by_user=updated_by_user_id
        )
        db.session.add(assignment)

    # Add a remark/update trace for the reassignment
    remarks = data.get("remarks")
    if not remarks:
        remarks = f"Manually reassigned to vendor: {vendor.company_name}"
    
    update_entry = ComplaintUpdate(
        complaint_id=complaint.complaint_id,
        updated_by=updated_by_user_id,
        remarks=remarks,
        status_after_update=complaint.status,
    )
    db.session.add(update_entry)
    db.session.commit()

    from app.tasks.email_tasks import notify_complaint_assigned
    notify_complaint_assigned.delay(
        vendor.company_name, complaint.title, complaint.complaint_id, vendor.email
    )

    return complaint
