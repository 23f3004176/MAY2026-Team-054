"""
Celery tasks for outbound notifications. Each one is a thin wrapper:
compose a message, call email_service.send_email(). Kept separate from
the synchronous request handlers (app/services/*.py) so a slow or failing
email never blocks or breaks the API response that triggered it — a
service calls `some_task.delay(...)` and moves on immediately.
"""
from app.celery_app import celery
from app.services.email_service import send_email


@celery.task(name="app.tasks.email_tasks.send_welcome_email")
def send_welcome_email(user_email: str, user_name: str, temporary_password: str):
    send_email(
        to=user_email,
        subject="Welcome to Habitia — your account is ready",
        body=(
            f"Hi {user_name},\n\n"
            f"Your Habitia account has been created.\n"
            f"Login email: {user_email}\n"
            f"Temporary password: {temporary_password}\n\n"
            f"You'll be asked to set your own password the first time you log in."
        ),
    )


@celery.task(name="app.tasks.email_tasks.send_password_reset_email")
def send_password_reset_email(user_email: str, user_name: str, reset_token: str):
    send_email(
        to=user_email,
        subject="Reset your Habitia password",
        body=(
            f"Hi {user_name},\n\n"
            f"A password reset was requested for your Habitia account.\n"
            f"Reset token (valid for 1 hour): {reset_token}\n\n"
            f"Submit this token with your new password to POST /api/v1/auth/reset-password.\n"
            f"If you didn't request this, you can safely ignore this email."
        ),
    )


@celery.task(name="app.tasks.email_tasks.notify_complaint_assigned")
def notify_complaint_assigned(vendor_name: str, complaint_title: str, complaint_id: int, vendor_email: str | None = None):
    send_email(
        to=vendor_email or f"{vendor_name.lower().replace(' ', '.')}@vendor.habitia.test",
        subject=f"New job assigned: {complaint_title}",
        body=f"Complaint #{complaint_id} ('{complaint_title}') has been routed to you. Please review and schedule a visit.",
    )


@celery.task(name="app.tasks.email_tasks.notify_announcement_posted")
def notify_announcement_posted(announcement_title: str, resident_emails: list):
    for email in resident_emails:
        send_email(
            to=email,
            subject=f"New announcement: {announcement_title}",
            body=f'A new announcement was posted: "{announcement_title}". Log in to Habitia to read it in full.',
        )


@celery.task(name="app.tasks.email_tasks.notify_bill_generated")
def notify_bill_generated(resident_email: str, bill_month: str, amount: float):
    send_email(
        to=resident_email,
        subject=f"Maintenance bill for {bill_month}",
        body=f"Your maintenance bill for {bill_month} (INR {amount:.2f}) is now available in Habitia.",
    )
