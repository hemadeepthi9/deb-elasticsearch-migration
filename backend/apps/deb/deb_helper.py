"""
DEB App Helper Functions

Business logic helpers for DEB APIs.
"""

from django.db.models import F

from backend.apps.mainsite.models import article_model
News = article_model.News
Ebook = article_model.Ebook
from backend.apps.deb.constants import DEB_TYPE_DICT


def get_news_queryset_by_ids(category_ids):
    """
    Returns queryset for News using category_relation_id.
    Excludes DEB interviews and orders by newsletter weight.
    """
    return (
        News.objects.filter(
            category_relation_id__in=category_ids,
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published'
        ).exclude(
            is_deb_interview=True
        ).order_by(
            F('newsletter_weight').asc(nulls_last=True), '-published'
        ).values(
            'id', 'title', 'slug', 'image', 'author_name', 'sub_heading', 'read_time'
        )
    )


def get_deb_related_news_from_same_category(news_id, news_category_relation_id, limit):
    """
    Returns queryset for DEB related news from the same category.
    """
    return (
        News.objects.filter(
            category_relation_id=news_category_relation_id,
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published',
            slug__isnull=False,
        ).values(
            'id', 'title', 'slug', 'author', 'author_name', 'read_time'
        ).exclude(
            slug=""
        ).exclude(
            id=news_id
        ).order_by("-published")[:limit]
    )


def get_deb_related_news_from_diff_category(news_id, all_cat_ids, limit):
    """
    Returns queryset for DEB related news from different categories.
    """
    return (
        News.objects.filter(
            category_relation_id__in=all_cat_ids,
            type='news_domain',
            newsletter_status=True,
            language_id=44,
            status='published',
            slug__isnull=False,
        ).values(
            'id', 'title', 'slug', 'author', 'author_name', 'read_time'
        ).exclude(
            slug=""
        ).exclude(
            id=news_id
        ).order_by("-published")[:limit]
    )


def get_all_category_ids():
    """
    Get all category IDs from DEB_TYPE_DICT.
    """
    return list({
        cat_id
        for item in DEB_TYPE_DICT.values()
        for cat_id in item.get('category_relation_id', [])
    })
