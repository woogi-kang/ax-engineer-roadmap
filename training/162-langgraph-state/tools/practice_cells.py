"""5·6·7강의 고쳐 보는 실습 셀(practice.json)을 만들고 확인해요. 각 강의의 gen_practice.py가 가져다 써요.

셀마다 처음 코드, 흔히 틀리는 답, 맞는 답을 진짜 langgraph와 브라우저용 흉내로 모두 실행해요.
맞는 답의 출력이 수업 출력(expect)이 돼요. 처음 코드나 틀린 답이 같은 출력을 내면 멈춰요.
"""

import json
import subprocess
import sys
from pathlib import Path

MINI = Path(__file__).resolve().parent / "mini_langgraph.py"

RUNNER = '''
import contextlib, io, json, sys

def cell(code):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            exec(compile(code, "<cell>", "exec"), {"__name__": "__main__"})
        except Exception as error:
            print(f"{type(error).__name__}: {error}".split("\\nFor troubleshooting")[0])
    return out.getvalue().rstrip("\\n").split("\\n")

print(json.dumps([cell(code) for code in json.load(sys.stdin)]))
'''


def run(codes: list[str], mini: bool) -> list[list[str]]:
    """브라우저 엔진처럼 차례로 실행해요. 오류는 마지막 한 줄만 출력해요."""
    head = MINI.read_text(encoding="utf-8") if mini else ""
    done = subprocess.run([sys.executable, *(["-I"] if mini else []), "-c", head + RUNNER], input=json.dumps(codes),
                          capture_output=True, text=True, timeout=600)
    if done.returncode:
        raise SystemExit(done.stderr)
    return json.loads(done.stdout)


def edit(code: str, changes: list[tuple[str, str]]) -> str:
    for old, new in changes:
        if code.count(old) != 1:
            raise SystemExit(f"{code.count(old)}번 나와요: {old!r}")
        code = code.replace(old, new)
    return code


def build(folder: Path, source: str, cells: list[dict], mini: bool = True) -> None:
    """cells: id, page, part, title, goal, code, answer(고칠 곳 목록), wrong(이름 → 고칠 곳 목록)

    langgraph를 쓰지 않는 강의는 mini=False로 호출해요. 준비 셀을 넣지 않고 셀마다 따로 실행해요."""
    out = [{"id": "ready", "chain": "g", "page": cells[0]["page"], "title": "준비", "part": cells[0]["part"],
            "hidden": True, "code": MINI.read_text(encoding="utf-8")}] if mini else []
    tries = {}
    for c in cells:
        for name, changes in {"처음 코드": [], **c["wrong"], "맞는 답": c["answer"]}.items():
            tries[c["id"], name] = edit(c["code"].strip("\n"), changes)
    real = dict(zip(tries, run(list(tries.values()), False)))
    if mini:
        for key, lines in zip(tries, run(list(tries.values()), True)):
            if lines != real[key]:
                raise SystemExit(f"{key}: 흉내와 진짜가 달라요\n{lines}\n{real[key]}")
    for c in cells:
        results = {name: lines for (cell, name), lines in real.items() if cell == c["id"]}
        goal = results["맞는 답"]
        for name, lines in results.items():
            if name != "맞는 답" and lines == goal:
                raise SystemExit(f"{c['id']} {name}: 고치지 않아도 수업 출력과 같아요")
            print(f"{c['id']} {name}: {lines[-1]}")
        out.append({"id": c["id"], "chain": "g" if mini else c["id"], "page": c["page"], "title": c["title"], "part": c["part"],
                    "code": tries[c["id"], "처음 코드"], "expect": goal, "diff": c["goal"]})
    data = {"v": 1, "kind": "python", "source": source, "cells": out}
    (folder / "practice.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("저장", folder / "practice.json")
