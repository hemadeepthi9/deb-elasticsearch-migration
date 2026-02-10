import jwt
import uuid
from datetime import timedelta
from django.conf import settings
from django.utils import timezone

def generate_tokens(user, months=6):
    now = timezone.now()
    access_expiry = now + timedelta(days=30 * months)

    access_payload = {
        "jti": str(uuid.uuid4()),
        "type": "access",
        "user_id": user.id,
        "email": user.email,
        "iat": int(now.timestamp()),
        "exp": int(access_expiry.timestamp()),
    }

    access_token = jwt.encode(
        access_payload,
        settings.SECRET_KEY,
        algorithm="HS256"
    )

    return access_token, access_expiry.isoformat()
