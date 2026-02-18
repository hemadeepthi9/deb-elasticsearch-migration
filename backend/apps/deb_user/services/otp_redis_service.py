import secrets
import logging
from django.core.cache import cache

logger = logging.getLogger(__name__)

class EmailOTPRedisService:

    OTP_TTL = 600
    RESEND_COOLDOWN = 30

    def __init__(self, email: str):
        self.email = email.lower().strip()
        self.otp_key = f"email_otp:{self.email}"
        self.cooldown_key = f"email_otp_cd:{self.email}"

    def _generate_otp(self):
        return secrets.randbelow(900000) + 100000

    def set_otp(self):

        cooldown_set = cache.add(
            self.cooldown_key,
            1,
            timeout=self.RESEND_COOLDOWN
        )

        if not cooldown_set:
            ttl = cache.ttl(self.cooldown_key) or 0
            return False, ttl

        otp = self._generate_otp()

        cache.set(
            self.otp_key,
            otp,
            timeout=self.OTP_TTL
        )
        logger.info(
            "OTP generated | email=%s | otp=%s | ttl=%s",
            self.email,
            otp,
            self.OTP_TTL
        )
        return True, otp

    def get_otp(self):
        return cache.get(self.otp_key)

    def clear_otp(self):
        cache.delete(self.otp_key)
        cache.delete(self.cooldown_key)
