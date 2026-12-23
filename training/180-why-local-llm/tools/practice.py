"""이 강의의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 부르지 않아요. 친 명령이 맞으면 tools/out에 담은 실제 출력을 보여 주는 재생형 칸이에요."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = "qwen3:4b-instruct-2507-q4_K_M"
ASK = f'ollama run {M} "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."'
P2, P3, P5 = "2. 설치하고 묻기", "3. 인터넷 없이 묻기", "5. 오류와 함정"
CELLS = [
    ("a1", 6, P2, "설치한 버전을 확인해요", [("ollama --version", "180-01")], None),
    ("a2", 7, P2, "모델을 받아요", [(f"ollama pull {M}", "180-02")], "이미 받은 컴퓨터에서 다시 친 결과예요. 처음 받을 때는 진행 막대가 먼저 나와요."),
    ("a3", 8, P2, "안내문을 부탁해요", [(ASK, "180-03")], "실제 모델은 칠 때마다 다른 문장을 써요. 여기서는 수업에서 받은 답을 보여 줘요."),
    ("a4", 9, P2, "디스크와 메모리를 차례로 봐요", [("ollama ls", "180-04"), ("ollama ps", "180-05")], None),
    ("b1", 10, P3, "끊긴 것을 확인하고 다시 물어요", [("curl -sS -m 5 -I https://ollama.com", "180-06"), (ASK, "180-07")], "바깥 연결을 막은 서버에서 받은 출력이에요."),
    ("b2", 11, P3, "인터넷 없이 새 모델을 받아 봐요", [("ollama pull qwen3:0.6b", "180-08")], None),
    ("c1", 18, P5, "틀린 이름으로 부르면 어떤 오류가 날까요", [("ollama run qwen3:4c 안녕", "180-12"), ("ollama ls", "180-04")], None),
]
cells = []
for cid, page, part, title, steps, diff in CELLS:
    cell = {"id": cid, "page": page, "title": title, "part": part,
            "steps": [{"cmd": cmd, "out": (HERE / "out" / f"{o}.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")} for cmd, o in steps]}
    if diff:
        cell["diff"] = diff
    cells.append(cell)
doc = {"v": 1, "kind": "replay", "source": "tools/gen_responses.py로 Ollama 0.40.25에서 실제로 받은 출력(2026-12-23)", "cells": cells}
(HERE.parent / "practice.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(cells), "칸")
