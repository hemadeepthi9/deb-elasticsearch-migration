import os

import sys
from dotenv import load_dotenv

def start_consumers():
    """
    Main entry point to start the Kafka consumer process.
    """
    try:
        # 1. Setup python path to include the project root
        # This allows importing 'backend.settings', etc.
        sys.path.append(os.getcwd())
        
        # 2. Load environment variables from .env file
        load_dotenv(".env")
        
        # 3. Set the Django settings module environment variable
        # This is needed because some backend modules might import 'django.conf.settings'
        # Even if we don't use 'django.setup()', the settings module must be defined.
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings.base")

        # 4. Import configuration and factory
        # These are imported AFTER setting up the path and env vars
        from backend.consumers.consumer_config import KAFKA_CONFIG
        from backend.consumers.consumer_factory import KafkaConsumerFactory

        # 5. Retrieve configuration values
        topic_names = KAFKA_CONFIG.get("topics")
        consumer_config = KAFKA_CONFIG.get("config")

        print("=" * 60)
        print("Starting DEB Kafka Consumers")
        print(f"Topics: {topic_names}")
        print("=" * 60)

        # 6. Initialize the Consumer Factory
        # This will start the consumption loop in the main thread
        KafkaConsumerFactory(consumer_config, topic_names)

    except Exception as e:
        print(f"Exception at start_consumers message, Error = {str(e)}")
        raise  # Re-raise the exception for debugging/logging purposes


if __name__ == "__main__":
    start_consumers()
