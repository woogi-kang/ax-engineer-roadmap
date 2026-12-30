"""상품 목록을 여러 번 열고, 그동안 데이터베이스에 몇 번 접속했는지 세요. 코드는 읽지 않아도 돼요.

쓰기: uv run count.py 100
"""

import sys
import time
import urllib.request

import psycopg

from settings import settings

times = int(sys.argv[1])
SESSIONS = "SELECT sessions FROM pg_stat_database WHERE datname = current_database()"

with psycopg.connect(settings.dsn, autocommit=True) as conn:
    time.sleep(1.5)
    before = conn.execute(SESSIONS).fetchone()[0]
    start = time.perf_counter()
    for _ in range(times):
        urllib.request.urlopen("http://127.0.0.1:8000/products").read()
    seconds = time.perf_counter() - start
    time.sleep(1.5)
    after = conn.execute(SESSIONS).fetchone()[0]

print(f"상품 목록 {times}번  {seconds:.2f}초")
print(f"데이터베이스 접속 {after - before}번")
