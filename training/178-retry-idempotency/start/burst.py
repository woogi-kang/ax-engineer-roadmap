"""같은 키로 같은 주문을 10번 동시에 보내요. 이 파일은 읽거나 고치지 않아도 돼요."""

import json
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:8000/orders"
BODY = json.dumps({"productId": 3, "qty": 1}).encode("utf-8")
HEADERS = {"Content-Type": "application/json", "Idempotency-Key": '"burst-1"'}


def one(_):
    try:
        with urlopen(Request(URL, BODY, HEADERS), timeout=10) as res:
            return res.status, json.load(res).get("id")
    except HTTPError as e:
        return e.code, None


with ThreadPoolExecutor(10) as pool:
    answers = list(pool.map(one, range(10)))
for status in sorted({a[0] for a in answers}):
    ids = [a[1] for a in answers if a[0] == status]
    print(f"{status} 답 {len(ids)}번, 주문 번호 {sorted({i for i in ids if i})}")
