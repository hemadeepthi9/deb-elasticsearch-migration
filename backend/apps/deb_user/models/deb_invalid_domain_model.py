
from django.db import models

class DebEmailInvalidDomain(models.Model):
    domain = models.CharField(max_length=100, unique=True)

    created_by = models.IntegerField()
    created_at = models.DateTimeField()

    updated_by = models.IntegerField()
    updated_at = models.DateTimeField()

    class Meta:
        db_table = "deb_email_invalid_domains"

    def __str__(self):
        return self.domain