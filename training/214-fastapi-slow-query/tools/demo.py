"""Runs every command of FastAPI 20강 (느린 조회 찾아 고치기) for real and saves the outputs to tools/out/res.json.

The project starts as ~/shop-api stands at the end of 19강 (s209) and ends as s214. many_orders.sql puts 1,000,000 orders in.
PostgreSQL settings (log_min_duration_statement, log_statement) are turned on for a scene and reset after it.
Usage: PG_CONTAINER=lab-pg PG_PORT=55414 REDIS_CONTAINER=lab-rd REDIS_PORT=56414 API_PORT=8064 UV=… python3 tools/demo.py
"""
import os, re, statistics, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import Lab, edit, step_file

lab = Lab(__file__, start="s209", end="s214", api=8064)
FILES = {f: open(os.path.join(lab.ch, f), encoding="utf-8").read() for f in ("many_orders.sql", "load.py")}
lab.code.update(FILES)
OLD, NEW = step_file("s209", "orders.py"), step_file("s214", "orders.py")
lab.code["s209/orders.py"] = OLD

# orders.py on the way: LIMIT only, then a page, then the product name asked order by order
READ_OLD = OLD[OLD.index('@router.get("")'):OLD.index('@router.post("", status')]
READ_NEW = NEW[NEW.index('@router.get("")'):NEW.index('@router.post("", status')]
V = {}
V["page"] = OLD.replace("Depends, HTTPException\n", "Depends, HTTPException, Query\n").replace('tags=["주문"])\n', 'tags=["주문"])\nLAST_ID = 2_147_483_647\n').replace(READ_OLD, '''@router.get("")
def read_orders(
    limit: int = Query(default=20, ge=1, le=100),
    before: int = LAST_ID,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> list[Order]:
    if user["isAdmin"]:
        sql = f"SELECT {ORDER_COLS} FROM orders WHERE id < %s ORDER BY id DESC LIMIT %s"
        return conn.execute(sql, (before, limit)).fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s AND id < %s ORDER BY id DESC LIMIT %s"
    return conn.execute(sql, (user["id"], before, limit)).fetchall()


''')
V["loop"] = edit(V["page"].replace("import Order, OrderIn, OrderPatch", "import Order, OrderIn, OrderLine, OrderPatch"), (") -> list[Order]:", ") -> list[OrderLine]:"),
                 ("        return conn.execute(sql, (before, limit)).fetchall()\n", "        orders = conn.execute(sql, (before, limit)).fetchall()\n"),
                 ('    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id', '    else:\n        sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id'),
                 ('    return conn.execute(sql, (user["id"], before, limit)).fetchall()\n', '''        orders = conn.execute(sql, (user["id"], before, limit)).fetchall()
    for order in orders:
        sql = "SELECT name FROM products WHERE id = %s"
        order["productName"] = conn.execute(sql, (order["productId"],)).fetchone()["name"]
    return orders
'''))
lab.code.update({"v/" + k: v for k, v in V.items()})

ADMIN = 'curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\\n" localhost:8000/orders -H "Authorization: Bearer $BOSS"'
CUSTOMER = ADMIN.replace("$BOSS", "$CUSTOMER")
LOAD = "TOKEN=$CUSTOMER uv run load.py 50 500 /orders"
MINE = "SELECT id, product_id, qty, status FROM orders WHERE user_id = 1"
LOGS = "docker logs --since 1m my-pg"


def setting(name, value=None):
    q = f"ALTER SYSTEM SET {name} = '{value}'" if value is not None else f"ALTER SYSTEM RESET {name}"
    lab.psql("", [q, "SELECT pg_reload_conf()"], keep=False)
    time.sleep(0.5)


lab.project()
lab.sql_file(step_file("s209", "shop.sql"))
for f, t in FILES.items():
    lab.write(f, t)
lab.versions()

# ---- part 1: four orders, then a million ----
srv = lab.server()
lab.people()
for n in (1, 3, 4, 1):
    lab.sh("curl -s -X POST localhost:8000/orders -H \"Authorization: Bearer $CUSTOMER\" -H 'Content-Type: application/json' -d '{\"productId\": %d}'" % n)
