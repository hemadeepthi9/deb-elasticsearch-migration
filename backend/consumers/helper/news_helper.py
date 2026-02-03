from django.utils import timezone

from backend import settings
from backend.consumers.helper.db_utilities import DBUtility
from backend.consumers.services.cdn_service import CDNService
from backend.consumers.services.logging_service import logger
from backend.helper.common_helper import (
    convert_gmt_to_ist_time,
    img_to_webp_replace,
)
from backend.helper.redis_helper import RedisCachingService


class NewsHelper:
    def __init__(self):
        self.redis_service = RedisCachingService(
            cache_host=settings.REDIS_HOST,
            cache_db=settings.REDIS_DB,
            cache_key_prefix=f"{settings.SESSION_DOMAIN_NAME}:1:news_cache",
            cache_key_suffix=None,
        )
        self.cdn_service = CDNService()
        self.db_utility = DBUtility(db_name="slave")

    def perform_redis_cache_update_for_news(self, msg):
        """this method is for clearing or updating the redis cache of news

        Args:
                msg (dict): whatever the message we are receiving in the news topics, we will consume in this method
        """
        # News Table on Update, we need to update redis caching of Homepage, News Details and Listing Page
        logger.log(
            source="NewsHelper/update_news_details",
            request=f"Got message from Kafka",
        )
        if msg:
            slug = msg.get("old", {}).get("slug") or msg.get("data").get(
                "slug"
            )
            category_relation_slug = msg.get("data").get(
                "category_relation_slug"
            )

            if not msg.get("data").get("author_name"):
                news_id = msg.get("data").get("id")
                author = self.db_utility.author_details(
                    msg.get("data").get("author")
                )
                author_name = author["display_name"] if author else None
                msg["data"]["author_name"] = author_name

                # self.db_utility = DBUtility(db_name="default")
                # self.db_utility.update_author_news(news_id, author_name)
            msg_data = msg.get("data")
            # checking language id before making the cache keys
            language_id = msg_data.get("language_id")

            cache_keys = {}
            if language_id == settings.ENGLISH_LANGUAGE_ID:
                cache_keys = {
                    # f"detail_news_domain_{slug}": self.update_news_details,
                    f"news_detail__*_{slug}": self.update_news_details,
                    f"detail__*_{slug}": self.update_news_details,
                    f"listing_news_domain_{category_relation_slug}_1": self.update_news_listing,
                    f"listing_news_domain_latest_1": self.update_news_listing,
                    f"listing_news_domain_latest_2": self.update_news_listing,
                    f"listing_news_domain_latest_3": self.update_news_listing,
                    f"listing_news_domain_latest_4": self.update_news_listing,
                    f"listing_news_domain_latest_5": self.update_news_listing,
                    f"listing_news_domain_featured-news_1": self.update_news_listing,
                    f"homepage_news_domain": self.update_news_homepage,
                }
            elif language_id == settings.HINDI_LANGUAGE_ID:
                cache_keys = {
                    f"news_detail__hindinews_{slug}": self.update_news_details,
                    f"detail_hindinews_{slug}": self.update_news_details,
                    f"listing_hindinews_{category_relation_slug}_1": self.update_news_listing,
                    f"listing_hindinews_latest_1": self.update_news_listing,
                    f"listing_hindinews_latest_2": self.update_news_listing,
                    f"listing_hindinews_latest_3": self.update_news_listing,
                    f"listing_hindinews_latest_4": self.update_news_listing,
                    f"listing_hindinews_latest_5": self.update_news_listing,
                    f"listing_hindinews_featured-news_1": self.update_news_listing,
                    f"homepage_hindinews": self.update_hindi_news_homepage,
                }


            for cache_key, caching_function in cache_keys.items():
                if msg.get("data", {}).get("slug"):
                    self.redis_service._delete_object_from_redis_by_key(
                        cache_key
                    )

                caching_function(cache_key, msg)
        else:
            print("go to else condition !!!!")
            logger.log(
                source="NewsHelper/update_news",
                request=f"message doest not exist",
            )

    def update_news_details(self, cache_key: str, msg: dict) -> None:
        """this method is for updating the news details in the redis cache

        Args:
                cache_key (str): this is the news_detail cache key string
                msg (dict): this is the message we are receiving from the news topic
        """
        logger.log(
            source="NewsHelper/update_news_details",
            request=f"Update function called",
        )
        msg_data = msg.get("data")
        news = self.redis_service._get_object_from_redis_by_key(cache_key)
        if news and len(news) > 0:
            logger.log(
                source="NewsHelper/update_news_details",
                request=f"Fetch data from redis with key {cache_key}",
                response=f"Got data",
            )
        else:
            logger.log(
                source="NewsHelper/update_news_details",
                request=f"Fetch data from redis with key {cache_key}",
                response=f"Fetching Failed",
            )

        updated = msg_data.get("updated", None)
        created = msg_data.get("created", None)
        published = msg_data.get("published", None)

        live_blog_start_date = msg_data.get("live_blog_start_date")
        live_blog_end_date = msg_data.get("live_blog_end_date")

        if live_blog_start_date:
            new_live_blog_start_date = convert_gmt_to_ist_time(
                msg_data.get("live_blog_start_date"), flag=1
            )
            msg_data["new_live_blog_start_date"] = new_live_blog_start_date
            live_blog_start_date = convert_gmt_to_ist_time(
                msg_data.get("live_blog_start_date")
            )

        if live_blog_end_date:
            new_live_blog_end_date = convert_gmt_to_ist_time(
                msg_data.get("live_blog_end_date"), flag=1
            )
            msg_data["new_live_blog_end_date"] = new_live_blog_end_date
            live_blog_end_date = convert_gmt_to_ist_time(
                msg_data.get("live_blog_end_date")
            )

        current_date_time = timezone.now()
        current_date_time = convert_gmt_to_ist_time(
            current_date_time.strftime("%Y-%m-%d %H:%M")
        )
        if updated:
            updated_at = convert_gmt_to_ist_time(
                msg_data.get("updated"), flag=1
            )
            msg_data["updated_at"] = updated_at
            updated = convert_gmt_to_ist_time(msg_data.get("updated"))
            msg_data["updated"] = updated

        if created:
            created_at = convert_gmt_to_ist_time(
                msg_data.get("created"), flag=1
            )
            msg_data["created_at"] = created_at
            msg_data["created"] = convert_gmt_to_ist_time(
                msg_data.get("created")
            )

        if published:
            msg_data["published"] = convert_gmt_to_ist_time(
                msg_data.get("published"), flag=1
            )

        if (
            live_blog_start_date
            and live_blog_end_date
            and current_date_time >= live_blog_start_date
            and current_date_time <= live_blog_end_date
        ):
            msg_data["live_blog"] = True

        if news:
            for k, v in news.items():
                if k in msg_data:
                    if k == "image" and v != "":
                        # news[k] = img_to_webp_replace(v)
                        news[k] = v
                    elif k == "live_blog":
                        news[k] = bool(v)
                    else:
                        news[k] = msg_data[k]

                if k == "description":
                    news["description"] = msg_data["page_description"]

            self.redis_service._create_or_update_object_from_redis_by_key(
                cache_key, news
            )

        logger.log(
            source="NewsHelper/update_news_details", request=f"Data updated"
        )

    def insert_news(self, msg_data, news_list):
        """method to prepare the news to insert in the redis cache

        Args:
                msg_data (dict): message data which is received from the news topic
                news_list (_type_): news list which we are getting from the news topic
        """

        flag = 0
        for news in news_list:
            if news.get("id") == msg_data.get("id"):
                news_list.remove(news)
                flag = 1
                break
        top_news = {
            "id": msg_data.get("id"),
            "title": msg_data.get("title"),
            "type": msg_data.get("type"),
            "slug": msg_data.get("slug"),
            "relate_to": msg_data.get("slug"),
            "caption": msg_data.get("caption"),
            "story": msg_data.get("story"),
            "author": msg_data.get("author"),
            "author_name": msg_data.get("author_name"),
            "image": msg_data.get("image"),
            "sub_heading": msg_data.get("sub_heading"),
            "live_blog": msg_data.get("live_blog"),
            "category_relation_name": msg_data.get("category_relation_name"),
            "mark_as": msg_data.get("mark_as"),
            "live_blog_description": msg_data.get("live_blog_description"),
            "published": convert_gmt_to_ist_time(
                msg_data.get("published"), flag=1
            )
            if "published" in msg_data and msg_data.get("published")
            else None,
            "updated": convert_gmt_to_ist_time(msg_data.get("updated")),
            "updated_at": convert_gmt_to_ist_time(
                msg_data.get("updated"), flag=1
            ),
            "created_at": convert_gmt_to_ist_time(
                msg_data.get("created"), flag=1
            ),
        }
        news_list.insert(0, top_news)
        if flag == 0:
            news_list.pop()

    def update_news_listing(self, cache_key, msg):
        """this method is for updating the redis cache for the news listing

        Args:
                cache_key (str): news listing cache key
                msg (dict): message received from the news topic against news topic
        """
        logger.log(
            source="NewsHelper/update_news_listing",
            request=f"Update function called",
        )
        self.redis_service._delete_object_from_redis_by_key(cache_key)

    def update_hindi_news_homepage(self, cache_key, msg):
        """this method is for updating the hindi news homepage cache

        Args:
                cache_key (str): hindi news homepage cache key string
                msg (dict): message received from the news topic against news topic
        """
        logger.log(
            source="NewsHelper/update_hindi_news_homepage",
            request=f"Update function called",
        )
        self.redis_service._delete_object_from_redis_by_key(cache_key)

    def update_news_homepage(self, cache_key, msg):
        logger.log(
            source="NewsHelper/update_news_homepage",
            request=f"Update function called",
        )
        self.redis_service._delete_object_from_redis_by_key(cache_key)

    def perform_cdn_cache_update_for_news(self, msg):
        """this method is for invalidating the CDN cache for partiular news slug

        Args:
                msg (dict): message received from the news topic
        """
        # News Table on Update, we need to update cdn caching of Homepage, News Details and Listing Page
        if msg:
            slug = msg.get("data").get("slug")
            language_id = msg.get("data").get("language_id")
            category_relation_slug = msg.get("data").get(
                "category_relation_slug"
            )
            logger.log(
                source="NewsHelper/perform_cdn_cache_update_for_news",
                request=f"check news slug {slug},check category slug {category_relation_slug}",
                response=f"Slug Check",
            )

            url_keys = [
                f"/{slug}",
                f"/{slug}/amp",
                "/latest",
                "/",
                "/featured-news",
                f"/{category_relation_slug}",
                f"/{category_relation_slug}/amp",
            ]
            
            self.cdn_service.purge_urls(url_keys, language_id=language_id)

            logger.log(
                source="NewsHelper/update_news cdn update",
                request=f"urls to purge {url_keys}",
            )
        else:
            logger.log(
                source="NewsHelper/update_news",
                request=f"Message does not exist",
            )

    def perform_redis_cache_update_for_category_relation(self, msg):
        """this method is for clearing the redis cache for news category relation

        Args:
                msg (dict): message received from the category relation topic
        """
        # On Update of category relation table data
        logger.log(
            source="NewsHelper/perform_redis_cache_update_for_category_relation",
            request=f"Update function called",
        )
        cache_keys = [f"header_footer_hindinews", f"header_footer_news_domain"]

        for cache_key in cache_keys:
            self.redis_service._delete_object_from_redis_by_key(cache_key)

    def perform_cdn_cache_update_for_category_relation(self, msg):
        """this method is for clearing the cdn cache for news category relation

        Args:
                msg (dict): message received from the category relation topic
        """
        # On Update of Category Relation, we are bursting the page caching
        if msg:
            category_relation_slug = msg.get("data").get(
                "category_relation_slug"
            )
            url_keys = [
                "/",
                "/latest",
                "/featured-news",
                f"/{category_relation_slug}",
                f"/{category_relation_slug}/amp",
            ]
            self.cdn_service.purge_urls(url_keys)
        else:
            logger.log(
                source="NewsHelper/update_category_relation",
                request=f"Message does not exist",
            )

    def perform_redis_cache_update_for_trending_search(self, msg):
        """this method is for cache update of trending search news

        Args:
                msg (dict): message received from the trending search news topic
        """
        logger.log(
            source="NewsHelper/perform_redis_cache_update_for_trending_search",
            request=f"Update function called",
        )
        # On Update of Trending Search
        cache_key_top_searches_hindi = f"top_search_hindinews"
        cache_key_top_searches = f"top_search_news_domain"

        if not msg.get("old"):
            self.redis_service._delete_object_from_redis_by_key(
                cache_key_top_searches_hindi
            )
            self.redis_service._delete_object_from_redis_by_key(
                cache_key_top_searches
            )

        top_search_hindi = self.redis_service._get_object_from_redis_by_key(
            cache_key_top_searches_hindi
        )
        top_search = self.redis_service._get_object_from_redis_by_key(
            cache_key_top_searches
        )

        if top_search:
            logger.log(
                source="NewsHelper/perform_redis_cache_update_for_trending_search",
                request=f"Fetch data from redis with key {cache_key_top_searches}",
                response=f"Got data",
            )
        else:
            logger.log(
                source="NewsHelper/perform_redis_cache_update_for_trending_search",
                request=f"Fetch data from redis with key {cache_key_top_searches}",
                response=f"Fetching Failed",
            )

        url = msg.get("old", {}).get("URL", "") or msg.get("data").get("URL")
        if msg:
            msg_data = msg.get("data")

            if top_search_hindi:
                for top_news in top_search_hindi:
                    if url == top_news.get("url"):
                        top_news["url"] = msg_data["URL"]
                        top_news["name"] = msg_data["title"]
                        self.redis_service._create_or_update_object_from_redis_by_key(
                            cache_key_top_searches_hindi, top_search_hindi
                        )

            if top_search:
                for top_news in top_search:
                    if url == top_news.get("url"):
                        top_news["url"] = msg_data["URL"]
                        top_news["name"] = msg_data["title"]
                        self.redis_service._create_or_update_object_from_redis_by_key(
                            cache_key_top_searches, top_search
                        )

    def perform_cdn_cache_update_for_trending_search(self, msg):
        """this method is for clearing CDN cache of trending search news

        Args:
                msg (dict): message received from the trending search news topic
        """
        # On Update of Trending Search clear cdn
        url = url = msg.get("data").get("URL")

        if url:
            url = url.replace("https://news.careers360.com", "")

        url_keys = ["/", "/latest", "/featured-news", f"/{url}"]
        self.cdn_service.purge_urls(url_keys)
