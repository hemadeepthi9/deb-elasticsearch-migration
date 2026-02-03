from django.db import models


class Domain(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    is_stream = models.BooleanField(default=False)
    weight = models.IntegerField(default=0)
    description = models.TextField()
    cdn_enabled = models.BooleanField(default=False)
    display_status = models.BooleanField(default=False)
    old_domain_name = models.CharField(max_length=255)
    old_domain_ids = models.IntegerField(null=False, blank=False)
    published = models.CharField(max_length=255)

    class Meta:
        db_table = "domain"
        verbose_name = "domain"
        verbose_name_plural = "domains"
        managed = False

    def __str__(self):
        return f"{self.id} - {self.name}"
