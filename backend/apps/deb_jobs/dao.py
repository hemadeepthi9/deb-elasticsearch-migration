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

from django.utils import timezone
import os
from django.db.models import F

from backend.apps.mainsite.models.article_model import NewsletterScheduleItem
from backend.apps.mainsite.models.job_opening_model import DEBJobOpening
from backend.apps.deb.constants import DEB_TYPE_DICT
from django.db.models import Case, When, Value, CharField, IntegerField

# Check environment variable
USE_DB_UTILITY = os.getenv("USE_DB_UTILITY", "false").lower() == "true"

if USE_DB_UTILITY:
    # Import DEB-specific DBUtility from consumer helper
    from backend.consumers.helper.deb_db_utility import DebDBUtility
    
    # Initialize singleton instance
    _deb_db_utility = DebDBUtility(db_name="slave")


class DebJobsDao:
    """
    Data Access Object for DEB Jobs
    """
    
    @staticmethod
    def get_scheduled_jobs(job_type_case, limit=10):
        """
        Get scheduled Jobs for Home Page.
        """
        # if USE_DB_UTILITY:
        #     return _deb_db_utility.get_reports(limit)

        today = timezone.localdate()

        # print('today--', today)
        
        # Django ORM Mode
        job_ids = list(NewsletterScheduleItem.objects.filter(entity_type = 'job',scheduled_date__lte=today).values_list('entity_id', flat=True
                ).order_by('-scheduled_date' ,'weight' )[:limit])
        
        # print('jobs ids', job_ids)
        
        preserved_order = Case(
            *[When(id=pk, then=pos) for pos, pk in enumerate(job_ids)],
            output_field=IntegerField()
        )        
        
        qs = DEBJobOpening.objects.filter(id__in=job_ids, status=True, application_link__isnull=False
                                                 ).annotate(job_type_display=job_type_case
                                                 ).order_by(preserved_order
                                                 ).values('id', 'company_id', 'company__name', 'company__logo', 'job_profile__title', 'job_type_display', 'location__loc_string', 'application_link')

        return job_ids, list(qs)
    
    @staticmethod
    def get_all_jobs(job_type_case):
        """
        Get all Jobs
        # """
        # if USE_DB_UTILITY:
        #     return _deb_db_utility.has_reports()
        
        # Django ORM Mode
        qs = (
            DEBJobOpening.objects.filter(
                status=True,
                application_link__isnull=False
            )
            .annotate(job_type_display=job_type_case)
            .values(
                'id',
                'company_id',
                'application_link',
                'job_type_display',
                company_name=F('company__name'),
                company_logo=F('company__logo'),
                job_title=F('job_profile__title'),
                loc_string=F('location__loc_string')
                
            )
            .order_by('-updated_at')
        )
       
        return list(qs)
    
    @staticmethod
    def has_jobs():
        """
        Check if any DEB job exist.
        """
        # if USE_DB_UTILITY:
        #     return _deb_db_utility.has_interviews()
        
        # Django ORM Mode
        return DEBJobOpening.objects.filter(
            status=True,
            application_link__isnull=False
        ).exists()
