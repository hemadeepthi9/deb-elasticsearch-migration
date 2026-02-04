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


class DebJobListingAPI(APIView):
    """API for listing DEB Jobs with pagination support and Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):

        job_type_case = Case(
            *[
                When(job_type=choice[0], then=Value(choice[1]))
                for choice in DEBJobOpening.JOB_TYPE_CHOICES
            ],
            output_field=CharField(),
        )

        jobs_data = DEBJobOpening.objects.filter(status=True, application_link__isnull=False
                                                #  ).select_related('company', 'job_profile'
                                                 ).annotate(job_type_display=job_type_case
                                                 ).order_by(F('weight').asc(nulls_last=True), '-updated_at'
                                                 ).values('id', 'company_id', 'company__name', 'company__logo', 'job_profile__title', 'job_type_display', 'location__loc_string', 'application_link')

        # response = {"msg" : "testing"}
        response = list(jobs_data)
    


        return SuccessResponse(response, status=status.HTTP_200_OK)

         