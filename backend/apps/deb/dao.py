"""
DEB App Data Access Objects - Dual Mode Support

Supports two modes via environment variable USE_DB_UTILITY:
- Django ORM Mode (USE_DB_UTILITY=false) - Uses Django models
- DBUtility Mode (USE_DB_UTILITY=true) - Uses raw SQL

Configuration:
    .env file:
        USE_DB_UTILITY=false  # Django ORM (default, development)
        USE_DB_UTILITY=true   # Raw SQL (production, performance)
"""

import os
from django.db.models import F, Value, CharField, Case, When, IntegerField, Subquery, Max
from django.db.models.functions import Concat

from backend.apps.mainsite.models import article_model
News = article_model.News
Ebook = article_model.Ebook
NewsletterScheduleItem = article_model.NewsletterScheduleItem
from backend.apps.deb.constants import DEB_TYPE_DICT
from django.utils.timezone import now
from backend.apps.deb_user.services.mailer_service import MailerService
from django.conf import settings
from django.template.loader import render_to_string
from backend.apps.deb_user.models.deb_user_model import DebUser
from backend.apps.deb.constants import get_image_url, get_pdf_url

# Check environment variable
USE_DB_UTILITY = os.getenv("USE_DB_UTILITY", "false").lower() == "true"

if USE_DB_UTILITY:
    # Import DEB-specific DBUtility from consumer helper
    from backend.consumers.helper.deb_db_utility import DebDBUtility
    
    # Initialize singleton instance
    _deb_db_utility = DebDBUtility(db_name="slave")


class DebNewsDao:
    """
    Data Access Object for DEB News operations.
    """
    
    @staticmethod
    def get_news_by_category_ids(category_ids, limit=None):
        """
        Get news queryset by category IDs.
        
        Mode-aware: Uses ORM or DBUtility based on config.
        """
        if USE_DB_UTILITY:
            # DBUtility Mode - Raw SQL
            return _deb_db_utility.get_news_by_category_ids(
                category_ids, 
                limit
            )
        
        # Django ORM Mode
        qs = News.objects.filter(
            category_relation_id__in=category_ids,
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published'
        ).exclude(
            is_deb_interview=True
        ).order_by(
            F('newsletter_weight').asc(nulls_last=True), '-published'
        ).values(
            'id', 'title', 'slug', 'image', 'author_name', 'sub_heading', 'read_time'
        )
        
        if limit:
            return list(qs[:limit])
        return list(qs)
    
    @staticmethod
    def get_interviews(limit=None):
        """
        Get DEB interview news.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.get_interviews(limit)
        
        # Django ORM Mode
        qs = News.objects.filter(
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published',
            is_deb_interview=True
        ).order_by(F('newsletter_weight').asc(nulls_last=True), '-published'
        ).annotate(
        interviewee_name=F('debinterview__interviewee_name'),
        interviewee_info=Concat(
            F('debinterview__interviewee_designation'),
            Value(', '),
            F('debinterview__interviewee_institution'),
            output_field=CharField()
        )
        ).values(
                'id', 'title', 'slug', 'image', 'author_name', 'sub_heading', 'read_time', 'video_url', 'video_caption', 'interviewee_name', 'interviewee_info'
            )
        
        if limit:
            return list(qs[:limit])
        return list(qs)
    
    @staticmethod
    def get_news_by_slug(slug):
        """
        Get single news detail by slug.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.get_news_by_slug(slug)
        
        # Django ORM Mode
        return News.objects.filter(
            slug=slug,
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published'
        ).values(
            'id', 'title', 'story', 'caption', 'category_relation_id', 'page_title',
            'author_name', 'image', 'sub_heading', 'read_time',
            'is_deb_interview', 'video_url', 'video_caption'
        ).first()
    
    @staticmethod
    def get_hero_and_quick_round_news(limit=5):
        """
        Get news for hero section and quick round.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.get_hero_and_quick_round_news(limit)
        
        # Django ORM Mode

        fields = (
        'id',
        'title',
        'slug',
        'is_deb_interview',
        'video_url',
        'image',
        'page_description',
        'read_time',
        'author_name'
        )
        
        latest_date_subquery = (
            NewsletterScheduleItem.objects
            .filter(entity_type='news', scheduled_date__lte=now().date())
            .order_by('-scheduled_date')
            .values('scheduled_date')[:1]
        )

        entity_ids = list(
            NewsletterScheduleItem.objects
            .filter(
                entity_type='news',
                scheduled_date=Subquery(latest_date_subquery)
            )
            .order_by('weight')
            .values_list('entity_id', flat=True)
        )

        entity_ids = entity_ids or [] 

        news_items = []

        if entity_ids:

            preserved_order = Case(
                *[When(id=pk, then=pos) for pos, pk in enumerate(entity_ids)],
                output_field=IntegerField()
            )

            news_items = list(
                News.objects
                .filter(id__in=entity_ids, status='published')
                .order_by(preserved_order)
                .values(*fields)
            )
 
        rest_items = []

        if len(news_items) < 4:
            remaining = limit - len(news_items)
            rest_items = list(
            News.objects.filter(
                type='news_domain',
                newsletter_status=True,
                language_id=44,
                status='published'
            )
            .exclude(id__in=entity_ids)
            .order_by('-published')
            .values(*fields)[:remaining]
        )

        return news_items + rest_items
  
    @staticmethod
    def has_news_for_category_ids(category_ids):
        """
        Check if any news exists for given category IDs.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.has_news_for_category_ids(category_ids)
        
        # Django ORM Mode
        return News.objects.filter(
            category_relation_id__in=category_ids,
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published'
        ).exclude(
            is_deb_interview=True
        ).exists()
    
    @staticmethod
    def has_interviews():
        """
        Check if any DEB interviews exist.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.has_interviews()
        
        # Django ORM Mode
        return News.objects.filter(
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published',
            is_deb_interview=True
        ).exists()
    
    @staticmethod
    def get_news_category_ids():
        """
        Get all category IDs that have news.
        """
        # Get all possible category IDs from constants
        all_category_ids = {
            cid
            for item in DEB_TYPE_DICT.values()
            for cid in item["category_relation_id"]
        }
        
        if USE_DB_UTILITY:
            return _deb_db_utility.get_news_category_ids(all_category_ids)
        
        # Django ORM Mode
        return set(
            News.objects.filter(
                category_relation_id__in=all_category_ids,
                type='news_domain',
                newsletter_status=True,
                language_id=44,
                status='published'
            ).exclude(
                is_deb_interview=True
            ).values_list("category_relation_id", flat=True)
        )


class DebEbookDao:
    """
    Data Access Object for DEB Reports/Ebooks.
    """
    
    @staticmethod
    def get_reports(limit=None):
        """
        Get DEB reports.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.get_reports(limit)
        
        # Django ORM Mode
        qs = Ebook.objects.filter(
            status="Published",
            language_id=44,
            is_deb_report=True,
        ).order_by(F('deb_weight').asc(nulls_last=True), '-updated'
        ).values(
            "id", "title", "description", "image_upload",
            "pdf_upload", "no_of_pages", "key_takeaways", "updated"
        )
        
        if limit:
            return list(qs[:limit])
        return list(qs)
    
    @staticmethod
    def has_reports():
        """
        Check if any DEB reports exist.
        """
        if USE_DB_UTILITY:
            return _deb_db_utility.has_reports()
        
        # Django ORM Mode
        return Ebook.objects.filter(
            status='Published',
            language_id=44,
            is_deb_report=True
        ).exists()

