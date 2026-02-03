# backend/apps/deb_user/tasks/email_tasks.py
from backend.apps.deb_user.services.mailer_service import MailerService
from django.conf import settings
import threading

def send_email_task(email_data):
    """
    Send email in a background thread instead of Celery.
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
    def task():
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
       
        print(f"Email sent to {email_data.get('to')} with status {response.status_code}")

    # Start background thread
    thread = threading.Thread(target=task)
    thread.start()
