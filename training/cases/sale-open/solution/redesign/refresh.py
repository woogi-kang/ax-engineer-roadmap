"""인기 목록을 5초마다 새로 집계해 Redis에 저장해요. 서버와 다른 터미널에서 실행해요."""

import time

from cache import save
from db import pool
from popular import count_popular

with pool:
    while True:
        save("popular:ready", count_popular(), 600)
        print(time.strftime("%H:%M:%S"), "인기 목록을 저장했어요")
        time.sleep(5)
