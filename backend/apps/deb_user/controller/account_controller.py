from rest_framework.views import APIView
from rest_framework import status

from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.authentication import CustomJWTAuthentication
from backend.helper.custom_permission import ApiKeyPermission
from backend.apps.deb_user.validators.email_validator import validate_email
from backend.apps.deb_user.validators.name_validator import validate_name
from backend.apps.deb_user.tasks.email_thread_tasks import send_email_task
from backend.apps.deb_user.utils.prepare_deb_subscription_email import prepare_deb_subscription_email


from backend.helper.response import (
    SuccessResponse,
    ErrorResponse,
    UnauthorizedResponse,
)


# class AccountStatusController(APIView):
#     authentication_classes = [CustomJWTAuthentication]
#     permission_classes = (ApiKeyPermission,)

#     def get(self, request, version):
#         user = request.user
#         if not user:
#             return UnauthorizedResponse()

#         user_email = user.email

#         subscription_service = SubscriptionService(user_email)

#         return SuccessResponse(
#             {
#                 "status": "success",
#                 "email": user_email,
#                 "is_subscribed": subscription_service.is_subscribed(),
#             },
#             status=status.HTTP_200_OK
#         )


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


class ManageSubscriptionController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email = request.data.get("email")
        full_name = request.data.get("full_name")
        subscribe_flag = request.data.get("subscribe")
        
        email = email.strip().lower()

        if not email:
            return ErrorResponse(
                "Email is required",
                status=status.HTTP_400_BAD_REQUEST
            )

        if subscribe_flag is None:
            return ErrorResponse(
                "Subscribe flag is required",
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            validate_email(email)
        except Exception as e:
            return ErrorResponse(str(e), status=status.HTTP_400_BAD_REQUEST)

        subscription_service = SubscriptionService(email)

        
        if subscribe_flag:
            if not full_name:
                return ErrorResponse(
                    "Full name is required for subscribing",
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                validate_name(full_name)
            except Exception as e:
                return ErrorResponse(str(e), status=status.HTTP_400_BAD_REQUEST)

            result = subscription_service.subscribe(full_name)

           
            if result["exist"]:
                return SuccessResponse(
                    {
                        "status": "error",
                        "new_subscription": False,
                        "message": "Subscription already exists",
                    },
                    status=status.HTTP_200_OK
                )

           
            if result.get("reactivated", False):
                email_data = prepare_deb_subscription_email(
                    email=email,
                    template_context={
                        "subscriber_name": full_name,
                    }
                )
                send_email_task(email_data)

                return SuccessResponse(
                    {
                        "status": "success",
                        "new_subscription": False,
                        "reactivated": True,
                        "message": "Subscription reactivated successfully",
                    },
                    status=status.HTTP_200_OK
                )

            email_data = prepare_deb_subscription_email(
                email=email,
                template_context={
                    "subscriber_name": full_name,
                }
            )
            send_email_task(email_data)

            return SuccessResponse(
                {
                    "status": "success",
                    "new_subscription": True,
                    "reactivated": False,
                    "message": "Subscription created successfully",
                },
                status=status.HTTP_201_CREATED
            )

        
        """
        else:
            result = subscription_service.unsubscribe()

            if not result:
                return SuccessResponse(
                    {
                        "status": "error",
                        "message": "No active subscription found",
                    },
                    status=status.HTTP_200_OK
                )

            return SuccessResponse(
                {
                    "status": "success",
                    "message": "Unsubscribed successfully",
                },
                status=status.HTTP_200_OK
            )
        """

        # If unsubscribe is disabled
        return ErrorResponse(
            "Unsubscribe functionality is currently disabled",
            status=status.HTTP_400_BAD_REQUEST
        )