srv.new_lines()
lab.timed("few", [ADMIN], srv=srv)
t0 = time.time()
r = subprocess.run(["docker", "exec", "-i", lab.pg, "psql", "-U", "postgres", "-d", "shop_demo"], input=FILES["many_orders.sql"], capture_output=True, text=True)
assert not r.stderr, r.stderr
lab.keep("fill", "docker exec -i my-pg psql -U postgres -d shop_demo < many_orders.sql", r.stdout.rstrip("\n"))
lab.facts["fill_seconds"] = round(time.time() - t0, 1)
lab.timed("many", [ADMIN, CUSTOMER], srv=srv)
lab.timed("load_before", [LOAD], key=lambda s: next(iter(s)))
srv.new_lines()
setting("log_min_duration_statement", "100")
time.sleep(62)
lab.sh(ADMIN)
lab.steps("slow_log", [LOGS])
setting("log_min_duration_statement")
# where the admin's seconds go: SQL alone, rows into Python dicts, models and JSON
PARTS = """
import time, psycopg
from psycopg.rows import dict_row
from pydantic import TypeAdapter
from models import Order
from settings import settings
A = TypeAdapter(list[Order])
with psycopg.connect(settings.dsn, row_factory=dict_row) as c:
    for _ in range(3):
        a = time.perf_counter(); rows = c.execute('SELECT id, product_id AS "productId", qty, status FROM orders ORDER BY id').fetchall()
        b = time.perf_counter(); body = A.dump_json(A.validate_python(rows)); d = time.perf_counter()
        print(round(b - a, 2), round(d - b, 2), len(body))
"""
lab.write("parts.py", PARTS)
rows = [[float(x) for x in l.split()] for l in lab.sh("uv run python parts.py").split("\n")]
sql_ms = lab.plan_times("admin_plan", "SELECT id, product_id, qty, status FROM orders ORDER BY id", 3)
lab.facts["admin_parts"] = {"sql_ms": sql_ms, "fetch": statistics.median(r[0] for r in rows), "json": statistics.median(r[1] for r in rows), "bytes": rows[0][2]}
print(lab.facts["admin_parts"])

# ---- part 2: ask the database how it looked ----
lab.psql("explain", ["EXPLAIN " + MINE])
lab.facts["scan_ms"] = lab.plan_times("scan", MINE)
lab.plan_times("pkey", "SELECT id, product_id, qty, status FROM orders WHERE id = 500000")
lab.psql("really", ["SELECT status FROM orders WHERE id = 1", "EXPLAIN ANALYZE UPDATE orders SET status = '완료' WHERE id = 1", "SELECT status FROM orders WHERE id = 1"])
lab.psql("safe", ["BEGIN; EXPLAIN ANALYZE UPDATE orders SET status = '접수' WHERE id = 1; ROLLBACK;", "SELECT status FROM orders WHERE id = 1"])
lab.psql("", ["UPDATE orders SET status = '접수' WHERE id = 1"], keep=False)

# ---- part 3: one index ----
lab.psql("create", ["CREATE INDEX orders_user_idx ON orders (user_id)"])
lab.facts["index_ms"] = lab.plan_times("index", MINE)
lab.timed("load_after", [LOAD], key=lambda s: next(iter(s)))
srv.new_lines()
lab.psql("describe", ["\\d orders"])
lab.psql("size", ["SELECT pg_size_pretty(pg_relation_size('orders')) AS \"표\", pg_size_pretty(pg_relation_size('orders_user_idx')) AS \"인덱스\""])

# ---- part 4: the index is there but not used ----
lab.plan_times("plus", "SELECT id, product_id, qty, status FROM orders WHERE user_id + 0 = 1")
PACKING = "SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id"
lab.plan_times("packing_before", PACKING)
lab.plan_times("packing_next", PACKING.replace("id > 0", "id > 1000004"))   # what the screen asks a second later: it knows the last number by then
lab.psql("packing_create", ["CREATE INDEX orders_status_id_idx ON orders (status, id)"])
lab.plan_times("packing_after", PACKING)
lab.plan_times("done", "SELECT id, product_id, qty, status FROM orders WHERE status = '완료'")
lab.facts["count_ms"] = lab.plan_times("count", "SELECT count(*) FROM orders")
lab.plan_times("recent_done", "SELECT id, product_id, qty, status FROM orders WHERE status = '완료' ORDER BY id DESC LIMIT 20")
lab.psql("status_count", ["SELECT status, count(*) FROM orders GROUP BY status"])
INSERT = "INSERT INTO orders (product_id, user_id, qty, unit_price) SELECT 1, 1 + n % 1000, 1, 4500 FROM generate_series(1, 100000) AS n"


def insert_ms():
    out = []
    for _ in range(5):
        r = subprocess.run(["docker", "exec", "-i", lab.pg, "psql", "-U", "postgres", "-d", "shop_demo", "-q"], input="\\timing on\nBEGIN;\n" + INSERT + ";\nROLLBACK;\n", capture_output=True, text=True).stdout
        out.append(float(re.findall(r"Time: ([\d.]+) ms", r)[1]))
    # the rolled back rows used up order numbers: give them back
    lab.psql("", ["VACUUM orders", "SELECT setval(pg_get_serial_sequence('orders', 'id'), (SELECT max(id) FROM orders))"], keep=False)
    return out


lab.facts["insert_two"] = insert_ms()
lab.psql("", ["DROP INDEX orders_user_idx, orders_status_id_idx"], keep=False)
lab.facts["insert_none"] = insert_ms()
lab.psql("", ["CREATE INDEX orders_user_idx ON orders (user_id)", "CREATE INDEX orders_status_id_idx ON orders (status, id)", "VACUUM ANALYZE orders"], keep=False)

