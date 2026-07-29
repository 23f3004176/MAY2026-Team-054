"""
Local dev entry point.

    python run.py                         # runs the dev server on :5000
    flask --app run seed                  # DEMO data: drops + recreates tables, fills with fictional Green Valley Heights data
    flask --app run seed --keep           # seeds demo data without dropping first
    flask --app run bootstrap ...         # REAL data: create tables + one real secretary account, then use the onboarding API
"""
import os

from app import create_app
from app.extensions import db
from app.bootstrap import register_cli as register_bootstrap_cli
from app.seed import register_cli as register_seed_cli

app = create_app()
register_seed_cli(app)
register_bootstrap_cli(app)


@app.cli.command("init-db")
def init_db():
    """Create tables without seeding demo data (e.g. for a fresh prod DB)."""
    with app.app_context():
        db.create_all()
        print("Tables created.")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
