import datetime
from datetime import timedelta

import pytz
from django.db import connections
from django.utils import timezone

from backend import settings


def create_cache_key_prefix(key, key_prefix, version):
    return ":".join([key_prefix, "1", key])


def dictfetchall(cursor):
    """
    Return all rows from a cursor as a dict
    :param cursor:
    :return: cursor queryset to list of dict
    """
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_data_from_django(query, query_kwargs):
    """
    common function to fetch data from django
    :param query:
    :return: return django data from query
    """

    cursor = connections["default"].cursor()

    cursor.execute(query, query_kwargs)
    data = dictfetchall(cursor)
    cursor.close()
    return data


def img_to_webp_replace(img_path):
    if img_path is not None:
        img_path = img_path.replace(" ", "%20")
        path = img_path.split(".")
        path[-1] = "webp"
        temp = path
        path = ".".join(temp)
        return path
    return img_path


def convert_gmt_to_ist_time(news_date, flag=0):
    if type(news_date) == str:
        news_date = news_date.replace("T", " ").split(".", 1)[0].split("+", 1)[0]
        news_date_splits = news_date.split(":")
        if len(news_date_splits) == 3:
            news_date = datetime.datetime.strptime(
                news_date, "%Y-%m-%d %H:%M:%S"
            )
        else:
            news_date = datetime.datetime.strptime(news_date, "%Y-%m-%d %H:%M")
        news_date = timezone.make_aware(news_date, timezone=timezone.utc)
    news_updated_time = timezone.localtime(news_date)
    if flag == 0:
        news_updated_time = news_updated_time.strftime('%Y-%m-%d %H:%M:%S')
        return news_updated_time
    news_updated_time = news_updated_time.strftime("%Y-%m-%dT%H:%M:%S%z").replace('+0530', '+05:30')
    return news_updated_time


def convert_gmt_to_ist_date(input_date, format="%Y-%m-%d", date_format=None):
    if type(input_date) == str:
        input_date = datetime.datetime.strptime(input_date, format)
        input_date = timezone.make_aware(input_date, timezone=timezone.utc)
    input_date = timezone.localtime(input_date)
    if date_format is not None:
        input_date_time = input_date.strftime(date_format)
    else:
        input_date_time = input_date.strftime(format)
    return input_date_time


class Singleton(type):
    "Singleton class based on singleton design pattern"
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(
                *args, **kwargs
            )
        return cls._instances[cls]


def check_mysql_connection():
    # checking the slave connection for our use case
    conn = connections["slave"]

    # Check if the connection is alive
    try:
        conn.ensure_connection()
        return True
    except Exception:
        return False
