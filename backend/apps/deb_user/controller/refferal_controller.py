from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from backend.apps.deb_user.services.refferal_service import process_referrals

class ReferralCreateAPIView(APIView):

    def post(self, request):
        referral_email = request.data.get("referral_email")
        referred_emails = request.data.get("referred_emails", [])

        if not referral_email or not isinstance(referred_emails, list):
            return Response(
                {"message": "Invalid payload"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(referred_emails) > 5:
            return Response(
                {"message": "Maximum 5 referral emails allowed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        created_count = process_referrals(
            referral_email=referral_email,
            referred_emails=referred_emails
            
        )

        return Response(
            {"created": created_count},
            status=status.HTTP_201_CREATED
        )
