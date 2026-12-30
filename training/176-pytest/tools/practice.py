"""이 챕터의 실습 셀이에요. pytest가 있는 파이썬으로 실행해요(practice.json을 다시 써요).

    uv run --no-project --with pytest python tools/practice.py

셀마다 처음 코드, 맞는 답(fix), 흔한 틀린 답(wrong)을 실제 pytest로 실행해요. 처음 코드나 틀린 답의 출력이 맞는 답과
같으면 멈춰요. 같은 코드를 test_*.py 파일로 저장해서 명령으로 실행한 pytest -q의 출력과도 비교해요(걸린 시간만 빼고).
화면에는 처음 코드와 hint(노란 줄)만 나가요. 브라우저에서는 Pyodide에 들어 있는 pytest를 써요.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stages import CASES, PRICE, REPORT, TEAM  # noqa: E402

COLS = "64"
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

# 셀에 적은 코드를 그대로 test_*.py로 저장하고 실제 pytest를 호출해요. 셀의 코드는 실행하는 쪽(cell 함수)의 src에 있어요.
PREP = f'''
import contextlib
import io
import os
import pathlib
import re
import sys
import tempfile

import pytest

sys.dont_write_bytecode = True
os.environ["COLUMNS"] = "{COLS}"


def run_pytest(name="test_price.py"):
    frame = sys._getframe()
    while "src" not in frame.f_locals:
        frame = frame.f_back
    code = frame.f_locals["src"]
    code = code[: code.rindex("run_pytest(")].rstrip() + "\\n"
    here, out = os.getcwd(), io.StringIO()
    with tempfile.TemporaryDirectory() as folder:
        pathlib.Path(folder, name).write_text(code, encoding="utf-8")
        os.chdir(folder)
        sys.modules.pop(name[:-3], None)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                pytest.main(["-q", "-p", "no:cacheprovider", name])
        finally:
            os.chdir(here)
    print(re.sub(r" in \\d+\\.\\d+s", "", out.getvalue()).strip("\\n"))
'''


def env():
    keep = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TMPDIR")}
    return {**keep, "LANG": "en_US.UTF-8", "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1", "COLUMNS": COLS}


def run(before, code):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, "-c", DRIVER], input=json.dumps(before + [code]), cwd=d, capture_output=True, text=True, timeout=60, env=env())
    if r.returncode:
        sys.exit(r.stderr)
    return json.loads(r.stdout)


def command(code):
    """같은 코드를 파일로 저장해서 명령으로 실행해요(uv run pytest -q test_price.py와 같아요)."""
    name = re.search(r'run_pytest\((?:"(.+?)")?\)\s*$', code)[1] or "test_price.py"
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d, name).write_text(code[: code.rindex("run_pytest(")].rstrip() + "\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", name], cwd=d, capture_output=True, text=True, timeout=60, env=env())
    return re.sub(r" in \d+\.\d+s", "", r.stdout).strip("\n").split("\n")


P1, P2, P3, P4, P5 = ("1. 첫 테스트 작성하기", "2. 실패 화면 읽기", "3. 여러 값으로 실행하기 (parametrize)", "4. 오류가 나는지 확인하기 (pytest.raises)", "5. 잘못 고친 코드 찾기")
PAGE = {s: i + 1 for i, s in enumerate(json.loads((HERE.parent / "slides" / "deck.json").read_text("utf-8"))["order"])}
C = []


def cell(id, slide, part, title, code, **kw):
    # 셀마다 흐름을 따로 둬요. 한 흐름으로 이으면 뒤 셀을 실행할 때 앞 셀의 pytest까지 다시 실행돼요
    C.append({"id": id[0] + "0" + id[1], "chain": id, "page": PAGE[slide], "part": part, "title": "준비", "code": PREP.strip("\n"), "hidden": True})
    C.append({"id": id, "chain": id, "page": PAGE[slide], "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


# ---- 1. 첫 테스트 작성하기
A1 = PRICE["fixed"] + '''

def check_small_order():
    assert pay(4500) == 4500

run_pytest()
'''
cell("a1", "names", P1, "pytest가 찾는 이름으로 바꾸기", A1, fix=A1.replace("check_small", "test_small"), wrong=[
    A1.replace("check_small", "check_test"), A1.replace("def check_small_order", "def small_order_test"), A1.replace("check_small", "tset_small")],
     hint="코드를 고쳐 봐요. 지금은 pytest가 테스트를 하나도 찾지 못해요. 함수 이름을 고쳐서 1 passed가 나오게 해요. 맨 아래 run_pytest()는 이 셀을 test_price.py로 저장하고 uv run pytest -q를 실행한 것과 같은 결과를 보여 줘요.")

# ---- 2. 실패 화면 읽기
B1 = PRICE["bug"] + '''

def test_15000_gets_discount():
    assert pay(15000) == 14000


def test_10000_gets_discount():
    assert pay(10000) == 9000

run_pytest()
'''
cell("b1", "fix", P2, "실패 화면을 읽고 함수 고치기", B1, fix=B1.replace("total > 10000", "total >= 10000"), wrong=[
    B1.replace("total > 10000", "total => 10000"), B1.replace("total > 10000", "total == 10000"), B1.replace("total > 10000", "total > 10000 - 1").replace("total - 1000", "total - 999")],
     hint="코드를 고쳐 봐요. 먼저 그대로 실행하고 E로 시작하는 줄에서 두 값을 비교해요. 규칙은 10,000원 이상이면 1,000원 할인이에요. 테스트는 두고 pay만 고쳐서 2 passed가 나오게 해요.")

B2 = PRICE["fixed"].replace("total - 1000", "total - 100") + '''

def test_15000_gets_discount():
    pay(15000) == 14000

run_pytest()
'''
cell("b2", "whowrong", P2, "언제나 통과하는 테스트 고치기", B2, fix=B2.replace("    pay(15000) ==", "    assert pay(15000) =="), wrong=[
    B2.replace("    pay(15000) ==", "    print(pay(15000)) =="), B2.replace("    pay(15000) ==", "    return pay(15000) ==")],
     hint="코드를 고쳐 봐요. 함수가 1,000원 대신 100원만 할인하는데도 1 passed가 나와요. 두 값을 비교하기만 하고, 결과가 거짓일 때 멈추게 하지 않았기 때문이에요. 함수는 두고 테스트에 단어 하나를 추가해서 실패가 나오게 해요.")

# ---- 3. 여러 값으로 실행하기
C1 = "import pytest\n\n\n" + PRICE["bug"] + '''

@pytest.mark.parametrize("total, want", [
    (4500, 4500),
    (15000, 14000),
])
def test_pay(total, want):
    assert pay(total) == want

run_pytest()
'''
LAST = "    (15000, 14000),\n"
cell("c1", "param", P3, "버그를 찾을 금액 한 줄 추가하기", C1, fix=C1.replace(LAST, LAST + "    (10000, 9000),\n"), wrong=[
    C1.replace(LAST, LAST + "    (9999, 9999),\n"), C1.replace(LAST, LAST + "    (10001, 9001),\n"), C1.replace(LAST, LAST + "    (10000, 10000),\n")],
     hint="코드를 고쳐 봐요. pay에는 >=를 적어야 할 자리에 >가 적혀 있는데, 지금 넣은 두 금액은 모두 통과해요. 함수는 두고 리스트 맨 아래에 (주문 금액, 결제 금액) 한 줄을 추가해서 이 버그 때문에 실패가 나오게 해요.")

C2 = "import pytest\n\n\n" + PRICE["order"] + '''

@pytest.mark.parametrize("total, want", [
''' + CASES + '''])
def test_pay(total, want):
    assert pay(total) == want

run_pytest()
'''
cell("c2", "order", P3, "실패한 값 두 개로 원인 찾기", C2, fix=C2.replace(PRICE["order"], PRICE["two"]), wrong=[
    C2.replace("total >= 50000", "total > 50000"), C2.replace("total >= 10000", "total > 10000"), C2.replace("total - 1000\n", "total - 5000\n")],
     hint="코드를 고쳐 봐요. 실행하면 50,000원과 70,000원만 틀려요. 두 금액이 어느 줄에서 return하는지 찾아보고, if 두 개의 순서를 바꿔서 5 passed가 나오게 해요.")

# ---- 4. 오류가 나는지 확인하기
D1 = "import pytest\n\n\n" + PRICE["raise"] + '''

def test_minus_is_an_error():
    pay(-500)

run_pytest()
'''
CALL = "    pay(-500)\n"
cell("d1", "raises", P4, "오류가 나면 통과하게 만들기", D1, fix=D1.replace(CALL, "    with pytest.raises(ValueError):\n        pay(-500)\n"), wrong=[
    D1.replace(CALL, "    with pytest.raises(TypeError):\n        pay(-500)\n"), D1.replace(CALL, "    assert pay(-500) == ValueError\n"), D1.replace(CALL, "    with pytest.raises(ValueError):\n        pass\n    pay(-500)\n")],
     hint="코드를 고쳐 봐요. pay는 음수를 받으면 규칙대로 ValueError를 내는데, 테스트는 실패해요. pay(-500)을 pytest.raises(ValueError)로 감싸서 1 passed가 나오게 해요.")

D2 = "import pytest\n\n\n" + PRICE["raise"] + '''

def test_minus_is_an_error():
    with pytest.raises(Exception):
        pya(-500)

run_pytest()
'''
cell("d2", "wide", P4, "Exception 때문에 놓친 오타 찾기", D2, fix=D2.replace("raises(Exception)", "raises(ValueError)"), wrong=[
    D2.replace("raises(Exception)", "raises(NameError)"), D2.replace("raises(Exception)", "raises(ValueError)").replace("pya(", "pay(")],
     hint="코드를 고쳐 봐요. pay를 pya로 잘못 적었는데도 통과해요. 오타는 그대로 두고 pytest.raises 괄호 안의 오류 이름만 바꿔서, 이 오타 때문에 실패가 나오게 해요.")

# ---- 5. 잘못 고친 코드 찾기
TWO = TEAM["both"][TEAM["both"].index("# 상품마다"):TEAM["both"].index("def main")].rstrip("\n") + "\n"
E1 = TWO + '''

def test_same_product_is_added_up():
    orders = [("볼펜", 5000, 1), ("필통", 5500, 1), ("볼펜", 5000, 2)]
    assert sales_by_product(orders) == {"볼펜": 15000, "필통": 5500}


def test_same_amount_stays():
    assert at_least({"볼펜": 5000, "필통": 5500}, 5500) == {"필통": 5500}

run_pytest("test_report.py")
'''
SUM, MIN = ("sales[product] = price * qty", "sales[product] = sales.get(product, 0) + price * qty"), ("won > minimum", "won >= minimum")
assert E1.count(SUM[0]) == 1 and E1.count(MIN[0]) == 1 and SUM[1] in REPORT and MIN[1] in REPORT
cell("e1", "caught", P5, "동료가 잘못 고친 함수 두 개 고치기", E1, fix=E1.replace(*SUM).replace(*MIN), wrong=[
    E1.replace(*SUM), E1.replace(*MIN), E1.replace(SUM[0], "sales[product] += price * qty").replace(*MIN)],
     hint="코드를 고쳐 봐요. 두 테스트의 E 줄을 읽고, 함수 위 주석에 적힌 규칙대로 함수마다 한 줄씩 고쳐서 2 passed가 나오게 해요.")

out, before = [], [PREP.strip("\n")]
for c in C:
    d = {k: c[k] for k in ("id", "chain", "page", "title", "part", "code")}
    if c.get("hidden"):
        out.append({**d, "hidden": True})
        continue
    first, _ = run(before, c["code"])
    expect, err = run(before, c["fix"])
    if first == expect or err:
        sys.exit(f"{c['id']}: 처음 코드가 이미 맞거나 맞는 답이 오류로 끝나요 {expect}")
    for code, got in ((c["code"], first), (c["fix"], expect)):
        if command(code) != got:
            sys.exit(f"{c['id']}: 명령으로 실행한 pytest와 출력이 달라요\n" + "\n".join(command(code)) + "\n---\n" + "\n".join(got))
    print(f"{c['id']} {c['title']}\n  처음 {first[-1]}\n  맞는 답 {expect[-1]}")
    for w in c["wrong"]:
        got = run(before, w)[0]
        if w == c["code"] or got == expect:
            sys.exit(f"{c['id']}: 틀린 답이 맞는 답과 같은 출력을 내거나 처음 코드와 같아요\n{w}")
        if not got[-1].startswith("SyntaxError") and command(w) != got:  # 문법 오류는 셀이 먼저 멈춰요
            sys.exit(f"{c['id']}: 틀린 답의 출력이 명령으로 실행한 pytest와 달라요\n" + "\n".join(command(w)) + "\n---\n" + "\n".join(got))
        print(f"  틀린 답 {got[-1]}")
    out.append({**d, "expect": expect, "diff": c["hint"]})
import pytest  # noqa: E402

f = HERE.parent / "practice.json"
f.write_text(json.dumps({"v": 1, "kind": "python", "packages": ["pytest", "packaging"],
                         "source": f"176-pytest/tools/practice.py의 맞는 답을 실제 pytest {pytest.__version__}로 실행한 출력이에요. 걸린 시간은 뺐어요.", "cells": out},
                        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("셀", sum("expect" in c for c in out), "개, Python", sys.version.split()[0], "pytest", pytest.__version__)
