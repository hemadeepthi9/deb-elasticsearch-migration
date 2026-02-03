"""
DEB Cache Helper

Provides cache warming functionality for DEB APIs.
Uses raw SQL queries via DBUtility (NOT Django models) to match NewsHelper pattern.
"""

import json
import os

from backend import settings
from backend.apps.deb.constants import DEB_TYPE_DICT, get_image_url
from backend.consumers.helper.db_utilities import DBUtility
from backend.consumers.services.logging_service import logger
from backend.helper.redis_helper import RedisCachingService

# Environment variable for DEB consumer logging
DEB_LOGGING_ENABLED = os.getenv("DEB_CONSUMER_LOGGING", "false").lower() == "true"


class DebCacheHelper:
    """
    Helper class for warming DEB Redis caches.
    Uses DBUtility for raw SQL queries (NO Django models).
    """

    def __init__(self):
        self.cache_service = RedisCachingService(
            cache_host=settings.REDIS_HOST,
            cache_db=settings.REDIS_DB,
            cache_key_prefix=f"{settings.SESSION_DOMAIN_NAME}:1:deb_cache",
            cache_key_suffix=None,
        )
        self.db_utility = DBUtility(db_name="slave")
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/__init__",
                request="[INIT] DebCacheHelper initialized with Redis and DBUtility"
            )

    def is_deb_news(self, msg: dict) -> bool:
        """
        Check if the news belongs to DEB categories.
        """
        if not msg:
            return False

        data = msg.get("data", {})
        
        # Check if newsletter_status is True
        if not data.get("newsletter_status"):
            return False

        # Check if language_id is 44 (English)
        if data.get("language_id") != 44:
            return False

        # Check if is_deb_interview
        if data.get("is_deb_interview"):
            return True

        # Check if category_relation_id belongs to DEB categories
        category_relation_id = data.get("category_relation_id")
        if category_relation_id:
            for item in DEB_TYPE_DICT.values():
                if category_relation_id in item.get("category_relation_id", []):
                    return True
        
        return False

    def get_category_slug_for_news(self, category_relation_id: int) -> str:
        """
        Get the DEB category slug for a given category_relation_id.
        """
        for item in DEB_TYPE_DICT.values():
            if category_relation_id in item.get("category_relation_id", []):
                return item["slug"]
        return ""

    # ========== Database Query Methods (Raw SQL) ==========

    def fetch_hero_and_quick_round_news(self, limit=5):
        """Fetch hero and quick round news using raw SQL"""
        query = """
            SELECT id, title, slug, image, author_name, sub_heading, read_time
            FROM cnext_news
            WHERE newsletter_status = 1
                AND language_id = 44
                AND status = 'published'
                AND type = 'news_domain'
            ORDER BY newsletter_weight ASC, published DESC
            LIMIT {}
        """.format(limit)
        
        return self.db_utility.db_conn.database_fetch_operation(query)

    def fetch_news_by_category_ids(self, category_ids, limit=None):
        """Fetch news by category IDs using raw SQL"""
        if not category_ids:
            return []
        
        category_ids_str = ",".join(map(str, category_ids))
        limit_clause = f"LIMIT {limit}" if limit else ""
        
        query = """
            SELECT id, title, slug, image, author_name, sub_heading, read_time
            FROM cnext_news
            WHERE category_relation_id IN ({})
                AND type = 'news_domain'
                AND newsletter_status = 1
                AND language_id = 44
                AND status = 'published'
                AND (is_deb_interview IS NULL OR is_deb_interview = 0)
            ORDER BY newsletter_weight ASC, published DESC
            {}
        """.format(category_ids_str, limit_clause)
        
        return self.db_utility.db_conn.database_fetch_operation(query)

    def fetch_interviews(self, limit=None):
        """Fetch DEB interviews using raw SQL"""
        limit_clause = f"LIMIT {limit}" if limit else ""
        
        query = """
            SELECT id, title, slug, image, author_name, sub_heading, read_time
            FROM cnext_news
            WHERE is_deb_interview = 1
                AND language_id = 44
                AND status = 'published'
            ORDER BY published DESC
            {}
        """.format(limit_clause)
        
        return self.db_utility.db_conn.database_fetch_operation(query)

    def fetch_reports(self):
        """Fetch DEB reports using raw SQL"""
        query = """
            SELECT id, title, description, image_upload as image
            FROM ebooks
            WHERE is_deb_report = 1
                AND language_id = 44
                AND status = 'Active'
            ORDER BY CAST(weight AS UNSIGNED) ASC
        """
        
        return self.db_utility.db_conn.database_fetch_operation(query)

    def fetch_news_by_slug(self, slug):
        """Fetch news by slug using raw SQL"""
        query = """
            SELECT *
            FROM cnext_news
            WHERE slug = '{}'
            LIMIT 1
        """.format(slug)
        
        result = self.db_utility.db_conn.database_fetch_operation(query)
        return result[0] if result else None

    # ========== Cache Warming Methods ==========

    def warm_home_page_cache(self):
        """
        Warm the DEB home page cache.
        """
        logger.log(
            source="DebCacheHelper/warm_home_page_cache",
            request="Warming home page cache",
        )

        # Clear existing cache
        self.cache_service._delete_object_from_redis_by_key("home_page_v2")

        # Fetch and build new cache data
        home_news = self.fetch_hero_and_quick_round_news(5)

        hero_news = None
        quick_round_news = []

        if home_news:
            # Format hero news
            hero = home_news[0]
            hero_news = {
                "id": hero["id"],
                "title": hero["title"],
                "slug": hero["slug"],
                "image": get_image_url(hero["image"]),
            }
            
            # Format quick round news
            quick_round_news = [
                {
                    "id": news["id"],
                    "title": news["title"],
                    "slug": news["slug"],
                }
                for news in home_news[1:]
            ]

        # Get category-wise news data
        categories_data = {}

        for key, deb_tab in DEB_TYPE_DICT.items():
            category_slug = deb_tab["slug"]
            limit = 3 if category_slug == "institutions" else 4

            if category_slug == "reports":
                reports = self.fetch_reports()
                news_qs = [
                    {
                        "id": r["id"],
                        "title": r["title"],
                        "description": r["description"],
                        "image": get_image_url(r["image"]),
                    }
                    for r in reports[:limit]
                ]
                total_records = len(reports)

            elif category_slug == "interviews":
                interviews = self.fetch_interviews(limit)
                news_qs = [
                    {
                        "id": i["id"],
                        "title": i["title"],
                        "slug": i["slug"],
                        "image": get_image_url(i["image"]),
                        "sub_heading": i["sub_heading"],
                        "read_time": i["read_time"],
                    }
                    for i in interviews
                ]
                total_records = len(interviews)

            elif category_slug in ["job-opportunities"]:
                continue

            else:
                category_ids = deb_tab.get("category_relation_id", [])
                if not category_ids:
                    continue

                all_news = self.fetch_news_by_category_ids(category_ids)
                news_qs = [
                    {
                        "id": n["id"],
                        "title": n["title"],
                        "slug": n["slug"],
                        "image": get_image_url(n["image"]),
                        "sub_heading": n["sub_heading"],
                        "read_time": n["read_time"],
                    }
                    for n in all_news[:limit]
                ]
                total_records = len(all_news)

            categories_data[category_slug] = {
                "news_data": news_qs,
                "news_count": total_records,
            }

        response = {
            "hero_news": hero_news,
            "quick_round_news": quick_round_news,
            "categories": categories_data,
        }

        self.cache_service._set_object_in_redis_by_key(
            "home_page_v2", response, timeout=3600
        )

        logger.log(
            source="DebCacheHelper/warm_home_page_cache",
            request="Home page cache warmed successfully",
        )

    def warm_navbar_cache(self):
        """
        Warm the DEB navbar cache.
        """
        logger.log(
            source="DebCacheHelper/warm_navbar_cache",
            request="Warming navbar cache",
        )

        self.cache_service._delete_object_from_redis_by_key("navbar_v1")

        # Simple navbar - just return all categories
        response = {
            "header": [
                {"name": item["name"], "slug": f'/{item["slug"]}'}
                for item in DEB_TYPE_DICT.values()
            ]
        }

        self.cache_service._set_object_in_redis_by_key(
            "navbar_v1", response, timeout=86400
        )

        logger.log(
            source="DebCacheHelper/warm_navbar_cache",
            request="Navbar cache warmed successfully",
        )

    def warm_category_listing_cache(self, category_slug: str, page: int = 1):
        """
        Warm the category listing cache for a specific category.
        """
        logger.log(
            source="DebCacheHelper/warm_category_listing_cache",
            request=f"Warming listing cache for {category_slug}, page {page}",
        )

        cache_key = f"listing_{category_slug}_{page}"
        self.cache_service._delete_object_from_redis_by_key(cache_key)

        deb_tab = None
        for item in DEB_TYPE_DICT.values():
            if item["slug"] == category_slug:
                deb_tab = item
                break

        if not deb_tab:
            return

        page_size = 16 if category_slug == "reports" else 8

        # Just delete cache, let API rebuild it on next request
        # This is simpler and matches NewsHelper pattern

        logger.log(
            source="DebCacheHelper/warm_category_listing_cache",
            request=f"Listing cache cleared for {category_slug}, page {page}",
        )

    def warm_news_detail_cache(self, news_slug: str):
        """
        Warm the news detail cache for a specific news article.
        """
        logger.log(
            source="DebCacheHelper/warm_news_detail_cache",
            request=f"Warming detail cache for {news_slug}",
        )

        cache_key = f"detail_{news_slug}"
        self.cache_service._delete_object_from_redis_by_key(cache_key)

        # Just delete cache, let API rebuild it on next request
        # This matches NewsHelper pattern of deleting and updating later

        logger.log(
            source="DebCacheHelper/warm_news_detail_cache",
            request=f"Detail cache cleared for {news_slug}",
        )

    # ========== Message Handlers ==========

    def handle_news_update(self, msg: dict):
        """
        Handle news update message - warm relevant caches.
        """
        if not self.is_deb_news(msg):
            return

        data = msg.get("data", {})
        slug = data.get("slug")
        news_id = data.get("id")
        category_relation_id = data.get("category_relation_id")
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_news_update",
                request=f"[SEQUENCE_1/5] Processing DEB news update - ID: {news_id}, Slug: {slug}",
                response=f"Data: category_id={category_relation_id}, is_interview={data.get('is_deb_interview')}"
            )

        # Clear caches (let API rebuild on next request)
        if slug:
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebCacheHelper/handle_news_update",
                    request=f"[SEQUENCE_2/5] Warming detail cache for slug: {slug}"
                )
            self.warm_news_detail_cache(slug)

        category_slug = self.get_category_slug_for_news(category_relation_id)
        if category_slug:
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebCacheHelper/handle_news_update",
                    request=f"[SEQUENCE_3/5] Warming category listing for: {category_slug}"
                )
            self.warm_category_listing_cache(category_slug, page=1)

        if data.get("is_deb_interview"):
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebCacheHelper/handle_news_update",
                    request=f"[SEQUENCE_3.5/5] Warming interviews listing"
                )
            self.warm_category_listing_cache("interviews", page=1)

        # Warm home page and navbar
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_news_update",
                request=f"[SEQUENCE_4/5] Warming home page cache"
            )
        self.warm_home_page_cache()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_news_update",
                request=f"[SEQUENCE_5/5] Warming navbar cache"
            )
        self.warm_navbar_cache()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_news_update",
                request=f"[COMPLETE] All caches updated successfully for news ID: {news_id}"
            )

    def handle_ebook_update(self, msg: dict):
        """
        Handle ebook/report update message - warm relevant caches.
        """
        data = msg.get("data", {})
        ebook_id = data.get("id")
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_ebook_update",
                request=f"[SEQUENCE_1/3] Processing DEB report update - ID: {ebook_id}"
            )

        # Clear reports listing cache
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_ebook_update",
                request=f"[SEQUENCE_2/3] Warming reports listing and home page"
            )
        self.warm_category_listing_cache("reports", page=1)

        # Warm home page and navbar
        self.warm_home_page_cache()
        self.warm_navbar_cache()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_ebook_update",
                request=f"[SEQUENCE_3/3] [COMPLETE] Report cache update finished for ID: {ebook_id}"
            )

    def handle_newsletter_update(self, msg: dict):
        """
        Handle newsletter schedule update message - warm relevant caches.
        """
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_newsletter_update",
                request="[SEQUENCE_1/2] Processing newsletter schedule update"
            )

        # Warm home page cache
        self.warm_home_page_cache()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebCacheHelper/handle_newsletter_update",
                request="[SEQUENCE_2/2] [COMPLETE] Newsletter cache update finished"
            )
