from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.deb_user.services.account_service import AccountService
from backend.apps.authentication import CustomJWTAuthentication
from backend.helper.custom_permission import ApiKeyPermission

class AccountStatusController(APIView):
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = (ApiKeyPermission,)

    def get(self, request,version):
        user = request.user
        if not user:
            return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

        user_id = user.id
        user_email = user.email
        account_service = AccountService(user_id)
        subscription_service = SubscriptionService(user_id)

        response_data = {
            "email": user_email,
            "is_subscribed": subscription_service.is_subscribed()
        }

        return Response(response_data, status=status.HTTP_200_OK)




