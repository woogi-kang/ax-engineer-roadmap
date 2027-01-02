"""같은 주소를 50번 열어 보고 가운데 시간을 알려 줘요. 쓰기: uv run measure.py http://localhost:8000/board"""

import statistics
import sys
import time

import httpx2

times = []
with httpx2.Client(timeout=10) as client:
    for _ in range(50):
        start = time.perf_counter()
        client.get(sys.argv[1]).raise_for_status()
        times.append((time.perf_counter() - start) * 1000)
print(f"가운데 시간 {statistics.median(times):.1f}ms")
