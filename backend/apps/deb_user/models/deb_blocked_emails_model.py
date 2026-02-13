from django.db import models

class DebBlockedEmail(models.Model):
    email = models.EmailField(max_length=255, unique=True)

    created_by = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    updated_by = models.IntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "deb_blocked_emails"

    def __str__(self):
        return self.email


    