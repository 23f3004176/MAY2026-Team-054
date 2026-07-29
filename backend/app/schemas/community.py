from marshmallow import Schema, fields, validate, validates_schema, ValidationError


class AnnouncementCreateSchema(Schema):
    """Story 4.1 — Secretary/Committee posts an announcement."""

    title = fields.String(required=True, validate=validate.Length(min=3, max=160))
    body = fields.String(required=True, validate=validate.Length(min=3, max=5000))
    pinned = fields.Boolean(required=False, load_default=False)


class AnnouncementUpdateSchema(Schema):
    title = fields.String(required=False, validate=validate.Length(min=3, max=160))
    body = fields.String(required=False, validate=validate.Length(min=3, max=5000))
    pinned = fields.Boolean(required=False)


class DocumentUploadSchema(Schema):
    """Story 4.2 — Secretary uploads a document. Used to validate the
    non-file form fields; the file itself is validated separately in the
    service layer (extension allowlist + size limit) since marshmallow
    doesn't handle multipart file parts natively."""

    category = fields.String(required=True, validate=validate.Length(min=2, max=60))


class DocumentUpdateSchema(Schema):
    """Rename or recategorize an existing document — the file itself
    can't be replaced this way, only its metadata."""

    name = fields.String(required=False, validate=validate.Length(min=1, max=255))
    category = fields.String(required=False, validate=validate.Length(min=2, max=60))


class PollCreateSchema(Schema):
    """Story 4.3 — Secretary/Committee creates a poll with 2+ options."""

    question = fields.String(required=True, validate=validate.Length(min=5, max=300))
    closes_on = fields.Date(required=True)
    options = fields.List(
        fields.String(validate=validate.Length(min=1, max=160)),
        required=True,
        validate=validate.Length(min=2, max=10),
    )

    @validates_schema
    def validate_unique_options(self, data, **kwargs):
        options = data.get("options", [])
        if len(set(options)) != len(options):
            raise ValidationError({"options": ["Poll options must be unique."]})


class PollUpdateSchema(Schema):
    """Edit the question or closing date — e.g. close early by setting
    closes_on to today. Options aren't editable once created (see
    community_service.update_poll's docstring for why)."""

    question = fields.String(required=False, validate=validate.Length(min=5, max=300))
    closes_on = fields.Date(required=False)


class PollVoteSchema(Schema):
    option_id = fields.Integer(required=True)
