"""
Finance routes — Epic 1 (Financial Management).

    POST /api/v1/expenses              Story 1.1 (treasurer)
    GET  /api/v1/expenses              supporting list/filter (treasurer, secretary, committee)
    GET  /api/v1/finance/dashboard     Story 1.2 (secretary, treasurer, committee)
    GET  /api/v1/bills/my              supporting — Resident's own dues (resident)
    POST /api/v1/bills/<bill_id>/pay   Story 1.3 (resident)
"""
from flask import Blueprint, request

from app.schemas.finance import (
    ExpenseCreateSchema,
    ExpenseUpdateSchema,
    PaymentCreateSchema,
)
from app.services import finance_service
from app.utils.context import get_resident_profile_or_404
from app.utils.decorators import current_user_id, roles_required
from app.utils.responses import created, no_content, ok, paginate_query

bp = Blueprint("finance", __name__, url_prefix="/api/v1")

expense_create_schema = ExpenseCreateSchema()
expense_update_schema = ExpenseUpdateSchema()
payment_create_schema = PaymentCreateSchema()


@bp.route("/expenses", methods=["POST"])
@roles_required("treasurer", "secretary")
def create_expense():
    data = expense_create_schema.load(request.get_json(silent=True) or {})
    expense = finance_service.create_expense(recorded_by=current_user_id(), data=data)
    return created(data=expense.to_dict())


@bp.route("/expenses", methods=["GET"])
@roles_required("treasurer", "secretary", "committee")
def list_expenses():
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=20, type=int)
    category_id = request.args.get("category_id", type=int)

    query = finance_service.list_expenses(page, per_page, category_id=category_id)
    items, meta = paginate_query(query, page, per_page)
    return ok(data=[e.to_dict() for e in items], meta=meta)


@bp.route("/expenses/<int:expense_id>", methods=["PATCH"])
@roles_required("treasurer", "secretary")
def update_expense(expense_id):
    data = expense_update_schema.load(request.get_json(silent=True) or {})
    expense = finance_service.update_expense(expense_id, data)
    return ok(data=expense.to_dict())


@bp.route("/expenses/<int:expense_id>", methods=["DELETE"])
@roles_required("treasurer", "secretary")
def delete_expense(expense_id):
    finance_service.delete_expense(expense_id)
    return no_content()


@bp.route("/finance/dashboard", methods=["GET"])
@roles_required("secretary", "treasurer", "committee")
def finance_dashboard():
    return ok(data=finance_service.get_dashboard())


@bp.route("/bills/my", methods=["GET"])
@roles_required("resident")
def my_bills():
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=20, type=int)
    profile = get_resident_profile_or_404(current_user_id())
    query = finance_service.list_bills_for_resident(profile.resident_id)
    items, meta = paginate_query(query, page, per_page)
    return ok(data=[b.to_dict() for b in items], meta=meta)


@bp.route("/bills", methods=["GET"])
@roles_required("treasurer", "secretary", "committee")
def list_all_bills():
    status = request.args.get("status")
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=20, type=int)
    query = finance_service.list_all_bills(status=status)
    items, meta = paginate_query(query, page, per_page)
    return ok(data=[b.to_dict() for b in items], meta=meta)


@bp.route("/bills/generate", methods=["POST"])
@roles_required("treasurer", "secretary")
def generate_bills():
    """On-demand trigger for the same logic Celery Beat runs automatically
    on the 1st of each month (app/services/scheduled_task_service.py) —
    useful the first time a real society goes live mid-month, or to
    manually re-run if Beat didn't fire for some reason. Idempotent: safe
    to call more than once in the same month."""
    from app.services import scheduled_task_service

    result = scheduled_task_service.generate_monthly_maintenance_bills()
    return created(data=result)


@bp.route("/bills/<int:bill_id>/pay", methods=["POST"])
@roles_required("resident")
def pay_bill(bill_id):
    data = payment_create_schema.load(request.get_json(silent=True) or {})
    profile = get_resident_profile_or_404(current_user_id())
    payment = finance_service.pay_bill(bill_id, profile.resident_id, data)
    return created(data=payment.to_dict())
