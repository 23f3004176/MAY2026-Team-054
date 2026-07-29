from marshmallow import Schema, fields, validate


class ExpenseCreateSchema(Schema):
    """Story 1.1 — Cashier/Treasurer records a society expense."""

    category_id = fields.Integer(required=True)
    amount = fields.Decimal(
        required=True, places=2, as_string=False, validate=validate.Range(min=0.01)
    )
    description = fields.String(required=True, validate=validate.Length(min=3, max=500))
    vendor = fields.String(required=False, allow_none=True, validate=validate.Length(max=120))
    expense_date = fields.Date(required=True)
    ai_categorized = fields.Boolean(required=False, load_default=False)


class ExpenseUpdateSchema(Schema):
    """Story-adjacent correction flow — edit an existing expense entry.
    All fields optional; only what's provided gets updated."""

    category_id = fields.Integer(required=False)
    amount = fields.Decimal(required=False, places=2, as_string=False, validate=validate.Range(min=0.01))
    description = fields.String(required=False, validate=validate.Length(min=3, max=500))
    vendor = fields.String(required=False, allow_none=True, validate=validate.Length(max=120))
    expense_date = fields.Date(required=False)


class PaymentCreateSchema(Schema):
    """Story 1.3 — Resident pays a maintenance bill online."""

    payment_method = fields.String(
        required=True, validate=validate.OneOf(["upi", "card", "netbanking", "cash"])
    )
    transaction_ref = fields.String(required=True, validate=validate.Length(min=4, max=80))
