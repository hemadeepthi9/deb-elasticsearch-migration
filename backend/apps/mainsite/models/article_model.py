from django.db import models

from backend.apps.mainsite.models.category_relation_model import CategoryRelation
from datetime import datetime
from django.utils import timezone


class News(models.Model):
    language_id = models.IntegerField(default=44)
    type = models.CharField(max_length=45, null=True, blank=True)
    relate_to = models.CharField(max_length=45, null=True, blank=True)
    title = models.CharField(max_length=250, null=True, blank=True)
    story = models.TextField(default=None)
    page_title = models.CharField(max_length=255, null=True, blank=True)
    page_description = models.TextField(default=None)
    status = models.CharField(max_length=255, null=True, blank=True)
    updated = models.DateTimeField(null=True, blank=True)
    created = models.DateTimeField(null=True, blank=True)
    published = models.DateTimeField(null=True, blank=True)
    featured = models.IntegerField(null=False, blank=False)
    slug = models.CharField(max_length=255)
    image = models.CharField(max_length=255)
    author_name = models.CharField(max_length=255)
    caption = models.CharField(max_length=255)
    live_blog = models.BooleanField(default=False)
    author = models.IntegerField()
    category_relation_id = models.IntegerField(default=0)
    category_relation_name = models.CharField(
        max_length=255, null=True, blank=True
    )
    category_relation_hindi_name = models.CharField(
        max_length=255, null=True, blank=True
    )
    category_relation_slug = models.CharField(
        max_length=255, null=True, blank=True
    )
    sub_heading = models.CharField(max_length=255)
    next_story_id = models.IntegerField(null=True, blank=True)
    article_keywords = models.CharField(max_length=255, null=True, blank=True)
    live_blog_start_date = models.DateTimeField(null=True, blank=True)
    live_blog_end_date = models.DateTimeField(null=True, blank=True)
    live_blog_description = models.TextField(default=None)
    mark_as = models.IntegerField(null=True, blank=True)
    read_time = models.CharField(max_length=255, null=True, blank=True)
    newsletter_status = models.BooleanField(default=0)
    newsletter_weight = models.IntegerField(default=None, null=False, blank=False)
    is_deb_interview = models.BooleanField(null=True,blank=True,default=None)
    video_url = models.CharField(max_length=255,null=True,blank=True)
    video_caption = models.CharField(max_length=255,null=True,blank=True)


    class Meta:
        db_table = "cnext_news"
        managed = False

    def __str__(self):
        return str(self.id)


class ArticleEntities(models.Model):
    relate_to = models.CharField(max_length=255)
    entity_id = models.IntegerField()
    sub_entity_type = models.CharField(max_length=255)
    article_id = models.IntegerField()

    class Meta:
        db_table = "article_entities"
        managed = False

    def __str__(self):
        return str(self.id)


class ArticleLiveBlog(models.Model):
    article = models.ForeignKey("News", on_delete=models.DO_NOTHING)
    title = models.CharField(max_length=255)
    description = models.TextField(default=None)
    updated_at = models.DateTimeField()
    updated_by = models.IntegerField(null=True, blank=True)
    highlight = models.BooleanField(default=False)
    status = models.IntegerField()
    created_by = models.IntegerField()
    created_at = models.DateTimeField()
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "article_live_blog"
        managed = False

    def __str__(self):
        return str(self.id)


class ArticleFilter(models.Model):
    filters_id = models.IntegerField()
    article_id = models.IntegerField()

    class Meta:
        db_table = "article_filters"
        managed = False

    def __str__(self):
        return str(self.id)
    
    
class PreferredEducationLevel(models.Model):
    name=models.CharField(max_length=255, null=False, unique=True, default=None)
    parent_id=models.IntegerField(default=False)
    
    class Meta:
        db_table='preferred_education_levels'
        verbose_name='Preferred Education Level'
        verbose_name_plural='Preferred Education Levels'
        managed=False
        indexes=[
            models.Index(fields=['name', ]),
            models.Index(fields=['parent_id', ]),
        ]
    
    def __str__(self):
        return self.name


