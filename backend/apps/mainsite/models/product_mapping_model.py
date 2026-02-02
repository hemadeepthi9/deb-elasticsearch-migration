from django.db import models
from django.utils import timezone


class Filters(models.Model):
    entity_type = models.CharField(max_length=255)
    name = models.CharField(max_length=255, null=True)
    created = models.DateTimeField(default=timezone.now)
    created_by = models.IntegerField(default=None, null=False, blank=False)
    updated = models.DateTimeField(default=timezone.now)
    updated_by = models.IntegerField(default=None, null=False, blank=False)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = "filters"
        indexes = [
            models.Index(
                fields=[
                    "id",
                ]
            ),
            models.Index(
                fields=[
                    "name",
                ]
            ),
            models.Index(
                fields=[
                    "entity_type",
                ]
            ),
            models.Index(
                fields=[
                    "status",
                ]
            ),
        ]
        managed = False

    def __str__(self):
        return self.name


class ProductMapping(models.Model):
    entity_type = models.CharField(max_length=50)
    entity_id = models.IntegerField()
    educationlevel_id = models.IntegerField()
    subject_id = models.IntegerField()
    preparetype_id = models.IntegerField()
    year = models.IntegerField()
    created = models.DateTimeField(null=True, blank=True)
    created_by = models.IntegerField()
    updated = models.DateTimeField(null=True, blank=True)
    updated_by = models.IntegerField()

    class Meta:
        db_table = "product_mapping"
        managed = False


class ProductMappingFilter(models.Model):
    product_type = models.CharField(max_length=50)
    filter = models.ForeignKey(Filters, on_delete=models.DO_NOTHING, null=True)
    sticky_cta_name = models.CharField(max_length=30)
    sticky_url_name = models.CharField(max_length=500)
    product_mapping_id = models.IntegerField()
    article_mapping_title = models.CharField(max_length=50)
    article_mapping_description = models.CharField(max_length=200)
    article_mapping_cta = models.CharField(max_length=30)
    article_mapping_url = models.CharField(max_length=250)
    text_mapping = models.TextField(default=None)
    mapping_type = models.TextField(default=None)
    embedded_form_pitch_text = models.CharField(
        max_length=255, blank=True, null=True
    )
    embedded_form_title = models.CharField(
        max_length=255, blank=True, null=True
    )
    embedded_form_cta = models.CharField(max_length=255, blank=True, null=True)
    embedded_form_url = models.CharField(max_length=255, blank=True, null=True)
    embedded_form_thankyou_page_text = models.CharField(
        max_length=255, blank=True, null=True
    )
    embedded_form_thankyou_page_cta_name = models.CharField(
        max_length=255, blank=True, null=True
    )
    learn_embedded_form_url = models.CharField(
        max_length=255, blank=True, null=True
    )
    form_type = models.CharField(max_length=255, blank=True, null=True)
    rank = models.CharField(max_length=255, blank=True, null=True)
    embedded_form_news_ndtv_position = models.CharField(
        max_length=255, blank=True, null=True
    )

    created = models.DateTimeField(null=True, blank=True)
    created_by = models.IntegerField()
    updated = models.DateTimeField(null=True, blank=True)
    updated_by = models.IntegerField()

    class Meta:
        db_table = "product_mapping_filter"
        managed = False
