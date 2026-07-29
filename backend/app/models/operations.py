"""
Society Operations entities — Epic 5 (Sprint 2).

Covers user stories (Milestone 1, Epic 5):
  5.1 Staff Management     (Secretary manages on-site staff + attendance)
  5.2 Utility Meter Reading (Secretary logs monthly meter readings)
  5.3 Work Progress Tracking (Secretary updates vendor work; Committee views)

WorkItem reuses the existing Vendor table (from complaints.py) rather than
duplicating vendor data — the same vendors doing complaint-triggered repairs
(FixIt Plumbers, OtisCare, etc.) are the ones running larger tracked jobs
like a repaint or lift modernization.
"""
from app.extensions import db
from app.models.base import SerializableMixin, utcnow

_METER_UNIT = {"water": "kL", "electricity": "kWh"}


class StaffMember(db.Model, SerializableMixin):
    __tablename__ = "staff_member"

    staff_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    designation = db.Column(db.String(60), nullable=False)  # Housekeeping, Gardener, Security, Electrician, ...
    shift = db.Column(db.String(20), nullable=False)  # Morning | Day | Night | On-call
    phone = db.Column(db.String(20))
    present = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)


class UtilityMeterReading(db.Model, SerializableMixin):
    __tablename__ = "utility_meter_reading"

    reading_id = db.Column(db.Integer, primary_key=True)
    block_name = db.Column(db.String(60), nullable=False)  # e.g. "Block A"
    meter_type = db.Column(db.String(20), nullable=False)  # water | electricity
    previous_reading = db.Column(db.Numeric(12, 2), nullable=False)
    current_reading = db.Column(db.Numeric(12, 2), nullable=False)
    reading_month = db.Column(db.String(20), nullable=False)  # e.g. "2026-06"
    recorded_by = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        base = super().to_dict()
        base["previous_reading"] = float(self.previous_reading)
        base["current_reading"] = float(self.current_reading)
        base["unit"] = _METER_UNIT.get(self.meter_type, "")
        base["consumption"] = float(self.current_reading) - float(self.previous_reading)
        base["block_label"] = f"{self.block_name} — {self.meter_type.capitalize()}"
        return base


class WorkItem(db.Model, SerializableMixin):
    __tablename__ = "work_item"

    work_item_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendor.vendor_id"), nullable=False)
    progress_percent = db.Column(db.Integer, default=0)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default="in-progress")  # in-progress | done
    created_by = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    vendor = db.relationship("Vendor")

    def to_dict(self):
        base = super().to_dict()
        base["vendor_name"] = self.vendor.company_name if self.vendor else None
        return base
