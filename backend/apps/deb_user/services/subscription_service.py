from django.utils import timezone
from backend.apps.deb_user.models.deb_suscription_model import DebSubscription


class SubscriptionService:

    def __init__(self, user_email: str):
        self.user_email = user_email

    def subscribe(self, subscriber_name: str):
        DebSubscription.objects.get_or_create(
            user_email=self.user_email,
            defaults={
                "subscriber_name": subscriber_name,
                "subscription_status": 1,
                "subscribed_at": timezone.now(),
                "created_by": 1,
                "updated_by": 1,
                "created_at": timezone.now(),
                "updated_at": timezone.now(),
            }
        )

    def is_subscribed(self) -> bool:
        return DebSubscription.objects.filter(
            user_email=self.user_email,
            subscription_status=1
        ).exists()
