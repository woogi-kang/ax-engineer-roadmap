from redis import Redis

from settings import settings

store = Redis.from_url(settings.redis_url, decode_responses=True)
WAITING = "jobs:waiting"
WORKING = "jobs:working"
ONE_DAY = 60 * 60 * 24


def add_job(kind, target=""):
    job_id = store.incr("jobs:last")
    job = {"id": job_id, "kind": kind, "target": target, "status": "기다리는 중"}
    store.hset(f"job:{job_id}", mapping=job)
    store.expire(f"job:{job_id}", ONE_DAY)
    store.lpush(WAITING, job_id)
    return job


def find_job(job_id):
    return store.hgetall(f"job:{job_id}")
