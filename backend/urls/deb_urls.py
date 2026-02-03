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
    path(
        "api/<int:version>/send-otp-signup",
         deb_emai_api_views.SignupOTPRequestController.as_view(),
         name="signup-otp=request"
    ),
    path(
        "api/<int:version>/send-otp-login",
         deb_emai_api_views.LoginOTPRequestController.as_view(),
         name="login-otp-request"
    ),
    path(
        "api/<int:version>/google-signup",
         deb_google_api_views.GoogleSignupController.as_view(),
         name="google-signup"
    ),
    path(
        "api/<int:version>/google-login",
         deb_google_api_views.GoogleLoginController.as_view(),
         name="google-login"
    ),
   path(
        "api/<int:version>/email-login",
         deb_emai_api_views.EmailLoginController.as_view(),
         name="email-login"
    ),
    path(
          "api/<int:version>/email-signup",
            deb_emai_api_views.EmailSignupController.as_view(),
            name="email-signup"
     ),
     path(
         
         "api/<int:version>/account/status",
            deb_acount_status_views.AccountStatusController.as_view(),
            name="acount-status"
     ),

     path(
         
         "api/<int:version>/gettoken/refreshtoken",
            JWTRefreshController.as_view(),
            name="refresh-token"
     )
]
