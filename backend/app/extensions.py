"""
Shared extension instances.

Kept in their own module (rather than inside __init__.py) so that models,
services, and routes can all `from app.extensions import db` without
triggering a circular import against the app factory.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()
