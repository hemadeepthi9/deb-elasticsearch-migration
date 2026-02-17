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
from backend.apps.mainsite.models.job_opening_model import Countries, States, Cities, CUSPopularCities, Location
from django.db.models.functions import Concat, Replace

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
            .annotate(job_type_display=DebJobsDao._get_job_type_case(),
                      loc_string=Replace(
            F('location__loc_string'),
            Value(','),
            Value(', ')
        ))
            .values(
                'id',
                'company_id',
                'application_link',
                'job_type_display',
                'loc_string',
                company_name=F('company__name'),
                company_logo=F('company__logo'),
                job_title=F('job_profile__title')            
                
            )
            .order_by(F('weight').asc(nulls_last=True),'-updated_at')
        )[:limit]

        jobs = list(qs)

        for job in jobs:
            if job.get('company_logo'):
                job['company_logo'] = get_image_url(job['company_logo'])
       
        return jobs
    
    @staticmethod
    def get_all_jobs(company_id=None, role_id=None, search=None, job_types=None, location_id=None):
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

        if job_types:
            qs = qs.filter(job_type__in=job_types)

        if location_id:
            qs = qs.filter(location_id=location_id)
        

        qs = qs.annotate(job_type_display=DebJobsDao._get_job_type_case(),
                         loc_string=Replace(
            F('location__loc_string'),
            Value(','),
            Value(', ')
        )
            ).values(
            'id',
            'company_id',
            'application_link',
            'job_type_display',
            'loc_string',
            company_name=F('company__name'),
            company_logo=F('company__logo'),
            job_title=F('job_profile__title')              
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

class DebLocationDao:
    """
    Location Search
    """
    def get_default_location_data(current_location):
        default_location = []

        location_split = current_location.split(",")

        city = location_split[0] if location_split else ""
        city_id = Cities.objects.filter(name=city).first()

        state = location_split[1] if len(location_split) > 1 else ""
        state_id = States.objects.filter(name=state).first()

        country = location_split[2] if len(location_split) > 2 else ""
        country_id = Countries.objects.filter(name=country).first()
        country_id = country_id.id if country_id else 1

        if country_id == 1 and city_id and state_id:
            default_location = Location.objects.filter(
                status="published",
                virtual_loc=0,
                country_id=country_id,
                state__name=state,
                city__name=city,
            ).annotate(
                location_string=Concat(F("loc_string"), Value(","), F("country__name")),
                city_name=F("city__name"),
                state_name=F("state__name"),
                location_id=F("id"),
            ).values(
                "id",
                "location_id",
                "loc_string",
                "city_id",
                "city_name",
                "state_id",
                "state_name",
                "location_string",
            ).first()

        return [default_location] if default_location else []


    def get_popular_location_data():
        print('---6')
        popular_location = CUSPopularCities.objects.filter(status=1).annotate(
            loc_string=F("location__loc_string"),
            location_string=Concat(
                F("location__loc_string"),
                Value(","),
                F("location__country__name"),
            ),
            state_name=F("state__name"),
            city_name=F("city__name"),
        ).values(
            "id",
            "location_id",
            "city_id",
            "city_name",
            "loc_string",
            "location_string",
            "state_id",
            "state_name",
        ).order_by("weight")

        print('---7')

        return popular_location


    @staticmethod
    def get_location_data(q=None, states=None, page_size=30, page_number=1, city_limit=None,state_limit=None,country_id=1, current_location=False):

        """
        DAO function to fetch location data.
        Controller should handle query params and pass them here.
        """
        print(1)
        cities_dropdown = {
            "default_location": [],
            "popular_cities": [],
            "locations": {},
            "total_pages": 0
        }

        # Default suggested location
        if current_location:
            print(2)
            cities_dropdown["default_location"] = DebLocationDao.get_default_location_data(current_location)

        # Popular Cities only for India
        if country_id == 1:
            print(3)
            cities_dropdown["popular_cities"] = DebLocationDao.get_popular_location_data()

        # Base filter
        all_location_filter = {
            "country_id": country_id,
            "state__is_group": 0,
            "status": "published",
            "virtual_loc": 0,
        }

        # State filter
        if states:
            try:
                state_ids = [int(s) for s in states.split(",")]
                all_location_filter["state_id__in"] = state_ids
            except Exception:
                pass

        # Query
        if q:
            q_city = Cities.objects.filter(
                name__istartswith=q
            ).values_list('id', flat=True)

            q_state = States.objects.filter(
                name__istartswith=q
            ).values_list('id', flat=True)

            loc_res = Location.objects.filter(
                Q(state__in=q_state, city__in=q_city) |
                Q(city__in=q_city),
                **all_location_filter
            ).order_by("-default_state", "state__name", "city__name")

        else:
            print(4)
            loc_res = Location.objects.filter(
                **all_location_filter
            ).order_by("state__name", "city__name")

        print(5)

        # Pagination
        start = page_size * (page_number - 1)
        end = start + page_size

        locations = list(
            loc_res.annotate(
                location_string=Concat(F("loc_string"), Value(","), F("country__name")),
                state_name=F("state__name"),
                city_name=F("city__name"),
                location_id=F("id")
            ).values(
                "id",
                "location_id",
                "city_name",
                "state_name",
                "loc_string",
                "location_string",
                "state_id",
                "city_id",
                "default_state"
            )[start:end]
        )

        total_count = loc_res.count()
        total_pages = (total_count + page_size - 1) // page_size  # correct pagination

        # Structure by state
        structured_locations = {}
        for item in locations:
            structured_locations.setdefault(item["state_name"], []).append(item)

        # Apply app limits
        if city_limit and state_limit:
            limited_structure = {}
            for idx, (state, cities) in enumerate(structured_locations.items()):
                if idx >= state_limit:
                    break
                limited_structure[state] = cities[:city_limit]
            structured_locations = limited_structure

        cities_dropdown["locations"] = structured_locations
        cities_dropdown["total_pages"] = total_pages

        return cities_dropdown
        