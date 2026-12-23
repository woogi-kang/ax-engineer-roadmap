"""이 강의의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 부르지 않아요. 친 명령이 맞으면 tools/out에 담은 실제 출력을 보여 주는 재생형 칸이에요."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = "qwen3:4b-instruct-2507-q4_K_M"
P1, P2, P3, P5 = "1. 들어가기", "2. 가게용 이름 만들기", "3. 주소로 묻기", "5. 오류와 함정"
CREATE = "ollama create cafe-guide -f Modelfile"
TUE = "ollama run cafe-guide '화요일에 가도 되나요?'"
ASK = "curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json"
SAME = "실제 모델은 칠 때마다 답이 조금 달라질 수 있어요. 여기서는 수업에서 받은 답을 보여 줘요."
CELLS = [
    ("a1", 3, P1, "가게를 모르는 모델에게 물어요", [(f"ollama run {M} '월요일에 가도 되나요?'", "183-01")], SAME),
    ("b1", 7, P2, "이름을 만들고 목록에서 찾아요", [(CREATE, "183-02"), ("ollama ls", "183-05")], "만들기 출력은 마지막 세 줄, 목록은 이 강의에서 쓰는 두 이름만 옮겼어요."),
    ("b2", 8, P2, "만든 이름에 두 가지를 물어요", [("ollama run cafe-guide '월요일에 가도 되나요?'", "183-03"), ("ollama run cafe-guide '주차할 수 있나요?'", "183-12")], SAME),
    ("b3", 9, P2, "이름에 묶인 설정과 글을 봐요", [("ollama show cafe-guide", "183-04")], None),
    ("c1", 11, P3, "ask.json을 주소로 보내요", [(ASK + " | uv run python -m json.tool --no-ensure-ascii", "183-06")], "id와 created는 요청할 때마다 달라요."),
    ("d1", 17, P5, "고친 Modelfile을 다시 만들기 전과 후를 견줘요", [(TUE, "183-14"), (CREATE, "183-02x"), (TUE, "183-15")], "Modelfile의 쉬는 날을 화요일로 고쳐 저장한 상태예요. 만들기 출력은 마지막 줄만 옮겼어요."),
    ("d2", 18, P5, "켜지 않은 1234번 포트로 물어요", [("curl -sS http://localhost:1234/v1/models", "183-08")], None),
]


def out(key):
    if key == "183-02x":
        return ["success"]
    return (HERE / "out" / f"{key}.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")


cells = []
for cid, page, part, title, steps, diff in CELLS:
    cell = {"id": cid, "page": page, "title": title, "part": part, "steps": [{"cmd": cmd, "out": out(o)} for cmd, o in steps]}
    if diff:
        cell["diff"] = diff
    cells.append(cell)
doc = {"v": 1, "kind": "replay", "source": "tools/gen_responses.py로 Ollama 0.40.25에서 실제로 받은 출력(2026-12-23)", "cells": cells}
(HERE.parent / "practice.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(cells), "칸")
