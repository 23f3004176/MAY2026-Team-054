# Habitia backend — production image.
# Same image is used for the web process, Celery worker, and Celery beat
# (docker-compose.yml just overrides the CMD) — one image, three roles.
FROM python:3.12-slim

WORKDIR /app

# System deps: psycopg2 needs libpq at runtime; build-essential only for
# the pip install step, then removed to keep the image small.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && pip install --no-cache-dir -r requirements.txt \
    && apt-get purge -y --auto-remove build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY . .

RUN mkdir -p instance/uploads/documents \
    && chmod +x scripts/docker-entrypoint.sh

EXPOSE 5000

# The entrypoint creates tables + seeds demo data when AUTO_INIT_DB=true
# (set on the web service only), then execs the CMD below. Without it a
# fresh `docker-compose up` would serve an empty database.
ENTRYPOINT ["/app/scripts/docker-entrypoint.sh"]

# Default: the web process. docker-compose.yml overrides this for the
# celery_worker and celery_beat services.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "run:app"]
