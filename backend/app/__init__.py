"""
Application factory.

Habitia backend — Team 054 (CosTan), Milestone 3 / Sprint 1.

`create_app()` is the single entry point used by run.py, pytest (see
tests/conftest.py), and any future WSGI server. Nothing at import time
touches the database or the network — that keeps `import app` side-effect
free, which is what makes the app trivially testable.
"""
from flask import Flask, jsonify

from app.config import get_config
from app.extensions import cors, db, jwt, migrate
from app.utils.errors import register_error_handlers


def create_app(env_name: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(env_name))

    _init_extensions(app)
    _register_blueprints(app)
    register_error_handlers(app)
    _register_jwt_callbacks(app)

    from app.utils.logging_config import configure_logging
    configure_logging(app)

    @app.route("/api/v1/health", methods=["GET"])
    def health():
        """Unauthenticated liveness check — useful for the CI pipeline and
        for the Sprint 2 frontend to confirm the API is reachable."""
        return jsonify({"success": True, "data": {"status": "ok", "service": "habitia-backend"}})

    return app


def _init_extensions(app: Flask):
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    from app.celery_app import init_celery

    init_celery(app)


def _register_blueprints(app: Flask):
    from app.routes import (
        ai,
        auth,
        community,
        complaints,
        finance,
        meta,
        onboarding,
        operations,
        security,
        vendors,
    )

    app.register_blueprint(auth.bp)
    app.register_blueprint(finance.bp)
    app.register_blueprint(security.bp)
    app.register_blueprint(complaints.bp)
    app.register_blueprint(community.bp)
    app.register_blueprint(operations.bp)
    app.register_blueprint(ai.bp)
    app.register_blueprint(meta.bp)
    app.register_blueprint(onboarding.bp)
    app.register_blueprint(vendors.bp)

    import os

    from flask import send_from_directory
    from flask_swagger_ui import get_swaggerui_blueprint

    SWAGGER_URL = '/api/docs'
    API_URL = '/api/docs/openapi.yaml'
    
    swaggerui_blueprint = get_swaggerui_blueprint(
        SWAGGER_URL,
        API_URL,
        config={'app_name': "Habitia API"}
    )
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

    @app.route(API_URL)
    def send_openapi():
        docs_dir = os.path.join(os.path.dirname(app.root_path), 'docs')
        return send_from_directory(docs_dir, 'openapi.yaml')


def _register_jwt_callbacks(app: Flask):
    """Make Flask-JWT-Extended's own error responses (expired/invalid/missing
    token) match our standard error envelope instead of its default body."""
    from app.utils.errors import AuthenticationError

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        err = AuthenticationError("The access token has expired. Please log in again.")
        return jsonify(err.to_dict()), err.status_code

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        err = AuthenticationError(f"Invalid access token: {reason}")
        return jsonify(err.to_dict()), err.status_code

    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        err = AuthenticationError(f"Authentication required: {reason}")
        return jsonify(err.to_dict()), err.status_code
