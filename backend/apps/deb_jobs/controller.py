"""
DEB App API Controllers

This module contains the API views for the DEB (Daily Education Brief) app.
All APIs use Redis caching for improved performance.
"""

from rest_framework import status
from rest_framework.views import APIView

from backend.helper.custom_permission import ApiKeyPermission
from backend.helper.response import SuccessResponse
from backend.helper.pagination_helper import PaginationHelper

from backend.apps.mainsite.models.job_opening_model import DEBJobOpening
from django.db.models import F
from django.db.models import Case, When, Value, CharField

from backend.apps.deb.services.deb_redis_cache_service import DebRedisCacheService
from backend.apps.deb_jobs.dao import DebJobsDao, DebLocationDao

class DebJobListingAPI(APIView):
    """API for listing DEB Jobs with pagination support and Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        page_number = int(request.query_params.get("page", 1))
        company_id = request.query_params.get("company_id")
        role_id = request.query_params.get("role_id")
        search = request.query_params.get("search")
        job_types_list = request.query_params.get("job_type", "")
        location_id = request.query_params.get("location_id")

        job_types = []

        if job_types_list:
            try:
                job_types = [int(x.strip()) for x in job_types_list.split(",") if x.strip()]
            except ValueError:
                job_types = []


        page_size = 10

        jobs_data = DebJobsDao.get_all_jobs(company_id=company_id, role_id=role_id, search=search, job_types=job_types, location_id=location_id)
        # print(len(jobs_data))

        pagination_helper = PaginationHelper(request=request)

        # Pagination logic for listing_page
        start = (page_number - 1) * page_size
        end = start + page_size
        paginated_jobs = jobs_data[start:end]

        pagination = pagination_helper.paginate(
            total_records=len(jobs_data),
            page_number=page_number,
            page_size=page_size
        )

        response= {
            "pagination": pagination,
            "jobs_data": paginated_jobs,
        }
 
        return SuccessResponse(response, status=status.HTTP_200_OK)
    
class DebJobSearchAPI(APIView):
    """API for searching DEB Jobs."""
    
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):

        query = request.GET.get("q", "")

        print(query)

        try:
            data = DebJobsDao.get_search_suggestions(query)

            return SuccessResponse(data, status=status.HTTP_200_OK)
 
        except Exception:
            return SuccessResponse("Something went wrong. Please try again.", status=status.HTTP_400_BAD_REQUEST)
 

class DebJobFilterAPI(APIView):
    """API for DEB Jobs filters."""
    
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):

        try:
            data = DebJobsDao.get_job_filters()

            return SuccessResponse(data, status=status.HTTP_200_OK)
 
        except Exception as e:
            print(e)
            return SuccessResponse("Something went wrong. Please try again.", status=status.HTTP_400_BAD_REQUEST)
        
class DebLocationSearchAPI(APIView):
    """API for Location Search."""
    
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        q=request.query_params.get("q")
        states=request.query_params.get("states")
        page_size=int(request.query_params.get("page_size", 30))
        page_number=int(request.query_params.get("page_number", 1))
        city_limit=request.query_params.get("city_limit")
        state_limit=request.query_params.get("state_limit")
        current_location=request.query_params.get("current_location")

        try:
            data = DebLocationDao.get_location_data(q=q, states=states, page_size=page_size, page_number=page_number, city_limit=city_limit, state_limit=state_limit, current_location=current_location)

            return SuccessResponse(data, status=status.HTTP_200_OK)
 
        except Exception as e:
            # print(e)
            return SuccessResponse("Something went wrong. Please try again.", status=status.HTTP_400_BAD_REQUEST)
 
         