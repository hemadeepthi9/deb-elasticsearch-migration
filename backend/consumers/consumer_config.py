from backend import settings
from backend.consumers.deb_consumers import (
    DebNewsConsumer,
    DebEbookConsumer,
    DebNewsletterConsumer,
)
import os

# Get the environment stage, default to 'dev'
environment = os.environ.get('STAGE', 'dev')

# Kafka Configuration Dictionary
KAFKA_CONFIG = {
    "topics": [
        # Topics to subscribe to
        f"{environment}_django360_cnext_news",  # For general news and DEB interviews/articles
        f"{environment}_django360_ebooks",      # For DEB reports/ebooks
        f"{environment}_django360_newsletter_schedule_item", # For newsletter updates
    ],
    "config": {
        # Kafka broker connection settings from settings.py
        "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
        "auto.offset.reset": "latest",  # Start reading from the latest message
        "group.id": "deb-consumer-group", # Consumer group ID
        "enable.auto.commit": False,      # Manual offset management
        # "session.timeout.ms": settings.KAFKA_SESSION_TIMEOUT_MS, # Optional: Tunable
        # "heartbeat.interval.ms": settings.KAFKA_HEARTBEAT_INTERVAL_MS, # Optional: Tunable
    },
}

# Mapping of Kafka topics to their respective Consumer classes
event_handlers = {
    f"{environment}_django360_cnext_news": DebNewsConsumer,
    f"{environment}_django360_ebooks": DebEbookConsumer,
    f"{environment}_django360_newsletter_schedule_item": DebNewsletterConsumer,
}
