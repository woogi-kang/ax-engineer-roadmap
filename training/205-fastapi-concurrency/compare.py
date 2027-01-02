"""같은 계산을 세 가지 방법으로 하고 걸린 시간을 재요."""

import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

from sales import ORDER_COUNTS, total_sales


def one_by_one(counts):
    return list(map(total_sales, counts))


def with_threads(counts):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(total_sales, counts))


def with_processes(counts):
    with ProcessPoolExecutor(max_workers=4) as pool:
        return list(pool.map(total_sales, counts))


def measure(name, work, counts):
    start = time.perf_counter()
    work(counts)
    print(f"{name} {time.perf_counter() - start:.3f}초")


if __name__ == "__main__":
    counts = [int(sys.argv[1])] * 4 if len(sys.argv) > 1 else ORDER_COUNTS
    measure("차례로      ", one_by_one, counts)
    measure("스레드 4개  ", with_threads, counts)
    measure("프로세스 4개", with_processes, counts)
