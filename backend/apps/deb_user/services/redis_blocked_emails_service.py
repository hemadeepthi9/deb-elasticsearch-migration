from django.core.cache import cache

REDIS_KEY = "deb:blocked:emails"


def add_email_to_redis(email: str):
    redis_client = cache.client.get_client()

    # Get connection details
    connection_info = redis_client.connection_pool.connection_kwargs
    host = connection_info.get("host")
    port = connection_info.get("port")
    db = connection_info.get("db")

    # Add to Redis
    redis_client.sadd(REDIS_KEY, email.lower())

    # Debug print
    print(
        f"Email '{email.lower()}' added to Redis at "
        f"{host}:{port}, DB={db}, KEY='{REDIS_KEY}'"
    )

def remove_email_from_redis(email: str):
    redis_client = cache.client.get_client()
    redis_client.srem(REDIS_KEY, email.lower())


def is_email_blocked(email: str) -> bool:
    redis_client = cache.client.get_client()
    return redis_client.sismember(REDIS_KEY, email.lower())
