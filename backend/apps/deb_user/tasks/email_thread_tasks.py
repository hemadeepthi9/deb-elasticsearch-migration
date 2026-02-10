# backend/apps/deb_user/tasks/email_tasks.py
from backend.apps.deb_user.services.mailer_service import MailerService
from django.conf import settings
import threading
import time


def send_email_task(email_data):
    """
    Send email in a background thread with conditional retry logic.

    Retry rules:
    - If email_data["otp"] == True:
        -> retry 2 times with 10 seconds gap
    - Else:
        -> retry 2 times with 10 minutes gap
    """

    def task():
        if not email_data.get("from_email"):
            email_data["from_email"] = settings.SERVER_EMAIL

        is_otp = email_data.get("otp", False)

        max_retries = 2
        retry_delay = 10 if is_otp else 600  

        mailer_service = MailerService()

        for attempt in range(1, max_retries + 2):  
            try:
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

                if response.status_code in (200, 202):
                    print(
                        f"Email sent to {email_data.get('to')} "
                        f"(attempt {attempt})"
                    )
                    return

                print(
                    f"Email failed (attempt {attempt}) "
                    f"status={response.status_code}"
                )

            except Exception as e:
                print(
                    f"Email exception (attempt {attempt}): {str(e)}"
                )

            if attempt <= max_retries:
                print(
                    f"Retrying in {retry_delay} seconds "
                    f"(otp={is_otp})"
                )
                time.sleep(retry_delay)

        print(
            f"Email permanently failed for {email_data.get('to')} "
            f"(otp={is_otp})"
        )

    thread = threading.Thread(target=task)
    thread.start()
