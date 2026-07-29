"""
Security & Visitor Management routes — Epic 2.

    POST  /api/v1/visitor-passes                      Story 2.2 (resident) — single-visit OR recurring
    GET   /api/v1/visitor-passes                       supporting list (resident, security)
    POST  /api/v1/visitor-passes/walk-in               Story 2.1/2.3 gap-fill (security) — unannounced guest
    POST  /api/v1/visitor-passes/<pass_id>/verify-otp  Story 2.1 (security)
    POST  /api/v1/couriers                             Story 2.3 (security)
    GET   /api/v1/couriers                             supporting list (security, resident)
    PATCH /api/v1/couriers/<courier_id>/collect        supporting action (security)
"""
from flask import Blueprint, request

from app.schemas.security import (
    CourierCreateSchema,
    OtpVerifySchema,
    VisitorPassCreateSchema,
    WalkInVisitorCreateSchema,
)
from app.services import security_service
from app.utils.context import get_resident_profile_or_404
from app.utils.decorators import current_user_id, current_user_role, roles_required
from app.utils.responses import created, ok

bp = Blueprint("security", __name__, url_prefix="/api/v1")

visitor_pass_schema = VisitorPassCreateSchema()
walkin_visitor_schema = WalkInVisitorCreateSchema()
otp_verify_schema = OtpVerifySchema()
courier_create_schema = CourierCreateSchema()


@bp.route("/visitor-passes", methods=["POST"])
@roles_required("resident")
def create_visitor_pass():
    data = visitor_pass_schema.load(request.get_json(silent=True) or {})
    profile = get_resident_profile_or_404(current_user_id())
    visitor_pass = security_service.create_visitor_pass(profile.resident_id, data)

    # The code is returned ONLY here, to the resident who just created the
    # pass, so they can share it with their guest out-of-band (SMS/WhatsApp/
    # verbally). It is deliberately absent from list_visitor_passes() and
    # from every other response — a security guard who could read it
    # straight from the API would defeat the point of the challenge.
    payload = visitor_pass.to_dict()
    if visitor_pass.pass_type == "recurring":
        payload["pass_code"] = visitor_pass.pass_code
    else:
        payload["otp_code"] = visitor_pass.otp.otp_code
    return created(data=payload)


@bp.route("/visitor-passes/walk-in", methods=["POST"])
@roles_required("security")
def create_walkin_visitor():
    """Gap-fill for VisitorsView.vue's guard-initiated 'add visitor' form —
    no OTP round-trip since the guard is verifying the guest in person."""
    data = walkin_visitor_schema.load(request.get_json(silent=True) or {})
    visitor_pass = security_service.create_walkin_pass(data["flat_number"], data, current_user_id())
    return created(data=visitor_pass.to_dict())


@bp.route("/visitor-passes", methods=["GET"])
@roles_required("resident", "security")
def list_visitor_passes():
    resident_id = None
    if current_user_role() == "resident":
        profile = get_resident_profile_or_404(current_user_id())
        resident_id = profile.resident_id

    passes = security_service.list_visitor_passes(resident_id=resident_id).all()
    return ok(data=[p.to_dict() for p in passes])


@bp.route("/visitor-passes/<int:pass_id>/verify-otp", methods=["POST"])
@roles_required("security")
def verify_otp(pass_id):
    data = otp_verify_schema.load(request.get_json(silent=True) or {})
    visitor_pass = security_service.verify_otp(pass_id, current_user_id(), data["otp_code"])
    return ok(data=visitor_pass.to_dict())


@bp.route("/visitor-passes/<int:pass_id>/mark-inside", methods=["PATCH"])
@roles_required("security")
def mark_visitor_inside(pass_id):
    visitor_pass = security_service.mark_inside(pass_id)
    return ok(data=visitor_pass.to_dict())


@bp.route("/couriers", methods=["POST"])
@roles_required("security")
def create_courier():
    data = courier_create_schema.load(request.get_json(silent=True) or {})
    courier = security_service.create_courier(data["flat_number"], data)
    return created(data=courier.to_dict())


@bp.route("/couriers", methods=["GET"])
@roles_required("security", "resident")
def list_couriers():
    resident_id = None
    if current_user_role() == "resident":
        profile = get_resident_profile_or_404(current_user_id())
        resident_id = profile.resident_id

    couriers = security_service.list_couriers(resident_id=resident_id).all()
    return ok(data=[c.to_dict() for c in couriers])


@bp.route("/couriers/<int:courier_id>/collect", methods=["PATCH"])
@roles_required("security")
def collect_courier(courier_id):
    courier = security_service.collect_courier(courier_id)
    return ok(data=courier.to_dict())
