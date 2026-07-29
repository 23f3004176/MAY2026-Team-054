"""
Society & Flat — root entities of the ER diagram (Milestone 2).
Table/column names intentionally match docs/er-dbml exactly.
"""
from app.extensions import db
from app.models.base import SerializableMixin, utcnow


class Society(db.Model, SerializableMixin):
    __tablename__ = "society"

    society_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    registration_no = db.Column(db.String(60))
    address = db.Column(db.Text)
    total_blocks = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=utcnow)

    flats = db.relationship("Flat", backref="society", lazy="dynamic")


class Flat(db.Model, SerializableMixin):
    __tablename__ = "flat"

    flat_id = db.Column(db.Integer, primary_key=True)
    society_id = db.Column(db.Integer, db.ForeignKey("society.society_id"), nullable=False)
    flat_number = db.Column(db.String(20), nullable=False)
    block_name = db.Column(db.String(40))
    floor_no = db.Column(db.Integer)
    occupancy_status = db.Column(db.String(20), default="occupied")  # occupied | vacant

    def __repr__(self):
        return f"<Flat {self.flat_number}>"
