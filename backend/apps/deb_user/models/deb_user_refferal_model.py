from django.db import models


class DebUserRefferal(models.Model):
    referral_email = models.EmailField(max_length=255)
    referred_email = models.EmailField(max_length=255)

    is_invitation_sent = models.BooleanField(
        default=False,
        help_text="0 = Not Sent, 1 = Sent"
    )

    created_by = models.IntegerField()
    updated_by = models.IntegerField()

    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        db_table = "deb_user_refferal"
        indexes = [
            models.Index(fields=["referral_email"], name="idx_referral_email"),
            models.Index(fields=["referred_email"], name="idx_referred_email"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["referral_email", "referred_email"],
                name="uq_referral_referred"
            )
        ]

    def __str__(self):
        return f"{self.referral_email} → {self.referred_email}"
