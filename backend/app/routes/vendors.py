"""
Vendor management routes.

    POST/GET    /api/v1/vendors            (secretary, treasurer)
    PATCH/DEL   /api/v1/vendors/<id>        (secretary, treasurer)
"""
from flask import Blueprint, request

from app.schemas.vendors import VendorCreateSchema, VendorUpdateSchema
from app.services import vendor_service
from app.utils.decorators import roles_required
from app.utils.responses import created, no_content, ok

bp = Blueprint("vendors", __name__, url_prefix="/api/v1/vendors")

vendor_create_schema = VendorCreateSchema()
vendor_update_schema = VendorUpdateSchema()


@bp.route("", methods=["POST"])
@roles_required("secretary", "treasurer")
def create_vendor():
    data = vendor_create_schema.load(request.get_json(silent=True) or {})
    vendor = vendor_service.create_vendor(data)
    return created(data=vendor.to_dict())


@bp.route("", methods=["GET"])
@roles_required("secretary", "treasurer")
def list_vendors():
    vendors = vendor_service.list_vendors()
    return ok(data=[v.to_dict() for v in vendors])


@bp.route("/<int:vendor_id>", methods=["PATCH"])
@roles_required("secretary", "treasurer")
def update_vendor(vendor_id):
    data = vendor_update_schema.load(request.get_json(silent=True) or {})
    vendor = vendor_service.update_vendor(vendor_id, data)
    return ok(data=vendor.to_dict())


@bp.route("/<int:vendor_id>", methods=["DELETE"])
@roles_required("secretary", "treasurer")
def delete_vendor(vendor_id):
    vendor_service.delete_vendor(vendor_id)
    return no_content()
