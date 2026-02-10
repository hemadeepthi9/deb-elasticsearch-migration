from django.utils import timezone
from backend.apps.deb_user.models.deb_user_model import DebUser
from backend.apps.deb_user.services.otp_redis_service import EmailOTPRedisService


class OTPService:

    def __init__(self, email: str):
        self.email = email
        self.redis_service = EmailOTPRedisService(email)

    def verify(self, entered_otp: str) -> bool:
        redis_otp = self.redis_service.get_otp()

        if not redis_otp:
            return False

        if str(redis_otp) != str(entered_otp):
            return False

        self.redis_service.clear_otp()

        DebUser.objects.filter(email=self.email).update(
            auth_verification_status=2,
            updated_at=timezone.now()
        )

        return True
