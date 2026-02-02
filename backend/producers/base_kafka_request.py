from backend import settings

from .kafka_producer import KafkaRequest


class BaseKafkaRequest(KafkaRequest):
    def __init__(self):
        self.kafka_producer_config = {
            "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
            "api.version.request": True,
            "acks": "all",
        }
        super().__init__(self.kafka_producer_config)

    def process_payload(self, data, topic):
        """
        form event payload and push into kafka
        """
        try:
            payload = {}
            key = ""
            self.push_to_kafka(key, payload, topic)
        except Exception as e:
            print("ERROR_PROCESS_PAYLOAD_EVENT_err={}".format(e))
