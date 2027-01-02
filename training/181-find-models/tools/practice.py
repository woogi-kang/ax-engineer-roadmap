"""이 강의의 "직접 해 보기"를 만들어요. 쓰는 법: python3 tools/practice.py (practice.json을 새로 써요)

모델은 호출하지 않아요. 입력한 명령이 맞으면 tools/out에 저장한 실제 출력을 보여 줘요."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = "qwen3:4b-instruct-2507-q4_K_M"
Q8 = "hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0"
P1, P3, P4, P5 = "1. 들어가기", "3. 받아서 실행하기", "4. 모델 카드와 라이선스", "5. 오류와 틀린 답"
CELLS = [
    ("a1", 3, P1, "원본 저장소의 이름을 그대로 넣어 보기", [("ollama pull hf.co/Qwen/Qwen3-0.6B", "181-07")], None),
    ("b1", 10, P3, "GGUF 저장소에서 받고 목록 확인하기", [(f"ollama pull {Q8}", "181-02"), ("ollama ls", "181-09")], "이미 받은 컴퓨터에서 다시 실행한 결과예요. 목록에는 3강에서 비교하려고 받아 둔 Q4_K_M 모델도 있어요."),
    ("b2", 11, P3, "받은 모델에 라떼를 물어보기", [(f"ollama run {Q8} --think=false '라떼를 한 문장으로 소개해 주세요.'", "181-03")], "직접 실행하면 다른 답이 나올 수 있어요. 여기에는 강의에 나온 답을 넣어 뒀어요."),
    ("c1", 13, P4, "1강에서 받은 모델의 정보 읽기", [(f"ollama show {M}", "181-01")], None),
    ("c2", 13, P4, "Hugging Face에서 받은 모델과 비교하기", [(f"ollama show {Q8}", "181-04")], None),
    ("c3", 14, P4, "라이선스 원문의 첫 세 줄 보기", [(f"ollama show {M} --license | head -3", "181-05")], None),
    ("d1", 16, P5, "저장소에 없는 압축을 적으면 어떤 오류가 날까요", [("ollama pull hf.co/Qwen/Qwen3-0.6B-GGUF:Q9_9", "181-06")], None),
    ("d2", 17, P5, "동의가 필요한 저장소에서 받아 보기", [("ollama pull hf.co/google/gemma-3-1b-it-qat-q4_0-gguf", "181-08")], "로그인하지 않고 Ollama 0.40.25로 받을 때 나온 메시지예요. 버전이 다르면 메시지도 다를 수 있어요."),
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
print(len(cells), "개")
