import re
from django.core.exceptions import ValidationError

# Only letters, dot and single spaces between words
NAME_REGEX = re.compile(r"^[A-Za-z]+(?:[.][A-Za-z]+| [A-Za-z]+)*$")

def validate_name(name: str):
    if not name:
        raise ValidationError("Please enter your name.")

    name = name.strip()

    # Length check
    if len(name) < 2 or len(name) > 60:
        raise ValidationError("Invalid Name. Please enter 2 to 60 characters.")

    # Consecutive spaces check
    if "  " in name:
        raise ValidationError("Invalid Name. Please enter 2 to 60 characters.")

    # Regex validation
    if not NAME_REGEX.fullmatch(name):
        raise ValidationError("Invalid Name. Please enter 2 to 60 characters.")