class ReportDao:

    @staticmethod
    def send_report_email(report_id: int, email: str):
        """
        Prepares and sends report email using MailerService.
        """

        username = DebUser.objects.filter(email=email, auth_verification_status=2, is_active=True).values_list('full_name', flat=True).first()
        # print('username---',username)

        report_data = Ebook.objects.filter(id=report_id, status='Published', language_id=44, is_deb_report=True).values('title', 'image_upload', 'pdf_upload').first()

        if not username or not report_data:
            return False, "Either user or report data is missing."
             
        report_name = report_data.get('title')

        # Process image URL
        if report_data.get('image_upload'):
            report_image = get_image_url(report_data['image_upload'])

        # Process pdf URL
        if report_data.get('pdf_upload'):
            report_link = get_pdf_url(report_data['pdf_upload'])

        # print(report_image)
        # print(report_link)

        email_data = ReportDao.prepare_report_email(username, email, report_name, report_image, report_link)

        mailer = MailerService()

        mail_response = mailer.send_mail_from_mailer_service(
            subject=email_data["subject"],
            html_content=email_data["html_content"],
            text_content=email_data["text_content"],
            from_email=email_data["from_email"],
            to=email_data["to"],
            attachment=email_data["attachment"],
        )
        if not mail_response:
            return False, "Failed to send email."
        
        return True, "Report email sent successfully."

    @staticmethod
    def prepare_report_email(username=None, email=None, report_name=None, report_image=None, report_link=None) -> dict:
        """
        Prepares email payload for report.
        """

        context = {
            "user_name": username,
            "report_name": report_name,
            "report_link": report_link,
            "report_image": report_image,
            "subject": "Your Report Is Ready to Download"
        }

        html_content = render_to_string("deb/report_download.html", context)
        
        # print(html_content)

        text_content = (
            f"Hello {context['user_name']},\n\n"
            f"Your report '{report_name}' is ready.\n"
            f"Download it here: {report_link}\n\n"
            f"If you didn’t request this, please ignore this email."
        )

        return {
            "subject": context["subject"],
            "from_email": settings.SERVER_EMAIL,
            "to": [email],
            "html_content": html_content,
            "text_content": text_content,
            "attachment": {
                "link": report_link,
                "name": f"{report_name}.pdf"
            }
        }
    
    
            
      