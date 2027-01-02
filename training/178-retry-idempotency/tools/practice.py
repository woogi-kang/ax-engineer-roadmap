"""이 강의의 실습 칸을 만들어 practice.json에 저장해요.

    PSQL=psql경로 python3 tools/practice.py 포트

- SQL 칸은 그 포트의 PostgreSQL(이 스크립트만 쓰는 shop_demo)에서 psql로, 파이썬 칸은 이 파이썬으로 실행해요. 처음 코드와 흔한 틀린 답도 실행해서
  맞는 답과 다른 결과가 나오는지 확인해요. 브라우저 엔진과 같은지는 site/scripts/practice-check.mjs가 확인해요.
- 터미널 칸은 tools/demo.py가 tools/out/에 남긴 화면을 그대로 옮겨요.
"""
import json
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
PSQL = [os.environ.get("PSQL", "psql"), "-X", "-h", "localhost", "-p", sys.argv[1], "-U", "postgres", "-d", "shop_demo"]
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "PSQL_PAGER": "cat", "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
SETUP = """DROP TABLE IF EXISTS shop_order, dead_letter;
CREATE TABLE shop_order (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id INTEGER NOT NULL,
    qty INTEGER NOT NULL CHECK (qty > 0),
    idem_key TEXT NOT NULL UNIQUE
);
CREATE TABLE dead_letter (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    idem_key TEXT NOT NULL UNIQUE,
    body TEXT NOT NULL,
    reason TEXT NOT NULL,
    tries INTEGER NOT NULL,
    resent_at TIMESTAMPTZ
);
"""


