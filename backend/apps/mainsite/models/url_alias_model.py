from django.db import models
from django.utils import timezone


class UrlAlias(models.Model):
    ACTIVE = 1
    INACTIVE = 2

    STATUS_CHOICES = [
        (ACTIVE, "Active"),
        (INACTIVE, "In Active"),
    ]

    id = models.AutoField(primary_key=True)
    url_meta_pattern_id = models.IntegerField(null=False)
    source = models.CharField(max_length=255, null=True)
    alias = models.CharField(max_length=255, null=True)
    created = models.IntegerField(("Created"), default=0)
    updated = models.IntegerField(("Updated"), default=0)
    created_by = models.IntegerField(null=False, blank=False)
    updated_by = models.IntegerField(null=False, blank=False)
    status = models.SmallIntegerField(
        choices=STATUS_CHOICES, null=False, blank=False
    )
    facet_flag = models.IntegerField(null=False, blank=False)
    push_to_sitemap = models.IntegerField(null=True, blank=True, default=1)
    h1_tag = models.CharField(max_length=255, null=True)

    class Meta:
        db_table = "base_url_alias"
        managed = False


class Keywords(models.Model):
    entity_id = models.IntegerField()
    entity_type = models.CharField(max_length=255)
    keyword = models.CharField(max_length=255)
    display_name = models.CharField(max_length=255)
    created = models.DateTimeField(default=timezone.now)
    created_by = models.IntegerField(default=None, null=False, blank=False)
    updated = models.DateTimeField(default=timezone.now)
    updated_by = models.IntegerField(default=None, null=False, blank=False)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = "keywords"
        managed = False
