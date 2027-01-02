"""서버처럼 켜 두고 2초마다 고객 열 명의 버전을 다시 골라요. 모델은 호출하지 않아요. Ctrl+C로 꺼요."""

import time

from canary import load_percent, pick_version
from config import CANARY_PROMPT

while True:
    versions = [pick_version(f"C-{number:03d}") for number in range(1, 11)]
    print(f"비율 {load_percent()}%, {CANARY_PROMPT}를 받는 고객 {versions.count(CANARY_PROMPT)}명")
    time.sleep(2)
