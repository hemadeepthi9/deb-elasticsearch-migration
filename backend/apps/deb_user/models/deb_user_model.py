from django.db import models


class DebUser(models.Model):

    LOGIN_MODE_CHOICES = [
        (0, 'Manual'),
        (1, 'Google'),
    ]

    SIGNUP_MODE_CHOICES = [
        (0, 'Manual'),
        (1, 'Google'),
    ]

    GENDER_CHOICES = [
        (1, 'Male'),
        (2, 'Female'),
        (3, 'Others'),
    ]

    DEVICE_TYPE_CHOICES = [
        (1, 'Desktop'),
        (2, 'Mobile'),
    ]

    AUTH_VERIFICATION_CHOICES = [
        (0, 'Phone not verified'),
        (1, 'Phone verified'),
        (2, 'Email verified'),
        (3, 'Phone + Email verified'),
    ]

    email = models.EmailField(unique=True, max_length=255)
    full_name = models.CharField(max_length=60)
    organization = models.CharField(max_length=60, null=True, blank=True)

    
    login_mode = models.PositiveSmallIntegerField(
    choices=LOGIN_MODE_CHOICES,
    null=True,
    blank=True
)

    
    signup_mode = models.PositiveSmallIntegerField(
        choices=SIGNUP_MODE_CHOICES
    )

    auth_verification_status = models.PositiveSmallIntegerField(
        choices=AUTH_VERIFICATION_CHOICES,
        null=True,
        blank=True
    )

    welcome_email_send = models.BooleanField(default=False)

    gender = models.PositiveSmallIntegerField(
        choices=GENDER_CHOICES,
        null=True,
        blank=True
    )

    device_type = models.PositiveSmallIntegerField(
        choices=DEVICE_TYPE_CHOICES,
        null=True,
        blank=True
    )

    source_url = models.TextField(null=True, blank=True)

    is_active = models.BooleanField(default=True)
    last_login = models.DateTimeField(null=True, blank=True)

    created_by = models.IntegerField()
    created_at = models.DateTimeField()

    updated_by = models.IntegerField()
    updated_at = models.DateTimeField()

    class Meta:
        db_table = "deb_user"
        indexes = [
            models.Index(
                fields=[
                    'device_type',
                    'login_mode',
                    'auth_verification_status'
                ],
                name="idx_device_login_auth",
            ),
        ]

    def __str__(self):
        return self.email
