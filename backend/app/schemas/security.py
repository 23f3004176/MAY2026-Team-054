from marshmallow import Schema, fields, validate, validates_schema, ValidationError


class VisitorPassCreateSchema(Schema):
    """Story 2.2 — Resident pre-approves a visitor.

    Two shapes, distinguished by `recurring`:
      - single_visit (default): requires `visit_date`, generates a one-time OTP.
      - recurring: requires `valid_until`, generates a persistent `pass_code`
        instead (e.g. daily house help — see PreApproveView.vue in the frontend).
    """

    visitor_name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    visitor_phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))
    id_proof = fields.String(required=False, allow_none=True, validate=validate.Length(max=80))
    purpose = fields.String(required=True, validate=validate.Length(min=2, max=120))

    recurring = fields.Boolean(required=False, load_default=False)
    visit_date = fields.DateTime(required=False, allow_none=True)
    valid_until = fields.Date(required=False, allow_none=True)

    @validates_schema
    def validate_type_specific_fields(self, data, **kwargs):
        if data.get("recurring"):
            if not data.get("valid_until"):
                raise ValidationError({"valid_until": ["Required when recurring=true."]})
        else:
            if not data.get("visit_date"):
                raise ValidationError({"visit_date": ["Required for a single-visit pass."]})


class WalkInVisitorCreateSchema(Schema):
    """Security Guard logs an unannounced walk-in directly at the gate — no
    OTP round-trip, since the guard is physically verifying the visitor."""

    flat_number = fields.String(required=True, validate=validate.Length(min=1, max=20))
    visitor_name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    visitor_phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))
    id_proof = fields.String(required=False, allow_none=True, validate=validate.Length(max=80))
    purpose = fields.String(required=True, validate=validate.Length(min=2, max=120))


class OtpVerifySchema(Schema):
    """Story 2.1 — Security Guard verifies a visitor's code before allowing entry.

    Accepts either a one-time OTP (single_visit passes) or a persistent
    pass_code (recurring passes) in the same `otp_code` field — the guard
    doesn't need to know which type they're looking at, they just enter
    whatever the visitor/resident told them.
    """

    otp_code = fields.String(required=True, validate=validate.Length(min=4, max=10))


class CourierCreateSchema(Schema):
    """Story 2.3 — Security Guard records an incoming courier and assigns it to a flat."""

    flat_number = fields.String(required=True, validate=validate.Length(min=1, max=20))
    courier_partner = fields.String(required=True, validate=validate.Length(min=2, max=60))
    tracking_number = fields.String(required=False, allow_none=True, validate=validate.Length(max=80))
