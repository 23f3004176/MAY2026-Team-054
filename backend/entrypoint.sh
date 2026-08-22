#!/bin/sh
# entrypoint.sh — Auto-seeds the database on first run, then starts the server.
#
# How it works:
#   1. Checks if the SQLite database file exists AND has the "user" table
#      (meaning seed has already been run).
#   2. If not, runs `flask --app run seed` to create + populate everything.
#   3. Then exec's the original CMD (gunicorn, celery worker, celery beat, etc.)
#
# This means `docker compose up` Just Works™ on a completely fresh setup
# AND on subsequent restarts when the DB volume already has data.

set -e

DB_PATH="/app/instance/habitia.db"

# Only the web process (gunicorn) should seed. Celery workers should skip.
# We detect this by checking if the CMD starts with "celery".
FIRST_ARG="$1"
IS_CELERY=false
case "$FIRST_ARG" in
  celery) IS_CELERY=true ;;
esac

if [ "$IS_CELERY" = false ]; then
  if [ ! -f "$DB_PATH" ] || ! python -c "
import sqlite3, sys
try:
    conn = sqlite3.connect('$DB_PATH')
    cursor = conn.execute(\"SELECT count(*) FROM user\")
    count = cursor.fetchone()[0]
    conn.close()
    sys.exit(0 if count > 0 else 1)
except Exception:
    sys.exit(1)
"; then
    echo "╔══════════════════════════════════════════════════╗"
    echo "║  Database not found or empty — running seed...  ║"
    echo "╚══════════════════════════════════════════════════╝"
    flask --app run seed
    echo "✓ Seed complete."
  else
    echo "✓ Database already seeded — skipping."
  fi
fi

# Hand off to the original CMD (gunicorn / celery / etc.)
exec "$@"
