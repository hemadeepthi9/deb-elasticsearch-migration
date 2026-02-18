from rest_framework.views import APIView
from rest_framework import status
from google.oauth2 import id_token
from google.auth.transport import requests
from django.conf import settings

from backend.apps.deb_user.services.google_auth_service import GoogleAuthService
from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.deb_user.services.account_service import AccountService
from backend.helper.custom_permission import ApiKeyPermission
from backend.apps.deb_user.validators.name_validator import validate_name
from backend.apps.deb_user.validators.organization_name_validator import validate_organization
from backend.helper.response import SuccessResponse, ErrorResponse
from backend.apps.deb_user.utils.prepare_deb_subscription_email import prepare_deb_subscription_email
from backend.apps.deb_user.tasks.email_thread_tasks import send_email_task
GOOGLE_CLIENT_ID = settings.GOOGLE_CLIENT_ID


class Google_Signup_login_Controller(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        token = request.data.get("token")
        subscribe = request.data.get("subscribe", False)
        organization = request.data.get("organization")
        device_type = request.data.get("device_type")
        source_url = request.data.get("source_url")

        if not token:
            return ErrorResponse(
                "Google token required",
                status=status.HTTP_400_BAD_REQUEST
            )

        if not organization:
            return ErrorResponse(
                "Organization required",
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            validate_organization(organization)
        except Exception as e:
            return ErrorResponse(
                str(e),
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                GOOGLE_CLIENT_ID,
                clock_skew_in_seconds=10,
            )

            if not idinfo.get("email_verified"):
                return ErrorResponse(
                    "Email not verified by Google",
                    status=status.HTTP_400_BAD_REQUEST
                )

            email = idinfo["email"]
            email = email.strip().lower()

            full_name = (
                idinfo.get("name")
                or f"{idinfo.get('given_name', '')} {idinfo.get('family_name', '')}".strip()
            )

            if not full_name:
                return ErrorResponse(
                    "Unable to fetch name from Google account",
                    status=status.HTTP_400_BAD_REQUEST
                )

            validate_name(full_name)

        except Exception as e:
            return ErrorResponse(
                f"Invalid Google token: {str(e)}",
                status=status.HTTP_400_BAD_REQUEST
            )

        service = GoogleAuthService(email, organization)

        try:
            access, access_expiry = service.signup(
                full_name=full_name,
                device_type=device_type,
                source_url=source_url
            )
        except ValueError as e:
            return ErrorResponse(
                str(e),
                status=status.HTTP_400_BAD_REQUEST
            )

        subscription_service = SubscriptionService(email)

        if subscribe:
            subscription_service.subscribe(full_name)
            email_data = prepare_deb_subscription_email(
                email=email,
                template_context={
                    "subscriber_name": full_name,
                }
            )
            send_email_task(email_data)
            message = "Sign Up successful and subscribed"
            subscribe = True
        else:
            message = "Sign Up successful"
            subscribe = False

        response = SuccessResponse(
            {
                
                "status": "success",
                "message": message,
                "email": email,
                "user_full_name": full_name,
                "organization": organization,
                "subscribe": subscribe,
                "access_expiry": access_expiry,
                "acess_token": access
            },
            status=status.HTTP_200_OK
        )

        response.set_cookie(
            key="access",
            value=access,
            max_age=15552000,
            httponly=True,
            secure=True,
            samesite="None",
            path="/",
        )

        return response




class GoogleLoginController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        token = request.data.get("token")

        if not token:
            return ErrorResponse(
                "Google token required",
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                GOOGLE_CLIENT_ID,
                clock_skew_in_seconds=10,
            )

            if not idinfo.get("email_verified"):
                return ErrorResponse(
                    "Email not verified by Google",
                    status=status.HTTP_400_BAD_REQUEST
                )

            email = idinfo.get("email")
            email = email.strip().lower()

            full_name_google = (
                idinfo.get("name")
                or f"{idinfo.get('given_name', '')} {idinfo.get('family_name', '')}".strip()
            )

        except Exception:
            return ErrorResponse(
                "Invalid Google token",
                status=status.HTTP_400_BAD_REQUEST
            )

        
        account_service = AccountService(email)
        exists, full_name = account_service.exists()

        if not exists:
         return SuccessResponse(
        {
            "status": "success",
            "new_user": True,
            "message": "Account does not exist. Please provide organization and complete signup.",
            "user_email": email,
            "user_full_name": full_name_google

        },
        status=status.HTTP_200_OK
    )


        service = GoogleAuthService(email)

        try:
            access, access_expiry, user_organization, full_name = service.login()
        except ValueError as e:
            return ErrorResponse(str(e), status=status.HTTP_400_BAD_REQUEST)

        is_subscribed = SubscriptionService(email).is_subscribed()

        response = SuccessResponse(
            {
                "status": "success",
                "new_user": False,
                "message": "Login successful",
                "is_subscribed": is_subscribed,
                "user_email": email,
                "user_full_name": full_name,
                "user_organization": user_organization,
                "access_expiry":access_expiry,
                "acess_token" :access
            },
            status=status.HTTP_200_OK
        )

        response.set_cookie(
    key="access",
    value=access,
    max_age=15552000,
    httponly=True,
    secure=True,          
    samesite="None",      
    path="/",
)


        return response
