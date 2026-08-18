"""
Complaint & Work Management routes — Epic 3.

    POST  /api/v1/complaints          Story 3.1 (resident)
    GET   /api/v1/complaints          Story 3.3 (resident, secretary, committee)
    GET   /api/v1/complaints/<id>     supporting detail view (resident, secretary, committee)
    PATCH /api/v1/complaints/<id>     Story 3.2 (secretary)
"""
from flask import Blueprint, request

from app.schemas.complaints import (
    ComplaintCreateSchema,
    ComplaintReassignSchema,
    ComplaintUpdateSchema,
)
from app.services import complaint_service
from app.utils.context import get_resident_profile_or_404
from app.utils.decorators import current_user_id, current_user_role, roles_required
from app.utils.responses import created, ok, paginate_query

bp = Blueprint("complaints", __name__, url_prefix="/api/v1/complaints")

complaint_create_schema = ComplaintCreateSchema()
complaint_update_schema = ComplaintUpdateSchema()
complaint_reassign_schema = ComplaintReassignSchema()


@bp.route("", methods=["POST"])
@roles_required("resident")
def create_complaint():
    data = complaint_create_schema.load(request.get_json(silent=True) or {})
    profile = get_resident_profile_or_404(current_user_id())
    complaint = complaint_service.create_complaint(profile.resident_id, data)
    return created(data=complaint.to_dict())


@bp.route("", methods=["GET"])
@roles_required("resident", "secretary", "committee")
def list_complaints():
    status = request.args.get("status")
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=20, type=int)

    resident_id = None
    if current_user_role() == "resident":
        profile = get_resident_profile_or_404(current_user_id())
        resident_id = profile.resident_id

    query = complaint_service.list_complaints(resident_id=resident_id, status=status)
    items, meta = paginate_query(query, page, per_page)
    return ok(data=[c.to_dict() for c in items], meta=meta)


@bp.route("/<int:complaint_id>", methods=["GET"])
@roles_required("resident", "secretary", "committee")
def get_complaint(complaint_id):
    resident_id = None
    if current_user_role() == "resident":
        profile = get_resident_profile_or_404(current_user_id())
        resident_id = profile.resident_id

    complaint = complaint_service.get_complaint(complaint_id, resident_id=resident_id)
    return ok(data=complaint.to_dict())


@bp.route("/<int:complaint_id>", methods=["PATCH"])
@roles_required("secretary")
def update_complaint(complaint_id):
    data = complaint_update_schema.load(request.get_json(silent=True) or {})
    complaint = complaint_service.update_complaint(complaint_id, current_user_id(), data)
    return ok(data=complaint.to_dict())


@bp.route("/<int:complaint_id>/reassign", methods=["PATCH"])
@roles_required("secretary")
def reassign_complaint(complaint_id):
    data = complaint_reassign_schema.load(request.get_json(silent=True) or {})
    complaint = complaint_service.reassign_complaint(complaint_id, current_user_id(), data)
    return ok(data=complaint.to_dict())
