import json
import os
import traceback

from backend.consumers.base_kafka_consumer import BaseKafkaConsumer
from backend.consumers.consumer_config import event_handlers


class KafkaConsumerFactory(BaseKafkaConsumer):
    """
    Factory class to initialize the consumer and dispatch messages.
    Inherits from BaseKafkaConsumer to get the polling loop.
    """
    def __init__(self, consumer_config, topic_names):
        # Allow overriding poll timeout via env var
        poll_timeout = int(os.environ.get("POLL", 1))
        # Initialize the base class which starts the loop
        super().__init__(consumer_config, topic_names, poll_timeout)

    def forgiving_json_deserializer(self, v):
        """
        Safely attempts to deserialize bytes to JSON.
        Returns None if deserialization fails.
        """
        try:
            return json.loads(v.decode("utf-8"))
        except json.decoder.JSONDecodeError as e:
            print(f"Exception at process message, Error = {str(e)}")
            return None

    def processMessage(self, message):
        """
        Process a single Kafka message.
        :param message: The raw Kafka message object
        """
        try:
            # Deserialize the message value
            data = self.forgiving_json_deserializer(message.value())
            if data:
                print(f"consumer data= {data}")
                topic = message.topic()
                # Dispatch to the specific consumer based on the topic
                return ConsumerEventFactory.getConsumerProcessor(topic, data)

        except Exception as e:
            print(f"Exception at process message, Error = {str(e)}")
            print(f"traceback at process message: {traceback.format_exc()}")


class ConsumerEventFactory:
    """
    Dispatcher class to instantiate the correct consumer.
    """
    @staticmethod
    def getConsumerProcessor(topic, data):
        # Look up the consumer class in the event_handlers map
        eventHandlerclass = event_handlers[topic]
        # Instantiate and call consume()
        return eventHandlerclass().consume(data)
