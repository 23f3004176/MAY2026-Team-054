"""
Import every model here so a single `from app import models` (done once in
the app factory) registers all tables with SQLAlchemy's metadata before
`db.create_all()` runs. Also gives routes/services a short import path,
e.g. `from app.models import User, Complaint`.
"""
from app.models.community import Announcement, Document, Poll, PollOption, PollVote
from app.models.complaints import (
    Complaint,
    ComplaintAssignment,
    ComplaintCategory,
    ComplaintUpdate,
    Vendor,
)
from app.models.finance import Expense, ExpenseCategory, MaintenanceBill, Payment
from app.models.operations import StaffMember, UtilityMeterReading, WorkItem
from app.models.security import Courier, Visitor, VisitorOTP, VisitorPass
from app.models.society import Flat, Society
from app.models.user import ResidentProfile, Role, User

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
