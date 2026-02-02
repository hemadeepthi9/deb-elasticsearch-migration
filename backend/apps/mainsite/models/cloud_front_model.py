from django.db import models


class CloudfrontCachePurgeRequests(models.Model):
    urls = models.TextField(null=True, blank=True)
    entity_type = models.CharField(max_length=255, null=True, blank=True)
    entity_id = models.IntegerField(null=True, blank=True)
    response = models.TextField(null=True, blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "cloudfront_cache_purge_requests"
        managed = False


class CloudfrontLambdaUrls(models.Model):
    #  NOT_TRIGGERED, OK, NOT_FOUND, INCOMPLETE = range(4)
    NOT_TRIGGERED, OK, NOT_FOUND = range(3)
    STATUS_CHOICES = (
        (NOT_TRIGGERED, "Not Triggered"),
        (OK, "Ok"),
        (NOT_FOUND, "Not Found"),
    )

    url = models.TextField(null=True, blank=True)
    status = models.IntegerField(
        choices=STATUS_CHOICES, default=0, null=True, blank=True
    )
    response = models.TextField(null=True, blank=True)
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "cloudfront_lambda_urls"
        managed = False
