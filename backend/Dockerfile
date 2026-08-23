# Habitia backend — production image.
# Same image is used for the web process, Celery worker, and Celery beat
# (docker-compose.yml just overrides the CMD) — one image, three roles.
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p instance/uploads/documents \
    && chmod +x entrypoint.sh

EXPOSE 5000

# The entrypoint auto-seeds the DB on first run (web process only),
# then exec's the CMD below. Celery services override CMD but still
# go through the entrypoint (which detects celery and skips seeding).
ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "run:app"]
