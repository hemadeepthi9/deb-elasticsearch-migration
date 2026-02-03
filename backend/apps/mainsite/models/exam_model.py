from django.db import models

from backend.apps.mainsite.models.domain_model import Domain


class Exam(models.Model):
    """
    Model for the Basic Details Tab of Exam
    """

    exam_name = models.CharField(max_length=255)
    exam_short_name = models.CharField(max_length=255, blank=True)
    exam_category = models.CharField(max_length=255, blank=True)
    type_of_exam = models.CharField(max_length=255, blank=True)
    exam_reference = models.CharField(max_length=255, null=True, blank=True)
    exam_conducting_body = models.CharField(
        max_length=255, null=True, blank=True
    )
    super_parent_id = models.IntegerField(null=True, default=None, blank=True)
    status = models.CharField(max_length=255, null=True, blank=True)
    domain = models.ForeignKey(Domain, on_delete=models.DO_NOTHING)
    updated = models.DateTimeField(null=True, blank=True)
    preferred_education_level_id = models.IntegerField(
        null=True, default=None, blank=True
    )

    class Meta:
        db_table = "exams"
        verbose_name = "Exam"
        verbose_name_plural = "Exams"
        managed = False


class ExamDates(models.Model):
    """
    Applications for Exam
    """

    ADVERTISEMENT_DATE = 1
    APPLICATION_DATE = 2
    LATE_FEE_APPLICATION_DATE = 3
    APPLICATION_CORRECTION_DATE = 4
    CHOICE_OF_EXAM_CITY = 5
    ADMIN_CARD_PRE_EXAM_TRAINING = 6
    ADMIT_CARD_DATE = 7
    SLOT_BOOKING_DATE = 8
    EXAM_DATE = 9
    ANSWER_KEY_DATE = 10
    SCORE_CARD_DATE = 11
    RESULT_DATE = 12
    COUNSELLING_DATE = 13
    INTERVIEW_DATE = 14
    OTHERS = 15

    DATE_TYPE = (
        (None, "-- Select Date Type --"),
        (1, "Advertisement Date"),
        (2, "Application Date"),
        (3, "Late Fee Application Date"),
        (4, "Application Correction Date"),
        (5, "Choice of Exam City"),
        (6, "Admit Card(Pre Exam Training)"),
        (7, "Admit Card Date"),
        (8, "Slot Booking Date"),
        (9, "Exam Date"),
        (10, "Answer Key Date"),
        (11, "Score Card Date"),
        (12, "Result Date"),
        (13, "Counselling Date"),
        (14, "Interview Date"),
        (15, "Others"),
    )

    date_type = models.CharField(
        max_length=255, blank=True, null=True, choices=DATE_TYPE
    )
    date_name = models.CharField(max_length=255, blank=True, null=True)
    mode = models.CharField(max_length=255, blank=True, null=True)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    tentative = models.CharField(max_length=255, blank=True, null=True)
    exam = models.ForeignKey(Exam, on_delete=models.DO_NOTHING)

    class Meta:
        db_table = "exam_dates"
        verbose_name = "ExamDate"
        verbose_name_plural = "ExamDates"
        managed = False