def run_sql(code):
    """문장마다 프롬프트를 붙인 psql 화면을 반환해요."""
    subprocess.run([*PSQL, "-q"], input="SET client_min_messages = warning;\n" + SETUP, text=True, env=ENV, check=True, capture_output=True)
    stmts = [s.strip("\n") + ";" for s in code.strip().rstrip(";").split(";\n")]
    feed = "\\set PROMPT1 ''\n\\set PROMPT2 ''\n" + "".join(f"\\echo @@{i}\n{s}\n" for i, s in enumerate(stmts))
    r = subprocess.run(PSQL, input=feed, text=True, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
    lines = []
    for s, got in zip(stmts, re.split(r"@@\d+\n", r.stdout)[1:], strict=True):
        depth = 0
        for i, t in enumerate(s.split("\n")):
            lines.append(f"shop_demo{'=' if i == 0 else '(' if depth else '-'}# {t}")
            depth += t.count("(") - t.count(")")
        lines += [x.rstrip() for x in got.removesuffix("\n").split("\n")]
    while not lines[-1]:
        lines.pop()
    return lines


def run_py(before, code):
    r = subprocess.run([sys.executable, "-c", "\n".join([*before, code])], text=True, env=ENV, capture_output=True, timeout=30)
    return (r.stdout + (r.stderr.strip().split("\n")[-1] if r.returncode else "")).rstrip("\n").split("\n")


def steps(name, ps="", cwd="", note=""):
    """tools/out의 화면을 명령마다 나눠요."""
    o = []
    for t in (OUT / f"{name}.txt").read_text("utf-8").rstrip("\n").split("\n"):
        m = re.match(r"(\$|shop_demo=#) (.*)", t)
        if m:
            o.append({"cmd": m[2], "out": [], **({"ps": "shop_demo=#"} if m[1] != "$" else {"cwd": "~/retry-lab"})})
        elif re.match(r"shop_demo[-(]# ", t):
            o[-1]["cmd"] += "\n" + t.split("# ", 1)[1]
        else:
            o[-1]["out"].append(t)
    if note:
        o[-1]["note"] = note
    return o


P1, P2, P3, P4, P5 = "응답이 오지 않은 주문", "ON CONFLICT", "멱등 키", "기다렸다 다시 보내기", "실패한 주문 모아 두기"
PAGE = {s: i + 1 for i, s in enumerate(json.loads((HERE.parent / "slides/deck.json").read_text("utf-8"))["order"])}
CELLS = []


def cell(id, kind, slide, part, title, code, fix=None, wrong=(), hint="", before=""):
    """fix가 있으면 고쳐 보는 칸이에요. 처음 코드를 보여 주고, expect에는 맞는 답의 출력을 넣어요."""
    code, fix, before = code.strip("\n"), (fix or code).strip("\n"), before.strip("\n")
    run = run_sql if kind == "sql" else lambda c: run_py([before], c)
    expect = run(fix)
    if fix != code:
        for w in [code, *wrong]:
            got = run(w.strip("\n"))
            if got == expect:
                sys.exit(f"{id}: 틀린 답이 맞는 답과 같은 화면이에요\n{w}")
            print(f"{id} 틀린 답 → {[t for t in got if 'ERROR' in t or 'Error' in t] or got[-1]}")
    print(f"{id} {title}\n   " + "\n   ".join(expect))
    base = {"kind": kind, "chain": id, "page": PAGE[slide], "part": part}
    if before:
        CELLS.append({"id": id + "0", **base, "title": "준비", "code": before, "hidden": True})
    CELLS.append({"id": id, **base, "title": title, "code": code, "expect": expect, **({"diff": hint} if hint else {}),
                  "check": {"fix": fix, "wrong": [w.strip("\n") for w in wrong]} if fix != code else None})


def replay(id, slide, part, title, *s):
    CELLS.append({"id": id, "kind": "replay", "page": PAGE[slide], "part": part, "title": title, "steps": [x for g in s for x in g]})


# ---- 1. 응답이 오지 않은 주문
replay("lost", "lost", P1, "응답이 없어서 한 번 더 보낸 뒤 저장된 주문 수 확인하기",
       steps("lost", note="첫 번째 요청은 시간 초과로 끝났고 두 번째 요청에는 응답이 왔어요. 테이블을 조회해서 몇 건인지 확인해요."),
       steps("lost-db", note="두 건이에요. 첫 번째 주문도 저장됐고 응답만 오지 않았어요."))

# ---- 2. ON CONFLICT
A = """INSERT INTO shop_order (idem_key, product_id, qty)
VALUES ('k-1', 1, 2);
INSERT INTO shop_order (idem_key, product_id, qty)
VALUES ('k-1', 1, 2)
ON CONFLICT (product_id) DO NOTHING;
SELECT count(*) FROM shop_order;"""
cell("target", "sql", "target", P2, "오류가 나는 ON CONFLICT 고치기", A, A.replace("(product_id) DO", "(idem_key) DO"), [A.replace("(product_id) DO", "(id) DO"), A.replace("(product_id) DO", "(idem_key, product_id) DO")],
     "직접 고쳐 보는 칸이에요. 두 번째 INSERT의 ON CONFLICT 괄호 안만 바꿔서 오류 없이 INSERT 0 0이 나오게 하세요. 괄호에는 UNIQUE를 건 열을 적어야 해요.")
cell("return", "sql", "returning", P2, "RETURNING으로 새로 저장됐는지 확인하기", """INSERT INTO shop_order (idem_key, product_id, qty)
VALUES ('k-1', 1, 2)
ON CONFLICT (idem_key) DO NOTHING
RETURNING id;
INSERT INTO shop_order (idem_key, product_id, qty)
VALUES ('k-1', 1, 2)
ON CONFLICT (idem_key) DO NOTHING
RETURNING id;
INSERT INTO shop_order (idem_key, product_id, qty)
VALUES ('k-2', 1, 2)
ON CONFLICT (idem_key) DO NOTHING
RETURNING id;""")

# ---- 3. 멱등 키
replay("three", "three", P3, "응답이 두 번 오지 않아 같은 키로 다시 보내기",
       steps("three", note="세 번째 요청에 응답이 왔어요. 1번은 첫 번째 요청에서 저장한 주문이에요."), steps("three-db", note="세 번 보냈지만 한 건만 저장됐어요."))
SERVER = '''
table = {}  # 키마다 주문을 하나씩 저장해요
answers = []
made = []

def new_key():
    made.append(f"k-{len(made) + 1}")
    return made[-1]

def post_order(key, order):
    status = answers.pop(0) if answers else 201
    if status in (None, 201):
        table.setdefault(key, order)
    return status
'''
B = '''order = {"productId": 1, "qty": 2}

for n in range(1, 4):
    key = new_key()
    status = post_order(key, order)
    print(n, key, status)

print("저장된 주문:", len(table))'''
cell("newkey", "python", "newkey", P3, "다시 보낼 때마다 주문이 늘어나는 코드 고치기", B,
     B.replace("    key = new_key()\n", "").replace("for n in", "key = new_key()\nfor n in"),
     [B.replace("    key = new_key()\n", "").replace('    print(n, key, status)', '    print(n, key, status)\n    key = new_key()').replace("for n in", "key = new_key()\nfor n in"),
      B.replace("range(1, 4)", "range(1, 2)")],
     "직접 고쳐 보는 칸이에요. 연습용 서버는 처음 두 번은 주문을 저장하고도 응답하지 않아요(None). 코드 한 줄을 옮겨서, 세 번 보내도 한 건만 저장되게 하세요. new_key()는 호출할 때마다 k-1, k-2처럼 새 키를 반환해요.",
     SERVER + "\nanswers[:] = [None, None, 201]")

# ---- 4. 기다렸다 다시 보내기
W = '''def worth_retry(status):
    return status is None or status >= 400

for status in (None, 503, 429, 408, 400, 422):
    print(status, "다시" if worth_retry(status) else "그만")'''
R = "status is None or status >= 500 or status in (408, 429)"
cell("which", "python", "which", P4, "다시 보낼 오류만 고르기", W, W.replace("status is None or status >= 400", R),
     [W.replace("status is None or status >= 400", "status is None or status >= 500"), W.replace("status is None or status >= 400", "status >= 500 or status in (408, 429) or status is None")],
     "직접 고쳐 보는 칸이에요. 지금은 400과 422도 다시 보내요. return 줄을 고쳐 앞의 네 개만 다시 보내게 하세요. status is None은 맨 앞에 둬요. None을 숫자와 먼저 비교하면 오류가 나요.")
L = '''def send(key, order, tries=4):
    wait = 1
    for n in range(1, tries + 1):
        status = post_order(key, order)
        print(f"{n}번째: {status}")
        if status == 201:
            return status, n
        print(f"  길어야 {wait}초 쉬어요")
        wait = wait * 2

for key, product_id in (("k-1", 1), ("k-2", 3)):
    status, n = send(key, {"productId": product_id, "qty": 2})
    print(f"{key} {n}번 보내고 끝: {status}")'''
cell("stop", "python", "loop", P4, "네 번째에도 실패하면 결과를 반환하고 끝내기", L, L.replace("if status == 201:", "if n == tries or status == 201:"),
     [L.replace("if status == 201:", "if n == tries and status == 201:"), L.replace("if status == 201:", "if n > tries or status == 201:"), L.replace("if status == 201:", "if n == tries:")],
     "직접 고쳐 보는 칸이에요. 연습용 서버는 k-1의 두 번째 요청에 201을 보내고, k-2에는 503만 보내요. 네 번째도 실패하면 쉬지 않고 바로 결과를 반환하게 if 줄을 고치세요. 201이면 바로 끝나는 동작은 그대로 둬요. 결과를 바로 볼 수 있게 time.sleep은 뺐어요.",
     SERVER + "\nanswers[:] = [503, 201] + [503] * 10")

# ---- 5. 실패한 주문 모아 두기
U = """INSERT INTO dead_letter (idem_key, body, reason, tries)
VALUES ('k1-0001', '{}', '503', 4);
INSERT INTO dead_letter (idem_key, body, reason, tries)
VALUES ('k1-0001', '{}', 'timed out', 4)
ON CONFLICT (idem_key) DO UPDATE
SET reason = excluded.reason, tries = excluded.tries;
SELECT idem_key, reason, tries FROM dead_letter;"""
cell("upsert", "sql", "upsert", P5, "보낸 횟수를 더해서 저장하기", U, U.replace("tries = excluded.tries", "tries = dead_letter.tries + excluded.tries"),
     [U.replace("tries = excluded.tries", "tries = tries + excluded.tries"), U.replace("tries = excluded.tries", "tries = dead_letter.tries")],
     "직접 고쳐 보는 칸이에요. 네 번씩 두 차례 보냈으니 tries가 8이어야 하는데 4예요. SET에서 tries = 뒤를 고치세요. 테이블에 있던 값은 dead_letter.tries, 이번에 넣으려던 값은 excluded.tries예요.")
replay("resend", "resend", P5, "실패한 주문을 다시 보내고, 400을 받은 주문은 고쳐서 새 키로 보내기",
       steps("resend1", note="첫째 주문은 처음에 저장한 1번을 받았어요. 둘째 주문은 내용을 고치지 않아서 또 400이에요."), steps("fix", note="상품을 고치면 다른 주문이 되니 키도 새로 적었어요."),
       steps("resend2"), steps("final-db", note="주문 세 개가 한 행씩 있어요."))

checks = {c["id"]: c.pop("check") for c in CELLS if c.get("check")}
for c in CELLS:
    c.pop("check", None)
version = subprocess.run([*PSQL, "-Atc", "SHOW server_version"], text=True, env=ENV, capture_output=True, check=True).stdout.split()[0]
data = {"v": 1, "kind": "sql", "source": f"178-retry-idempotency/tools/practice.py. SQL은 PostgreSQL {version} psql, 파이썬은 {sys.version.split()[0]}, 터미널은 tools/demo.py의 화면이에요.",
        "prompt": "shop_demo", "setup": SETUP, "cells": CELLS}
(HERE.parent / "practice.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
if len(sys.argv) > 2:  # 브라우저 엔진으로도 맞는 답과 틀린 답을 돌려 볼 때 써요
    pathlib.Path(sys.argv[2]).write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding="utf-8")
print("칸", sum(not c.get("hidden") for c in CELLS), "개")
