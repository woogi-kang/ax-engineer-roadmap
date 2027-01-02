"""고객 20명이 같은 순간에 503을 받았을 때, 다시 보내는 요청이 언제 몰리는지 계산해요(슬라이드 그림).

    python3 tools/jitter.py

send_order.py와 같은 규칙이에요. 한도는 1초, 2초, 4초로 늘고, 무작위로 기다릴 때는 0초부터 한도 사이에서 값을 골라요.
서버가 응답하는 시간은 0초로 계산했어요. 무작위 결과는 계산할 때마다 달라서, 2,000번 계산해 가운데 값을 구하고
그 값이 나온 첫 번째 시드의 그림을 써요. 다시 실행해도 같은 그림이 나와요.
"""
import json
import pathlib
import random
import statistics

PEOPLE, LIMITS, BIN = 20, (1, 2, 4), 0.25


def times(pick):
    """한 사람이 다시 보내는 세 시각이에요."""
    now, out = 0.0, []
    for limit in LIMITS:
        now += pick(limit)
        out.append(round(now, 3))
    return out


def busiest(people):
    """0.25초 칸으로 나눴을 때 가장 붐비는 칸의 요청 수예요."""
    count = {}
    for t in [t for one in people for t in one]:
        count[int(t / BIN)] = count.get(int(t / BIN), 0) + 1
    return max(count.values())


same = [times(lambda limit: limit) for _ in range(PEOPLE)]


def shaken(seed):
    random.seed(seed)
    return [times(lambda limit: random.uniform(0, limit)) for _ in range(PEOPLE)]


runs = [busiest(shaken(seed)) for seed in range(2000)]
middle = int(statistics.median(runs))
picked = shaken(runs.index(middle))
data = {"bin": BIN, "same": {"times": same, "busiest": busiest(same)}, "shaken": {"times": picked, "busiest": middle}}
out = pathlib.Path(__file__).resolve().parent / "out" / "jitter.json"
out.write_text(json.dumps(data) + "\n", encoding="utf-8")
print("그대로", data["same"]["busiest"], "흔들면 가운데 값", middle, "가장 적게", min(runs), "가장 많게", max(runs))
