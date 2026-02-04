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


class DebJobListingAPI(APIView):
    """API for listing DEB Jobs with pagination support and Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):

        jobs_data = DEBJobOpening.objects.filter(status=True, application_link__isnull=False
                                                 ).values('id', 'company__name', 'company__logo', 'job_profile__title', 'job_type', 'location_id')

        # response = {"msg" : "testing"}
        response = jobs_data
    


        return SuccessResponse(response, status=status.HTTP_200_OK)

         