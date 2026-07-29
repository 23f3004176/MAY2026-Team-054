from marshmallow import Schema, fields, validate


class StaffCreateSchema(Schema):
    """Story 5.1 — Secretary adds a staff member."""

    name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    designation = fields.String(required=True, validate=validate.Length(min=2, max=60))
    shift = fields.String(required=True, validate=validate.OneOf(["Morning", "Day", "Night", "On-call"]))
    phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))


class StaffUpdateSchema(Schema):
    """Edit staff details — all fields optional, partial updates."""

    name = fields.String(required=False, validate=validate.Length(min=2, max=120))
    designation = fields.String(required=False, validate=validate.Length(min=2, max=60))
    shift = fields.String(required=False, validate=validate.OneOf(["Morning", "Day", "Night", "On-call"]))
    phone = fields.String(required=False, allow_none=True, validate=validate.Length(max=20))


class MeterReadingCreateSchema(Schema):
    """Story 5.2 — Secretary logs a monthly meter reading for a block."""

    block_name = fields.String(required=True, validate=validate.Length(min=1, max=60))
    meter_type = fields.String(required=True, validate=validate.OneOf(["water", "electricity"]))
    previous_reading = fields.Decimal(required=True, places=2, validate=validate.Range(min=0))
    current_reading = fields.Decimal(required=True, places=2, validate=validate.Range(min=0))
    reading_month = fields.String(required=True, validate=validate.Length(min=4, max=20))


class MeterReadingUpdateSchema(Schema):
    """Updates just the current reading for an existing month's entry
    (matches the mock's `updateMeter(id, curr)` action)."""

    current_reading = fields.Decimal(required=True, places=2, validate=validate.Range(min=0))


class WorkItemCreateSchema(Schema):
    """Story 5.3 — Secretary opens a tracked work item against a vendor."""

    title = fields.String(required=True, validate=validate.Length(min=3, max=160))
    vendor_id = fields.Integer(required=True)
    due_date = fields.Date(required=True)


class WorkItemProgressUpdateSchema(Schema):
    progress_percent = fields.Integer(required=True, validate=validate.Range(min=0, max=100))


class WorkItemUpdateSchema(Schema):
    """Edit project details (title/due_date/vendor) — separate from
    WorkItemProgressUpdateSchema, which only ever touches progress."""

    title = fields.String(required=False, validate=validate.Length(min=3, max=160))
    vendor_id = fields.Integer(required=False)
    due_date = fields.Date(required=False)
