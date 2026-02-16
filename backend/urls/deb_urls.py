"""
DEB App URL Configuration
"""

from django.urls import path
from backend.apps.deb import controller as deb_api_views
from backend.apps.deb_jobs import controller as job_api_view


urlpatterns = [
    path(
        "api/<int:version>/deb/news-listing",
        deb_api_views.DebNewsListingAPI.as_view(),
        name="deb.news-listing-api",
    ),
    path(
        "api/<int:version>/deb/navbar-listing",
        deb_api_views.DebNavBarAPI.as_view(),
        name="deb.navbar-api",
    ),
    path(
        "api/<int:version>/deb/news-detail-page",
        deb_api_views.DebNewsDetailAPI.as_view(),
        name="deb.news-detail-page-api",
    ),
    path(
        "api/<int:version>/deb/home-page",
        deb_api_views.DebHomePageAPI.as_view(),
        name="deb.home-page-api",
    ),
    path(
        "api/<int:version>/deb/job-listing",
        job_api_view.DebJobListingAPI.as_view(),
        name="deb.job-listing-api",
    ),
    path(
        "api/<int:version>/deb/job-search",
        job_api_view.DebJobSearchAPI.as_view(),
        name="deb.job-search-api",
    ),
    path(
        "api/<int:version>/deb/job-filter",
        job_api_view.DebJobFilterAPI.as_view(),
        name="deb.job-filter-api",
    ),
    path(
        "api/<int:version>/deb/location-search",
        job_api_view.DebLocationSearchAPI.as_view(),
        name="deb.location-search-api",
    ),
    path(
        "api/<int:version>/deb/report-download",
        deb_api_views.DebReportDownload.as_view(),
        name="deb.report-download-api",
    ),
]
