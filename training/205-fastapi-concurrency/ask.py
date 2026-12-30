"""고객 여러 명이 동시에 요청을 보내는 흉내를 내고, 답이 온 시각을 재요. 코드는 읽지 않아도 돼요.

쓰기: uv run ask.py 3 /delivery-fees            고객 3명이 동시에
      uv run ask.py 3 /delivery-fees /products     0.1초 뒤에 다른 고객이 /products도 물어요
로그인이 필요한 주소는 앞에 토큰을 붙여요: TOKEN=$BOSS uv run ask.py 1 /reports/sales
"""

import os
import sys
import threading
import time
import urllib.error
import urllib.request

SERVER = "http://127.0.0.1:8000"
count, path = int(sys.argv[1]), sys.argv[2]
other = sys.argv[3] if len(sys.argv) > 3 else None
headers = {"Authorization": "Bearer " + os.environ["TOKEN"]} if os.environ.get("TOKEN") else {}
answers = []


def ask(name, url):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(SERVER + url, headers=headers), timeout=60) as res:
            res.read()
            status = res.status
    except urllib.error.HTTPError as error:
        status = error.code
    except OSError:
        status = "연결 안 됨"
    answers.append((name, status, time.perf_counter() - start))


customers = [threading.Thread(target=ask, args=(path, path)) for _ in range(count)]
for customer in customers:
    customer.start()
if other:
    time.sleep(0.1)
    customers.append(threading.Thread(target=ask, args=(other, other)))
    customers[-1].start()
for customer in customers:
    customer.join()

mine = [a for a in answers if a[0] == path]
if count > 10:
    print(f"가장 빠른 답  {mine[0][1]}  {mine[0][2]:.1f}초")
    print(f"가장 늦은 답  {mine[-1][1]}  {mine[-1][2]:.1f}초")
else:
    for number, (_, status, seconds) in enumerate(mine, 1):
        print(f"{number}번째 답  {status}  {seconds:.1f}초")
for name, status, seconds in answers:
    if name == other and other != path:
        print(f"{name}  {status}  {seconds:.2f}초")
