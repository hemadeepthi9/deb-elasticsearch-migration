"""
CMS URL Configuration for management APIs
"""

from django.urls import path
from backend.apps.deb.newsletter_controller import NewsletterPreviewAPI, NewsletterTestRunAPI
from backend.apps.deb.sync_controller import DebLiveSyncAPI

urlpatterns = [
    path(
        "api/<int:version>/deb/newsletter/preview",
        NewsletterPreviewAPI.as_view(),
        name="deb.newsletter-preview-api",
    ),
    path(
        "api/<int:version>/deb/newsletter/test-run",
        NewsletterTestRunAPI.as_view(),
        name="deb.newsletter-test-run-api",
    ),
    path(
        "api/<int:version>/deb/live-sync",
        DebLiveSyncAPI.as_view(),
        name="deb.live-sync-api",
    ),
]
