from django.utils import timezone
from backend.apps.deb_user.models.deb_suscription_model import DebSubscription


class SubscriptionService:

    def __init__(self, user_id: int):
        self.user_id = user_id

    def subscribe(self):
        DebSubscription.objects.get_or_create(
            user_id=self.user_id,
            defaults={
                "subscription_status": 1,
                "subscribed_at": timezone.now(),
                "created_by": self.user_id,
                "updated_by": self.user_id,
                "created_at": timezone.now(),
                "updated_at": timezone.now(),
            }
        )
    
    def is_subscribed(self) -> bool:
        """
        Returns True if the user has an active subscription.
        """
        return DebSubscription.objects.filter(
            user_id=self.user_id,
            subscription_status=1
        ).exists()