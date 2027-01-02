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


if __name__ == "__main__":
    key = str(uuid.uuid4())
    print("키:", key)
    print(post_order(key, {"productId": 1, "qty": 2}))
