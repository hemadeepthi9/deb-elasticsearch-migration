from rest_framework.views import APIView
from rest_framework import status

from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.authentication import CustomJWTAuthentication
from backend.helper.custom_permission import ApiKeyPermission
from backend.apps.deb_user.validators.email_validator import validate_email
from backend.apps.deb_user.validators.name_validator import validate_name

from backend.helper.response import (
    SuccessResponse,
    ErrorResponse,
    UnauthorizedResponse,
)


class AccountStatusController(APIView):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version):
        user = request.user
        if not user:
            return UnauthorizedResponse()

        user_email = user.email

        subscription_service = SubscriptionService(user_email)

        return SuccessResponse(
            {
                "status": "success",
                "email": user_email,
                "is_subscribed": subscription_service.is_subscribed(),
            },
            status=status.HTTP_200_OK
        )


class CheckSubscriptionController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email = request.data.get("email")

        subscription_service = SubscriptionService(email)

        return SuccessResponse(
            {
                "status": "success",
                "is_subscribed": subscription_service.is_subscribed(),
            },
            status=status.HTTP_200_OK
        )


class CreateSubscriptionController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email = request.data.get("email")
        full_name = request.data.get("full_name")

        try:
            validate_email(email)
            validate_name(full_name)
        except Exception as e:
            return ErrorResponse(
                str(e),
                status=status.HTTP_400_BAD_REQUEST
            )

        subscription_service = SubscriptionService(email)
        result = subscription_service.subscribe(full_name)

        # Subscription already exists
        if result["exist"]:
            return SuccessResponse(
                {
                    "status": "error",
                    "new_subscription": False,
                    "message": "Subscription already exists",
                },
                status=status.HTTP_200_OK
            )

        # Subscription newly created
        return SuccessResponse(
            {
                "status": "success",
                "new_subscription": True,
                "message": "Subscription created successfully",
            },
            status=status.HTTP_201_CREATED
        )
