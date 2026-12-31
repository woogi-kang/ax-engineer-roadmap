"""고객 역할이에요. 상품 목록을 보고 주문하는 요청을 1초에 네 번 보내요."""
import json
import random
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

SHOP = "http://app:8000"
HEADERS = {"content-type": "application/json"}


def send(path, body=None):
    data = json.dumps(body).encode() if body else None
    request = Request(SHOP + path, data, HEADERS)
    try:
        urlopen(request, timeout=10).read()
    except OSError:
        pass


with ThreadPoolExecutor(40) as customers:
    while True:
        customers.submit(send, "/products")
        customers.submit(send, "/orders", {"product_id": random.randint(1, 4), "qty": 1})
        time.sleep(0.5)
