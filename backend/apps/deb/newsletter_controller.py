"""
Newsletter API Controllers

Preview and Test Run endpoints for newsletter management.
"""

import logging
from datetime import datetime

from django.http import HttpResponse
from rest_framework import status
from rest_framework.views import APIView

from backend.apps.deb.services.newsletter_service import NewsletterService
from backend.helper.custom_permission import ApiKeyPermission
from backend.helper.response import SuccessResponse, ErrorResponse, NotFoundResponse

logger = logging.getLogger("django")


class NewsletterPreviewAPI(APIView):
    """
    API to preview a newsletter's rendered HTML.

    POST /api/<version>/deb/newsletter/preview
    Body: { "scheduled_date": "2026-02-10" }  (optional, defaults to today)

    Returns: { "result": true, "data": { "title": "...", "html": "..." } }
    """

    permission_classes = (ApiKeyPermission,)

    def get(self, request, version):
        # disable toolbar for this one view
        request._debug_toolbar = False
        
        scheduled_date = request.GET.get("scheduled_date")

        if scheduled_date:
            try:
                scheduled_date = datetime.strptime(scheduled_date, "%Y-%m-%d").date()
            except ValueError:
                return ErrorResponse(
                    "Invalid date format. Use YYYY-MM-DD.",
                    status=status.HTTP_400_BAD_REQUEST,
                )

        service = NewsletterService()
        data = service.get_newsletter_items(scheduled_date)

        if data is None:
            return NotFoundResponse(
                "No newsletter found for the given date.",
                status=status.HTTP_404_NOT_FOUND,
            )

        html = service.render_newsletter_html(
            title=data["title"],
            news_list=data["news"],
            jobs_list=data["jobs"],
        )

        return HttpResponse(html, content_type="text/html")


        # return SuccessResponse(
        #     {"title": data["title"], "html": str(html)},
        #     status=status.HTTP_200_OK,
        # )


class NewsletterTestRunAPI(APIView):
    """
    API to send a test newsletter to specified email addresses.

    POST /api/<version>/deb/newsletter/test-run
    Body: {
        "emails": "a@test.com, b@test.com",
        "scheduled_date": "2026-02-10"  (optional)
    }
    """

    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email_string = request.data.get("emails", "")
        scheduled_date = request.data.get("scheduled_date")

        # Validate emails
        valid_emails, error = NewsletterService.validate_emails(email_string)
        if error:
            return ErrorResponse(
                f"Please enter valid comma-separated email addresses. {error}",
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Parse date
        if scheduled_date:
            try:
                scheduled_date = datetime.strptime(scheduled_date, "%Y-%m-%d").date()
            except ValueError:
                return ErrorResponse(
                    "Invalid date format. Use YYYY-MM-DD.",
                    status=status.HTTP_400_BAD_REQUEST,
                )

        service = NewsletterService()
        data = service.get_newsletter_items(scheduled_date)

        if data is None:
            return NotFoundResponse(
                "No newsletter found for the given date.",
                status=status.HTTP_404_NOT_FOUND,
            )

        html = service.render_newsletter_html(
            title=data["title"],
            news_list=data["news"],
            jobs_list=data["jobs"],
        )

        try:
            response = service.send_test_email(
                subject=data["title"],
                html=html,
                recipient_emails=valid_emails,
            )

            if response.status_code in (200, 202):
                logger.info(f"Test newsletter sent to: {valid_emails}")
                return SuccessResponse(
                    {"message": "Test email sent successfully."},
                    status=status.HTTP_200_OK,
                )
            else:
                logger.error(f"Test newsletter failed: status={response.status_code}")
                return ErrorResponse(
                    "Failed to send test mail. Please try again.",
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        except Exception as e:
            logger.error(f"Test newsletter exception: {e}")
            return ErrorResponse(
                "Failed to send test mail. Please try again.",
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
