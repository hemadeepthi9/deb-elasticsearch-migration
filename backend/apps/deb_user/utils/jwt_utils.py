import jwt
import uuid
from datetime import timedelta
from django.conf import settings
from django.utils import timezone

def generate_tokens(user, access_minutes=60, months=6):
    """
    Generate a pair of JWT tokens (access and refresh) for a user.

    Args:
        user: User object for which tokens are generated
        access_minutes: Lifetime of access token in minutes
        months: Lifetime of refresh token in months

    Returns:
        tuple: (access_token, refresh_token)
    """
    now = timezone.now()

    # Access token payload
    access_payload = {
        "jti": str(uuid.uuid4()),
        "type": "access",
        "user_id": user.id,
        "email": user.email,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=access_minutes)).timestamp()),
    }

    # Refresh token payload
    refresh_payload = {
        "jti": str(uuid.uuid4()),
        "type": "refresh",
        "user_id": user.id,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=30 * months)).timestamp()),
    }

    # Encode tokens
    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm="HS256")
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm="HS256")

    # Return as tuple for easy unpacking
    return access_token, refresh_token
