"""
Vendor management — the Vendor table already existed (used by complaint
auto-routing and work items), but had no CRUD API of its own; secretary/
treasurer had no way to register a new vendor except through a seed
script. This closes that gap.
"""
from app.extensions import db
from app.models import Vendor
from app.utils.errors import ConflictError, NotFoundError


def create_vendor(data: dict) -> Vendor:
    existing = Vendor.query.filter_by(company_name=data["company_name"]).first()
    if existing:
        raise ConflictError(f"A vendor named '{data['company_name']}' already exists.")

    vendor = Vendor(
        company_name=data["company_name"],
        contact_person=data.get("contact_person"),
        phone=data.get("phone"),
        email=data.get("email"),
        service_type=data.get("service_type"),
    )
    db.session.add(vendor)
    db.session.commit()
    return vendor


def list_vendors():
    return Vendor.query.order_by(Vendor.company_name).all()


def update_vendor(vendor_id: int, data: dict) -> Vendor:
    vendor = Vendor.query.get(vendor_id)
    if not vendor:
        raise NotFoundError(f"No vendor with id {vendor_id}.")
    for field in ("company_name", "contact_person", "phone", "email", "service_type"):
        if field in data:
            setattr(vendor, field, data[field])
    db.session.commit()
    return vendor


def delete_vendor(vendor_id: int) -> None:
    from app.models import Complaint, ComplaintAssignment, WorkItem

    vendor = Vendor.query.get(vendor_id)
    if not vendor:
        raise NotFoundError(f"No vendor with id {vendor_id}.")

    in_use = (
        ComplaintAssignment.query.filter_by(assigned_vendor_id=vendor_id).first()
        or WorkItem.query.filter_by(vendor_id=vendor_id).first()
    )
    if in_use:
        raise ConflictError(
            "Cannot delete a vendor with existing complaint assignments or work items. "
            "Reassign or remove those first."
        )
    db.session.delete(vendor)
    db.session.commit()
