"""
Role-based access control (RBAC) built on top of Flask-JWT-Extended.

Habitia has five roles (Milestone 1 user identification): secretary,
treasurer, security, resident, committee. The role is embedded as a JWT
claim at login time (see services/auth_service.py) so every protected
route can check it without a DB round-trip.

Usage:
    @bp.route("/expenses", methods=["POST"])
    @roles_required("treasurer")
    def create_expense():
        ...

    @bp.route("/complaints", methods=["GET"])
    @roles_required("resident", "secretary", "committee")
    def list_complaints():
        ...
"""
from functools import wraps

from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity

from app.utils.errors import AuthorizationError

# Canonical role identifiers — must stay in sync with app/models/user.py::Role
# and the frontend's src/config/roles.js ROLES enum so the two layers never drift.
VALID_ROLES = {"secretary", "treasurer", "security", "resident", "committee"}


def roles_required(*allowed_roles):
    """Require a valid JWT AND that its `role` claim is one of allowed_roles.

    Raises AuthorizationError (403) rather than returning Flask-JWT-Extended's
    default body, so the error shape matches every other endpoint.
    """
    for role in allowed_roles:
        assert role in VALID_ROLES, f"Unknown role '{role}' in roles_required(...)"

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            if role not in allowed_roles:
                raise AuthorizationError(
                    f"This action requires one of roles {sorted(allowed_roles)}, "
                    f"but the authenticated user has role '{role}'."
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def any_authenticated_user(fn):
    """Require a valid JWT but place no constraint on role."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        return fn(*args, **kwargs)

    return wrapper


def current_user_id() -> int:
    """Convenience accessor: the authenticated user's integer primary key."""
    return int(get_jwt_identity())


def current_user_role() -> str:
    return get_jwt().get("role")
