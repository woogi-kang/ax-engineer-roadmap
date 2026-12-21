"""174강 슬라이드에만 쓰는 출력을 실제로 받아요(README 응답 칸과 따로). 모델에 묻지는 않아요.

이 폴더에서 실행해요.

    uv run tools/gen_slides_extra.py

174-07: ollama list (설치된 모델과 ID). 슬라이드에는 수업 모델 줄만 옮겨요.
174-08: 손님 C-001~C-010의 zlib.crc32(...) % 100 칸 번호와, CANARY_PERCENT 50일 때 받는 판이에요(canary.py의 pick_version과 같은 셈).
결과는 tools/out/174-07.txt, 174-08.txt에만 저장해요. README 응답 칸(174-01~06)은 건드리지 않아요.
"""

import subprocess
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"

done = subprocess.run(["ollama", "list"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
(OUT / "174-07.txt").write_text(done.stdout.rstrip() + "\n", encoding="utf-8")
print(done.stdout.rstrip())

lines = []
for number in range(1, 11):
    customer_id = f"C-{number:03d}"
    bucket = zlib.crc32(customer_id.encode()) % 100
    lines.append(f"{customer_id}  칸 {bucket:>2}  {'v2' if bucket < 50 else 'v1'}")
(OUT / "174-08.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
