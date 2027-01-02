"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

파이썬 문제는 src/memory.py의 계산을 실제로 실행해 expect를 정해요. 고쳐 보는 문제는 code를 일부러 틀리게 두고, 고친 코드(fix)의
출력을 expect에 넣어요. 터미널 문제는 모델을 실행하지 않고 tools/out에 저장한 실제 출력을 보여 줘요."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = "qwen3:4b-instruct-2507-q4_K_M"
P2, P3, P4, P5 = "2. 컨텍스트가 쓰는 메모리", "3. num_ctx 바꾸기", "4. 양자화 Q4와 Q8", "5. 크기 고르기"
FUNC = '''LAYERS = 36        # 모델의 층 수
KV_HEADS = 8       # 층마다 저장하는 키와 값의 묶음 수
HEAD_SIZE = 128    # 묶음 하나에 든 숫자의 개수
BYTES = 2          # 숫자 하나의 바이트 수
WEIGHTS_GB = 2.5   # ollama ls에 나온 SIZE


def context_gb(tokens):
    return tokens * LAYERS * KV_HEADS * HEAD_SIZE * 2 * BYTES / 1_000_000_000


'''
CHOOSE = FUNC + '''my_share = 8.0   # 모델에 쓸 메모리(GB)
for tokens in [4096, 16384, 32768, 65536]:
    total = context_gb(tokens) + WEIGHTS_GB
    if total %s my_share:
        print(f"{tokens}토큰: {total:.1f}GB, 들어가요")
    else:
        print(f"{tokens}토큰: {total:.1f}GB, 모자라요")'''
FILES = '''def q4_gb(billions):
    return billions * %s


for name, billions in [("4b", 4), ("30b-a3b", %s)]:
    print(f"{name}: {q4_gb(billions):.1f}GB")'''
ASK = "수령 창구는 월요일에 쉬고, 화요일부터 일요일까지 오전 10시에 열어요. 월요일에 가도 되나요? 한 문장으로 답해 주세요."
CELLS = [
    {"id": "one", "page": 5, "part": P2, "title": "토큰 하나에 필요한 바이트 계산하기", "code": "one_token = 36 * 8 * 128 * 2 * 2\nprint(f\"토큰 하나: {one_token:,}바이트\")\nprint(f\"4,096토큰: {one_token * 4096 / 1_000_000_000:.1f}GB\")"},
    {"id": "eight", "page": 7, "part": P2, "title": "8,192토큰일 때의 메모리 계산하기", "code": FUNC + 'tokens = 4096\nprint(f"{tokens}토큰: {context_gb(tokens) + WEIGHTS_GB:.1f}GB")',
     "fix": FUNC + 'tokens = 8192\nprint(f"{tokens}토큰: {context_gb(tokens) + WEIGHTS_GB:.1f}GB")', "diff": "`tokens`를 8192로 고쳐 보세요. 컨텍스트 메모리는 두 배가 되지만, 가중치 2.5GB는 그대로라서 합계가 두 배까지 늘지는 않아요."},
    {"id": "ps", "page": 8, "part": P2, "title": "실행 중인 모델의 메모리 확인하기", "steps": [("ollama ps", "182-02")], "diff": "Mac에서 4,096토큰으로 실행했을 때의 출력이에요. 내 컴퓨터에서는 CONTEXT와 SIZE가 다르게 나올 수 있어요."},
    {"id": "ps8", "page": 11, "part": P3, "title": "8,192토큰으로 바꾸고 다시 확인하기", "steps": [("ollama ps", "182-09")], "diff": "Mac의 대화 화면에서 `/set parameter num_ctx 8192`를 입력하고 한 번 질문한 뒤에 확인했어요. SIZE를 앞에서 계산한 3.7GB와 비교해 보세요."},
    {"id": "file", "page": 15, "part": P4, "title": "30b-a3b 파일이 몇 GB인지 짐작하기", "code": FILES % ("0.65", "3"), "fix": FILES % ("0.65", "30"), "diff": "지금은 a3b의 3으로 계산해서 2.0GB밖에 나오지 않아요. 파일에는 파라미터 300억 개가 모두 들어 있으니 앞의 30으로 고쳐 보세요."},
    {"id": "fit", "page": 17, "part": P5, "title": "메모리에 들어가는 토큰 수 찾기", "code": CHOOSE % ">=", "fix": CHOOSE % "<=", "diff": "지금은 8GB를 넘는 조합을 들어간다고 출력해요. 필요한 메모리가 `my_share`보다 작거나 같을 때 들어간다고 나오도록 비교 연산자를 고쳐 보세요."},
    {"id": "verbose", "page": 19, "part": P5, "title": "답이 나오는 속도 재기", "steps": [(f'ollama run {M} --verbose "{ASK}"', "182-08")], "diff": "CPU가 4개이고 GPU가 없는 리눅스 서버에서 쟀어요. 속도는 컴퓨터마다 다르니 내 컴퓨터에서도 재 보세요."},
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
doc = {"v": 1, "kind": "python", "source": "src/memory.py의 계산을 실행한 출력과 tools/gen_responses.py로 Ollama에서 받은 출력(Mac은 2026-12-23의 0.40.25, 리눅스 서버는 2027-01-02의 0.40.26)", "cells": cells}
(HERE.parent / "practice.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(cells), "개")
