"""
DEB App URL Configuration
"""

from django.urls import path
from backend.apps.deb_user.controller import email_controller as deb_emai_api_views
from backend.apps.deb_user.controller import google_controller as deb_google_api_views
from backend.apps.deb_user.controller import  account_controller as deb_acount_status_views
from backend.apps.authentication import JWTRefreshController
from backend.apps.deb_user.controller.account_controller import ManageSubscriptionController
from backend.apps.deb_user.controller import refferal_controller as deb_referral_views

urlpatterns = [
    path(
        "api/<int:version>/send-otp-signup",
        deb_emai_api_views.SignupOTPRequestController.as_view(),
        name="deb.signup-otp=request"
    ),
    path(
        "api/<int:version>/send-otp-login",
        deb_emai_api_views.LoginOTPRequestController.as_view(),
        name="deb.login-otp-request"
    ),
    path(
        "api/<int:version>/google-signup-login",
        deb_google_api_views.Google_Signup_login_Controller.as_view(),
        name="deb.google-signup"
    ),
    path(
        "api/<int:version>/google-login",
        deb_google_api_views.GoogleLoginController.as_view(),
        name="deb.google-login"
    ),
    path(
        "api/<int:version>/email-login",
        deb_emai_api_views.EmailLoginController.as_view(),
        name="deb.email-login"
    ),
    path(
        "api/<int:version>/email-signup",
        deb_emai_api_views.EmailSignupController.as_view(),
        name="deb.email-signup"
    ),
    # path(  
    #     "api/<int:version>/account/status",
    #     deb_acount_status_views.AccountStatusController.as_view(),
    #     name="deb.acount-status"
    # ),
    
    path(
        "api/<int:version>/gettoken/refreshtoken",
        JWTRefreshController.as_view(),
        name="deb.refresh-token"
    ),
    # path(
    #     "api/<int:version>/check-subscription",
    #     CheckSubscriptionController.as_view(),
    #     name="deb.check-subscription"
    # ),
    path(
        "api/<int:version>/subscription",
        ManageSubscriptionController.as_view(),
        name="deb.create-subscription"
    ),
     path(
        "api/<int:version>/refer/user",
        deb_referral_views.ReferralCreateAPIView.as_view(),
        name="deb.home-page-api",
    ),
]
