"""
Complaint & Work Management entities — Epic 3.

Covers user stories:
  3.1 Raise Complaint         (Resident)
  3.2 Complaint Resolution    (Society Secretary updates status/remarks)
  3.3 Complaint Tracking      (Resident monitors their own complaints)

Also backs Story 6.7 (Smart Complaint Routing) via ComplaintAssignment,
populated by app/services/routing_service.py — a rule-based heuristic for
Sprint 1 (see that module's docstring for the Sprint-2/AI upgrade path).

Scope note: the Milestone-2 ER diagram's ComplaintAssignment also allows
assignment to a StaffMember. Staff Management (Epic 5) is out of Sprint 1
scope, so `assigned_staff_id` is included for schema fidelity but is not
populated or exposed by any Sprint 1 endpoint.
"""
from app.extensions import db
from app.models.base import SerializableMixin, utcnow


class ComplaintCategory(db.Model, SerializableMixin):
    __tablename__ = "complaint_category"

    category_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)


class Vendor(db.Model, SerializableMixin):
    __tablename__ = "vendor"

    vendor_id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(120), nullable=False)
    contact_person = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    service_type = db.Column(db.String(60))  # e.g. Plumbing, Electrical, Lift


class Complaint(db.Model, SerializableMixin):
    __tablename__ = "complaint"

    complaint_id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("resident_profile.resident_id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("complaint_category.category_id"), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(10), default="medium")  # low | medium | high
    status = db.Column(db.String(20), default="open")  # open | in-progress | resolved
    created_at = db.Column(db.DateTime, default=utcnow)

    resident = db.relationship("ResidentProfile")
    category = db.relationship("ComplaintCategory")
    assignment = db.relationship("ComplaintAssignment", backref="complaint", uselist=False)
    updates = db.relationship(
        "ComplaintUpdate", backref="complaint", order_by="ComplaintUpdate.created_at"
    )

    def to_dict(self):
        base = super().to_dict()
        base["category_name"] = self.category.name if self.category else None
        base["flat_number"] = (
            self.resident.flat.flat_number if self.resident and self.resident.flat else None
        )
        base["assigned_vendor"] = (
            self.assignment.vendor.company_name
            if self.assignment and self.assignment.vendor
            else None
        )
        base["ai_routed"] = bool(self.assignment and self.assignment.assigned_by_user is None)
        base["latest_remarks"] = self.updates[-1].remarks if self.updates else None
        return base


class ComplaintAssignment(db.Model, SerializableMixin):
    __tablename__ = "complaint_assignment"

    assignment_id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey("complaint.complaint_id"), unique=True, nullable=False)
    assigned_staff_id = db.Column(db.Integer, nullable=True)  # reserved: Epic 5, not populated in Sprint 1
    assigned_vendor_id = db.Column(db.Integer, db.ForeignKey("vendor.vendor_id"), nullable=True)
    assigned_by_user = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=True)  # null => AI/system routed
    assigned_at = db.Column(db.DateTime, default=utcnow)

    vendor = db.relationship("Vendor")


class ComplaintUpdate(db.Model, SerializableMixin):
    __tablename__ = "complaint_update"

    update_id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey("complaint.complaint_id"), nullable=False)
    updated_by = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    remarks = db.Column(db.Text)
    status_after_update = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)
