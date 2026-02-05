from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.deb_user.models.deb_user_refferal_model import DebUserRefferal
from backend.helper.custom_permission import ApiKeyPermission
from django.utils import timezone
from backend.apps.deb_user.validators.email_validator import validate_email

class RefferUser(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        referral_email = request.data.get("referral_email")
        referred_emails = request.data.get("referred_emails", [])

        validate_email(referral_email)

        if not isinstance(referred_emails, list) or not referred_emails:
            return Response(
                {"error": "referred_emails must be a non-empty list"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        if not SubscriptionService(referral_email).is_subscribed():
            return Response(
                {"error": "Referral email is not subscribed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        created = []
        skipped = []
#
        
        for email in referred_emails:
            
            if not isinstance(email, str):
                skipped.append(email)
                continue

            
            if SubscriptionService(email).is_subscribed():
                skipped.append(email)
                continue

            
            DebUserRefferal.objects.get_or_create(
                referral_email=referral_email,
                referred_email=email,
                defaults={
                    "is_invitation_sent": 0,
                    "created_at": timezone.now(),
                    "updated_at": timezone.now(),
                }
            )

            created.append(email)

        return Response(
            {
                "message": "Referral processed successfully",
                "created_referrals": created,
                "skipped_emails": skipped,
            },
            status=status.HTTP_200_OK
        )
