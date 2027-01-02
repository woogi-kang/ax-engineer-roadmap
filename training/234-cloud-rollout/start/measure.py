"""nginx 기록에서 안정 버전과 새 버전의 결과를 나눠 세요. 사용법: uv run measure.py [최근 몇 건]"""

import subprocess
import sys
from math import ceil


def read_log():
    """nginx가 요청마다 남긴 줄을 (받은 쪽, 상태 코드, 걸린 초)로 바꿔요."""
    command = ["docker", "compose", "logs", "--no-log-prefix", "--no-color", "door"]
    text = subprocess.run(command, capture_output=True, encoding="utf-8", check=True).stdout
    rows = [line.split() for line in text.splitlines()]
    return [(r[0], int(r[1]), float(r[2])) for r in rows if len(r) > 3 and r[0] in ("stable", "canary")]


def summarize(rows, target):
    """요청 수, 5xx 오류 수, 오류율(%), p95(밀리초)를 구해요."""
    mine = [row for row in rows if row[0] == target]
    if not mine:
        return {"count": 0, "errors": 0, "error_rate": 0.0, "p95_ms": 0}
    errors = sum(status >= 500 for _, status, _ in mine)
    times = sorted(seconds for _, _, seconds in mine)
    p95 = times[ceil(len(times) * 0.95) - 1]
    return {"count": len(mine), "errors": errors, "error_rate": 100 * errors / len(mine), "p95_ms": round(p95 * 1000)}


def show(rows):
    for target in ("stable", "canary"):
        s = summarize(rows, target)
        print(f"{target} 요청 {s['count']:>5}건  오류 {s['errors']:>3}건  오류율 {s['error_rate']:>5.1f}%  p95 {s['p95_ms']}ms")


if __name__ == "__main__":
    recent = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    show(read_log()[-recent:])
