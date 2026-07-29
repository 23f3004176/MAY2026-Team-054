from marshmallow import Schema, fields, validate


class VendorCreateSchema(Schema):
    company_name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    contact_person = fields.String(required=False, allow_none=True, validate=validate.Length(max=120))
    phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))
    email = fields.Email(required=False, allow_none=True)
    service_type = fields.String(required=False, allow_none=True, validate=validate.Length(max=60))


class VendorUpdateSchema(Schema):
    company_name = fields.String(required=False, validate=validate.Length(min=2, max=120))
    contact_person = fields.String(required=False, allow_none=True, validate=validate.Length(max=120))
    phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))
    email = fields.Email(required=False, allow_none=True)
    service_type = fields.String(required=False, allow_none=True, validate=validate.Length(max=60))


class ExpenseCategoryCreateSchema(Schema):
    category_name = fields.String(required=True, validate=validate.Length(min=2, max=60))
    description = fields.String(required=False, allow_none=True, validate=validate.Length(max=500))


class ComplaintCategoryCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=60))
