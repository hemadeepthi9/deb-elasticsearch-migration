from django.db import models
from backend.apps.deb_user.models.deb_user_model import DebUser


class DebSubscription(models.Model):
    SUBSCRIPTION_STATUS_CHOICES = [
        (0, 'Inactive'),
        (1, 'Active'),
    ]

    user = models.OneToOneField(
        DebUser,
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="subscription"
    )

    subscription_status = models.PositiveSmallIntegerField(
        choices=SUBSCRIPTION_STATUS_CHOICES,
        default=1
    )

    subscribed_at = models.DateTimeField()

    created_by = models.IntegerField()
    created_at = models.DateTimeField()

    updated_by = models.IntegerField()
    updated_at = models.DateTimeField()

    class Meta:
        db_table = "deb_subscription"
        indexes = [
            
            models.Index(fields=['subscription_status', 'subscribed_at']),
        ]

    def __str__(self):
        return f"Subscription for {self.user.email} ({self.get_subscription_status_display()})"
