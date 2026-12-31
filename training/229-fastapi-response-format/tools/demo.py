"""Runs every command of FastAPI 29강 against real servers and saves what they printed to tools/out/*.txt.
How to set up the containers: ../../tools/formatlab.py. Also needs node and jsdom (NODE_PATH). Takes about a minute."""

import json
import os
import re
import statistics
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from formatlab import Lab  # noqa: E402

lab = Lab(__file__)
BOSS, ME = '-H "Authorization: Bearer $BOSS"', '-H "Authorization: Bearer $TOKEN"'
FRONT = """node -e 'fetch("http://localhost:8000/products").then((res) => res.json()).then((products) => console.log(products.filter((p) => !p.soldOut).length + "개를 살 수 있어요"))'"""
OK_CHECK = """node -e 'fetch("http://localhost:8000/wrapped/products/99").then(async (res) => console.log(res.status, "res.ok =", res.ok, await res.text()))'"""

start, project = lab.make("start"), lab.make("project")
READ = 'sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"'
cost = lab.make("project", ("products.py", (READ, READ.replace("{PRODUCT_COLS}", "{PRODUCT_COLS}, cost"))))
leak = lab.make("project", ("products.py", (READ, READ.replace("{PRODUCT_COLS}", "{PRODUCT_COLS}, cost")), ("from pydantic import ValidationError\n", "from fastapi.responses import JSONResponse\nfrom pydantic import ValidationError\n"),
                            ('raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")\n    return product\n\n\n@router.post("", ', 'raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")\n    return JSONResponse(product)\n\n\n@router.post("", ')))
no_null = lab.make("project", ("products.py", ('@router.get("/{product_id}")\n', '@router.get("/{product_id}", response_model_exclude_none=True)\n')))
broken = lab.make("project", ("products.py", ('def read_products(maxPrice: int | None = None) -> list[Product]:', 'def read_products(maxPrice: int | None = None) -> Page[Product]:'), ("        save(\"products\", products, 60)\n    return products\n", "        save(\"products\", products, 60)\n    return {\"items\": products}\n"),
                              ("from models import NumberedPage, ", "from models import NumberedPage, Page, ")))
always200 = lab.make("project", ("wrapped.py", ("        response.status_code = error.status_code\n", "")))


