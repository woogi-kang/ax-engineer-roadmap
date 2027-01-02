"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델을 실행하지 않아요. 입력한 명령이 맞으면 tools/out에 저장한 실제 출력을 보여 줘요."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = "qwen3:4b-instruct-2507-q4_K_M"
P1, P2, P3, P5 = "1. 들어가기", "2. 쇼핑몰용 모델 만들기", "3. API로 질문하기", "5. 오류와 틀린 답"
CREATE = "ollama create shop-guide -f Modelfile"
TUE = "ollama run shop-guide '화요일에 가도 되나요?'"
ASK = "curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json"
SAME = "내 컴퓨터에서 실행하면 답이 조금 다르게 나와요. 여기에는 수업에서 받은 답이 나와요."
CELLS = [
    ("a1", 3, P1, "운영 시간을 모르는 모델에 질문하기", [(f"ollama run {M} '월요일에 가도 되나요?'", "183-01")], SAME),
    ("b1", 7, P2, "모델을 만들고 목록에서 확인하기", [(CREATE, "183-02"), ("ollama ls", "183-05")], "create의 출력은 마지막 세 줄만, ls의 목록은 이 강의에서 쓰는 두 모델만 옮겼어요. 두 모델은 2.5GB 파일 하나를 함께 써요."),
    ("b2", 8, P2, "만든 모델에 두 가지 질문하기", [("ollama run shop-guide '월요일에 가도 되나요?'", "183-03"), ("ollama run shop-guide '주차할 수 있나요?'", "183-12")], SAME),
    ("b3", 9, P2, "저장된 설정과 안내 보기", [("ollama show shop-guide", "183-04")], None),
    ("c1", 11, P3, "ask.json을 API로 보내기", [(ASK + " | uv run python -m json.tool --no-ensure-ascii", "183-06")], "답은 content에 있어요. id와 created는 요청할 때마다 다르게 나와요."),
    ("d1", 17, P5, "모델을 다시 만들기 전과 후의 답 비교하기", [(TUE, "183-14"), (CREATE, "183-02x"), (TUE, "183-15")], "Modelfile의 쉬는 날을 화요일로 고치고 저장한 뒤에 시작해요. create의 출력은 마지막 줄만 옮겼어요."),
    ("d2", 18, P5, "서버가 꺼진 1234번 포트로 요청하기", [("curl -sS http://localhost:1234/v1/models", "183-08")], None),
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
doc = {"v": 1, "kind": "replay", "source": "tools/gen_responses.py로 Ollama 0.40.25에서 실제로 받은 출력(2027-01-02)", "cells": cells}
(HERE.parent / "practice.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(cells), "개")
