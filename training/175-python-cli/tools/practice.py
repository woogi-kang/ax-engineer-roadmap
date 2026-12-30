"""이 챕터의 실습 셀이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

셀마다 처음 코드, 맞는 답(fix), 흔한 틀린 답(wrong)을 실제 파이썬으로 실행해요. 처음 코드나 틀린 답의 출력이
맞는 답과 같으면 멈춰요. 화면에는 처음 코드와 hint(노란 줄)만 나가요. 브라우저 파이썬처럼 표준 출력과 표준 오류를
한 곳에 이어서 담고, 오류는 "이름: 설명" 한 줄로 보여요.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stages import LEAST, ORDERS, READ_1, READ_2, SALES  # noqa: E402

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
sys.stdout = sys.stderr = io.StringIO()
for b in before:
    cell(b, ns)
sys.stdout = sys.stderr = out = io.StringIO()
try:
    cell(code, ns)
except BaseException as e:
    err = True
    print(line(e), file=out)
sys.stdout = real
print(json.dumps([out.getvalue().rstrip("\n").split("\n") if out.getvalue() else [], err], ensure_ascii=True))
'''


def run(before, code):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, "-I", "-c", DRIVER], input=json.dumps(before + [code]), cwd=d,
                           capture_output=True, text=True, timeout=30, env={"PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8", "NO_COLOR": "1"})
    if r.returncode:
        sys.exit(r.stderr)
    return json.loads(r.stdout)


P1, P2, P3, P4, P5 = ("1. 파일 이름이 코드 안에 있으면", "2. 옵션과 도움말 (argparse)", "3. 파이프와 표준 오류", "4. 종료 코드", "5. 환경 변수와 비밀 값")
PAGE = {s: i + 1 for i, s in enumerate(json.loads((HERE.parent / "slides" / "deck.json").read_text("utf-8"))["order"])}
C = []


def cell(id, chain, slide, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": PAGE[slide], "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


def files(*names):
    return "\n".join(f'with open("{n}", "w", encoding="utf-8") as f:\n    f.write({chr(10).join(ORDERS[n]) + chr(10)!r})' for n in names) + "\n\n\n"


# ---- 1. 파일 이름
cell("a0", "a", "argvuse", P1, "준비", files("mon.txt", "tue.txt") + READ_1 + "\n\n" + SALES, hidden=True)
A1 = '''
import sys

for name in ["mon.txt", "tue.txt"]:
    sys.argv = ["report.py", name]

    with open("mon.txt", encoding="utf-8") as f:
        orders = read_orders(f)
    print(sys.argv, sales_by_product(orders))
'''
cell("a1", "a", "argvuse", P1, "명령에서 받은 이름으로 파일 열기", A1, fix=A1.replace('open("mon.txt"', "open(sys.argv[1]"), wrong=[
    A1.replace('open("mon.txt"', "open(sys.argv[0]"), A1.replace('open("mon.txt"', 'open("sys.argv[1]"'), A1.replace('open("mon.txt"', 'open("tue.txt"')],
     hint="코드를 고쳐 봐요. sys.argv에는 uv run report.py mon.txt와 uv run report.py tue.txt를 실행했을 때 들어오는 값을 차례로 넣었어요. 출력의 둘째 줄이 화요일 매출이 되도록 파일을 여는 줄을 고쳐요.")

# ---- 2. argparse
cell("b0", "b", "apmin", P2, "준비", LEAST, hidden=True)
B1 = '''
import argparse
import sys

sys.argv = ["report.py", "tue.txt", "--min", "10000"]
parser = argparse.ArgumentParser()
parser.add_argument("file")
parser.add_argument("--min", default=0)
args = parser.parse_args()
print(at_least({"볼펜": 15000, "스프링노트": 4500, "필통": 11000}, args.min))
'''
cell("b1", "b", "apmin", P2, "--min으로 받은 값을 숫자로 바꾸기", B1, fix=B1.replace("default=0", "type=int, default=0"), wrong=[
    B1.replace("default=0", 'type="int", default=0'), B1.replace("default=0", 'default="0"')],
     hint="코드를 고쳐 봐요. 지금은 at_least에서 금액을 비교하다가 멈춰요. --min을 등록하는 add_argument 줄만 고쳐서 볼펜과 필통이 남게 해요.")

B2 = '''
import argparse
import sys

for words in [["tue.txt", "--total"], ["tue.txt"]]:
    sys.argv = ["report.py"] + words
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--total")
    args = parser.parse_args()
    print(args.file, args.total)
'''
cell("b2", "b2", "aptotal", P2, "--total을 값 없는 옵션으로 만들기", B2, fix=B2.replace('"--total")\n    args', '"--total", action="store_true")\n    args'), wrong=[
    B2.replace('"--total")\n    args', '"--total", type=bool)\n    args'), B2.replace('"--total")\n    args', '"--total", default=True)\n    args'),
    B2.replace('"--total")\n    args', '"--total", action="store_false")\n    args')],
     hint="코드를 고쳐 봐요. 지금은 --total 뒤에 값이 없다는 오류로 멈춰요. --total을 적으면 True, 안 적으면 False가 나오게 고쳐요.")

# ---- 3. 파이프와 표준 오류
cell("c0", "c", "stdin", P3, "준비", files("mon.txt") + READ_1 + "\n\n" + SALES, hidden=True)
C1 = '''
import io
import sys

for name in ["mon.txt", "-"]:
    sys.stdin = io.StringIO("볼펜 5000 3\\n필통 5500 2\\n")

    with open(name, encoding="utf-8") as f:
        orders = read_orders(f)
    print(name, sum(sales_by_product(orders).values()))
'''
cell("c1", "c", "stdin", P3, "-를 적으면 표준 입력에서 읽기", C1, fix=C1.replace('''    with open(name, encoding="utf-8") as f:
        orders = read_orders(f)
''', '''    if name == "-":
        orders = read_orders(sys.stdin)
    else:
        with open(name, encoding="utf-8") as f:
            orders = read_orders(f)
'''), wrong=[C1.replace("open(name,", "open(sys.stdin,"), C1.replace('''    with open(name, encoding="utf-8") as f:
        orders = read_orders(f)
''', "    orders = read_orders(sys.stdin)\n")],
     hint="코드를 고쳐 봐요. sys.stdin에 넣은 두 줄은 파이프로 들어온 주문이라고 생각해요. 이름이 mon.txt면 파일에서, -면 sys.stdin에서 읽어서 합계 28500과 26000이 나오게 고쳐요.")

C2 = READ_2.replace(" and parts[1].isdecimal() and parts[2].isdecimal()", "") + '''

lines = ["볼펜 5000 2", "필통 5500 두개", "가위 오천원 1", "스프링노트 4500"]
orders, bad = read_orders(lines)
print(orders)
print(bad)
'''
cell("c2", "c2", "read2", P3, "숫자가 아닌 줄 모아 두기", C2, fix=C2.replace("len(parts) == 3", "len(parts) == 3 and parts[1].isdecimal() and parts[2].isdecimal()"), wrong=[
    C2.replace("len(parts) == 3", "len(parts) == 3 and parts[2].isdecimal()"), C2.replace("len(parts) == 3", "parts[1].isdecimal() and parts[2].isdecimal()")],
     hint="코드를 고쳐 봐요. 지금은 두개를 숫자로 바꾸다가 멈춰요. 틀린 줄 세 개가 bad에 모이도록 if 줄에 조건을 추가해요.")

PIPE = '''
import contextlib
import io
import sys


def pipe(first, second):
    box = io.StringIO()
    with contextlib.redirect_stdout(box):
        first()
    second(box.getvalue().splitlines())


def bars(lines):
    for line in lines:
        product, won = line.split()
        print("#" * (int(won) // 1000), product)
'''
cell("d0", "d", "stderr", P3, "준비", PIPE, hidden=True)
D1 = '''
import sys

def report():
    print("건너뜀:", "필통 5500 두개")
    print("스프링노트", 13500)
    print("볼펜", 10000)

pipe(report, bars)
'''
cell("d1", "d", "stderr", P3, "안내를 파이프로 넘기지 않기", D1, fix=D1.replace('"필통 5500 두개")', '"필통 5500 두개", file=sys.stderr)'), wrong=[
    D1.replace('    print("건너뜀:", "필통 5500 두개")\n', ""), D1.replace('"필통 5500 두개")', '"필통 5500 두개", file="stderr")')],
     hint="코드를 고쳐 봐요. pipe는 앞 함수가 표준 출력으로 내보낸 글만 뒤 함수에 넘겨요. 건너뜀 안내는 화면에 나오고, 막대는 두 줄이 그려지게 고쳐요.")

# ---- 4. 종료 코드
AND = files("mon.txt") + '''
def run_and(func, name, after):
    code = 0
    try:
        func(name)
    except SystemExit as e:
        code = e.code or 0
    print("종료 코드", code)
    if code == 0:
        print(after)
'''
cell("e0", "e", "exit", P4, "준비", AND, hidden=True)
E1 = '''
import os
import sys

def main(name):
    if not os.path.exists(name):
        print("파일이 없어요:", name, file=sys.stderr)
        return
    print("매출을 출력했어요:", name)

for name in ["mon.txt", "sun.txt"]:
    run_and(main, name, "보고서를 보냈어요")
'''
cell("e1", "e", "exit", P4, "실패했을 때 종료 코드 1 남기기", E1, fix=E1.replace("        return\n", "        sys.exit(1)\n"), wrong=[
    E1.replace("        return\n", "        return 1\n"), E1.replace("        return\n", "        sys.exit()\n")],
     hint="코드를 고쳐 봐요. run_and는 터미널의 &&처럼, main의 종료 코드가 0일 때만 보고서를 보냈다고 출력해요. 없는 파일인 sun.txt에서는 종료 코드 1이 남고 보냈다는 글이 나오지 않게 고쳐요.")

# ---- 5. 환경 변수
F1 = '''
import argparse
import os
import sys

os.environ["REPORT_MIN"] = "10000"
for words in [["mon.txt"], ["mon.txt", "--min", "5500"]]:
    sys.argv = ["report.py"] + words
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--min", type=int, default=0)
    args = parser.parse_args()
    args.min = int(os.environ.get("REPORT_MIN", "0"))
    print(words, "기준", args.min)
'''
DROP = '    args.min = int(os.environ.get("REPORT_MIN", "0"))\n'
cell("f1", "f", "export", P5, "옵션을 환경 변수보다 먼저 쓰기", F1, fix=F1.replace(DROP, "").replace("default=0", 'default=os.environ.get("REPORT_MIN", "0")'), wrong=[
    F1.replace(DROP, ""), F1.replace("default=0", 'default=os.environ.get("REPORT_MIN", "0")')],
     hint="코드를 고쳐 봐요. --min 5500을 적었는데도 기준이 10000으로 나와요. 환경 변수를 읽는 코드를 default로 옮겨서 둘째 줄의 기준이 5500이 되게 고쳐요.")

G1 = '''
import os

for value in ["demo-secret-123", ""]:
    os.environ["SHOP_API_KEY"] = value
    key = os.environ.get("SHOP_API_KEY")
    if key is None:
        print("SHOP_API_KEY가 없어요")
    else:
        print("SHOP_API_KEY가 있어요:", key)
'''
cell("g1", "g", "secret", P5, "비밀 값은 출력하지 않고 빈 값도 확인하기", G1, fix=G1.replace("if key is None:", "if not key:").replace('있어요:", key)', '있어요")'), wrong=[
    G1.replace('있어요:", key)', '있어요")'), G1.replace("if key is None:", "if not key:")],
     hint="코드를 고쳐 봐요. 키가 있으면 값은 빼고 있다고만 출력하고, 키가 빈 값이면 없다고 출력하게 고쳐요. .env.example을 복사하고 값을 채우지 않으면 빈 값이 들어와요.")

out, before = [], {}
for c in C:
    prev = before.setdefault(c["chain"], [])
    d = {k: c[k] for k in ("id", "chain", "page", "title", "part", "code")}
    if c.get("hidden"):
        prev.append(c["code"])
        out.append({**d, "hidden": True})
        continue
    first, _ = run(prev, c["code"])
    expect, err = run(prev, c["fix"])
    if first == expect or err:
        sys.exit(f"{c['id']}: 처음 코드가 이미 맞거나 맞는 답이 오류로 끝나요 {expect}")
    print(f"{c['id']} {c['title']}\n  처음 {first}\n  맞는 답 {expect}")
    for w in c["wrong"]:
        got = run(prev, w)[0]
        if w == c["code"] or got == expect:
            sys.exit(f"{c['id']}: 틀린 답이 맞는 답과 같은 출력을 내거나 처음 코드와 같아요\n{w}")
        print(f"  틀린 답 {got}")
    out.append({**d, "expect": expect, "diff": c["hint"]})
f = HERE.parent / "practice.json"
f.write_text(json.dumps({"v": 1, "kind": "python", "source": "175-python-cli/tools/practice.py의 맞는 답을 실제 파이썬(CPython 3.14)으로 실행한 출력이에요.", "cells": out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("셀", sum("expect" in c for c in out), "개, Python", sys.version.split()[0])
