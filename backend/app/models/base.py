"""Shared model mixins and the serialization contract every model follows."""
from datetime import date, datetime, timezone
from decimal import Decimal

from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class SerializableMixin:
    """Every model exposes to_dict() so routes never hand-roll serialization.

    Subclasses may override `serialize_fields` to whitelist columns, or just
    rely on the default (all mapped columns).
    """

    serialize_fields: tuple[str, ...] | None = None

    def to_dict(self):
        cols = self.serialize_fields or [c.name for c in self.__table__.columns]
        out = {}
        for col in cols:
            value = getattr(self, col)
            # datetime must be checked before date (datetime IS-A date).
            if isinstance(value, datetime):
                value = value.isoformat()
            elif isinstance(value, date):
                value = value.isoformat()
            elif isinstance(value, Decimal):
                value = float(value)
            out[col] = value
        return out
