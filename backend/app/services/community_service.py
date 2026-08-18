"""
Community Engagement business logic — Epic 4 (Sprint 2).

Story 4.1 Post Announcements  -> create_announcement(), list_announcements()
Story 4.2 Document Repository -> save_document(), list_documents(), get_document_or_404()
Story 4.3 Polls & Voting      -> create_poll(), list_polls(), vote_poll()
"""
import os
import uuid
from datetime import date

from flask import current_app
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models import Announcement, Document, Poll, PollOption, PollVote
from app.utils.errors import ConflictError, NotFoundError, ValidationApiError


# ---------------------------------------------------------------------------
# Announcements
# ---------------------------------------------------------------------------
def create_announcement(author_user_id: int, data: dict) -> Announcement:
    announcement = Announcement(
        title=data["title"], body=data["body"], author_user_id=author_user_id, pinned=data.get("pinned", False)
    )
    db.session.add(announcement)
    db.session.commit()

    from app.models import (
        ResidentProfile,  # local import — keeps this module's top-level imports finance-community-scoped
    )
    from app.tasks.email_tasks import (
        notify_announcement_posted,  # lazy import — see onboarding_service for why
    )

    resident_emails = [
        p.user.email for p in ResidentProfile.query.all() if p.user and p.user.email
    ]
    if resident_emails:
        notify_announcement_posted.delay(announcement.title, resident_emails)

    return announcement


def list_announcements():
    return Announcement.query.order_by(Announcement.pinned.desc(), Announcement.created_at.desc()).all()


def get_announcement_or_404(announcement_id: int) -> Announcement:
    announcement = Announcement.query.get(announcement_id)
    if not announcement:
        raise NotFoundError(f"No announcement with id {announcement_id}.")
    return announcement


def update_announcement(announcement_id: int, data: dict) -> Announcement:
    announcement = get_announcement_or_404(announcement_id)
    if "title" in data:
        announcement.title = data["title"]
    if "body" in data:
        announcement.body = data["body"]
    if "pinned" in data:
        announcement.pinned = data["pinned"]
    db.session.commit()
    return announcement


def delete_announcement(announcement_id: int) -> None:
    announcement = get_announcement_or_404(announcement_id)
    db.session.delete(announcement)
    db.session.commit()


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
def _extension_of(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def save_document(uploaded_by_user_id: int, category: str, file_storage) -> Document:
    if not file_storage or not file_storage.filename:
        raise ValidationApiError("A file is required.", details={"file": "No file was uploaded."})

    original_name = secure_filename(file_storage.filename)
    ext = _extension_of(original_name)
    allowed = current_app.config["ALLOWED_DOCUMENT_EXTENSIONS"]
    if ext not in allowed:
        raise ValidationApiError(
            "Unsupported file type.",
            details={"file": f"'.{ext}' is not allowed. Allowed types: {sorted(allowed)}"},
        )

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    # Prefix with a UUID so two uploads named the same thing never collide,
    # while keeping the original name visible in the DB record for display.
    stored_name = f"{uuid.uuid4().hex}_{original_name}"
    storage_path = os.path.join(upload_folder, stored_name)

    file_storage.save(storage_path)
    size_bytes = os.path.getsize(storage_path)

    max_size = current_app.config["MAX_DOCUMENT_SIZE_BYTES"]
    if size_bytes > max_size:
        os.remove(storage_path)
        raise ValidationApiError(
            "File too large.", details={"file": f"Maximum size is {max_size // (1024*1024)} MB."}
        )

    document = Document(
        name=original_name,
        file_type=ext.upper(),
        size_bytes=size_bytes,
        category=category,
        storage_path=storage_path,
        uploaded_by=uploaded_by_user_id,
    )
    db.session.add(document)
    db.session.commit()
    return document


def list_documents():
    return Document.query.order_by(Document.created_at.desc()).all()


def get_document_or_404(document_id: int) -> Document:
    document = Document.query.get(document_id)
    if not document:
        raise NotFoundError(f"No document with id {document_id}.")
    return document


def update_document(document_id: int, data: dict) -> Document:
    document = get_document_or_404(document_id)
    if "name" in data:
        document.name = data["name"]
    if "category" in data:
        document.category = data["category"]
    db.session.commit()
    return document


def delete_document(document_id: int) -> None:
    document = get_document_or_404(document_id)
    storage_path = document.storage_path
    db.session.delete(document)
    db.session.commit()
    # Best-effort file cleanup — the DB record is the source of truth; a
    # missing/already-gone file on disk shouldn't turn a delete into a 500.
    if storage_path and os.path.exists(storage_path):
        try:
            os.remove(storage_path)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Polls
# ---------------------------------------------------------------------------
def create_poll(created_by_user_id: int, data: dict) -> Poll:
    poll = Poll(question=data["question"], closes_on=data["closes_on"], created_by=created_by_user_id)
    db.session.add(poll)
    db.session.flush()

    for i, option_text in enumerate(data["options"]):
        db.session.add(PollOption(poll_id=poll.poll_id, text=option_text, display_order=i))

    db.session.commit()
    return poll


def list_polls():
    return Poll.query.order_by(Poll.created_at.desc()).all()


def get_poll_or_404(poll_id: int) -> Poll:
    poll = Poll.query.get(poll_id)
    if not poll:
        raise NotFoundError(f"No poll with id {poll_id}.")
    return poll


def update_poll(poll_id: int, data: dict) -> Poll:
    """Edit the question/closing date, or close a poll early by setting
    closes_on to today. Options themselves aren't editable once votes may
    exist against them — create a new poll for a different option set."""
    poll = get_poll_or_404(poll_id)
    if "question" in data:
        poll.question = data["question"]
    if "closes_on" in data:
        poll.closes_on = data["closes_on"]
    db.session.commit()
    return poll


def delete_poll(poll_id: int) -> None:
    poll = get_poll_or_404(poll_id)
    db.session.delete(poll)
    db.session.commit()


def vote_poll(poll_id: int, option_id: int, user_id: int) -> Poll:
    poll = get_poll_or_404(poll_id)

    if poll.status_for(date.today()) == "closed":
        raise ConflictError("This poll is closed and no longer accepting votes.")

    option = next((o for o in poll.options if o.option_id == option_id), None)
    if not option:
        raise ValidationApiError(
            "Invalid option for this poll.", details={"option_id": "Does not belong to this poll."}
        )

    already_voted = any(v.user_id == user_id for v in poll.votes)
    if already_voted:
        raise ConflictError("You have already voted in this poll.")

    vote = PollVote(poll_id=poll_id, option_id=option_id, user_id=user_id)
    db.session.add(vote)
    db.session.commit()
    db.session.refresh(poll)
    return poll
