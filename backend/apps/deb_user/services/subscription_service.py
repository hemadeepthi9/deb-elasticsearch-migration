from django.utils import timezone
from backend.apps.deb_user.models.deb_suscription_model import DebSubscription


class SubscriptionService:

    def __init__(self, user_email: str):
        self.user_email = user_email



    def create_subscription(self, subscriber_name:str):
        """
        Create a new subscription.
        before using this please verify first subscription account should not exist.
        """
        return DebSubscription.objects.create(
            user_email=self.user_email,
            subscriber_name=subscriber_name,
            subscription_status=1,
            subscribed_at=timezone.now(),
            created_by=1,
            updated_by=1,
            created_at=timezone.now(),
            updated_at=timezone.now(),
        )
    
    def subscribe(self, subscriber_name: str):
     subscription, created = DebSubscription.objects.get_or_create(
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

   
     if not created:
        
        if subscription.subscription_status == 0:
            subscription.subscription_status = 1
            subscription.subscriber_name = subscriber_name
            subscription.subscribed_at = timezone.now()
            subscription.updated_at = timezone.now()
            subscription.updated_by = 1
            subscription.save(
                update_fields=[
                    "subscription_status",
                    "subscriber_name",
                    "subscribed_at",
                    "updated_at",
                    "updated_by",
                ]
            )

            return {
                "exist": False,
                "reactivated": True,
                "created": False,
                "subscription": subscription
            }

        
        return {
            "exist": True,
            "reactivated": False,
            "created": False,
            "subscription": subscription
        }

    
     return {
        "exist": False,
        "reactivated": False,
        "created": True,
        "subscription": subscription
    }

    
    def unsubscribe(self) -> bool:
     subscription = DebSubscription.objects.filter(
        user_email=self.user_email,
        subscription_status=1
    ).first()

     if not subscription:
        return False

     subscription.subscription_status = 0
     subscription.updated_at = timezone.now()
     subscription.updated_by = 1
     subscription.save(update_fields=["subscription_status", "updated_at", "updated_by"])

     return True


    def is_subscribed(self) -> bool:
        return DebSubscription.objects.filter(
            user_email=self.user_email,
            subscription_status=1
        ).exists()
