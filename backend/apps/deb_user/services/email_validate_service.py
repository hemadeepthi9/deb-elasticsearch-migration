from django.core.exceptions import ValidationError
from backend.apps.deb_user.models.deb_blocked_emails_model import DebBlockedEmail


class EmailValidationService:
    @staticmethod
    def is_blocked_email(email: str) -> bool:
        """
        Check if the given email exists in the blocked emails table.

        Args:
            email (str): Full email address to check.

        Returns:
            bool: True if email is blocked, False otherwise.
        """
        if not email:
            return False  # Email format validation handled elsewhere

        return DebBlockedEmail.objects.filter(email__iexact=email).exists()
