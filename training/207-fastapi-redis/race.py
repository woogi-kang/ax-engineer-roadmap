"""관리자가 스프링노트 가격을 여러 번 바꾸는 동안 고객 셋이 상품 목록을 계속 열어요. 코드는 읽지 않아도 돼요.

쓰기: TOKEN=$BOSS uv run race.py 5
가격을 바꾼 다음 상품 목록을 다시 열어서 옛 가격이 나오면 세요. 끝나면 4500원으로 돌려놔요.
"""

import json
import os
import sys
import threading
import urllib.request

URL = "http://127.0.0.1:8000/products"
HEADERS = {"Authorization": "Bearer " + os.environ["TOKEN"], "Content-Type": "application/json"}


def read_price():
    return json.loads(urllib.request.urlopen(URL).read())[0]["price"]


def change_price(price):
    body = json.dumps({"name": "스프링노트", "price": price}).encode()
    urllib.request.urlopen(urllib.request.Request(URL + "/1", body, HEADERS, method="PUT")).read()


def keep_reading(stop):
    while not stop.is_set():
        read_price()


times = int(sys.argv[1])
old = 0
for number in range(times):
    stop = threading.Event()
    customers = [threading.Thread(target=keep_reading, args=(stop,)) for _ in range(3)]
    for customer in customers:
        customer.start()
    change_price(4600 + number)
    stop.set()
    for customer in customers:
        customer.join()
    if read_price() != 4600 + number:
        old += 1
change_price(4500)
print(f"가격을 바꾼 횟수  {times}번")
print(f"옛 가격이 남은 횟수  {old}번")
