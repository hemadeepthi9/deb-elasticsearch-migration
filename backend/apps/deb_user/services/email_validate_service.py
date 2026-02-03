# backend/apps/deb_user/services/email_service.py

from backend.apps.deb_user.models.deb_invalid_domain_model import DebEmailInvalidDomain

class EmailValidationService:
    @staticmethod
    def is_invalid_domain(domain: str) -> bool:
        """
        Check if the given domain exists in the invalid domains table.
        
        Args:
            domain (str): The domain part of the email to check.
        
        Returns:
            bool: True if domain is invalid, False otherwise.
        """
        if not domain:
            return False  # Empty domain is not handled here, validation elsewhere

        return DebEmailInvalidDomain.objects.filter(domain__iexact=domain).exists()
