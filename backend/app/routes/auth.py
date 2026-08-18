"""
Auth routes.

    POST  /api/v1/auth/login              Exchange email+password for a JWT (all roles)
    GET   /api/v1/auth/me                 Return the authenticated user's own profile
    PATCH /api/v1/auth/me                 Update own name/phone (all roles)
    POST  /api/v1/auth/change-password    Set a new password, already logged in (all roles)
    POST  /api/v1/auth/forgot-password    Request a reset token by email (public)
    POST  /api/v1/auth/reset-password     Consume the token, set a new password (public)

Not a Milestone-1 user story on its own — it's the access-control
foundation ("Register and manage user profiles ... with strict role-based
access", Design of Components #1) that every other story's role
restriction depends on.
"""
from flask import Blueprint, request

from app.models import User
from app.schemas.auth import LoginSchema
from app.schemas.onboarding import (
    ChangePasswordSchema,
    ForgotPasswordSchema,
    ProfileUpdateSchema,
    ResetPasswordSchema,
)
from app.services import auth_service, onboarding_service
from app.utils.decorators import any_authenticated_user, current_user_id
from app.utils.responses import ok

bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

login_schema = LoginSchema()
change_password_schema = ChangePasswordSchema()
profile_update_schema = ProfileUpdateSchema()
forgot_password_schema = ForgotPasswordSchema()
reset_password_schema = ResetPasswordSchema()


@bp.route("/login", methods=["POST"])
def login():
    data = login_schema.load(request.get_json(silent=True) or {})
    result = auth_service.authenticate(data["email"], data["password"])
    return ok(data=result)


@bp.route("/me", methods=["GET"])
@any_authenticated_user
def me():
    user = User.query.get(current_user_id())
    return ok(data=user.to_public_dict())


@bp.route("/me", methods=["PATCH"])
@any_authenticated_user
def update_me():
    data = profile_update_schema.load(request.get_json(silent=True) or {})
    user = User.query.get(current_user_id())
    user = auth_service.update_profile(user, data)
    return ok(data=user.to_public_dict())


@bp.route("/change-password", methods=["POST"])
@any_authenticated_user
def change_password():
    data = change_password_schema.load(request.get_json(silent=True) or {})
    user = User.query.get(current_user_id())
    onboarding_service.change_password(user, data["current_password"], data["new_password"])
    return ok(data=user.to_public_dict())


@bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = forgot_password_schema.load(request.get_json(silent=True) or {})
    auth_service.request_password_reset(data["email"])
    # Same response whether or not the email exists — see
    # auth_service.request_password_reset's docstring for why.
    return ok(data={"message": "If that email is registered, a reset link has been sent."})


@bp.route("/reset-password", methods=["POST"])
def reset_password():
    data = reset_password_schema.load(request.get_json(silent=True) or {})
    auth_service.reset_password(data["token"], data["new_password"])
    return ok(data={"message": "Password reset successfully. You can now log in with your new password."})