class Ebook(models.Model):
    title = models.CharField(("Title"), max_length=255, null=False, blank=False)
    type = models.CharField(("Type"), max_length=255, null=False)
    subscription_type = models.CharField(("Subscription type"), max_length=255, null=False)
    entity_type = models.CharField(("Entity type"), max_length=255, null=False, blank=False)
    entity_id = models.IntegerField(("Entity id"), null=True, blank=True)
    domain_id = models.IntegerField(("Domain id"), null=False, blank=False)
    description = models.TextField(("Description"), null=False, blank=False)
    table_of_content = models.TextField(("Table of Content"), null=False, blank=False)
    created = models.DateTimeField(("Created"), default=timezone.now)
    created_by = models.IntegerField(("Created by"), default=None, null=False, blank=False)
    updated = models.DateTimeField(("Update"), default=timezone.now)
    updated_by = models.IntegerField(("Updated by"), default=None, null=False, blank=False)
    now = datetime.now()
    image_upload = models.ImageField(
        'Image Uploaded',
        upload_to='private/ebooks/images/' + str(now.year) + '/' + str(now.strftime('%h')) + '/' + str(now.day) + '/',
        null=False,
        blank=False
    )
    pdf_upload = models.ImageField(
        'PDF Uploaded',
        upload_to='private/ebooks/pdf/' + str(now.year) + '/' + str(now.strftime('%h')) + '/' + str(now.day) + '/',
        null=False,
        blank=False
    )
    status = models.CharField(("Status"), max_length=255, null=False, blank=False)
    total_downloads = models.IntegerField(("Total Downloads"), null=False, blank=False, default=0)
    old_nid = models.IntegerField(("Old nid"), null=True, blank=True, default=0)
    weight = models.CharField(default=1, max_length=255)
    # preparetype = models.ForeignKey(Filters, related_name='ebooks', on_delete=models.DO_NOTHING)
    year = models.IntegerField(null=True, default=None, blank=True)
    # subject = models.ForeignKey(Subject, related_name='ebooks', on_delete=models.DO_NOTHING)
    # educationlevel = models.ForeignKey(EducationLevel, related_name='ebooks', on_delete=models.DO_NOTHING)
    language_id = models.IntegerField(null=True, default=None, blank=True)
    key_takeaways = models.TextField(null=True, blank=True)
    no_of_pages = models.IntegerField(null=True, blank=True)
    is_deb_report = models.BooleanField(null=True, blank=True)
    english_title_eid = models.IntegerField(null=True, default=None, blank=True)
    deb_weight = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        db_table = 'ebooks'
        indexes = [
            models.Index(fields=['title', ]),
            models.Index(fields=['entity_type', ]),
            models.Index(fields=['domain_id', ]),
            models.Index(fields=['created', ]),
            models.Index(fields=['entity_id', ]),
            models.Index(fields=['status', ]),
            models.Index(fields=['type', ]),
        
        ]


class NewsletterScheduleItem(models.Model):
    '''
    Docstring for NewsletterScheduleItem
    status = Draft , Schedule , Sent
    '''

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('scheduled', 'Scheduled'),
        ('sent', 'Sent'),
    ]

    ENTITY_TYPE_CHOICES = [
        ('news', 'News'),
		('report', 'Report'),
        ('job', 'Job'),
    ]


    title = models.CharField(max_length=255)
    scheduled_date = models.DateField()
    status = models.CharField(max_length=255, null=True, blank=True)
    entity_type = models.CharField(max_length=255, null=True, blank=True)

    entity_id = models.PositiveIntegerField()

    weight = models.PositiveSmallIntegerField()

    created_at = models.DateTimeField(null=True, blank=True)
    created_by = models.PositiveIntegerField(null=True, blank=True)

    updated_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "newsletter_schedule_item"

    def __str__(self):
        return self.title    
    
class DebInterview(models.Model):
    entity = models.ForeignKey(
        'News',
        on_delete=models.CASCADE,
        db_column='entity_id'
    )
    
    interviewee_name = models.CharField(max_length=255)
    interviewee_designation = models.CharField(max_length=255, blank=True, null=True)
    interviewee_institution = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'deb_interview'
        constraints = [
            models.UniqueConstraint(
                fields=['entity'],
                name='uq_interview_entity'
            )
        ]

    def __str__(self):
        return f"{self.interviewee_name} - {self.interview_type}"
