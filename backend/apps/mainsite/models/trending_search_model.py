from django.db import models


class TrendingSearch(models.Model):
    domain_id = models.IntegerField()
    title = models.CharField(max_length=10)
    url = models.CharField(max_length=10)
    status = models.CharField(max_length=50)
    weight = models.IntegerField()

    class Meta:
        db_table = "trending_search"
        managed = False

    def __str__(self):
        return str(self.id)


class BaseHit(models.Model):
    view_date = models.DateTimeField(null=True, blank=True)
    entity_id = models.IntegerField()
    entity_type = models.CharField(max_length=255)
    ip = models.CharField(max_length=255)
    device_type = models.CharField(max_length=255)

    class Meta:
        db_table = "base_hit"
        managed = False
