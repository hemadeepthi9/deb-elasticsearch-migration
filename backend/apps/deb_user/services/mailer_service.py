# backend/apps/service/mailer_service.py
import json
import logging
from requests_futures.sessions import FuturesSession
from django.conf import settings


class MailerService:
    """
    Service to send emails via Mailer API.
    """

    def __init__(self):
        self.logger = logging.getLogger('django')
        from backend.urls.service_url import MAILER_SERVICE_URL
        self.session = FuturesSession()
        self.headers = {
            'x-api-key': settings.WEB_API_KEY,
            'Content-Type': 'application/json'
        }
        self.api_url = f"{MAILER_SERVICE_URL}/api/1/mailer/send"

    def send_mail_from_mailer_service(
        self,
        subject,
        html_content,
        text_content,
        from_email,
        to,
        cc=None,
        bcc=None,
        attachment=None,
        body_fields=None
    ):
        print(to)
        """
        Sends email using the mailer service.

        email_data dictionary example:
        {
            "subject": "Subject here",
            "html_content": "<p>Hello</p>",
            "text_content": "Hello",
            "from_email": "server@example.com",
            "to": ["user@example.com"],
            "cc": [],
            "bcc": [],
            "attachment": {"link": "https://...", "name": "file.pdf"},
            "body_fields": {...}  # optional dynamic template values
        }
        """
        if body_fields is None:
            body_fields = html_content

        context = {
            "subject": subject,
            "to": to,
            "cc": cc,
            "bcc": bcc,
            "from_email": from_email,
            "text": text_content,
            "html": html_content,
            "body_fields": body_fields,
            "attachment": attachment,
        }

        try:
            # Validate JSON serializable
            json.dumps(context)
        except Exception as e:
            self.logger.error("Email context not JSON serializable: %s", e)
            raise
        
        print(to)
        # Send async
        future = self.session.post(self.api_url, json=context, headers=self.headers)
        response = future.result()

        self.logger.info("Mailer API Status Code: %s", response.status_code)
        self.logger.info("Mailer API Response: %s", response.text)

        return response
