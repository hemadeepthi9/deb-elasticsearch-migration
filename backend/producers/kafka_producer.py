import json

from confluent_kafka import Producer
from retry.api import retry


class KafkaRequest:
    """
    - A wrapper class for sending data to Kafka.
    - This class provides methods for transforming, validating, and pushing data to a Kafka topic.
    """

    MAX_ATTEMPT = 3
    MULTIPLIER = 1000
    TIMEOUT = 3

    def __init__(self, kafka_producer_config):
        """Initialize a new instance of KafkaRequest."""
        self._kafka_client = None
        self.KAFKA_PRODUCER_CONFIG = kafka_producer_config

    def transform_for_kafka(self, data):
        """Override this method to set behaviour"""
        return data

    def validate_data(self, data):
        """Override this method to set validation logic"""
        return data

    def get_kafka_client(self):
        """Get a Kafka producer client."""
        if not self._kafka_client:
            self._kafka_client = Producer(self.KAFKA_PRODUCER_CONFIG)
        return self._kafka_client

    @staticmethod
    def kafka_callback(err, msg, key):
        """
        Handle the result of a Kafka push.
        Args:
            err: The error, if any.
            msg: The message that was sent.
            key: The key used to send the message.
        """
        if err:
            print(
                f"Kafka_push_failed_for_key__{key} error__{err} message__{msg.value()}"
            )
            raise err
        else:
            print(f"Kafka_push_succeeded_for_key__{key} message_{msg.value()}")

    @retry(tries=MAX_ATTEMPT, backoff=MULTIPLIER)
    def write_data_to_kafka(self, key, data, kafka_topic, flush=True):
        """
        Write data to a Kafka topic.
        Args:
            key: The key to use when sending the data.
            data: The data to send.
            kafka_topic: The Kafka topic to send the data to.
        """
        print(f"sending {data} to kafka topic {kafka_topic}, key = {key}")
        self.get_kafka_client().produce(
            kafka_topic,
            json.dumps(data).encode("utf-8"),
            key,
            callback=lambda err, msg: self.kafka_callback(err, msg, key),
        )
        if flush == True:
            self.get_kafka_client().flush(timeout=self.TIMEOUT)

    def push_to_kafka(self, key, data, kafka_topic, flush=True):
        """
        - perform any validation is needed
        - write to kafka
        """
        try:
            print("Push to kafka {}, {}, {}".format(key, data, kafka_topic))
            # will see if we have to validate the data before pushing it to kafka
            print("Validated data in Push to kafka {}".format(data))
            self.write_data_to_kafka(key, data, kafka_topic, flush=flush)
        except Exception as e:
            print(f"Exception at push data to kafka, Error = {str(e)}")
            raise Exception(message=f"Write data to kafka failed, Error = {e}")

    def flush(self):
        if self.get_kafka_client():
            self.get_kafka_client().flush(timeout=self.TIMEOUT)
