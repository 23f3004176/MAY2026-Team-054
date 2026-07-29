"""
Security & Visitor Management entities — Epic 2.

Covers user stories:
  2.1 Visitor Entry Verification (Security Guard verifies OTP)
  2.2 Visitor Approval            (Resident pre-approves a visitor)
  2.3 Courier Tracking            (Security Guard records deliveries)

Sprint 2 extension: the Milestone 2 frontend prototype (VisitorsView.vue,
PreApproveView.vue) models two flows beyond the literal Milestone 1 story
text, so VisitorPass grew two extra fields to cover them without a second
table:

  - pass_type = "single_visit" (default): the original OTP flow — resident
    pre-approves one visit, guard verifies the OTP at the gate.
  - pass_type = "recurring": a standing pass (e.g. daily house help) with a
    persistent `pass_code` (e.g. "GV-2291") and a `valid_until` date instead
    of a one-time OTP. Verifying it does not consume it — it can be reused
    until valid_until.

`initiated_by_role` distinguishes a resident's own pre-approval from a
security guard logging an unannounced walk-in directly (the guard is
physically looking at the visitor, so no OTP round-trip is needed — the
pass is created already 'verified').
"""
from app.extensions import db
from app.models.base import SerializableMixin, utcnow


class Visitor(db.Model, SerializableMixin):
    __tablename__ = "visitor"

    visitor_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    id_proof = db.Column(db.String(80))  # e.g. "Aadhaar-XXXX1234"


class VisitorPass(db.Model, SerializableMixin):
    __tablename__ = "visitor_pass"

    pass_id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("resident_profile.resident_id"), nullable=False)
    visitor_id = db.Column(db.Integer, db.ForeignKey("visitor.visitor_id"), nullable=False)
    visit_date = db.Column(db.DateTime, nullable=True)  # single_visit only
    purpose = db.Column(db.String(120))
    status = db.Column(db.String(20), default="awaiting")  # awaiting | verified | inside | expired
    created_at = db.Column(db.DateTime, default=utcnow)

    pass_type = db.Column(db.String(20), default="single_visit")  # single_visit | recurring
    valid_until = db.Column(db.Date, nullable=True)  # recurring only
    pass_code = db.Column(db.String(20), unique=True, nullable=True)  # recurring only, e.g. "GV-2291"
    last_used_at = db.Column(db.DateTime, nullable=True)  # recurring only — updated on each successful use
    initiated_by_role = db.Column(db.String(20), default="resident")  # resident | security

    visitor = db.relationship("Visitor")
    resident = db.relationship("ResidentProfile")
    otp = db.relationship("VisitorOTP", backref="visitor_pass", uselist=False)

    def to_dict(self):
        base = super().to_dict()
        base["visitor_name"] = self.visitor.name if self.visitor else None
        base["flat_number"] = (
            self.resident.flat.flat_number if self.resident and self.resident.flat else None
        )
        return base


class VisitorOTP(db.Model, SerializableMixin):
    __tablename__ = "visitor_otp"

    otp_id = db.Column(db.Integer, primary_key=True)
    pass_id = db.Column(db.Integer, db.ForeignKey("visitor_pass.pass_id"), unique=True, nullable=False)
    verified_by = db.Column(db.Integer, db.ForeignKey("user.user_id"))
    otp_code = db.Column(db.String(10), nullable=False)
    verified_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default="pending")  # pending | verified | failed


class Courier(db.Model, SerializableMixin):
    __tablename__ = "courier"

    courier_id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("resident_profile.resident_id"), nullable=False)
    courier_partner = db.Column(db.String(60), nullable=False)
    tracking_number = db.Column(db.String(80))
    received_at = db.Column(db.DateTime, default=utcnow)
    status = db.Column(db.String(20), default="at-gate")  # at-gate | collected

    resident = db.relationship("ResidentProfile")

    def to_dict(self):
        base = super().to_dict()
        base["flat_number"] = (
            self.resident.flat.flat_number if self.resident and self.resident.flat else None
        )
        return base
