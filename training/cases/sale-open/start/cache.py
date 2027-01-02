import json

import redis

store = redis.Redis(host="127.0.0.1", port=6380, decode_responses=True)


def load(key):
    saved = store.get(key)
    return None if saved is None else json.loads(saved)


def save(key, value, seconds):
    store.set(key, json.dumps(value), ex=seconds)
