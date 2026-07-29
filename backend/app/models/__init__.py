"""
Import every model here so a single `from app import models` (done once in
the app factory) registers all tables with SQLAlchemy's metadata before
`db.create_all()` runs. Also gives routes/services a short import path,
e.g. `from app.models import User, Complaint`.
"""
from app.models.society import Society, Flat
from app.models.user import Role, User, ResidentProfile
from app.models.finance import ExpenseCategory, Expense, MaintenanceBill, Payment
from app.models.security import Visitor, VisitorPass, VisitorOTP, Courier
from app.models.complaints import (
    ComplaintCategory,
    Vendor,
    Complaint,
    ComplaintAssignment,
    ComplaintUpdate,
)
from app.models.community import Announcement, Document, Poll, PollOption, PollVote
from app.models.operations import StaffMember, UtilityMeterReading, WorkItem

__all__ = [
    "Society",
    "Flat",
    "Role",
    "User",
    "ResidentProfile",
    "ExpenseCategory",
    "Expense",
    "MaintenanceBill",
    "Payment",
    "Visitor",
    "VisitorPass",
    "VisitorOTP",
    "Courier",
    "ComplaintCategory",
    "Vendor",
    "Complaint",
    "ComplaintAssignment",
    "ComplaintUpdate",
    "Announcement",
    "Document",
    "Poll",
    "PollOption",
    "PollVote",
    "StaffMember",
    "UtilityMeterReading",
    "WorkItem",
]
