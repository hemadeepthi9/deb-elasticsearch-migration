import json
from unittest.mock import MagicMock, patch
from django.test import RequestFactory, TestCase
from rest_framework import status

from backend.apps.deb.newsletter_controller import NewsletterPreviewAPI

class TestNewsletterPreviewAPI(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.url = "/api/v1/deb/newsletter/preview"

    @patch("backend.apps.deb.newsletter_controller.NewsletterService")
    def test_preview_api_success(self, MockService):
        # Setup Mock
        mock_service_instance = MockService.return_value
        mock_service_instance.get_newsletter_items.return_value = {
            "title": "Test Newsletter",
            "news": [{"title": "News 1", "image": "img.jpg", "slug": "slug1", "short_description": "desc"}],
            "jobs": [{"title": "Job 1", "company_name": "Comp", "location": "Loc"}]
        }
        mock_service_instance.render_newsletter_html.return_value = "<html>Test HTML</html>"

        # Create Request
        request = self.factory.post(self.url, {"scheduled_date": "2026-02-10"}, content_type="application/json")
        
        # Instantiate View
        view = NewsletterPreviewAPI.as_view()
        
        # Execute
        response = view(request, version="v1")

        # Assert
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["result"])
        self.assertEqual(response.data["data"]["html"], "<html>Test HTML</html>")
        
        # Verify Service Calls
        mock_service_instance.get_newsletter_items.assert_called()
        mock_service_instance.render_newsletter_html.assert_called()

    @patch("backend.apps.deb.newsletter_controller.NewsletterService")
    def test_preview_api_not_found(self, MockService):
        # Setup Mock to return None
        mock_service_instance = MockService.return_value
        mock_service_instance.get_newsletter_items.return_value = None

        request = self.factory.post(self.url, {}, content_type="application/json")
        view = NewsletterPreviewAPI.as_view()
        response = view(request, version="v1")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
