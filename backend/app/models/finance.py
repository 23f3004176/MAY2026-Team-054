"""
Finance entities — Epic 1 (Financial Management).

Covers user stories:
  1.1 Record Society Expenses      (Cashier/Treasurer)
  1.2 View Financial Dashboard     (Society Secretary)
  1.3 Online Maintenance Payment   (Resident)

Note: `receipt_scan_id` on Expense (AI receipt-scanning, Story 6.2) is
intentionally deferred — Epic 6 (AI features) is out of Sprint 1 scope per
the sprint plan. The column is easy to add without a breaking migration
later since we're additive-only.
"""
from app.extensions import db
from app.models.base import SerializableMixin, utcnow


class ExpenseCategory(db.Model, SerializableMixin):
    __tablename__ = "expense_category"

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(60), unique=True, nullable=False)
    description = db.Column(db.Text)


class Expense(db.Model, SerializableMixin):
    __tablename__ = "expense"

    expense_id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("expense_category.category_id"), nullable=False)
    recorded_by = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    description = db.Column(db.Text)
    vendor = db.Column(db.String(120))
    expense_date = db.Column(db.Date, nullable=False)
    ai_categorized = db.Column(db.Boolean, default=False)  # true when sourced from the AI receipt scanner (Epic 6)
    created_at = db.Column(db.DateTime, default=utcnow)

    category = db.relationship("ExpenseCategory")
    recorded_by_user = db.relationship("User")

    def to_dict(self):
        base = super().to_dict()
        base["amount"] = float(self.amount)
        base["category_name"] = self.category.category_name if self.category else None
        base["recorded_by_name"] = self.recorded_by_user.name if self.recorded_by_user else None
        return base


class MaintenanceBill(db.Model, SerializableMixin):
    __tablename__ = "maintenance_bill"

    bill_id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("resident_profile.resident_id"), nullable=False)
    bill_month = db.Column(db.String(20), nullable=False)  # e.g. "2026-07"
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default="pending")  # pending | paid | overdue
    generated_at = db.Column(db.DateTime, default=utcnow)

    payment = db.relationship("Payment", backref="bill", uselist=False)

    def to_dict(self):
        base = super().to_dict()
        base["amount"] = float(self.amount)
        if self.payment:
            base["paid_on"] = self.payment.payment_date.date().isoformat()
            base["payment_method"] = self.payment.payment_method
        else:
            base["paid_on"] = None
            base["payment_method"] = None
        return base


class Payment(db.Model, SerializableMixin):
    __tablename__ = "payment"

    payment_id = db.Column(db.Integer, primary_key=True)
    bill_id = db.Column(db.Integer, db.ForeignKey("maintenance_bill.bill_id"), unique=True, nullable=False)
    amount_paid = db.Column(db.Numeric(12, 2), nullable=False)
    payment_method = db.Column(db.String(30), nullable=False)  # upi | card | netbanking | cash
    transaction_ref = db.Column(db.String(80), nullable=False)
    payment_date = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        base = super().to_dict()
        base["amount_paid"] = float(self.amount_paid)
        return base
