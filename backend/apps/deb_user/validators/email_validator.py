import re
from django.core.exceptions import ValidationError
from backend.apps.deb_user.services.email_validate_service import EmailValidationService

EMAIL_REGEX = re.compile(
    r"^[a-zA-Z0-9]+(?:\.[a-zA-Z0-9]+)*"  
    r"@[a-zA-Z0-9]+(?:\.[a-zA-Z0-9]+)*"  
    r"\.[a-zA-Z]{1,}(?:\.[a-zA-Z]{1,})?$"  
)

def validate_email(email: str):
    if not email:
        raise ValidationError("Please enter your email.")

    email = email.strip().lower()

    # No spaces allowed
    if " " in email:
        raise ValidationError("Invalid Email. Please update.")

    # Check regex format
    if not EMAIL_REGEX.fullmatch(email):
        raise ValidationError("Invalid Email. Please update.")

    # Check for consecutive dots
    if ".." in email:
        raise ValidationError("Invalid Email. Please update.")

    # Dot cannot be first or last character
    if email.startswith(".") or email.endswith("."):
        raise ValidationError("Invalid Email. Please update.")

    # Split domain part and check invalid domains via service
    domain = email.split("@")[-1]
    if EmailValidationService.is_invalid_domain(domain):
        raise ValidationError("Invalid Email. Not Allowed")
