"""
Tests for Newsletter Preview, Test Run, and Live Sync APIs
"""

from unittest.mock import patch, MagicMock
from datetime import date

from django.test import TestCase, Client

from backend.apps.deb.services.newsletter_service import NewsletterService
from backend.apps.deb.services.sync_service import SyncService


class NewsletterServiceTest(TestCase):
    """Tests for NewsletterService."""

    def test_validate_emails_valid(self):
        """Valid comma-separated emails should return list."""
        emails, error = NewsletterService.validate_emails("a@test.com, b@test.com")
        self.assertIsNone(error)
        self.assertEqual(emails, ["a@test.com", "b@test.com"])

    def test_validate_emails_invalid(self):
        """Invalid emails should return error message."""
        emails, error = NewsletterService.validate_emails("bad-email, b@test.com")
        self.assertIsNotNone(error)
        self.assertIn("bad-email", error)

    def test_validate_emails_empty(self):
        """Empty string should return error."""
        emails, error = NewsletterService.validate_emails("")
        self.assertIsNone(emails)
        self.assertIn("required", error)

    def test_validate_emails_whitespace(self):
        """Whitespace-only input should return error."""
        emails, error = NewsletterService.validate_emails("   ")
        self.assertIsNone(emails)

    def test_render_newsletter_html(self):
        """Rendered HTML should contain news and job content."""
        service = NewsletterService()
        html = service.render_newsletter_html(
            title="Test Newsletter",
            news_list=[
                {"rank": 1, "id": 1, "title": "News One", "slug": "news-one",
                 "short_description": "Description one", "image": ""},
                {"rank": 2, "id": 2, "title": "News Two", "slug": "news-two",
                 "short_description": "Description two", "image": ""},
            ],
            jobs_list=[
                {"rank": 1, "id": 1, "title": "Job One",
                 "company_name": "Acme", "location": "Delhi"},
            ],
        )
        self.assertIn("Test Newsletter", html)
        self.assertIn("News One", html)
        self.assertIn("News Two", html)
        self.assertIn("Job One", html)
        self.assertIn("Acme", html)
        self.assertIn("DEB Daily Brief", html)


class NewsletterPreviewAPITest(TestCase):
    """Tests for Newsletter Preview API endpoint."""

    def setUp(self):
        self.client = Client()
        self.url = "/api/1/deb/newsletter/preview"

    def test_preview_invalid_date(self):
        """Should return 400 for invalid date format."""
        response = self.client.post(
            self.url,
            {"scheduled_date": "not-a-date"},
            content_type="application/json",
        )
        # May get 403 (api key) or 400 (bad date) depending on auth setup
        self.assertIn(response.status_code, [400, 403])

    def test_preview_endpoint_exists(self):
        """Endpoint should not return 404."""
        response = self.client.post(self.url, {}, content_type="application/json")
        self.assertNotEqual(response.status_code, 404, "Newsletter preview endpoint not found")


class NewsletterTestRunAPITest(TestCase):
    """Tests for Newsletter Test Run API endpoint."""

    def setUp(self):
        self.client = Client()
        self.url = "/api/1/deb/newsletter/test-run"

    def test_testrun_endpoint_exists(self):
        """Endpoint should not return 404."""
        response = self.client.post(self.url, {}, content_type="application/json")
        self.assertNotEqual(response.status_code, 404, "Newsletter test-run endpoint not found")


class LiveSyncAPITest(TestCase):
    """Tests for Live Sync API endpoint."""

    def setUp(self):
        self.client = Client()
        self.url = "/api/1/deb/live-sync"

    def test_sync_endpoint_exists(self):
        """Endpoint should not return 404."""
        response = self.client.post(self.url, {}, content_type="application/json")
        self.assertNotEqual(response.status_code, 404, "Live sync endpoint not found")

    def test_sync_requires_auth(self):
        """Should return 403 without proper authentication."""
        response = self.client.post(self.url, {}, content_type="application/json")
        self.assertIn(response.status_code, [401, 403])


class SyncServiceValidationTest(TestCase):
    """Tests for SyncService.validate_deb_data()."""

    @patch("backend.apps.deb.services.sync_service.NewsletterScheduleItem")
    def test_validate_no_items(self, mock_model):
        """Empty queryset should pass validation."""
        mock_qs = MagicMock()
        mock_qs.exclude.return_value = []
        mock_model.objects = mock_qs

        service = SyncService()
        is_valid, errors = service.validate_deb_data()
        self.assertTrue(is_valid)
        self.assertEqual(errors, [])


class NewsletterTaskTest(TestCase):
    """Tests for dispatch_daily_newsletter Celery task."""

    @patch("backend.apps.deb.tasks.newsletter_tasks.NewsletterScheduleItem")
    def test_dispatch_no_scheduled_items(self, mock_model):
        """Should return skipped when no items are scheduled."""
        mock_qs = MagicMock()
        mock_qs.filter.return_value = mock_qs
        mock_qs.order_by.return_value = mock_qs
        mock_qs.exists.return_value = False
        mock_model.objects = mock_qs

        from backend.apps.deb.tasks.newsletter_tasks import dispatch_daily_newsletter

        result = dispatch_daily_newsletter()
        self.assertEqual(result["status"], "skipped")
