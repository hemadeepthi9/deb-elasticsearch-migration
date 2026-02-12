"""
DEB App Constants

This module contains constants specific to the DEB (Digital Education Bureau) app.
"""

from backend import settings


# DEB Category Type Configuration
DEB_TYPE_DICT = {
    1: {
        'id': 1,
        'name': 'Policies & Reforms',
        'slug': 'policies-reforms',
        'type': 'news',
        'category_relation_id': [7],
        'db_model': 'cnext_news',
    },
    2: {
        'id': 2,
        'name': 'Research & Analysis',
        'slug': 'research-analysis',
        'type': 'news',
        'category_relation_id': [14],
        'db_model': 'cnext_news',
    },
    3: {
        'id': 3,
        'name': 'Institutions',
        'slug': 'institutions',
        'type': 'news',
        'category_relation_id': [2, 10, 11, 12, 13, 15],
        'db_model': 'cnext_news',
    },
    4: {
        'id': 4,
        'name': 'Opinion',
        'slug': 'opinion',
        'type': 'news',
        'category_relation_id': [5],
        'db_model': 'cnext_news',
    },
    5: {
        'id': 5,
        'name': 'Interviews',
        'slug': 'interviews',
        'type': 'news',
        'category_relation_id': [],
        'db_model': 'cnext_news',
    },
    6: {
        'id': 6,
        'name': 'Reports',
        'slug': 'reports',
        'type': 'ebook',
        'category_relation_id': [],
        'db_model': 'ebook',
    },
    7: {
        'id': 7,
        'name': 'Job Opportunities',
        'slug': 'job-opportunities',
        'type': 'job',
        'category_relation_id': [],
        'db_model': 'deb_job_opening',
    },
}


def get_image_url(url):
    """
    Returns the full image URL based on environment settings.
    """
    if url:
        if settings.DEBUG:
            return f"https://static-assets.careers360.de/media/{url}"
        else:
            return f"{settings.IMAGE_BASE_PATH}{url}"
    return None


def get_deb_tab_by_slug(category_slug):
    """
    Get DEB tab configuration by slug.
    """
    for item in DEB_TYPE_DICT.values():
        if item.get("slug") == category_slug:
            return item
    return None


def get_category_slug_for_news(category_relation_id):
    """
    Get category slug for a given category_relation_id.
    """
    for item in DEB_TYPE_DICT.values():
        if category_relation_id in item.get('category_relation_id', []):
            return item['slug']
    return ""

def get_pdf_url(url):
    """
    Returns the full pdf URL based on environment settings.
    """
    if url:
        if settings.DEBUG:
            return f"https://static-assets.careers360.de/media/{url}"
        else:
            return f"{settings.IMAGE_BASE_PATH}{url}"
    return None