"""이 강의의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

파이썬 칸은 src/memory.py의 셈을 실제로 실행해 expect를 정해요. 고쳐 보는 칸은 code를 일부러 다르게 두고, 고친 코드(fix)의
출력을 expect로 담아요. 터미널 칸은 모델을 부르지 않고 tools/out에 담은 실제 출력을 보여 줘요."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = "qwen3:4b-instruct-2507-q4_K_M"
P2, P3, P4, P5, P6 = "2. 컨텍스트가 쓰는 메모리", "3. num_ctx 바꾸기", "4. 양자화 Q4와 Q8", "5. 크기 고르기", "6. 함정과 실제 상황"
FUNC = '''LAYERS = 36        # 층 수
KV_HEADS = 8       # 층마다 있는 키·값 묶음 수
HEAD_SIZE = 128    # 묶음 하나의 숫자 개수
BYTES = 2          # 숫자 하나가 쓰는 바이트
WEIGHTS_GB = 2.5   # ollama ls의 SIZE


def context_gb(tokens):
    return tokens * LAYERS * KV_HEADS * HEAD_SIZE * 2 * BYTES / 1_000_000_000


'''
CHOOSE = FUNC + '''my_share = 8.0   # 모델에 줄 메모리(GB)
for tokens in [4096, 16384, 32768, 65536]:
    total = context_gb(tokens) + WEIGHTS_GB
    if total %s my_share:
        print(f"{tokens}칸: {total:.1f}GB, 들어가요")
    else:
        print(f"{tokens}칸: {total:.1f}GB, 모자라요")'''
FILES = '''def q4_gb(billions):
    return billions * %s


for name, billions in [("4b", 4), ("30b-a3b", %s)]:
    print(f"{name}: {q4_gb(billions):.1f}GB")'''
ASK = "우리 카페는 월요일에 쉬고, 화요일부터 일요일까지 오전 10시에 열어요. 월요일에 가도 되나요? 한 문장으로 답해 주세요."
CELLS = [
    {"id": "one", "page": 5, "part": P2, "title": "조각 하나가 쓰는 바이트를 곱해요", "code": "one_token = 36 * 8 * 128 * 2 * 2\nprint(f\"조각 하나: {one_token:,}바이트\")\nprint(f\"4,096칸: {one_token * 4096 / 1_000_000_000:.1f}GB\")"},
    {"id": "eight", "page": 7, "part": P2, "title": "8,192칸을 셈하도록 고쳐요", "code": FUNC + 'tokens = 4096\nprint(f"{tokens}칸: {context_gb(tokens) + WEIGHTS_GB:.1f}GB")',
     "fix": FUNC + 'tokens = 8192\nprint(f"{tokens}칸: {context_gb(tokens) + WEIGHTS_GB:.1f}GB")', "diff": "`tokens`를 8192로 고쳐요. 칸이 두 배여도 가중치 2.5GB는 그대로라 전체가 두 배가 되지는 않아요."},
    {"id": "ps", "page": 8, "part": P2, "title": "켜 둔 모델의 메모리를 확인해요", "steps": [("ollama ps", "182-02")], "diff": "4,096칸으로 켰을 때 받은 출력이에요. 내 컴퓨터에서는 CONTEXT와 SIZE가 다를 수 있어요."},
    {"id": "ps8", "page": 11, "part": P3, "title": "8,192칸으로 바꿔 물은 뒤 다시 확인해요", "steps": [("ollama ps", "182-09")], "diff": "대화 화면에서 `/set parameter num_ctx 8192`를 치고 한 번 물은 뒤의 출력이에요. 앞에서 셈한 3.7GB와 견줘 봐요."},
    {"id": "file", "page": 15, "part": P4, "title": "30B 모델의 크기로 고쳐요", "code": FILES % ("0.65", "3"), "fix": FILES % ("0.65", "30"), "diff": "`30b-a3b`는 앞의 30으로 셈해요. 지금은 a3b의 3을 넣어서 메모리를 너무 작게 봤어요."},
    {"id": "fit", "page": 17, "part": P5, "title": "내 메모리에 들어가는 칸 수를 찾게 고쳐요", "code": CHOOSE % ">=", "fix": CHOOSE % "<=", "diff": "들어가려면 전체가 모델 몫보다 작거나 같아야 해요. 비교 기호를 `<=`로 고쳐요."},
    {"id": "verbose", "page": 19, "part": P5, "title": "답이 나오는 빠르기를 재요", "steps": [(f'ollama run {M} --verbose "{ASK}"', "182-08")], "diff": "바쁜 컴퓨터에서 잰 값이에요. 빠르기는 내 컴퓨터에서 다시 재요."},
]


def run(code):
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=20)
    if done.returncode:
        sys.exit(done.stderr)
    return done.stdout.rstrip("\n").split("\n")


cells = []
for c in CELLS:
    cell = {"id": c["id"], "kind": "replay" if "steps" in c else "python", "page": c["page"], "title": c["title"], "part": c["part"]}
    if "steps" in c:
        cell["steps"] = [{"cmd": cmd, "out": [line.strip() if k == "182-08" else line for line in (HERE / "out" / f"{k}.txt").read_text(encoding="utf-8").rstrip("\n").split("\n") if line.strip()]} for cmd, k in c["steps"]]
    else:
        cell.update(chain=c["id"], code=c["code"], expect=run(c.get("fix", c["code"])))
        if "fix" in c and run(c["code"]) == cell["expect"]:
            sys.exit(f"{c['id']}: 처음 코드가 이미 맞는 답과 같아요")
        print(c["id"], cell["expect"])
    if "diff" in c:
        cell["diff"] = c["diff"]
    cells.append(cell)
doc = {"v": 1, "kind": "python", "source": "src/memory.py의 셈을 실제로 실행한 출력과, tools/gen_responses.py로 Ollama 0.40.25에서 받은 출력(2026-12-23)", "cells": cells}
(HERE.parent / "practice.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(cells), "칸")
