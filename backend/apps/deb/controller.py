"""
DEB App API Controllers

This module contains the API views for the DEB (Digital Education Bureau) app.
All APIs use Redis caching for improved performance.
"""

from rest_framework import status
from rest_framework.views import APIView

from backend.helper.custom_permission import ApiKeyPermission
from backend.helper.response import SuccessResponse
from backend.helper.pagination_helper import PaginationHelper

from backend.apps.deb.constants import DEB_TYPE_DICT, get_deb_tab_by_slug, get_category_slug_for_news
from backend.apps.deb.dao import DebNewsDao, DebEbookDao
from backend.apps.deb.serializers import DebNewsSerializer, DebReportSerializer
from backend.apps.deb.services.deb_redis_cache_service import DebRedisCacheService
from backend.apps.deb_jobs.dao import DebJobsDao
from backend.apps.deb.dao import ReportDao


class DebNewsListingAPI(APIView):
    """API for listing DEB news with pagination support and Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        category_slug = request.query_params.get("category_slug")
        page_type = request.query_params.get("page_type")
        page_number = int(request.query_params.get("page", 1))
        flag = request.query_params.get("flag", "0")

        if page_type not in ["home_page", "listing_page"]:
            return SuccessResponse(
                "Please enter a valid page_type",
                status=status.HTTP_400_BAD_REQUEST,
            )

        deb_tab = get_deb_tab_by_slug(category_slug)
        if not category_slug or not deb_tab:
            return SuccessResponse(
                "Invalid or missing category slug",
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Initialize cache service
        cache_service = DebRedisCacheService()

        # Clear cache if flag is set
        if flag == "1":
            cache_service.clear_category_listing_cache(category_slug, page_number)

        # Try to get from cache (for listing_page only)
        if page_type == "listing_page":
            cached_data = cache_service.get_category_listing(category_slug, page_number)
            if cached_data:
                return SuccessResponse(cached_data, status=status.HTTP_200_OK)

        pagination_helper = PaginationHelper(request=request)
        limit = 3 if category_slug == "institutions" else 4

        # Reports tab
        if category_slug == "reports":
            page_size = 16
            reports = DebEbookDao.get_reports()
            total_records = len(reports)
            news_qs = DebReportSerializer.serialize_reports(reports)

        # Interviews
        elif category_slug == "interviews":
            page_size = 8
            interviews = DebNewsDao.get_interviews()
            total_records = len(interviews)
            news_qs = DebNewsSerializer.serialize_news_list(interviews)

        # Regular news categories
        else:
            page_size = 8
            category_ids = deb_tab.get("category_relation_id", [])
            news_list = DebNewsDao.get_news_by_category_ids(category_ids)
            total_records = len(news_list)
            news_qs = DebNewsSerializer.serialize_news_list(news_list)

        if page_type == "home_page":
            response_data = {
                "pagination": None,
                "news_data": news_qs[:limit],
                "news_count": total_records
            }
            return SuccessResponse(response_data, status=status.HTTP_200_OK)

        # Pagination logic for listing_page
        start = (page_number - 1) * page_size
        end = start + page_size
        paginated_news = news_qs[start:end]

        pagination = pagination_helper.paginate(
            total_records=total_records,
            page_number=page_number,
            page_size=page_size
        )

        response_data = {
            "pagination": pagination,
            "news_data": paginated_news,
        }

        # Cache the response
        cache_service.set_category_listing(category_slug, response_data, page_number)

        return SuccessResponse(response_data, status=status.HTTP_200_OK)


class DebNavBarAPI(APIView):
    """API for the DEB navigation bar with Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        flag = request.query_params.get("flag", "0")

        cache_service = DebRedisCacheService()

        if flag == "1":
            cache_service.clear_navbar_cache()
        else:
            cached_data = cache_service.get_navbar_data()
            if cached_data:
                return SuccessResponse(cached_data, status=status.HTTP_200_OK)

        allowed_ids = set(DEB_TYPE_DICT.keys())
        news_category_ids = DebNewsDao.get_news_category_ids()

        # Check each category type
        for key in [1, 2, 3, 4]:
            if not set(DEB_TYPE_DICT[key]["category_relation_id"]) & news_category_ids:
                allowed_ids.discard(key)

        # Reports Section
        if not DebEbookDao.has_reports():
            allowed_ids.discard(6)

        # Interviews Section
        if not DebNewsDao.has_interviews():
            allowed_ids.discard(5)

        # Job Section
        if not DebJobsDao.has_jobs():
            allowed_ids.discard(7)

        response = {
            "header": [
                {"name": item["name"], "slug": f'/{item["slug"]}'}
                for key, item in DEB_TYPE_DICT.items()
                if key in allowed_ids
            ]
        }

        cache_service.set_navbar_data(response)
        return SuccessResponse(response, status=status.HTTP_200_OK)


