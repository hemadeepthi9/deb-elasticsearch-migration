from django.db import models




class College(models.Model):
    OWNERSHIP = [
        (0, "Select"),
        (1, "Public/Government"),
        (2, "Private"),
        (3, "Community"),
        (4, "Trade/Career "),
        (5, "Global Partnership"),
        (6, "Public Private Partnership"),
    ]
    name = models.CharField(max_length=250, null=False)
    short_name = models.CharField(
        max_length=250, blank=True, null=True, default=None
    )
    ownership = models.IntegerField(
        choices=OWNERSHIP, blank=True, null=True, default=None
    )

    class Meta:
        verbose_name = "college"
        verbose_name_plural = "colleges"
        db_table = "colleges"
        managed = False
