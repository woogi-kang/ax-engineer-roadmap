import sys

import jobs
from db import pool
from receipt import send_receipt
from sales import ORDER_COUNTS, total_sales
from shrink import shrink

ONE_DAY = 60 * 60 * 24


def run(job):
    if job["kind"] == "receipt":
        return send_receipt(int(job["target"]))
    if job["kind"] == "photo":
        return shrink(int(job["target"]))
    return str([total_sales(count) for count in ORDER_COUNTS])


def work_once(mine=jobs.WORKING):
    job_id = jobs.store.blmove(jobs.WAITING, mine, 1, "RIGHT", "LEFT")
    if job_id is None:
        return
    name = f"job:{job_id}"
    jobs.store.hset(name, "status", "하는 중")
    try:
        done = {"status": "끝", "result": run(jobs.find_job(job_id))}
    except Exception as error:
        done = {"status": "실패", "result": str(error)}
    jobs.store.hset(name, mapping=done)
    jobs.store.expire(name, ONE_DAY)
    jobs.store.lrem(mine, 1, job_id)
    print(f"{job_id}번 작업 {done['status']}: {done['result']}", flush=True)


def bring_back(mine=jobs.WORKING):
    while jobs.store.lmove(mine, jobs.WAITING, "RIGHT", "RIGHT"):
        print("하다 만 작업을 대기 큐에 다시 넣었어요", flush=True)


if __name__ == "__main__":
    mine = f"{jobs.WORKING}:{sys.argv[1]}" if len(sys.argv) > 1 else jobs.WORKING
    bring_back(mine)
    print("작업을 기다려요", flush=True)
    try:
        with pool:
            while True:
                work_once(mine)
    except KeyboardInterrupt:
        pass
