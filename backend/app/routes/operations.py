"""
Society Operations routes — Epic 5 (Sprint 2).

    POST  /api/v1/staff                        Story 5.1 (secretary)
    GET   /api/v1/staff                        Story 5.1 (secretary)
    PATCH /api/v1/staff/<id>/toggle-present     Story 5.1 (secretary)
    POST  /api/v1/utility-readings              Story 5.2 (secretary)
    GET   /api/v1/utility-readings              Story 5.2 (secretary)
    PATCH /api/v1/utility-readings/<id>         Story 5.2 (secretary)
    POST  /api/v1/work-items                    Story 5.3 (secretary)
    GET   /api/v1/work-items                    Story 5.3 (secretary, committee)
    PATCH /api/v1/work-items/<id>/progress      Story 5.3 (secretary)

Write/view permissions here directly follow the frontend's own nav-level
role gates (config/roles.js), which — unlike Epic 4's "roles: 'all'" pages
— explicitly scope these to secretary (and committee for read-only Work
Tracking), so there's no ambiguity to document a choice around.
"""
from flask import Blueprint, request

from app.schemas.operations import (
    MeterReadingCreateSchema,
    MeterReadingUpdateSchema,
    StaffCreateSchema,
    StaffUpdateSchema,
    WorkItemCreateSchema,
    WorkItemProgressUpdateSchema,
    WorkItemUpdateSchema,
)
from app.services import operations_service
from app.utils.decorators import current_user_id, roles_required
from app.utils.responses import created, no_content, ok

bp = Blueprint("operations", __name__, url_prefix="/api/v1")

staff_create_schema = StaffCreateSchema()
staff_update_schema = StaffUpdateSchema()
meter_reading_create_schema = MeterReadingCreateSchema()
meter_reading_update_schema = MeterReadingUpdateSchema()
work_item_create_schema = WorkItemCreateSchema()
work_item_update_schema = WorkItemUpdateSchema()
work_item_progress_schema = WorkItemProgressUpdateSchema()


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------
@bp.route("/staff", methods=["POST"])
@roles_required("secretary")
def create_staff():
    data = staff_create_schema.load(request.get_json(silent=True) or {})
    staff = operations_service.create_staff(data)
    return created(data=staff.to_dict())


@bp.route("/staff", methods=["GET"])
@roles_required("secretary")
def list_staff():
    staff = operations_service.list_staff()
    return ok(data=[s.to_dict() for s in staff])


@bp.route("/staff/<int:staff_id>/toggle-present", methods=["PATCH"])
@roles_required("secretary")
def toggle_staff_present(staff_id):
    staff = operations_service.toggle_staff_present(staff_id)
    return ok(data=staff.to_dict())


@bp.route("/staff/<int:staff_id>", methods=["PATCH"])
@roles_required("secretary")
def update_staff(staff_id):
    data = staff_update_schema.load(request.get_json(silent=True) or {})
    staff = operations_service.update_staff(staff_id, data)
    return ok(data=staff.to_dict())


@bp.route("/staff/<int:staff_id>", methods=["DELETE"])
@roles_required("secretary")
def delete_staff(staff_id):
    operations_service.delete_staff(staff_id)
    return no_content()


# ---------------------------------------------------------------------------
# Utility meter readings
# ---------------------------------------------------------------------------
@bp.route("/utility-readings", methods=["POST"])
@roles_required("secretary")
def create_meter_reading():
    data = meter_reading_create_schema.load(request.get_json(silent=True) or {})
    reading = operations_service.create_meter_reading(current_user_id(), data)
    return created(data=reading.to_dict())


@bp.route("/utility-readings", methods=["GET"])
@roles_required("secretary")
def list_meter_readings():
    readings = operations_service.list_meter_readings()
    return ok(data=[r.to_dict() for r in readings])


@bp.route("/utility-readings/<int:reading_id>", methods=["PATCH"])
@roles_required("secretary")
def update_meter_reading(reading_id):
    data = meter_reading_update_schema.load(request.get_json(silent=True) or {})
    reading = operations_service.update_meter_reading(reading_id, data)
    return ok(data=reading.to_dict())


@bp.route("/utility-readings/<int:reading_id>", methods=["DELETE"])
@roles_required("secretary")
def delete_meter_reading(reading_id):
    operations_service.delete_meter_reading(reading_id)
    return no_content()


# ---------------------------------------------------------------------------
# Work items
# ---------------------------------------------------------------------------
@bp.route("/work-items", methods=["POST"])
@roles_required("secretary")
def create_work_item():
    data = work_item_create_schema.load(request.get_json(silent=True) or {})
    work_item = operations_service.create_work_item(current_user_id(), data)
    return created(data=work_item.to_dict())


@bp.route("/work-items", methods=["GET"])
@roles_required("secretary", "committee")
def list_work_items():
    work_items = operations_service.list_work_items()
    return ok(data=[w.to_dict() for w in work_items])


@bp.route("/work-items/<int:work_item_id>/progress", methods=["PATCH"])
@roles_required("secretary")
def update_work_item_progress(work_item_id):
    data = work_item_progress_schema.load(request.get_json(silent=True) or {})
    work_item = operations_service.update_work_item_progress(work_item_id, data["progress_percent"])
    return ok(data=work_item.to_dict())


@bp.route("/work-items/<int:work_item_id>", methods=["PATCH"])
@roles_required("secretary")
def update_work_item(work_item_id):
    data = work_item_update_schema.load(request.get_json(silent=True) or {})
    work_item = operations_service.update_work_item(work_item_id, data)
    return ok(data=work_item.to_dict())


@bp.route("/work-items/<int:work_item_id>", methods=["DELETE"])
@roles_required("secretary")
def delete_work_item(work_item_id):
    operations_service.delete_work_item(work_item_id)
    return no_content()
