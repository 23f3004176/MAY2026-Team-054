#!/bin/sh
# Entrypoint shared by the web, celery_worker, and celery_beat containers.
#
# Only the service with AUTO_INIT_DB=true (the web service, in
# docker-compose.yml) initialises the database — the Celery containers boot
# from the same image and must not race it. Everything else just execs the
# command it was given, so this file is a no-op for them.
set -e

if [ "${AUTO_INIT_DB}" = "true" ]; then
    echo "[entrypoint] Ensuring database schema and demo data..."
    python -m scripts.init_db
fi

exec "$@"
