"""Runs every command of FastAPI 30강 against real servers and saves what they printed to tools/out/*.txt.
How to set up the containers: ../../tools/formatlab.py. Also needs node and jsdom (NODE_PATH). Takes about a minute and a half."""

import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from formatlab import Lab  # noqa: E402

lab = Lab(__file__)
BOSS, ME = '-H "Authorization: Bearer $BOSS"', '-H "Authorization: Bearer $TOKEN"'
DOCS = "curl localhost:8000/openapi.json | uv run python -c \"import json, sys; print(list(json.load(sys.stdin)['paths']['/orders']['post']['responses']))\""

start, project = lab.make("start"), lab.make("project")
half = lab.make("project", ("main.py", ("from starlette.exceptions import HTTPException\n", ""), ("from fastapi import Depends, FastAPI\n", "from fastapi import Depends, FastAPI, HTTPException\n"),
                            ('    responses={"4XX": {"model": ErrorBody, "description": "요청을 고쳐야 해요"}},\n', "")))
bug = ("products.py", ('def read_product(product_id: int, conn=Depends(get_conn, scope="function")) -> Product:\n', 'def read_product(product_id: int, conn=Depends(get_conn, scope="function")) -> Product:\n    stock = 10 / (product_id - 4)\n'))
start_bug, project_bug = lab.make("start", bug), lab.make("project", bug)


def order(product, qty=None):
    body = f'{{"productId": {product}}}' if qty is None else f'{{"productId": {product}, "qty": {qty}}}'
    return f"curl -i localhost:8000/orders {ME} --json '{body}'"


def shop(d, name, off=False):
    r = subprocess.run(["node", os.path.join(lab.here, "shop.js")] + (["1"] if off else []), env={**lab.env, "BASE": f"http://localhost:{lab.port}", "PG_CONTAINER": lab.box}, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    lab.save(name, r.stdout)


def same(d, tag, t):
    """The six failures every version is asked for."""
    lab.sh(d, order(2), tag + "_sold", **t)
    lab.sh(d, order(1, 0), tag + "_qty", **t)
    lab.sh(d, "curl -i localhost:8000/products/99", tag + "_none")
    lab.sh(d, "curl -i localhost:8000/product", tag + "_address")
    lab.sh(d, "curl -i localhost:8000/orders", tag + "_login")
    lab.sh(d, """curl -i localhost:8000/users --json '{"name": "bada", "password": "sea-1"}'""", tag + "_password")


lab.seed(start)
lab.sh(start, "uv run pytest", "test_start")
lab.sh(project, "uv run pytest", "test_project")
with lab.server(start) as s:
    same(start, "old", s.tokens())
    lab.sh(start, DOCS, "docs_old")
    lab.seed(start)
    shop(start, "shop_start")
with lab.server(start_bug) as s:
    lab.sh(start_bug, "curl -i localhost:8000/products/4", "old_bug")
with lab.server(project) as s:
    t = s.tokens()
    same(project, "new", t)
    lab.sh(project, """curl -i localhost:8000/orders -H "Authorization: Bearer old" --json '{"productId": 1}'""", "new_expired")
    lab.sh(project, 'curl -i localhost:8000/token -d "username=haneul" -d "password=wrong-pass"', "new_wrong")
    lab.sh(project, f"""curl -i localhost:8000/products {BOSS} --json '{{"price": 0}}'""", "new_two", **t)
    lab.sh(project, DOCS, "docs_new")
    lab.sh(project, "curl -i -X DELETE localhost:8000/orders", "new_method")
    lab.seed(project)
    shop(project, "shop_project", True)
    time.sleep(1)
with lab.server(project_bug) as s:
    lab.sh(project_bug, "curl -i localhost:8000/products/4", "new_bug")
    number = open(os.path.join(lab.out, "new_bug.txt"), encoding="utf-8").read().split('"requestId":"')[1][:8]
    lab.save("bug_log", "\n".join(s.lines(number)))
    lab.save("bug_error", "\n".join(s.lines("ZeroDivisionError")))
with lab.server(half) as s:
    lab.sh(half, "curl -i localhost:8000/product", "half_address")
    lab.sh(half, "curl -i localhost:8000/products/99", "half_none")
    lab.sh(half, DOCS, "docs_half")
lab.versions()
lab.close()
