from marshmallow import Schema, fields, validate


class ChatMessageSchema(Schema):
    message = fields.String(required=True, validate=validate.Length(min=1, max=1000))


class MomGenerateSchema(Schema):
    notes = fields.String(required=True, validate=validate.Length(min=10, max=8000))


class ForecastQuerySchema(Schema):
    periods_ahead = fields.Integer(required=False, load_default=3, validate=validate.Range(min=1, max=12))
