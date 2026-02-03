"""
DEB Redis Cache Service

Provides caching functionality for DEB APIs using Redis.
"""

from backend import settings
from backend.helper.redis_helper import RedisCachingService

# DEB-specific cache prefix
DEB_REDIS_CACHE_PREFIX = "deb_cache"

# Cache timeouts (in seconds)
DEB_CACHE_TIMEOUT_SHORT = 60 * 15  # 15 minutes
DEB_CACHE_TIMEOUT_MEDIUM = 60 * 60  # 1 hour
DEB_CACHE_TIMEOUT_LONG = 60 * 60 * 24  # 24 hours


class DebRedisCacheService:
    """
    Redis caching service for DEB APIs.
    
    Provides methods to get and set cached data for:
    - Home page data
    - Category listings
    - Navbar data
    """
    
    def __init__(self):
        self.cache_service = RedisCachingService(
            cache_host=settings.REDIS_HOST,
            cache_db=settings.REDIS_DB,
            cache_key_prefix=f"{settings.SESSION_DOMAIN_NAME}:1:{DEB_REDIS_CACHE_PREFIX}",
            cache_key_suffix=None,
        )
    
    # Cache key generators
    @staticmethod
    def get_home_page_cache_key():
        return "home_page_v2"
    
    @staticmethod
    def get_navbar_cache_key():
        return "navbar_v1"
    
    @staticmethod
    def get_category_listing_cache_key(category_slug, page_number=1):
        return f"listing_{category_slug}_{page_number}"
    
    @staticmethod
    def get_news_detail_cache_key(news_slug):
        return f"detail_{news_slug}"
    
    # Get methods
    def get_cached_data(self, cache_key):
        """Get data from cache by key."""
        return self.cache_service._get_object_from_redis_by_key(cache_key)
    
    def get_home_page_data(self):
        """Get cached home page data."""
        return self.get_cached_data(self.get_home_page_cache_key())
    
    def get_navbar_data(self):
        """Get cached navbar data."""
        return self.get_cached_data(self.get_navbar_cache_key())
    
    def get_category_listing(self, category_slug, page_number=1):
        """Get cached category listing."""
        cache_key = self.get_category_listing_cache_key(category_slug, page_number)
        return self.get_cached_data(cache_key)
    
    def get_news_detail(self, news_slug):
        """Get cached news detail."""
        cache_key = self.get_news_detail_cache_key(news_slug)
        return self.get_cached_data(cache_key)
    
    # Set methods
    def set_cached_data(self, cache_key, data, timeout=DEB_CACHE_TIMEOUT_MEDIUM):
        """Set data in cache with specified timeout."""
        return self.cache_service._create_or_update_object_from_redis_by_key(
            cache_key, data, timeout
        )
    
    def set_home_page_data(self, data, timeout=DEB_CACHE_TIMEOUT_MEDIUM):
        """Cache home page data."""
        return self.set_cached_data(self.get_home_page_cache_key(), data, timeout)
    
    def set_navbar_data(self, data, timeout=DEB_CACHE_TIMEOUT_LONG):
        """Cache navbar data."""
        return self.set_cached_data(self.get_navbar_cache_key(), data, timeout)
    
    def set_category_listing(self, category_slug, data, page_number=1, timeout=DEB_CACHE_TIMEOUT_MEDIUM):
        """Cache category listing."""
        cache_key = self.get_category_listing_cache_key(category_slug, page_number)
        return self.set_cached_data(cache_key, data, timeout)
    
    def set_news_detail(self, news_slug, data, timeout=DEB_CACHE_TIMEOUT_MEDIUM):
        """Cache news detail."""
        cache_key = self.get_news_detail_cache_key(news_slug)
        return self.set_cached_data(cache_key, data, timeout)
    
    # Delete methods
    def delete_cached_data(self, cache_key):
        """Delete data from cache by key."""
        return self.cache_service._delete_object_from_redis_by_key(cache_key)
    
    def clear_home_page_cache(self):
        """Clear home page cache."""
        return self.delete_cached_data(self.get_home_page_cache_key())
    
    def clear_navbar_cache(self):
        """Clear navbar cache."""
        return self.delete_cached_data(self.get_navbar_cache_key())
    
    def clear_category_listing_cache(self, category_slug, page_number=None):
        """Clear category listing cache. If page_number is None, clears all pages."""
        if page_number is None:
            # Clear all pages for this category using wildcard
            cache_key = f"listing_{category_slug}_*"
        else:
            cache_key = self.get_category_listing_cache_key(category_slug, page_number)
        return self.delete_cached_data(cache_key)
    
    def clear_news_detail_cache(self, news_slug):
        """Clear news detail cache."""
        return self.delete_cached_data(self.get_news_detail_cache_key(news_slug))
    
    def clear_all_deb_cache(self):
        """Clear all DEB-related cache using wildcard pattern."""
        return self.delete_cached_data("*")
