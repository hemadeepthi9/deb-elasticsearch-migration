# Common Function
import math

from django.conf import settings
from rest_framework.exceptions import NotFound


class PaginationHelper:
    def __init__(self, *args, **kwargs):
        self.request = kwargs.get("request")
        self.slug = kwargs.get("slug")
        self.author_id = kwargs.get("author_id")

    def paginate(self, total_records, page_number, page_size=10, **kwargs):
        """
        :param total_records:
        :param page_size:
        :param page_number:
        :param total_page: total record of the rows
        :param kwargs: pass variable keyword argument
        :return: dictionary of data that is used in pagination
        """
        start = (page_number - 1) * page_size
        end = start + page_size

        if page_number > math.ceil(total_records / page_size):
            # raise NotFound({"status": "error", "message": "Page Not Found"})
            pagination_format = {
                "total_records": total_records,
                "total_page": math.ceil(total_records / page_size),
                "next_page": None,
                "prev_page": None,
                "current_page": page_number,
                }
            return pagination_format


        if end >= total_records:
            next_page = None
            if page_number > 1:
                prev_page = f"{str(self.request.build_absolute_uri().split('page')[0]).replace('http', 'https')}page={page_number - 1}"
            else:
                prev_page = None
        else:
            if page_number > 1:
                prev_page = f"{str(self.request.build_absolute_uri().split('page')[0]).replace('http', 'https')}page={page_number - 1}"
            else:
                prev_page = None
            if self.request:
                next_page = f"{str(self.request.build_absolute_uri().split('page')[0]).replace('http', 'https')}page={page_number + 1}"
            else:
                if self.slug:
                    next_page = f"{settings.API_URL}/api/1/news-detail?slug={self.slug}?page=1"
                elif self.author_id:
                    next_page = f"{settings.API_URL}/api/1/news-detail?author_id={self.author_id}?page=1"

        pagination_format = {
            "total_records": total_records,
            "total_page": math.ceil(total_records / page_size),
            "next_page": next_page,
            "prev_page": prev_page,
            "current_page": page_number,
        }
        return pagination_format
