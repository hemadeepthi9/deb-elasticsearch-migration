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

# from backend.apps.deb.constants import DEB_TYPE_DICT, get_deb_tab_by_slug, get_category_slug_for_news
# from backend.apps.deb.dao import DebNewsDao, DebEbookDao
# from backend.apps.deb.serializers import DebNewsSerializer, DebReportSerializer
# from backend.apps.deb.services.deb_redis_cache_service import DebRedisCacheService


class DebJobListingAPI(APIView):
    """API for listing DEB news with pagination support and Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        # category_slug = request.query_params.get("category_slug")
        # page_type = request.query_params.get("page_type")
        # page_number = int(request.query_params.get("page", 1))
        # flag = request.query_params.get("flag", "0")

        response = {"msg" : "testing"}


        return SuccessResponse(response, status=status.HTTP_200_OK)

         