class DebNewsDetailAPI(APIView):
    """API for DEB news detail page with Redis caching."""
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        news_slug = request.query_params.get("news_slug")
        flag = request.query_params.get("flag", "0")

        if not news_slug:
            return SuccessResponse(
                "Slug is mandatory.",
                status=status.HTTP_400_BAD_REQUEST,
            )

        cache_service = DebRedisCacheService()

        if flag == "1":
            cache_service.clear_news_detail_cache(news_slug)
        else:
            cached_data = cache_service.get_news_detail(news_slug)
            if cached_data:
                return SuccessResponse(cached_data, status=status.HTTP_200_OK)

        news_detail = DebNewsDao.get_news_by_slug(news_slug)

        if not news_detail:
            return SuccessResponse({}, status=status.HTTP_200_OK)

        serialized = DebNewsSerializer.serialize_news_detail(news_detail)
        if news_detail.get('is_deb_interview'):
            cat_slug = "interviews"
        else:
            cat_slug = get_category_slug_for_news(news_detail.get('category_relation_id'))

        response = {
            "news_data": serialized,
            "news_category_slug": cat_slug,
        }

        cache_service.set_news_detail(news_slug, response)
        return SuccessResponse(response, status=status.HTTP_200_OK)


class DebHomePageAPI(APIView):
    """
    API for the DEB home page with Redis caching.
    Returns all category data in a flattened response structure.
    """
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None):
        flag = request.query_params.get("flag", "0")

        cache_service = DebRedisCacheService()

        if flag == "1":
            cache_service.clear_home_page_cache()
        else:
            cached_data = cache_service.get_home_page_data()
            if cached_data:
                return SuccessResponse(cached_data, status=status.HTTP_200_OK)

        # Get hero and quick round news
        home_news = DebNewsDao.get_hero_and_quick_round_news(5)

        hero_news = None
        quick_round_news = None

        if home_news:
            hero_news = DebNewsSerializer.serialize_hero_news(home_news[0])
            quick_round_news = DebNewsSerializer.serialize_quick_round_news(home_news[1:])

        # Initialize response with hero and quick round
        response = {
            "hero_news": hero_news,
            "quick_round_news": quick_round_news if quick_round_news else None,
        }

        # Get category-wise news data and add directly to response
        for key, deb_tab in DEB_TYPE_DICT.items():
            category_slug = deb_tab['slug']
            limit = 3 if category_slug == "institutions" else 4
            
            # Convert slug to valid key name (replace hyphens with underscores)
            category_key = category_slug.replace('-', '_')

            if category_slug == "reports":
                reports = DebEbookDao.get_reports()
                if reports:
                    news_qs = DebReportSerializer.serialize_reports(reports[:limit])
                    response[category_key] = {
                        "news_data": news_qs,
                        "news_count": len(reports)
                    }
                else:
                    response[category_key] = None

            elif category_slug == "interviews":
                interviews = DebNewsDao.get_interviews(limit)
                if interviews:
                    news_qs = DebNewsSerializer.serialize_news_list(interviews)
                    response[category_key] = {
                        "news_data": news_qs,
                        "news_count": len(interviews)
                    }
                else:
                    response[category_key] = None

            elif category_slug == "job-opportunities":

                jobs_data = DebJobsDao.get_scheduled_jobs()

                response[category_key] = {
                        "news_data": jobs_data,
                        "news_count": len(jobs_data)
                    }

            else:
                category_ids = deb_tab.get("category_relation_id", [])
                if not category_ids:
                    response[category_key] = None
                    continue

                all_news = DebNewsDao.get_news_by_category_ids(category_ids)
                if all_news:
                    news_qs = DebNewsSerializer.serialize_news_list(all_news[:limit])
                    response[category_key] = {
                        "news_data": news_qs,
                        "news_count": len(all_news)
                    }
                else:
                    response[category_key] = None

        cache_service.set_home_page_data(response)
        return SuccessResponse(response, status=status.HTTP_200_OK)

class DebReportDownload(APIView):
    """
    To get DEB Report Download mail.

    EndPoint : api/<int:version>/deb/report-download
 
    """
    permission_classes = (ApiKeyPermission,)

    def get(self, request, version, format=None, **kwargs):

        user_email = request.query_params.get("user_email")
        report_id = request.query_params.get("report_id")

        if not user_email or not report_id:
            return SuccessResponse(
                "Missing required query parameters: user_email and report_id",
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            success, message = ReportDao.send_report_email(report_id, user_email)

            if not success:
                return SuccessResponse(
                    message,
                    status=status.HTTP_400_BAD_REQUEST
                )

            return SuccessResponse(
                message,
                status=status.HTTP_200_OK
            )

        except Exception as error:
            print(error)
            return SuccessResponse("Something went wrong. Please try again.", status=status.HTTP_400_BAD_REQUEST)
         
         