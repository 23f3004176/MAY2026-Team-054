"""
Role, User, ResidentProfile — auth & identity entities.

Role names are the same five strings used across the whole stack:
secretary, treasurer, security, resident, committee. Keeping the exact
string (rather than an int enum) in the JWT claim and in the DB means the
Sprint 2 frontend integration can reuse `src/config/roles.js` unmodified.
"""
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db
from app.models.base import SerializableMixin, utcnow


class Role(db.Model, SerializableMixin):
    __tablename__ = "role"

    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(30), unique=True, nullable=False)
    permissions_json = db.Column(db.Text)  # reserved for fine-grained permissions (post-Sprint-1)

    users = db.relationship("User", backref="role", lazy="dynamic")


class User(db.Model, SerializableMixin):
    __tablename__ = "user"

    serialize_fields = ("user_id", "role_id", "name", "email", "phone", "status")  # never serialize password_hash

    user_id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("role.role_id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default="active")  # active | suspended
    must_change_password = db.Column(db.Boolean, default=False)  # set True for admin-created real accounts

    resident_profile = db.relationship(
        "ResidentProfile", backref="user", uselist=False, lazy="joined"
    )

    def set_password(self, raw_password: str):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def to_public_dict(self):
        """Safe-for-API-response projection, including the human-readable role."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "role": self.role.role_name if self.role else None,
            "status": self.status,
            "must_change_password": self.must_change_password,
        }


class ResidentProfile(db.Model, SerializableMixin):
    __tablename__ = "resident_profile"

    resident_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), unique=True, nullable=False)
    flat_id = db.Column(db.Integer, db.ForeignKey("flat.flat_id"), nullable=False)
    ownership_type = db.Column(db.String(20), default="owner")  # owner | tenant
    move_in_date = db.Column(db.Date)
    emergency_contact = db.Column(db.String(20))

    flat = db.relationship("Flat")

    def to_dict(self):
        base = super().to_dict()
        base["flat_number"] = self.flat.flat_number if self.flat else None
        return base
