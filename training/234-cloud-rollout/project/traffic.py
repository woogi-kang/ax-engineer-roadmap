"""고객 대신 요청을 보내요. 사용법: uv run traffic.py [초당 요청 수] [몇 초]"""

import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = "http://localhost:18200"


def send(kind):
    """상품 목록을 조회하거나 상품 하나를 주문하고 상태 코드를 반환해요. 연결이 안 되면 0이에요."""
    if kind == "주문":
        order = {"product_id": random.randint(1, 4), "qty": 1}
        request = Request(URL + "/orders", json.dumps(order).encode(), {"Content-Type": "application/json"})
    else:
        request = Request(URL + "/products")
    try:
        with urlopen(request, timeout=10) as response:
            return kind, response.status
    except HTTPError as error:
        return kind, error.code
    except (URLError, OSError):
        return kind, 0


def main(rate, seconds):
    jobs, start = [], time.monotonic()
    with ThreadPoolExecutor(20) as workers:
        for i in range(rate * seconds):
            time.sleep(max(0, start + i / rate - time.monotonic()))
            jobs.append(workers.submit(send, "주문" if i % 2 else "목록"))
    results = [job.result() for job in jobs]
    for kind in ("목록", "주문"):
        codes = [code for name, code in results if name == kind]
        failed = sum(code == 0 or code >= 500 for code in codes)
        print(f"{kind} {len(codes)}건 가운데 실패 {failed}건")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:] or (50, 60)))
