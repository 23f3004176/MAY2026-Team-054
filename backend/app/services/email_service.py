"""
Pluggable email sending. Defaults to a 'console' backend — logs the
email instead of sending it — so this works out of the box with zero
configuration and zero cost, and so tests never need a real mail server.
Set EMAIL_BACKEND=smtp plus the SMTP_* env vars to send real email
through any standard SMTP provider (a free Gmail app password works,
no paid service required).

Called from Celery tasks (app/tasks/email_tasks.py), never called
directly from a request handler — sending mail is exactly the kind of
slow, external, nobody's-waiting-on-it work Celery exists for.
"""
import logging
import smtplib
from email.mime.text import MIMEText

from flask import current_app

logger = logging.getLogger("habitia.email")


def send_email(to: str, subject: str, body: str) -> None:
    backend = current_app.config.get("EMAIL_BACKEND", "console")
    if backend == "smtp":
        _send_smtp(to, subject, body)
    else:
        logger.info(
            "=== EMAIL (console backend — set EMAIL_BACKEND=smtp for real delivery) ===\n"
            "To: %s\nSubject: %s\n\n%s\n"
            "================================================================",
            to, subject, body,
        )


def _send_smtp(to: str, subject: str, body: str) -> None:
    cfg = current_app.config
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = cfg["SMTP_FROM"]
    msg["To"] = to

    with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"], timeout=10) as server:
        server.starttls()
        server.login(cfg["SMTP_USER"], cfg["SMTP_PASSWORD"])
        server.sendmail(cfg["SMTP_FROM"], [to], msg.as_string())
