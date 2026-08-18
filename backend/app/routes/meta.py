"""
Meta / lookup routes.

The frontend mock refers to categories by name (e.g. "Plumbing"), but the
real API's create endpoints take a category_id FK. These read-only
endpoints let the frontend adapter (stores/data.js) resolve name -> id
once at hydration time instead of hardcoding IDs that could drift from
the seed data. The POST endpoints let a secretary add categories beyond
the seeded five/six without a database script.
"""
from flask import Blueprint, request

from app.extensions import db
from app.models import ComplaintCategory, ExpenseCategory
from app.schemas.vendors import (
    ComplaintCategoryCreateSchema,
    ExpenseCategoryCreateSchema,
)
from app.utils.decorators import any_authenticated_user, roles_required
from app.utils.errors import ConflictError
from app.utils.responses import created, ok

bp = Blueprint("meta", __name__, url_prefix="/api/v1/meta")

expense_category_create_schema = ExpenseCategoryCreateSchema()
complaint_category_create_schema = ComplaintCategoryCreateSchema()


@bp.route("/expense-categories", methods=["GET"])
@any_authenticated_user
def expense_categories():
    categories = ExpenseCategory.query.order_by(ExpenseCategory.category_name).all()
    return ok(data=[{"id": c.category_id, "name": c.category_name} for c in categories])


@bp.route("/expense-categories", methods=["POST"])
@roles_required("secretary", "treasurer")
def create_expense_category():
    data = expense_category_create_schema.load(request.get_json(silent=True) or {})
    if ExpenseCategory.query.filter_by(category_name=data["category_name"]).first():
        raise ConflictError(f"Expense category '{data['category_name']}' already exists.")
    category = ExpenseCategory(category_name=data["category_name"], description=data.get("description"))
    db.session.add(category)
    db.session.commit()
    return created(data={"id": category.category_id, "name": category.category_name})


@bp.route("/complaint-categories", methods=["GET"])
@any_authenticated_user
def complaint_categories():
    categories = ComplaintCategory.query.order_by(ComplaintCategory.name).all()
    return ok(data=[{"id": c.category_id, "name": c.name} for c in categories])


@bp.route("/complaint-categories", methods=["POST"])
@roles_required("secretary")
def create_complaint_category():
    data = complaint_category_create_schema.load(request.get_json(silent=True) or {})
    if ComplaintCategory.query.filter_by(name=data["name"]).first():
        raise ConflictError(f"Complaint category '{data['name']}' already exists.")
    category = ComplaintCategory(name=data["name"])
    db.session.add(category)
    db.session.commit()
    return created(data={"id": category.category_id, "name": category.name})
