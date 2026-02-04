from django.db import models


class DebSubscription(models.Model):
    SUBSCRIPTION_STATUS_CHOICES = [
        (0, 'Inactive'),
        (1, 'Active'),
    ]

    user_email = models.EmailField(
        max_length=255,
        unique=True
    )

    subscriber_name = models.CharField(
        max_length=60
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
        return f"Subscription for {self.user_email} ({self.get_subscription_status_display()})"
