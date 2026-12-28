import json

import redis

from logs import log
from settings import settings

store = redis.Redis.from_url(
    settings.redis_url, decode_responses=True, socket_timeout=1, retry=None
)


def load(key):
    try:
        saved = store.get(key)
    except redis.RedisError as error:
        log.warning("Redis에서 오류가 났어요 %s", error)
        return None
    return None if saved is None else json.loads(saved)


def save(key, value, seconds):
    try:
        store.set(key, json.dumps(value), ex=seconds)
    except redis.RedisError as error:
        log.warning("Redis에서 오류가 났어요 %s", error)


def forget(key):
    try:
        store.delete(key)
    except redis.RedisError as error:
        log.warning("Redis에서 오류가 났어요 %s", error)


def count_up(key, seconds):
    try:
        with store.pipeline() as pipe:
            pipe.incr(key)
            pipe.expire(key, seconds, nx=True)
            return pipe.execute()[0]
    except redis.RedisError as error:
        log.warning("Redis에서 오류가 났어요 %s", error)
        return 0
