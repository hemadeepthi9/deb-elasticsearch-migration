"""
DEB App URL Configuration
"""

from django.urls import path
from backend.apps.deb import controller as deb_api_views
from backend.apps.deb_user.controller import email_controller as deb_emai_api_views
from backend.apps.deb_user.controller import google_controller as deb_google_api_views
from backend.apps.deb_user.controller import  account_status as deb_acount_status_views
from backend.apps.authentication import JWTRefreshController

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
    
]
