"""
Centralised error handling.

Every error path in the API — validation failures, missing resources, auth
failures, role mismatches — flows through one of the exceptions below, so
the JSON error shape is identical everywhere:

    {
        "success": false,
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Human readable summary",
            "details": { ... optional field-level info ... }
        }
    }

This is registered once in the app factory (see app/__init__.py) via
`register_error_handlers(app)`.
"""
from flask import jsonify
from marshmallow import ValidationError as MarshmallowValidationError


class ApiError(Exception):
    """Base class for all deliberately-raised API errors."""

    status_code = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message, details=None, status_code=None, code=None):
        super().__init__(message)
        self.message = message
        self.details = details
        if status_code is not None:
            self.status_code = status_code
        if code is not None:
            self.code = code

    def to_dict(self):
        payload = {"success": False, "error": {"code": self.code, "message": self.message}}
        if self.details is not None:
            payload["error"]["details"] = self.details
        return payload


class ValidationApiError(ApiError):
    status_code = 400
    code = "VALIDATION_ERROR"


class AuthenticationError(ApiError):
    status_code = 401
    code = "AUTHENTICATION_ERROR"


class AuthorizationError(ApiError):
    status_code = 403
    code = "AUTHORIZATION_ERROR"


class NotFoundError(ApiError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(ApiError):
    status_code = 409
    code = "CONFLICT"


class AIServiceUnavailableError(ApiError):
    """Raised when an AI-powered endpoint can't reach its provider — missing
    API key, network failure, rate limit, or a malformed provider response.
    Deliberately a distinct 503 (not 500): the rest of the API is healthy,
    only the AI integration is degraded."""

    status_code = 503
    code = "AI_SERVICE_UNAVAILABLE"


class RateLimitError(ApiError):
    status_code = 429
    code = "RATE_LIMITED"


def register_error_handlers(app):
    """Attach handlers so every error path — ours, Marshmallow's, or an
    uncaught 404/405 from Flask's router — returns the same JSON envelope."""

    @app.errorhandler(ApiError)
    def handle_api_error(err):
        return jsonify(err.to_dict()), err.status_code

    @app.errorhandler(MarshmallowValidationError)
    def handle_marshmallow_error(err):
        api_err = ValidationApiError("Request validation failed.", details=err.messages)
        return jsonify(api_err.to_dict()), api_err.status_code

    @app.errorhandler(404)
    def handle_404(err):
        api_err = NotFoundError("The requested resource or route does not exist.")
        return jsonify(api_err.to_dict()), api_err.status_code

    @app.errorhandler(405)
    def handle_405(err):
        api_err = ApiError(
            "This HTTP method is not allowed on this route.",
            status_code=405,
            code="METHOD_NOT_ALLOWED",
        )
        return jsonify(api_err.to_dict()), api_err.status_code

    @app.errorhandler(500)
    def handle_500(err):
        api_err = ApiError("An unexpected server error occurred.", status_code=500, code="INTERNAL_ERROR")
        return jsonify(api_err.to_dict()), api_err.status_code
