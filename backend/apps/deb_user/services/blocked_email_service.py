from django.db import transaction
from backend.apps.deb_user.models.deb_blocked_emails_model import DebBlockedEmail

class DebBlockedEmailService:
    @staticmethod
    @transaction.atomic
    def add_email(email: str) -> DebBlockedEmail:
        """
        Add a new blocked email.
        Signals will run automatically on create.
        """
        blocked_email, created = DebBlockedEmail.objects.get_or_create(
            email=email.lower().strip(),
            defaults={
                "created_by": 1,
                "updated_by": 1,
            },
        )

        if not created:
            # Optional: update updated_by if already exists
            blocked_email.updated_by = 1
            blocked_email.save(update_fields=["updated_by", "updated_at"])

        return blocked_email

    @staticmethod
    @transaction.atomic
    def delete_email(email: str) -> int:
        """
        Delete a blocked email.
        Signals will run automatically on delete.
        Returns number of deleted objects.
        """
        deleted_count, _ = DebBlockedEmail.objects.filter(email=email.lower().strip()).delete()
        return deleted_count
