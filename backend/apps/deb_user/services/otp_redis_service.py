import random
from django.core.cache import cache


class EmailOTPRedisService:
    """
    Redis is ONLY responsible for:
    - setting OTP
    - reading OTP
    - clearing OTP
    - enforcing resend cooldown
    """

    OTP_TTL = 600          # 10 minutes
    RESEND_COOLDOWN = 30   # 30 seconds

    def __init__(self, email: str):
        self.email = email.lower().strip()

    def _otp_key(self):
        return f"email_otp:{self.email}"

    def _cooldown_key(self):
        return f"email_otp_cd:{self.email}"

    def _generate_otp(self):
        return random.randint(100000, 999999)

    def can_set_otp(self):
        """
        Check resend cooldown
        """
        ttl = cache.ttl(self._cooldown_key())
        if ttl and ttl > 0:
            return False, ttl
        return True, 0

    def set_otp(self):
        """
        Set OTP in Redis (no email sending here)
        """
        can_set, wait = self.can_set_otp()
        if not can_set:
            return False, wait

        otp = self._generate_otp()
        cache.set(self._otp_key(), otp, self.OTP_TTL)
        cache.set(self._cooldown_key(), 1, self.RESEND_COOLDOWN)

        return True, otp

    def get_otp(self):
        """
        Fetch OTP from Redis
        """
        return cache.get(self._otp_key())

    def clear_otp(self):
        """
        Remove OTP and cooldown
        """
        cache.delete(self._otp_key())
        cache.delete(self._cooldown_key())
