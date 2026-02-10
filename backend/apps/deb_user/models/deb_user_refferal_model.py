from django.db import models
from django.utils import timezone


class DebUserRefferal(models.Model):
    referral_email = models.EmailField(max_length=255)
    referred_email = models.EmailField(max_length=255)

    is_invitation_sent = models.BooleanField(default=False)
    refer_count = models.PositiveIntegerField(default=1)

    created_by = models.IntegerField()
    updated_by = models.IntegerField()

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "deb_user_refferal"
        indexes = [
            models.Index(
                fields=["referral_email", "created_at"],
                name="idx_referral_created_at"
            ),
           
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["referral_email", "referred_email"],
                name="uq_referral_referred"
            )
        ]
