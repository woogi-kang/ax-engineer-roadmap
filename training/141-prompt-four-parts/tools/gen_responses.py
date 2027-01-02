"""141강 README에 싣는 모델의 답을 실제로 실행해서 받아요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/141-NN.txt에만 저장해요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


done = subprocess.run([sys.executable, "reviews.py"], capture_output=True, text=True, cwd=SRC)
full = (done.stdout + done.stderr).strip()

# 0번 답은 리뷰마다 아주 길어서 README에는 첫 리뷰 하나만 싣고, 1번과 2번은 그대로 실어요.
v0, rest = full.split("===== 프롬프트 1번 =====")
first_v0 = v0.split("\n\n리뷰: ")[0]
save("141-01", first_v0 + "\n\n(나머지 리뷰 4개에도 이렇게 긴 답이 이어져요)\n\n===== 프롬프트 1번 =====" + rest)

# 같은 실행 결과에서 리뷰마다 '분류:' 줄을 뽑아 비교표를 만들어요.
sys.path.insert(0, str(SRC))
from reviews import REVIEWS  # noqa: E402

table = {}
version = ""
review = ""
for line in full.splitlines():
    if line.startswith("===== 프롬프트"):
        version = line.split()[2]
    elif line.startswith("리뷰: "):
        review = line[4:]
    elif line.startswith("분류:") and version and review:
        table.setdefault(review, {})[version] = line[3:].strip()

rows = ["| 리뷰 | 0번 | 1번 | 2번 |", "| --- | --- | --- | --- |"]
for r in REVIEWS:
    got = table.get(r, {})
    rows.append(f"| {r} | {got.get('0번', '(분류 줄 없음)')} | {got.get('1번', '(분류 줄 없음)')} | {got.get('2번', '(분류 줄 없음)')} |")
save("141-02", "\n".join(rows))
