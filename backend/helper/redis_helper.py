# Common Function
import pickle

import redis

from backend import settings
from backend.helper.common_helper import Singleton


class RedisCachingService(metaclass=Singleton):
    def __init__(self, *args, **kwargs):
        self.cache_key_prefix = kwargs.get("cache_key_prefix")
        self.cache_key_suffix = kwargs.get("cache_key_suffix")
        self.cache_db = kwargs.get("cache_db")
        self.cache_host = kwargs.get("cache_host")
        r = redis.from_url(f"redis://{self.cache_host}:6379/{self.cache_db}")
        self.redis_client = r

    def _get_key(self, key):
        cache_key_full = f"{key}"
        if self.cache_key_prefix:
            cache_key_full = f"{self.cache_key_prefix}_{key}"

        if self.cache_key_suffix:
            cache_key_full = (
                f"{self.cache_key_prefix}_{key}_{self.cache_key_suffix}"
            )

        return cache_key_full

    def _get_object_from_redis_by_key(self, key, **kwargs):
        cache_key_full = f"{key}"
        if self.cache_key_prefix:
            cache_key_full = f"{self.cache_key_prefix}_{key}"

        if self.cache_key_suffix:
            cache_key_full = (
                f"{self.cache_key_prefix}_{key}_{self.cache_key_suffix}"
            )

        data = self.redis_client.get(cache_key_full)
        if data is not None:
            try:
                data = pickle.loads(data)
            except Exception as e:
                print(f"JSON Decode Error:{e}")
        return data

    def _create_or_update_object_from_redis_by_key(self, key, data, cache_timeout=settings.MAX_CACHE_TIMEOUT):
        cache_key_full = f"{key}"
        if self.cache_key_prefix:
            cache_key_full = f"{self.cache_key_prefix}_{key}"

        if self.cache_key_suffix:
            cache_key_full = (
                f"{self.cache_key_prefix}_{key}_{self.cache_key_suffix}"
            )
        print(cache_key_full)
        if data is not None:
            try:
                data = pickle.dumps(data)
            except Exception as e:
                print(f"JSON Decode Error:{e}")
        self.redis_client.set(cache_key_full, data, cache_timeout)
        return True

    def _delete_object_from_redis_by_key(self, key, **kwargs):
        cache_key_full = f"{key}"
        if self.cache_key_prefix:
            cache_key_full = f"{self.cache_key_prefix}_{key}"

        if self.cache_key_suffix:
            cache_key_full = (
                f"{self.cache_key_prefix}_{key}_{self.cache_key_suffix}"
            )

        if "*" in cache_key_full:
            print(" delete with * pattern ", cache_key_full)
            matching_keys = self.redis_client.keys(cache_key_full)
            if matching_keys:
                print("redis key to delete {}".format(matching_keys))
                self.redis_client.delete(*matching_keys)
        else:
            print("redis key to delete {}".format(cache_key_full))
            self.redis_client.delete(cache_key_full)
        return True

    def _get_many_objects_from_redis_by_keys(self, keys):
        full_keys = [self._get_key(k) for k in keys]
        raw_values = self.redis_client.mget(full_keys)

        results = {}
        for key, raw in zip(keys, raw_values):
            if raw is not None:
                try:
                    results[key] = pickle.loads(raw)
                except Exception as e:
                    print(f"Pickle Decode Error:{e}")
                    results[key] = None
            else:
                results[key] = None
        return results

    def create_or_update_many_objects_from_redis_by_keys(self, data_dict, with_ttl=True):
        """
        data_dict = {
            "key1": value1,
            "key2": value2
        }
        with_ttl=True => use pipeline + SETEX (each key with expiry)
        with_ttl=False => use MSET (no expiry)
        """
        if with_ttl:
            pipe = self.redis_client.pipeline()
            for key, val in data_dict.items():
                cache_key_full = self._get_key(key)
                try:
                    val = pickle.dumps(val)
                except Exception as e:
                    print(f"Pickle Encode Error:{e}")
                pipe.setex(cache_key_full, settings.MAX_CACHE_TIMEOUT, val)
            pipe.execute()
        else:
            to_store = {}
            for key, val in data_dict.items():
                cache_key_full = self._get_key(key)
                try:
                    val = pickle.dumps(val)
                except Exception as e:
                    print(f"Pickle Encode Error:{e}")
                to_store[cache_key_full] = val

            # Fast batch set (but no expiry)
            self.redis_client.mset(to_store)

        return True


    def _delete_many_objects_from_redis_by_keys(self, keys):
        full_keys = [self._get_key(k) for k in keys]
        if full_keys:
            self.redis_client.delete(*full_keys)
        return True


