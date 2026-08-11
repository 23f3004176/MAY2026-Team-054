from marshmallow import Schema, fields, validate


class ComplaintCreateSchema(Schema):
    """Story 3.1 — Resident raises a complaint under a predefined category."""

    category_id = fields.Integer(required=True)
    title = fields.String(required=True, validate=validate.Length(min=5, max=160))
    description = fields.String(required=False, allow_none=True, validate=validate.Length(max=2000))
    priority = fields.String(
        required=False, load_default="medium", validate=validate.OneOf(["low", "medium", "high"])
    )


class ComplaintUpdateSchema(Schema):
    """Story 3.2 — Society Secretary updates complaint status with remarks."""

    status = fields.String(
        required=True, validate=validate.OneOf(["open", "in-progress", "resolved"])
    )
    remarks = fields.String(required=True, validate=validate.Length(min=3, max=1000))


class ComplaintReassignSchema(Schema):
    """Story 3.x — Secretary manually reassigns a complaint to a specific vendor."""

    vendor_id = fields.Integer(required=True)
    remarks = fields.String(required=False, allow_none=True, validate=validate.Length(max=1000))
