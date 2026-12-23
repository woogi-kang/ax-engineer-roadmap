"""186강의 출력을 실제로 받아요. 186-09와 186-10은 186-01~03을 두 번 더 돌린 기록이에요(2026-12-23). 결과는 tools/out/186-NN.txt와 src/result-*.json에 담겨요. 실행: python3 tools/gen_responses.py [번호 …]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from ollama_capture import Capture  # noqa: E402

c = Capture(__file__)
ONLY = sys.argv[1:]
SRC = str(c.here.parent / "src")
UV = "uv run --no-project --python 3.13 --with ollama==0.6.5 python "
JOBS = [
    ("186-01", UV + "compare.py qwen3:4b-instruct-2507-q4_K_M"),
    ("186-02", UV + "compare.py qwen3.5:2b"),
    ("186-03", UV + "compare.py qwen3.5:0.8b"),
    ("186-04", UV + "diff.py result-qwen3-4b-instruct-2507-q4_K_M.json result-qwen3.5-2b.json"),
    ("186-05", UV + "diff.py result-qwen3.5-2b.json result-qwen3.5-0.8b.json"),
    ("186-06", UV + "diff.py result-qwen3-4b-instruct-2507-q4_K_M.json result-qwen3.5-0.8b.json"),
    ("186-07", UV + "fair.py qwen3.5:2b"),
    ("186-08", UV + "fair.py qwen3:4b-instruct-2507-q4_K_M"),
    ("186-11", "python3 coin.py"),
]
for case_id, cmd in JOBS:
    if not ONLY or case_id in ONLY:
        c.sh(case_id, cmd, cwd=SRC, timeout=900)  # 문의 40개라 느린 컴퓨터에서는 몇 분 걸려요