def screen(d, name):
    r = subprocess.run(["node", os.path.join(lab.here, "orders.js")], env={**lab.env, "BASE": f"http://localhost:{lab.port}"}, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    lab.save(name, r.stdout)


def psql(sql, name=None):
    r = subprocess.run(["docker", "exec", lab.box, "psql", "-U", "postgres", "-d", "format_demo", "-c", sql], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    if name:
        lab.save(name, f"$ {sql}\n{r.stdout}")
    return r.stdout


lab.seed(start)
lab.sh(start, "uv run pytest", "test_start")
lab.sh(project, "uv run pytest", "test_project")
broken_tests = lab.make("start", add={"orders.py": open(os.path.join(project, "orders.py"), encoding="utf-8").read(), "models.py": open(os.path.join(project, "models.py"), encoding="utf-8").read()})
lab.sh(broken_tests, "uv run pytest", "test_changed")

with lab.server(start) as s:
    t = s.tokens()
    lab.sh(start, f'curl "localhost:8000/orders?limit=2" {ME}', "list_first", **t)
    lab.sh(start, f'curl "localhost:8000/orders?limit=2&before=3" {ME}', "list_last", **t)
    lab.sh(start, f'curl "localhost:8000/orders?limit=2&before=1" {ME}', "list_empty", **t)
    lab.sh(start, FRONT, "front_ok")
    screen(start, "screen_start")
with lab.server(project) as s:
    t = s.tokens()
    lab.sh(project, f'curl "localhost:8000/orders?limit=2" {ME}', "page_first", **t)
    lab.sh(project, f'curl "localhost:8000/orders?limit=2&before=3" {ME}', "page_last", **t)
    lab.sh(project, f'curl "localhost:8000/orders?limit=1" {ME}', "page_one", **t)
    lab.sh(project, f'curl "localhost:8000/orders" {BOSS} | uv run python -c "import json, sys; page = json.load(sys.stdin); print(len(page[\'items\']), page[\'nextBefore\'])"', "page_20", **t)
    lab.sh(project, 'curl "localhost:8000/v2/products?page=1&size=3"', "v2_1")
    lab.sh(project, 'curl "localhost:8000/v2/products?page=2&size=3"', "v2_2")
    lab.sh(project, "curl localhost:8000/products/1", "plain_one")
    lab.sh(project, f'curl "localhost:8000/wrapped/orders?limit=1" {ME}', "wrap_list", **t)
    lab.sh(project, "curl localhost:8000/wrapped/products/1", "wrap_one")
    lab.sh(project, "curl -i localhost:8000/wrapped/products/99", "wrap_404")
    lab.sh(project, OK_CHECK, "ok_404")
    lab.sh(project, FRONT, "front_after")
    lab.sh(project, "curl localhost:8000/openapi.json | uv run python -c \"import json, sys; doc = json.load(sys.stdin); print([name for name in doc['components']['schemas'] if 'Page' in name]); print(doc['paths']['/products']['get']['deprecated'])\"", "docs")
    screen(project, "screen_project")
    psql("SELECT id FROM orders ORDER BY id DESC LIMIT 3 OFFSET 0", "drift_1")
    lab.sh(project, f"""curl localhost:8000/orders {ME} --json '{{"productId": 1}}'""", "drift_order", **t)
    psql("SELECT id FROM orders ORDER BY id DESC LIMIT 3 OFFSET 3", "drift_2")
    psql("SELECT id FROM orders WHERE id < 18 ORDER BY id DESC LIMIT 3", "drift_3")
with lab.server(cost):
    lab.sh(cost, "curl localhost:8000/products/1", "cost_safe")
with lab.server(leak):
    lab.sh(leak, "curl localhost:8000/products/1", "cost_leak")
with lab.server(no_null):
    lab.sh(no_null, "curl localhost:8000/products/1", "no_null_1")
    lab.sh(no_null, "curl localhost:8000/products/2", "no_null_2")
with lab.server(broken):
    lab.sh(broken, "curl localhost:8000/products", "broken_list")
    out = lab.sh(broken, FRONT)
    lab.save("front_broken", "$ " + FRONT + "\n" + "\n".join(l for l in out.split("\n") if "TypeError" in l))
with lab.server(always200):
    lab.sh(always200, "curl -i localhost:8000/wrapped/products/99", "wrap_200")
    lab.sh(always200, OK_CHECK, "ok_200")

# how long each way of paging takes in a table of a million orders
psql("CREATE TABLE big_orders AS SELECT n AS id, n % 5000 + 1 AS user_id, 1 AS qty FROM generate_series(1, 1000000) AS n")
psql("ALTER TABLE big_orders ADD PRIMARY KEY (id)")
psql("CREATE INDEX big_orders_user_idx ON big_orders (user_id, id)")
psql("VACUUM ANALYZE big_orders")


def ms(sql):
    times = [float(re.search(r"Execution Time: ([\d.]+)", psql("EXPLAIN ANALYZE " + sql))[1]) for _ in range(11)]
    return statistics.median(times)


Q = {"count": "SELECT count(*) FROM big_orders", "count_mine": "SELECT count(*) FROM big_orders WHERE user_id = 7", "page_1": "SELECT * FROM big_orders ORDER BY id DESC LIMIT 20 OFFSET 0",
     "page_far": "SELECT * FROM big_orders ORDER BY id DESC LIMIT 20 OFFSET 900000", "cursor_far": "SELECT * FROM big_orders WHERE id < 100001 ORDER BY id DESC LIMIT 21"}
lab.save("speed", json.dumps({k: ms(v) for k, v in Q.items()}))
psql("DROP TABLE big_orders")
lab.versions()
lab.close()
