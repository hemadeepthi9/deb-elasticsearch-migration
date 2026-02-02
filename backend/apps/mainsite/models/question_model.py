from django.db import models

from backend.apps.mainsite.models.url_alias_model import Keywords


class Question(models.Model):
    QUESTION_STATUS = (
        ("Published", "Published"),
        ("Unpublished", "Unpublished"),
        ("Deleted", "Deleted"),
    )
    title = models.TextField(max_length=300, blank=False, null=False)
    description = models.TextField(max_length=300, blank=True, null=True)
    user_id = models.IntegerField()
    status = models.CharField(max_length=255, choices=QUESTION_STATUS)
    entity_id = models.IntegerField(null=True, blank=True, default=0)
    entity_type = models.CharField(null=True, blank=True, max_length=255)
    answer_count = models.IntegerField(default=0)
    is_faq = models.IntegerField(null=True, blank=True, default=0)

    class Meta:
        verbose_name = "questions"
        verbose_name_plural = "questions"
        db_table = "questions"
        managed = False


class QuestionKeyword(models.Model):
    TAGGING_CHOICES = ((0, "manual"), (1, "auto"))
    id = models.AutoField(primary_key=True)
    question = models.ForeignKey(
        "Question",
        db_column="question_id",
        related_name="question_keyword",
        on_delete=models.DO_NOTHING,
    )
    keyword = models.ForeignKey(
        Keywords, db_column="keyword_id", on_delete=models.DO_NOTHING
    )
    tagged = models.IntegerField(choices=TAGGING_CHOICES)

    class Meta:
        db_table = "question_keywords"
        indexes = [
            models.Index(
                fields=[
                    "id",
                ]
            ),
            models.Index(
                fields=[
                    "question_id",
                ]
            ),
            models.Index(
                fields=[
                    "keyword_id",
                ]
            ),
        ]
        managed = False
