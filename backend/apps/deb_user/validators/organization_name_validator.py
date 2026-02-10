from django.core.exceptions import ValidationError


def validate_organization(organization: str):
    if not organization:
        raise ValidationError("Please enter your organization.")

    organization = organization.strip()

    if len(organization) < 2 or len(organization) > 60:
        raise ValidationError("Organization must be 2 to 60 characters.")
