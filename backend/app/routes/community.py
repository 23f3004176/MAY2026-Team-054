"""
Community Engagement routes — Epic 4 (Sprint 2).

    POST /api/v1/announcements               Story 4.1 (secretary, committee)
    GET  /api/v1/announcements                Story 4.1 (all roles)
    POST /api/v1/documents                    Story 4.2 (secretary) — multipart/form-data
    GET  /api/v1/documents                    Story 4.2 (all roles)
    GET  /api/v1/documents/<id>/download      Story 4.2 (all roles)
    POST /api/v1/polls                        Story 4.3 (secretary, committee)
    GET  /api/v1/polls                        Story 4.3 (all roles)
    POST /api/v1/polls/<id>/vote              Story 4.3 (all roles, once each)

Write permissions for "all roles can view" pages aren't specified by the
frontend's route-level roles (which only gate page visibility), so
creation is deliberately restricted to the governance roles (secretary /
committee) — documented here rather than left as a silent, unexplained
choice.
"""
from flask import Blueprint, request, send_file

from app.schemas.community import (
    AnnouncementCreateSchema,
    AnnouncementUpdateSchema,
    DocumentUpdateSchema,
    DocumentUploadSchema,
    PollCreateSchema,
    PollUpdateSchema,
    PollVoteSchema,
)
from app.services import community_service
from app.utils.decorators import any_authenticated_user, current_user_id, roles_required
from app.utils.responses import created, no_content, ok

bp = Blueprint("community", __name__, url_prefix="/api/v1")

announcement_create_schema = AnnouncementCreateSchema()
announcement_update_schema = AnnouncementUpdateSchema()
document_upload_schema = DocumentUploadSchema()
document_update_schema = DocumentUpdateSchema()
poll_create_schema = PollCreateSchema()
poll_update_schema = PollUpdateSchema()
poll_vote_schema = PollVoteSchema()


# ---------------------------------------------------------------------------
# Announcements
# ---------------------------------------------------------------------------
@bp.route("/announcements", methods=["POST"])
@roles_required("secretary", "committee")
def create_announcement():
    data = announcement_create_schema.load(request.get_json(silent=True) or {})
    announcement = community_service.create_announcement(current_user_id(), data)
    return created(data=announcement.to_dict())


@bp.route("/announcements", methods=["GET"])
@any_authenticated_user
def list_announcements():
    announcements = community_service.list_announcements()
    return ok(data=[a.to_dict() for a in announcements])


@bp.route("/announcements/<int:announcement_id>", methods=["PATCH"])
@roles_required("secretary", "committee")
def update_announcement(announcement_id):
    data = announcement_update_schema.load(request.get_json(silent=True) or {})
    announcement = community_service.update_announcement(announcement_id, data)
    return ok(data=announcement.to_dict())


@bp.route("/announcements/<int:announcement_id>", methods=["DELETE"])
@roles_required("secretary", "committee")
def delete_announcement(announcement_id):
    community_service.delete_announcement(announcement_id)
    return no_content()


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
@bp.route("/documents", methods=["POST"])
@roles_required("secretary")
def upload_document():
    data = document_upload_schema.load(request.form.to_dict() or {})
    document = community_service.save_document(current_user_id(), data["category"], request.files.get("file"))
    return created(data=document.to_dict())


@bp.route("/documents", methods=["GET"])
@any_authenticated_user
def list_documents():
    documents = community_service.list_documents()
    return ok(data=[d.to_dict() for d in documents])


@bp.route("/documents/<int:document_id>/download", methods=["GET"])
@any_authenticated_user
def download_document(document_id):
    document = community_service.get_document_or_404(document_id)
    return send_file(document.storage_path, download_name=document.name, as_attachment=True)


@bp.route("/documents/<int:document_id>", methods=["PATCH"])
@roles_required("secretary")
def update_document(document_id):
    data = document_update_schema.load(request.get_json(silent=True) or {})
    document = community_service.update_document(document_id, data)
    return ok(data=document.to_dict())


@bp.route("/documents/<int:document_id>", methods=["DELETE"])
@roles_required("secretary")
def delete_document(document_id):
    community_service.delete_document(document_id)
    return no_content()


# ---------------------------------------------------------------------------
# Polls
# ---------------------------------------------------------------------------
@bp.route("/polls", methods=["POST"])
@roles_required("secretary", "committee")
def create_poll():
    data = poll_create_schema.load(request.get_json(silent=True) or {})
    poll = community_service.create_poll(current_user_id(), data)
    return created(data=poll.to_dict(current_user_id=current_user_id()))


@bp.route("/polls", methods=["GET"])
@any_authenticated_user
def list_polls():
    polls = community_service.list_polls()
    uid = current_user_id()
    return ok(data=[p.to_dict(current_user_id=uid) for p in polls])


@bp.route("/polls/<int:poll_id>/vote", methods=["POST"])
@any_authenticated_user
def vote_poll(poll_id):
    data = poll_vote_schema.load(request.get_json(silent=True) or {})
    poll = community_service.vote_poll(poll_id, data["option_id"], current_user_id())
    return ok(data=poll.to_dict(current_user_id=current_user_id()))


@bp.route("/polls/<int:poll_id>", methods=["PATCH"])
@roles_required("secretary", "committee")
def update_poll(poll_id):
    data = poll_update_schema.load(request.get_json(silent=True) or {})
    poll = community_service.update_poll(poll_id, data)
    return ok(data=poll.to_dict(current_user_id=current_user_id()))


@bp.route("/polls/<int:poll_id>", methods=["DELETE"])
@roles_required("secretary", "committee")
def delete_poll(poll_id):
    community_service.delete_poll(poll_id)
    return no_content()
