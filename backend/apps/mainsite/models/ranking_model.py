from django.db import models


class Ranking(models.Model):
    ranking_authority = models.CharField(
        max_length=255, null=False, blank=True
    )
    ranking_entity = models.CharField(max_length=255, null=False, blank=True)
    ranking_stream = models.PositiveIntegerField(null=True, blank=True)
    year = models.PositiveIntegerField(null=True, default=None)
    nirf_stream = models.CharField(max_length=255, null=True, blank=True)
    added_on = models.DateTimeField(
        db_column="created", auto_now_add=True, blank=True
    )
    created_by = models.IntegerField(default=None, null=False, blank=True)
    status = models.IntegerField(default=0)

    class Meta:
        verbose_name = "ranking"
        verbose_name_plural = "rankings"
        db_table = "ranking"
        managed = False

    def __str__(self):
        return self.ranking_authority


class RankingUploadList(models.Model):
    college = models.ForeignKey(
        "College",
        db_column="college_id",
        related_name="rul_colleges",
        null=True,
        on_delete=models.DO_NOTHING,
    )
    overall_rank = models.CharField(max_length=255, null=True, blank=True)
    overall_score = models.FloatField(null=True)
    overall_score_total = models.PositiveIntegerField(null=True)
    overall_rating = models.CharField(max_length=255, null=True, blank=True)
    ranking = models.ForeignKey(
        "Ranking", related_name="rul_ranking", on_delete=models.CASCADE
    )
    rank_band = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        verbose_name = "ranking_upload_list"
        verbose_name_plural = "ranking_upload_lists"
        db_table = "ranking_upload_list"
        managed = False

    def __str__(self):
        return self.college.name


class CollegeReview(models.Model):
    title = models.CharField(max_length=256, blank=True, null=True)
    uid = models.IntegerField(blank=True, null=True)
    college_id = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    graduation_year = models.DateField(blank=True, null=True)
    batch_graduation_year = models.DateField(blank=True, null=True)
    overall_rating = models.IntegerField(default=0, blank=True, null=True)
    status = models.BooleanField(default=False)
    added_on = models.DateTimeField(
        db_column="created", auto_now_add=True, blank=True
    )

    class Meta:
        ordering = ["-added_on"]
        db_table = "college_reviews"
        managed = False
