"""
Onboarding & administration routes — secretary-only. This is what replaces
`flask seed`'s hardcoded demo data with real society setup: name the
society, add real flats, create real accounts for real residents/staff.

    GET/PATCH /api/v1/society        Society settings (singleton)
    POST/GET  /api/v1/flats          Flat management
    PATCH/DEL /api/v1/flats/<id>
    POST/GET  /api/v1/users          Real account creation
    PATCH     /api/v1/users/<id>     Activate/suspend
"""
from flask import Blueprint, request

from app.schemas.onboarding import (
    FlatCreateSchema,
    FlatUpdateSchema,
    SocietyUpdateSchema,
    UserCreateSchema,
    UserUpdateSchema,
)
from app.services import onboarding_service
from app.utils.decorators import roles_required
from app.utils.responses import created, no_content, ok

bp = Blueprint("onboarding", __name__, url_prefix="/api/v1")

society_update_schema = SocietyUpdateSchema()
flat_create_schema = FlatCreateSchema()
flat_update_schema = FlatUpdateSchema()
user_create_schema = UserCreateSchema()
user_update_schema = UserUpdateSchema()


# ---------------------------------------------------------------------------
# Society
# ---------------------------------------------------------------------------
@bp.route("/society", methods=["GET"])
@roles_required("secretary")
def get_society():
    society = onboarding_service.get_or_create_society()
    return ok(data=society.to_dict())


@bp.route("/society", methods=["PATCH"])
@roles_required("secretary")
def update_society():
    data = society_update_schema.load(request.get_json(silent=True) or {})
    society = onboarding_service.update_society(data)
    return ok(data=society.to_dict())


# ---------------------------------------------------------------------------
# Flats
# ---------------------------------------------------------------------------
@bp.route("/flats", methods=["POST"])
@roles_required("secretary")
def create_flat():
    data = flat_create_schema.load(request.get_json(silent=True) or {})
    flat = onboarding_service.create_flat(data)
    return created(data=flat.to_dict())


@bp.route("/flats", methods=["GET"])
@roles_required("secretary")
def list_flats():
    flats = onboarding_service.list_flats()
    return ok(data=[f.to_dict() for f in flats])


@bp.route("/flats/<int:flat_id>", methods=["PATCH"])
@roles_required("secretary")
def update_flat(flat_id):
    data = flat_update_schema.load(request.get_json(silent=True) or {})
    flat = onboarding_service.update_flat(flat_id, data)
    return ok(data=flat.to_dict())


@bp.route("/flats/<int:flat_id>", methods=["DELETE"])
@roles_required("secretary")
def delete_flat(flat_id):
    onboarding_service.delete_flat(flat_id)
    return no_content()


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
@bp.route("/users", methods=["POST"])
@roles_required("secretary")
def create_user():
    data = user_create_schema.load(request.get_json(silent=True) or {})
    result = onboarding_service.create_user(data)
    return created(data=result)


@bp.route("/users", methods=["GET"])
@roles_required("secretary")
def list_users():
    users = onboarding_service.list_users()
    return ok(data=[u.to_public_dict() for u in users])


@bp.route("/users/<int:user_id>", methods=["PATCH"])
@roles_required("secretary")
def update_user(user_id):
    data = user_update_schema.load(request.get_json(silent=True) or {})
    user = onboarding_service.update_user(user_id, data)
    return ok(data=user.to_public_dict())
