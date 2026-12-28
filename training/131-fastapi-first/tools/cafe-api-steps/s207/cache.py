import json

import redis

from settings import settings

store = redis.Redis.from_url(
    settings.redis_url, decode_responses=True, socket_timeout=1, retry=None
)


def load(key):
    try:
        saved = store.get(key)
    except redis.RedisError:
        return None
    return None if saved is None else json.loads(saved)


def save(key, value, seconds):
    try:
        store.set(key, json.dumps(value), ex=seconds)
    except redis.RedisError:
        pass


def forget(key):
    try:
        store.delete(key)
    except redis.RedisError:
        pass


def count_up(key, seconds):
    try:
        with store.pipeline() as pipe:
            pipe.incr(key)
            pipe.expire(key, seconds, nx=True)
            return pipe.execute()[0]
    except redis.RedisError:
        return 0
