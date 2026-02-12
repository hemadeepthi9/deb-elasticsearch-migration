from django.test import SimpleTestCase, Client, override_settings
from unittest.mock import patch, MagicMock
from django.core.exceptions import ValidationError

@override_settings(WEB_API_KEY="test-key")
class NewsletterDateParsingTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()
        self.preview_url = "/api/1/deb/newsletter/preview"
        self.api_header = {"HTTP_X_API_KEY": "test-key"}

    @patch("backend.apps.deb.services.newsletter_service.NewsletterService.get_newsletter_items")
    @patch("backend.apps.deb.services.newsletter_service.NewsletterService.render_newsletter_html")
    def test_preview_valid_date_string(self, mock_render, mock_get_items):
        """Should pass string date correctly to service."""
        mock_get_items.return_value = {"title": "Title", "news": [], "jobs": []}
        mock_render.return_value = "<html></html>"
        
        response = self.client.post(
            self.preview_url,
            {"scheduled_date": "2026-02-12"},
            content_type="application/json",
            **self.api_header
        )
        
        self.assertEqual(response.status_code, 200)
        # Verify it passes "2026-02-12" string to service
        mock_get_items.assert_called_with("2026-02-12", title_override=None)

    @patch("backend.apps.deb.services.newsletter_service.NewsletterService.get_newsletter_items")
    @patch("backend.apps.deb.services.newsletter_service.NewsletterService.render_newsletter_html")
    def test_preview_invalid_date_string(self, mock_render, mock_get_items):
        """Should raise error or filter with invalid date string if not parsed in controller."""
        # Here we mock the service effectively, but in reality Django filter might fail.
        # This test ensures controller doesn't block it.
        mock_get_items.side_effect = ValidationError("Bad date")
        
        response = self.client.post(
            self.preview_url,
            {"scheduled_date": "invalid-date"},
            content_type="application/json",
            **self.api_header
        )
        
        # If service raises ValidationError, APIView usually returns 500 unless handled globally
        # We just want to ensure controller passes it through
        self.assertNotEqual(response.status_code, 400) # It won't be our custom 400 anymore
        mock_get_items.assert_called_with("invalid-date", title_override=None)
