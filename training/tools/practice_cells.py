"""파이썬 실습 칸(practice.json)을 만들어요. 챕터 tools/practice.py가 칸을 적고 build()를 불러요.

칸마다 처음 코드, 맞는 답(fix), 흔한 틀린 답(wrong)을 실제 파이썬으로 실행해요.
- expect는 맞는 답을 실행한 출력이에요. fix가 없으면 처음 코드의 출력이에요.
- 처음 코드나 틀린 답의 출력이 맞는 답과 같으면 멈춰요.
화면에는 처음 코드와 hint(노란 줄)만 나가요. 브라우저 파이썬과의 대조는 site/scripts/practice-check.mjs가 해요.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

# site/engines/python-core.mjs와 같은 방식: 마지막 줄이 값이면 보여 주고, 오류는 "이름: 설명" 한 줄이에요.
DRIVER = r'''
import ast, io, json, sys
def cell(src, ns):
    tree = ast.parse(src, "<cell>", "exec")
    last = ast.Expression(tree.body.pop().value) if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    exec(compile(tree, "<cell>", "exec"), ns)
    if last is not None:
        v = eval(compile(last, "<cell>", "eval"), ns)
        if v is not None:
            print(repr(v))
def line(e):
    if isinstance(e, SyntaxError):
        return f"{type(e).__name__}: {e.msg}"
    return f"{type(e).__name__}: {e}" if str(e) else type(e).__name__
*before, code = json.loads(sys.stdin.read())
ns, real, err = {"__name__": "__main__"}, sys.stdout, False
sys.stdout = io.StringIO()
for b in before:
    try:
        cell(b, ns)
    except Exception:
        pass
sys.stdout = out = io.StringIO()
try:
    cell(code, ns)
except Exception as e:
    err = True
    print(line(e))
sys.stdout = real
print(json.dumps([out.getvalue().rstrip("\n").split("\n") if out.getvalue() else [], err], ensure_ascii=True))
'''


def run(before, code):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, "-I", "-c", DRIVER], input=json.dumps(before + [code]), cwd=d,
                           capture_output=True, text=True, timeout=30)
    if r.returncode:
        sys.exit(r.stderr)
    return json.loads(r.stdout)


def build(tools_dir, source, cells):
    out, before = [], {}
    for c in cells:
        prev = before.setdefault(c["chain"], [])
        first, _ = run(prev, c["code"])
        expect, err = run(prev, c["fix"]) if "fix" in c else run(prev, c["code"])
        if "fix" in c and first == expect:
            sys.exit(f"{c['id']}: 처음 코드가 이미 맞는 답과 같아요")
        for w in c.get("wrong", []):
            if run(prev, w)[0] == expect:
                sys.exit(f"{c['id']}: 틀린 답이 맞는 답과 같은 출력을 내요\n{w}")
        prev.append(c["code"])
        d = {k: c[k] for k in ("id", "chain", "page", "title", "part", "code") if k in c}
        if c.get("hidden"):
            d["hidden"] = True
        else:
            d["expect"] = expect
            if err:
                d["err"] = True
            if "hint" in c:
                d["diff"] = c["hint"]
        out.append(d)
        print(f"{c['id']}: 처음 {first} / 맞는 답 {expect} / 틀린 답 {len(c.get('wrong', []))}개")
    f = pathlib.Path(tools_dir).resolve().parent / "practice.json"
    f.write_text(json.dumps({"v": 1, "kind": "python", "source": source, "cells": out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{f.parent.name}: 칸 {sum('expect' in c for c in out)}개, Python {sys.version.split()[0]}")
