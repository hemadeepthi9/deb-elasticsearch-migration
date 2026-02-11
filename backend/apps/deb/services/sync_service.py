"""
Sync Service

Provides DEB data validation and cache/CDN sync functionality.
"""

import logging
from collections import defaultdict

from django.utils import timezone

from backend.apps.mainsite.models.article_model import NewsletterScheduleItem
from backend.consumers.services.cdn_service import CDNService
from backend.consumers.helper.deb_helper import DebCacheHelper

logger = logging.getLogger("django")


class SyncService:
    """
    Service for validating DEB data integrity and triggering
    cache purge / CDN invalidation.
    """

    def __init__(self):
        self.cdn_service = CDNService()
        self.cache_helper = DebCacheHelper()

    # ──────────────────────────────────────────────
    # Validation
    # ──────────────────────────────────────────────

    def validate_deb_data(self):
        """
        Pre-sync validation:
        1. No duplicate ranks within the same sub-category (entity_type + scheduled_date)
        2. No missing mandatory fields (title, entity_id, weight)

        Returns:
            (is_valid, errors_list)
        """
        errors = []

        # Get all non-Sent items (Draft and Scheduled are active)
        items = NewsletterScheduleItem.objects.exclude(status="Sent")

        # Check mandatory fields
        for item in items:
            item_ref = f"Item id={item.id}"

            if not item.title or not item.title.strip():
                errors.append(f"{item_ref}: Missing title")

            if not item.entity_id:
                errors.append(f"{item_ref}: Missing entity_id")

            if item.weight is None or item.weight < 1:
                errors.append(f"{item_ref}: Invalid or missing weight (rank)")

            if not item.entity_type:
                errors.append(f"{item_ref}: Missing entity_type")

        # Check duplicate ranks within same sub-category (entity_type + date)
        rank_map = defaultdict(list)
        for item in items:
            key = (item.entity_type, str(item.scheduled_date))
            rank_map[key].append(item.weight)

        for (entity_type, sched_date), weights in rank_map.items():
            seen = set()
            duplicates = set()
            for w in weights:
                if w in seen:
                    duplicates.add(w)
                seen.add(w)

            if duplicates:
                errors.append(
                    f"Duplicate rank(s) {sorted(duplicates)} for "
                    f"entity_type='{entity_type}', date={sched_date}"
                )

        return (len(errors) == 0, errors)

    # ──────────────────────────────────────────────
    # Sync Execution
    # ──────────────────────────────────────────────

    def execute_sync(self, user_email="system"):
        """
        Execute live sync:
        1. Purge CDN cache for DEB URLs
        2. Warm Redis caches

        This operation is idempotent and safe to retry.

        Args:
            user_email: Email of the user triggering the sync (for audit logging)

        Returns:
            dict with status and message
        """
        start_time = timezone.now()
        log_prefix = f"[LiveSync by {user_email}]"

        logger.info(f"{log_prefix} Starting DEB live sync")

        try:
            # 1. Purge CDN (Akamai) for DEB URLs
            deb_urls = [
                "/",
                "/job-opportunities/",
            ]

            try:
                self.cdn_service.purge_urls(url=deb_urls)
                logger.info(f"{log_prefix} CDN cache purged for: {deb_urls}")
            except Exception as e:
                logger.error(f"{log_prefix} CDN purge failed: {e}")
                # Continue with cache warming even if CDN purge fails

            # 2. Warm Redis caches
            self.cache_helper.warm_home_page_cache()
            logger.info(f"{log_prefix} Home page cache warmed")

            self.cache_helper.warm_navbar_cache()
            logger.info(f"{log_prefix} Navbar cache warmed")

            duration = (timezone.now() - start_time).total_seconds()
            logger.info(
                f"{log_prefix} Sync completed in {duration:.1f}s"
            )

            return {
                "status": "Success",
                "message": "Sync Successful. Changes are live.",
                "duration_seconds": round(duration, 1),
            }

        except Exception as e:
            duration = (timezone.now() - start_time).total_seconds()
            logger.error(
                f"{log_prefix} Sync failed after {duration:.1f}s: {e}"
            )
            return {
                "status": "Failed",
                "message": "Sync Failed. Please try again.",
                "error": str(e),
            }
