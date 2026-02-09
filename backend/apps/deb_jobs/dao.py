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
from django.db.models import F, Q

from backend.apps.mainsite.models.article_model import NewsletterScheduleItem
from backend.apps.mainsite.models.job_opening_model import DEBJobOpening
from backend.apps.deb.constants import DEB_TYPE_DICT, get_image_url
from django.db.models import Case, When, Value, CharField, IntegerField
import re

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
    def _get_job_type_case():
        return Case(
            *[
                When(job_type=choice[0], then=Value(choice[1]))
                for choice in DEBJobOpening.JOB_TYPE_CHOICES
            ],
            output_field=CharField(),
        )
    
    @staticmethod
    def get_scheduled_jobs(limit=10):
        """
        Get scheduled Jobs for Home Page.
        """
        # if USE_DB_UTILITY:
        #     return _deb_db_utility.get_reports(limit)

        qs = (
            DEBJobOpening.objects.filter(
                status=True,
                application_link__isnull=False
            )
            .annotate(job_type_display=DebJobsDao._get_job_type_case())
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
            .order_by(F('weight').asc(nulls_last=True),'-updated_at')
        )[:limit]

        jobs = list(qs)

        for job in jobs:
            if job.get('company_logo'):
                job['company_logo'] = get_image_url(job['company_logo'])
       
        return jobs
    
    @staticmethod
    def get_all_jobs(company_id=None, role_id=None, search=None):
        """
        Get all Jobs
        # """
        # if USE_DB_UTILITY:
        #     return _deb_db_utility.has_reports()
        
        # Django ORM Mode
        qs = DEBJobOpening.objects.filter(
                status=True,
                application_link__isnull=False
            )

        if company_id:
            qs = qs.filter(company_id=company_id)

        if role_id:
            qs = qs.filter(job_profile_id=role_id)

        if search and len(search) >= 3:
            qs = qs.filter(
                Q(company__name__icontains=search) |
                Q(job_profile__title__icontains=search)
            )

        qs = qs.annotate(job_type_display=DebJobsDao._get_job_type_case()
            ).values(
            'id',
            'company_id',
            'application_link',
            'job_type_display',
            company_name=F('company__name'),
            company_logo=F('company__logo'),
            job_title=F('job_profile__title'),
            loc_string=F('location__loc_string')                
        ).order_by('-updated_at')

        jobs = list(qs)

        for job in jobs:
            if job.get('company_logo'):
                job['company_logo'] = get_image_url(job['company_logo'])
       
        return jobs
        

    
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
    
    @staticmethod
    def get_search_suggestions(query: str):

        query = re.sub(r'[^a-zA-Z0-9\s]', '', query).strip()

        if len(query) < 3:
            return {"companies": [], "roles": []}

        base_qs = (
            DEBJobOpening.objects
            .filter(
                status=True,
                application_link__isnull=False
            )
            .select_related('company', 'job_profile')
        )

        # Company Search

        company_qs = (
            base_qs
            .annotate(
                company_name=F('company__name'),
                priority=Case(
                    When(company__name__iexact=query, then=Value(1)),
                    default=Value(2),
                    output_field=IntegerField(),
                )
            )
            .filter(company__name__icontains=query)
            .values('company_id', 'company_name', 'priority')
            .distinct()
            .order_by('priority', 'company_name')[:5]
        )

        # Role Search

        role_qs = (
            base_qs
            .annotate(
                job_title=F('job_profile__title'),
                priority=Case(
                    When(job_profile__title__iexact=query, then=Value(1)),
                    default=Value(2),
                    output_field=IntegerField(),
                )
            )
            .filter(job_profile__title__icontains=query)
            .values('job_profile_id', 'job_title', 'priority')
            .distinct()
            .order_by('priority', 'job_title')[:5]
        )

        return {
            "companies": list(company_qs),
            "roles": list(role_qs)
        }
    
    @staticmethod
    def get_job_filters():

        qs = (
            DEBJobOpening.objects
            .filter(
                status=True,
                application_link__isnull=False
            )
            .exclude(
                application_link=""
            )
            .exclude(
                job_type__isnull=True
            )
            .values_list("job_type", flat=True)
            .distinct()
            .order_by("job_type")   # important with DISTINCT
        )

        job_type_map = dict(DEBJobOpening.JOB_TYPE_CHOICES)

        return [
            {
                "id": jt,
                "label": job_type_map.get(jt),
            }
            for jt in qs
        ]

        