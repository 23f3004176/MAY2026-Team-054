"""
Container start-up database initialisation — idempotent and safe to re-run.

The web process runs gunicorn against `run:app`, and `create_app()` never
touches the database (that is what keeps `import app` side-effect free and
the test suite fast). On a fresh `docker-compose up` that leaves Postgres
completely empty: `/api/v1/health` answers 200 while every real request dies
with "no such table: user". This script closes that gap.

    python -m scripts.init_db      # from the backend/ directory

It differs from `flask --app run seed` in one important way: it NEVER drops
anything. Tables are created if missing, and the demo dataset is only loaded
when the database has no users at all — so restarting the stack preserves
whatever you did in the previous session.
"""
from app import create_app
from app.extensions import db
from app.models import User
from app.seed import DEMO_PASSWORD, run_seed


def main() -> None:
    app = create_app()
    with app.app_context():
        db.create_all()

        if db.session.query(User.user_id).first() is not None:
            print("[init_db] Existing data found — tables ensured, seed skipped.")
            return

        run_seed()
        print(f"[init_db] Empty database seeded. Demo login password: {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
