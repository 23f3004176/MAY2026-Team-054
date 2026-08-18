from marshmallow import Schema, ValidationError, fields, validate, validates_schema


class SocietyUpdateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    registration_no = fields.String(required=False, allow_none=True, validate=validate.Length(max=60))
    address = fields.String(required=False, allow_none=True, validate=validate.Length(max=2000))
    total_blocks = fields.Integer(required=False, load_default=1, validate=validate.Range(min=1))


class FlatCreateSchema(Schema):
    flat_number = fields.String(required=True, validate=validate.Length(min=1, max=20))
    block_name = fields.String(required=False, allow_none=True, validate=validate.Length(max=40))
    floor_no = fields.Integer(required=False, allow_none=True)
    occupancy_status = fields.String(
        required=False, load_default="vacant", validate=validate.OneOf(["occupied", "vacant"])
    )


class FlatUpdateSchema(Schema):
    block_name = fields.String(required=False, allow_none=True, validate=validate.Length(max=40))
    floor_no = fields.Integer(required=False, allow_none=True)
    occupancy_status = fields.String(required=False, validate=validate.OneOf(["occupied", "vacant"]))


VALID_ROLES = ["secretary", "treasurer", "security", "resident", "committee"]


class UserCreateSchema(Schema):
    """Secretary onboards a real account. If role == 'resident', flat_id and
    ownership_type are required so a ResidentProfile is created atomically
    in the same request — a resident account with no flat isn't useful."""

    name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    email = fields.Email(required=True)
    phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))
    role = fields.String(required=True, validate=validate.OneOf(VALID_ROLES))

    flat_id = fields.Integer(required=False, allow_none=True)
    ownership_type = fields.String(required=False, load_default="owner", validate=validate.OneOf(["owner", "tenant"]))

    @validates_schema
    def validate_resident_has_flat(self, data, **kwargs):
        if data.get("role") == "resident" and not data.get("flat_id"):
            raise ValidationError({"flat_id": ["Required when role is 'resident'."]})


class UserUpdateSchema(Schema):
    """Secretary edits an existing account — status only for now (role
    changes and flat reassignment are deliberately out of scope: they touch
    identity/history in ways that deserve a dedicated flow, not a quick
    PATCH)."""

    status = fields.String(required=True, validate=validate.OneOf(["active", "suspended"]))


class ChangePasswordSchema(Schema):
    current_password = fields.String(required=True, validate=validate.Length(min=1))
    new_password = fields.String(required=True, validate=validate.Length(min=8, max=128))


class ProfileUpdateSchema(Schema):
    name = fields.String(required=False, validate=validate.Length(min=2, max=120))
    phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))


class ForgotPasswordSchema(Schema):
    email = fields.Email(required=True)


class ResetPasswordSchema(Schema):
    token = fields.String(required=True, validate=validate.Length(min=10))
    new_password = fields.String(required=True, validate=validate.Length(min=8, max=128))
