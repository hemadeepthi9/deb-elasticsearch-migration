"""
DEB Kafka Consumers

Consumers for handling DEB-related Kafka messages and warming Redis caches.
Supports environment-based logging via DEB_CONSUMER_LOGGING env variable.
"""

import os
from backend.consumers.helper.deb_helper import DebCacheHelper
from backend.consumers.services.logging_service import logger

KAFKA_CLEAR_MESSAGE_QUEUE = os.getenv("KAFKA_MSG_CLEAR")

# Environment variable for DEB consumer logging
DEB_LOGGING_ENABLED = os.getenv("DEB_CONSUMER_LOGGING", "false").lower() == "true"


class DebNewsConsumer:
    """
    Consumer for DEB news updates.
    Warms Redis caches when DEB news is created/updated.
    
    Environment Variables:
        DEB_CONSUMER_LOGGING: Set to "true" to enable detailed logging (default: false)
    """

    def __init__(self, *args, **kwargs):
        self.deb_helper = DebCacheHelper()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebNewsConsumer/__init__",
                request="[INIT] DEB News Consumer initialized"
            )

    def consume(self, msg):
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebNewsConsumer/consume",
                request=f"[START] Received message",
                response=f"Message keys: {list(msg.keys()) if msg else 'None'}"
            )
        
        if KAFKA_CLEAR_MESSAGE_QUEUE == "true":
            pass
        else:
            data = msg.get("data", {})
            news_id = data.get("id")
            slug = data.get("slug")
            category_id = data.get("category_relation_id")
            
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebNewsConsumer/consume",
                    request=f"[PROCESSING] News update - ID: {news_id}, Slug: {slug}, Category: {category_id}"
                )
            
            # Handle news update
            self.deb_helper.handle_news_update(msg)
            
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebNewsConsumer/consume",
                    request=f"[COMPLETE] DEB news cache update finished for ID: {news_id}"
                )


class DebEbookConsumer:
    """
    Consumer for DEB ebook/report updates.
    Warms Redis caches when DEB reports are created/updated.
    
    Environment Variables:
        DEB_CONSUMER_LOGGING: Set to "true" to enable detailed logging (default: false)
    """

    def __init__(self, *args, **kwargs):
        self.deb_helper = DebCacheHelper()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebEbookConsumer/__init__",
                request="[INIT] DEB Ebook Consumer initialized"
            )

    def consume(self, msg):
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebEbookConsumer/consume",
                request=f"[START] Received ebook/report message",
                response=f"Message keys: {list(msg.keys()) if msg else 'None'}"
            )
        
        if KAFKA_CLEAR_MESSAGE_QUEUE == "true":
            pass
        else:
            data = msg.get("data", {})
            ebook_id = data.get("id")
            title = data.get("title", "Unknown")
            
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebEbookConsumer/consume",
                    request=f"[PROCESSING] Report update - ID: {ebook_id}, Title: {title[:50]}"
                )
            
            # Handle ebook update
            self.deb_helper.handle_ebook_update(msg)
            
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebEbookConsumer/consume",
                    request=f"[COMPLETE] DEB report cache update finished for ID: {ebook_id}"
                )


class DebNewsletterConsumer:
    """
    Consumer for newsletter schedule updates.
    Warms Redis caches when newsletter schedule changes.
    
    Environment Variables:
        DEB_CONSUMER_LOGGING: Set to "true" to enable detailed logging (default: false)
    """

    def __init__(self, *args, **kwargs):
        self.deb_helper = DebCacheHelper()
        
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebNewsletterConsumer/__init__",
                request="[INIT] DEB Newsletter Consumer initialized"
            )

    def consume(self, msg):
        if DEB_LOGGING_ENABLED:
            logger.log(
                source="DebNewsletterConsumer/consume",
                request=f"[START] Received newsletter schedule message",
                response=f"Message keys: {list(msg.keys()) if msg else 'None'}"
            )
        
        if KAFKA_CLEAR_MESSAGE_QUEUE == "true":
            pass
        else:
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebNewsletterConsumer/consume",
                    request=f"[PROCESSING] Newsletter schedule update"
                )
            
            # Handle newsletter update
            self.deb_helper.handle_newsletter_update(msg)
            
            if DEB_LOGGING_ENABLED:
                logger.log(
                    source="DebNewsletterConsumer/consume",
                    request=f"[COMPLETE] Newsletter cache update finished"
                )
