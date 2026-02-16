from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from backend.apps.deb_user.services.refferal_service import process_referrals
from backend.helper.response import SuccessResponse, ErrorResponse
from backend.helper.custom_permission import ApiKeyPermission


class ReferralCreateAPIView(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        referral_email = request.data.get("referral_email")
        referred_emails = request.data.get("referred_emails", [])

        # Basic validation
        if not referral_email or not isinstance(referred_emails, list):
            return ErrorResponse(
                "Invalid payload",
                status=status.HTTP_400_BAD_REQUEST
            )

        if not referred_emails:
            return ErrorResponse(
                "Referred emails list cannot be empty",
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(referred_emails) > 5:
            return ErrorResponse(
                "Maximum 5 referral emails allowed",
                status=status.HTTP_400_BAD_REQUEST
            )

        result = process_referrals(
            referral_email=referral_email,
            referred_emails=referred_emails
        )

        if not result.get("success"):
            return ErrorResponse(
                result.get("message", "Referral processing failed"),
                status=status.HTTP_400_BAD_REQUEST
            )

        # status_code = (
        #     status.HTTP_200_OK
        #     if result.get("message") == "All referred users are already subscribed"
        #     else status.HTTP_201_CREATED
        # )

        return SuccessResponse(
            {
                "status": "success",
                "message": result["message"],
                "total_processed": result["count"],
                "created": result["created"],
                "updated": result["updated"],
            },
            status=status.HTTP_201_CREATED
        )


