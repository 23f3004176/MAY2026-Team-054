"""
Community Engagement entities — Epic 4 (Sprint 2).

Covers user stories (Milestone 1, Epic 4):
  4.1 Post Announcements   (Secretary/Committee -> all residents)
  4.2 Document Repository  (Secretary uploads; everyone can view/download)
  4.3 Polls & Voting       (Secretary/Committee create; everyone votes once)

Field names mirror the Milestone 2 frontend mock (src/stores/data.js)
closely, but PollVote is a real addition: the mock tracks voting with a
single shared `voted: false` boolean per poll, which can't actually tell
who voted (every user in the same browser session shares it). Recording
one PollVote row per (poll, user) is what makes "voted once" a real
guarantee rather than a UI convenience.
"""
from app.extensions import db
from app.models.base import SerializableMixin, utcnow

# Matches ROLE_META display labels in the frontend's config/roles.js, so
# announcements show the same author label the mock already used.
_ROLE_DISPLAY_LABEL = {
    "secretary": "Society Secretary",
    "treasurer": "Cashier / Treasurer",
    "security": "Security Guard",
    "resident": "Resident",
    "committee": "Committee",
}


class Announcement(db.Model, SerializableMixin):
    __tablename__ = "announcement"

    announcement_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, nullable=False)
    author_user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    pinned = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    author = db.relationship("User")

    def to_dict(self):
        base = super().to_dict()
        base["author"] = (
            _ROLE_DISPLAY_LABEL.get(self.author.role.role_name, self.author.name)
            if self.author and self.author.role
            else None
        )
        return base


class Document(db.Model, SerializableMixin):
    __tablename__ = "document"

    document_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)  # original filename, as uploaded
    file_type = db.Column(db.String(10), nullable=False)  # PDF, DOCX, XLSX, PNG, JPG
    size_bytes = db.Column(db.Integer, nullable=False)  # real size of the stored file, not client-supplied
    category = db.Column(db.String(60), nullable=False)  # e.g. Legal, Meetings, Finance, Safety
    storage_path = db.Column(db.String(500), nullable=False)  # internal path, never serialized
    uploaded_by = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    serialize_fields = (
        "document_id", "name", "file_type", "size_bytes", "category", "uploaded_by", "created_at",
    )  # storage_path deliberately excluded — never expose the server filesystem layout

    def to_dict(self):
        base = super().to_dict()
        base["size_kb"] = round(self.size_bytes / 1024, 1)
        return base


class Poll(db.Model, SerializableMixin):
    __tablename__ = "poll"

    poll_id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(300), nullable=False)
    closes_on = db.Column(db.Date, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    options = db.relationship(
        "PollOption", backref="poll", order_by="PollOption.display_order", cascade="all, delete-orphan"
    )
    votes = db.relationship("PollVote", backref="poll", cascade="all, delete-orphan")

    def status_for(self, today) -> str:
        return "closed" if today > self.closes_on else "open"

    def to_dict(self, current_user_id: int | None = None, today=None):
        from datetime import date as _date

        today = today or _date.today()
        base = super().to_dict()
        base["status"] = self.status_for(today)
        base["options"] = [
            {"option_id": o.option_id, "text": o.text, "votes": len(o.votes)} for o in self.options
        ]
        base["total_votes"] = sum(len(o.votes) for o in self.options)
        base["voted"] = (
            current_user_id is not None
            and any(v.user_id == current_user_id for v in self.votes)
        )
        return base


class PollOption(db.Model, SerializableMixin):
    __tablename__ = "poll_option"

    option_id = db.Column(db.Integer, primary_key=True)
    poll_id = db.Column(db.Integer, db.ForeignKey("poll.poll_id"), nullable=False)
    text = db.Column(db.String(160), nullable=False)
    display_order = db.Column(db.Integer, default=0)

    votes = db.relationship("PollVote", backref="option", cascade="all, delete-orphan")


class PollVote(db.Model, SerializableMixin):
    __tablename__ = "poll_vote"
    __table_args__ = (db.UniqueConstraint("poll_id", "user_id", name="uq_poll_vote_once_per_user"),)

    vote_id = db.Column(db.Integer, primary_key=True)
    poll_id = db.Column(db.Integer, db.ForeignKey("poll.poll_id"), nullable=False)
    option_id = db.Column(db.Integer, db.ForeignKey("poll_option.option_id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False)
    voted_at = db.Column(db.DateTime, default=utcnow)
