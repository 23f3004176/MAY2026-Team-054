from marshmallow import Schema, fields, validate


class LoginSchema(Schema):
    email = fields.Email(required=True, error_messages={"required": "email is required."})
    password = fields.String(
        required=True,
        validate=validate.Length(min=1, error="password cannot be empty."),
    )
