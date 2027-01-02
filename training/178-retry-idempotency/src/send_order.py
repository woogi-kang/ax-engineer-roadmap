import json
import random
import time
import uuid
from urllib.error import HTTPError
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:8000/orders"


def post_order(key, order):
    """주문을 한 번 보내고 (상태 코드, 응답 본문)을 반환해요. 응답이 없으면 상태 코드 자리에 None을 넣어요."""
    req = Request(
        URL,
        data=json.dumps(order).encode("utf-8"),
        headers={"Content-Type": "application/json", "Idempotency-Key": f'"{key}"'},
        method="POST",
    )
    try:
        with urlopen(req, timeout=1) as res:
            return res.status, res.read().decode("utf-8").strip()
    except HTTPError as e:
        return e.code, e.read().decode("utf-8").strip()
    except OSError as e:
        return None, f"답을 못 받았어요: {e}"


def worth_retry(status):
    """다시 보내 볼 만한 결과면 True를 반환해요."""
    return status is None or status >= 500 or status in (408, 429)


def send(key, order, tries=4):
    """성공할 때까지 다시 보내고 (상태 코드, 응답 본문, 보낸 횟수)를 반환해요. tries번까지만 보내요."""
    wait = 1
    for n in range(1, tries + 1):
        status, text = post_order(key, order)
        print(f"  {n}번째: {status} {text}")
        if n == tries or not worth_retry(status):
            return status, text, n
        pause = random.uniform(0, wait)
        print(f"  {pause:.1f}초 기다려요 (길어야 {wait}초)")
        time.sleep(pause)
        wait = wait * 2


if __name__ == "__main__":
    key = str(uuid.uuid4())
    print("키:", key)
    send(key, {"productId": 1, "qty": 2})
