from backend.apps.deb_user.services.redis_blocked_emails_service import (
    is_email_blocked,
)


class EmailValidationService:
    @staticmethod
    def is_blocked_email(email: str) -> bool:
        """
        Check if the given email exists in the blocked emails
        Redis set (no database query).

        Args:
            email (str): Full email address to check.

        Returns:
            bool: True if email is blocked, False otherwise.
        """
        if not email:
            return False  # Email format validation handled elsewhere

        return is_email_blocked(email)
