"""
Finance business logic — Epic 1 (Financial Management).

Story 1.1 Record Society Expenses      -> create_expense()
Story 1.2 View Financial Dashboard     -> get_dashboard()
Story 1.3 Online Maintenance Payment   -> list_bills_for_resident(), pay_bill()
"""
from datetime import date

from sqlalchemy import func

from app.extensions import db
from app.models import Expense, ExpenseCategory, MaintenanceBill, Payment, ResidentProfile
from app.services import cache_service
from app.utils.errors import ConflictError, NotFoundError, ValidationApiError

_DASHBOARD_CACHE_KEY = "finance:dashboard"


def create_expense(recorded_by: int, data: dict) -> Expense:
    category = ExpenseCategory.query.get(data["category_id"])
    if not category:
        raise ValidationApiError(
            "Unknown expense category.", details={"category_id": "No such category_id exists."}
        )

    expense = Expense(
        category_id=data["category_id"],
        recorded_by=recorded_by,
        amount=data["amount"],
        description=data["description"],
        vendor=data.get("vendor"),
        expense_date=data["expense_date"],
        ai_categorized=data.get("ai_categorized", False),
    )
    db.session.add(expense)
    db.session.commit()
    cache_service.delete(_DASHBOARD_CACHE_KEY)  # dashboard totals just changed
    return expense


def list_expenses(page: int, per_page: int, category_id: int | None = None):
    query = Expense.query.order_by(Expense.expense_date.desc())
    if category_id is not None:
        query = query.filter(Expense.category_id == category_id)
    return query


def update_expense(expense_id: int, data: dict) -> Expense:
    expense = Expense.query.get(expense_id)
    if not expense:
        raise NotFoundError(f"No expense with id {expense_id}.")

    if "category_id" in data:
        if not ExpenseCategory.query.get(data["category_id"]):
            raise ValidationApiError(
                "Unknown expense category.", details={"category_id": "No such category_id exists."}
            )
        expense.category_id = data["category_id"]
    for field in ("amount", "description", "vendor", "expense_date"):
        if field in data:
            setattr(expense, field, data[field])

    db.session.commit()
    cache_service.delete(_DASHBOARD_CACHE_KEY)
    return expense


def delete_expense(expense_id: int) -> None:
    expense = Expense.query.get(expense_id)
    if not expense:
        raise NotFoundError(f"No expense with id {expense_id}.")
    db.session.delete(expense)
    db.session.commit()
    cache_service.delete(_DASHBOARD_CACHE_KEY)


def get_dashboard() -> dict:
    """Story 1.2 — aggregated numbers a Society Secretary / Treasurer / Committee
    member needs at a glance. Cached briefly (Redis) since it's a handful of
    aggregate queries that don't need to be recomputed on every single
    dashboard view — see cache_service for the fail-safe-to-a-cache-miss behaviour."""
    cached = cache_service.get_json(_DASHBOARD_CACHE_KEY)
    if cached is not None:
        return cached

    total_expenses = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).scalar()

    collected = db.session.query(
        func.coalesce(func.sum(Payment.amount_paid), 0)
    ).scalar()

    expected = db.session.query(
        func.coalesce(func.sum(MaintenanceBill.amount), 0)
    ).scalar()

    pending_bills = MaintenanceBill.query.filter(MaintenanceBill.status == "pending").count()

    by_category_rows = (
        db.session.query(ExpenseCategory.category_name, func.coalesce(func.sum(Expense.amount), 0))
        .join(Expense, Expense.category_id == ExpenseCategory.category_id, isouter=True)
        .group_by(ExpenseCategory.category_name)
        .all()
    )

    result = {
        "total_expenses": float(total_expenses),
        "total_collected": float(collected),
        "total_expected": float(expected),
        "pending_bill_count": pending_bills,
        "expense_by_category": [
            {"category": name, "amount": float(amount)} for name, amount in by_category_rows
        ],
    }
    cache_service.set_json(_DASHBOARD_CACHE_KEY, result, ttl_seconds=300)
    return result


def list_bills_for_resident(resident_id: int):
    return (
        MaintenanceBill.query.filter_by(resident_id=resident_id)
        .order_by(MaintenanceBill.due_date.desc())
    )


def list_all_bills(status: str | None = None):
    """Treasurer/secretary/committee view across the whole society (as
    opposed to list_bills_for_resident, which is scoped to one resident)."""
    query = MaintenanceBill.query.order_by(MaintenanceBill.bill_month.desc())
    if status is not None:
        query = query.filter(MaintenanceBill.status == status)
    return query


def get_ledger_balance() -> float:
    collected = db.session.query(func.coalesce(func.sum(Payment.amount_paid), 0)).scalar()
    expenses = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).scalar()
    return float(collected) - float(expenses)


def pay_bill(bill_id: int, resident_id: int, data: dict) -> Payment:
    bill = MaintenanceBill.query.get(bill_id)
    if not bill:
        raise NotFoundError(f"No maintenance bill with id {bill_id}.")
    if bill.resident_id != resident_id:
        raise NotFoundError(f"No maintenance bill with id {bill_id}.")  # avoid leaking others' bill IDs
    if bill.status == "paid":
        raise ConflictError("This maintenance bill has already been paid.")

    payment = Payment(
        bill_id=bill.bill_id,
        amount_paid=bill.amount,
        payment_method=data["payment_method"],
        transaction_ref=data["transaction_ref"],
    )
    bill.status = "paid"
    db.session.add(payment)
    db.session.commit()
    cache_service.delete(_DASHBOARD_CACHE_KEY)  # dashboard totals just changed
    return payment
