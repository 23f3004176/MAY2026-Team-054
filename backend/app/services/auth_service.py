"""Authentication business logic — kept out of the route layer so it can be
unit tested (and reused, e.g. by a future mobile client) without spinning up
a request context."""
import secrets

from flask_jwt_extended import create_access_token

from app.models import User
from app.utils.errors import AuthenticationError, ValidationApiError

_RESET_TOKEN_TTL_SECONDS = 3600  # 1 hour
_RESET_TOKEN_PREFIX = "password_reset:"


def authenticate(email: str, password: str) -> dict:
    """Validate credentials and issue a JWT.

    Returns a dict of {access_token, user} on success.
    Raises AuthenticationError on any failure — deliberately generic
    ("Invalid email or password") so the API never reveals whether the
    email exists (a basic anti-enumeration precaution).
    """
    user = User.query.filter_by(email=email.lower().strip()).first()
    if not user or not user.check_password(password):
        raise AuthenticationError("Invalid email or password.")

    if user.status != "active":
        raise AuthenticationError("This account is not active. Contact the society secretary.")

    role_name = user.role.role_name if user.role else None
    additional_claims = {"role": role_name, "name": user.name}
    access_token = create_access_token(identity=str(user.user_id), additional_claims=additional_claims)

    return {"access_token": access_token, "user": user.to_public_dict()}


def update_profile(user: User, data: dict) -> User:
    """Story 29-adjacent — a user updates their own display name/phone.
    Email and role are deliberately not editable here: email is the login
    identifier (changing it is an account-recovery-sensitive operation,
    not a quick profile edit) and role changes are a secretary/admin
    decision (see onboarding_service.update_user), not self-service."""
    if "name" in data:
        user.name = data["name"]
    if "phone" in data:
        user.phone = data["phone"]

    from app.extensions import db

    db.session.commit()
    return user


def request_password_reset(email: str) -> None:
    """Generates a one-time reset token (Redis-backed, 1-hour TTL) and
    emails it — via the same Celery + email_service path as everything
    else, see app/tasks/email_tasks.py. Deliberately silent about whether
    the email exists (same anti-enumeration reasoning as authenticate()):
    the API always responds the same way either way, at the route layer."""
    user = User.query.filter_by(email=email.lower().strip()).first()
    if not user:
        return  # silently no-op — caller always gets the same generic response

    from app.redis_client import get_redis_client

    token = secrets.token_urlsafe(32)
    get_redis_client().set(f"{_RESET_TOKEN_PREFIX}{token}", str(user.user_id), ex=_RESET_TOKEN_TTL_SECONDS)

    from app.tasks.email_tasks import (
        send_password_reset_email,  # lazy import — see onboarding_service for why
    )

    send_password_reset_email.delay(user.email, user.name, token)


def reset_password(token: str, new_password: str) -> None:
    from app.extensions import db
    from app.redis_client import get_redis_client

    client = get_redis_client()
    key = f"{_RESET_TOKEN_PREFIX}{token}"
    user_id = client.get(key)
    if not user_id:
        raise ValidationApiError(
            "This reset link is invalid or has expired.", details={"token": "Invalid or expired."}
        )

    user = User.query.get(int(user_id))
    if not user:
        raise ValidationApiError("This reset link is invalid or has expired.", details={"token": "Invalid or expired."})

    user.set_password(new_password)
    user.must_change_password = False
    db.session.commit()
    client.delete(key)  # one-time use — never valid again after a successful reset
