from django.db import models


class CategoryRelation(models.Model):
    name = models.CharField(max_length=50)
    hindi_name = models.CharField(max_length=50)
    slug = models.CharField(max_length=50, null=True, blank=True)
    parent_category = models.ForeignKey("self", on_delete=models.DO_NOTHING)
    news_type = models.IntegerField()
    meta_title = models.CharField(max_length=500, null=True, blank=True)
    meta_description = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        db_table = "category_relation"
        managed = False