# ---- part 5: twenty at a time ----
lab.write("db.py", step_file("s209", "db.py"))
PAGE = "SELECT id, product_id, qty, status FROM orders ORDER BY id DESC LIMIT 20"
lab.facts["offset"] = {str(n): lab.plan_times(f"offset{n}", PAGE + f" OFFSET {n}") for n in (0, 1000, 100000, 500000, 900000)}
lab.psql("tail", ["SELECT id FROM orders ORDER BY id DESC LIMIT 1 OFFSET 899999"])
last = re.findall(r"\d{4,}", lab.sc["tail"][0]["out"])[0]
lab.facts["last"] = int(last)
lab.facts["before_ms"] = lab.plan_times("before", f"SELECT id, product_id, qty, status FROM orders WHERE id < {last} ORDER BY id DESC LIMIT 20")
lab.psql("shift", ["SELECT id, status FROM orders ORDER BY id DESC LIMIT 3", "INSERT INTO orders (product_id, user_id, qty, unit_price) VALUES (1, 1, 1, 4500)", "SELECT id, status FROM orders ORDER BY id DESC LIMIT 3 OFFSET 3"])
MY20 = "SELECT id, product_id, qty, status FROM orders WHERE user_id = {} ORDER BY id DESC LIMIT 20"
lab.sh("curl -s -X POST localhost:8000/users -H 'Content-Type: application/json' -d '{\"name\": \"newbie\", \"password\": \"shop-pass-1\"}'")
new_id = int(lab.psql("", ["SELECT id FROM users WHERE name = 'newbie'"], keep=False)[0].split("\n")[2])
lab.facts["newbie"] = new_id
lab.plan_times("my20_one", MY20.format(1))
lab.plan_times("newbie_one", MY20.format(new_id))
lab.psql("two_cols", ["DROP INDEX orders_user_idx", "CREATE INDEX orders_user_id_idx ON orders (user_id, id)"])
lab.plan_times("my20_two", MY20.format(1))
lab.plan_times("newbie_two", MY20.format(new_id))
lab.write("orders.py", V["page"])
srv.stop()
srv = lab.server()
lab.timed("page", [ADMIN, CUSTOMER], srv=srv)
AUTH = ' -H "Authorization: Bearer $CUSTOMER"'
lab.steps("page_curl", ['curl "localhost:8000/orders?limit=2"' + AUTH])
two = re.findall(r'"id":(\d+)', lab.sc["page_curl"][0]["out"])
lab.steps("page_curl", [f'curl "localhost:8000/orders?limit=2&before={two[1]}"' + AUTH, 'curl "localhost:8000/orders?limit=1000000"' + AUTH])
lab.timed("load_page", [LOAD], key=lambda s: next(iter(s)))
srv.new_lines()

# ---- part 6: one request, a hundred and one queries ----
lab.put("models.py")
lab.write("orders.py", V["loop"])
srv.stop()
srv = lab.server()
setting("log_statement", "all")
time.sleep(62)
MANY = ADMIN.replace("localhost:8000/orders", '"localhost:8000/orders?limit=100"')
lab.steps("loop", [MANY, LOGS + ' 2>&1 | grep -c "SELECT name FROM products"'])
lab.steps("loop_log", [LOGS + ' 2>&1 | tail -6'])
setting("log_statement")
lab.timed("loop_time", [MANY], times=5, srv=srv)
lab.psql("ambiguous", ['SELECT id, product_id, qty, status, products.name FROM orders JOIN products ON products.id = orders.product_id LIMIT 3'])
lab.psql("join", ['SELECT orders.id, orders.qty, products.name FROM orders JOIN products ON products.id = orders.product_id ORDER BY orders.id DESC LIMIT 3'])
lab.put("db.py", "orders.py", "indexes.sql", "test_order_pages.py")
srv.stop()
srv = lab.server()
setting("log_statement", "all")
time.sleep(62)
lab.steps("joined", [MANY, LOGS + ' 2>&1 | grep -c "JOIN products"'])
setting("log_statement")
lab.timed("joined_time", [MANY], times=5, srv=srv)
lab.steps("final", ['curl "localhost:8000/orders?limit=2"' + AUTH])
lab.timed("final_time", [ADMIN, CUSTOMER], srv=srv)
lab.steps("tests", ["uv run pytest test_order_pages.py -v"], cols=100)
lab.steps("tests_all", ["uv run pytest"], cols=100)
lab.write("orders.py", NEW.replace("WHERE orders.user_id = %s AND orders.id < %s", "WHERE orders.id < %s").replace('(user["id"], before, limit)', "(before, limit)"))
lab.steps("tests_broken", ["uv run pytest -q"], cols=100)
lab.psql("undo", ["TRUNCATE orders", "DELETE FROM users WHERE name LIKE '연습고객%'"])
lab.save()
