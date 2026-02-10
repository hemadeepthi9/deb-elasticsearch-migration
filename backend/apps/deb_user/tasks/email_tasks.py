# backend/apps/deb_user/tasks/email_tasks.py
from celery import shared_task
from backend.apps.deb_user.services.mailer_service import MailerService
from django.conf import settings

@shared_task(bind=True)
def send_email_task(self, email_data):
    """
    email_data: dict containing
        - subject
        - from_email
        - to
        - text_content
        - html_content
        - cc (optional)
        - bcc (optional)
        - attachment (optional)
    """
    if not email_data.get("from_email"):
        email_data["from_email"] = settings.SERVER_EMAIL

    mailer_service = MailerService()
    response = mailer_service.send_mail_from_mailer_service(
        subject=email_data.get("subject"),
        html_content=email_data.get("html_content"),
        text_content=email_data.get("text_content"),
        from_email=email_data.get("from_email"),
        to=email_data.get("to"),
        cc=email_data.get("cc"),
        bcc=email_data.get("bcc"),
        attachment=email_data.get("attachment")
    )

    return {
        "status_code": response.status_code,
        "to": email_data.get("to")
    }
