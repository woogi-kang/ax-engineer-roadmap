"""Runs every command of "규칙을 웹에서 떼어 내기" for real and saves the outputs to tools/out/res.json.

- The project is ../start copied to a scratch folder as ~/practice/cafe-layers. The files the lesson writes are in tools/steps
  (the versions on the way) and tools/end (the last ones); each step puts its files in and runs the tests again.
- PostgreSQL is a running postgres:18 container my-pg (port 5432, password cafe1234); the script makes layers_demo and
  layers_test if they are missing and loads cafe.sql, which DROPS their tables. Redis is a running redis:8 container my-redis:
  number 2 is emptied at the start, the tests empty number 1.
- The server is `uv run fastapi run` on port 8000. SECRET_KEY comes from the environment, never from a file.
- A timed command runs three times and the run with the median time is kept.
Usage: python3 tools/demo.py        env: UV, UV_PYTHON
"""
import json, os, re, secrets, shutil, signal, statistics, subprocess, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
UV = os.environ.get("UV") or shutil.which("uv")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l219-"))
PROJ = os.path.join(WORK, "cafe-layers")
SHOW = "/Users/haneul/practice/cafe-layers"
ENV = {**os.environ, "NO_COLOR": "1", "TZ": "Asia/Seoul", "COLUMNS": "66", "SECRET_KEY": secrets.token_hex(32),
       "PATH": os.path.dirname(UV) + ":" + os.environ["PATH"]}
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {}}
QUEUE = "docker exec my-redis redis-cli -n 2 LLEN jobs:waiting"


def show(t):
    t = t.replace(PROJ, SHOW)
    t = re.sub(r"/[^\s\"]*?/(cpython-3)", r"/Users/haneul/.local/share/uv/python/\1", t)
    return "\n".join(l.rstrip() for l in t.rstrip("\n").split("\n"))


def sh(cmd):
    r = subprocess.run(["bash", "-c", cmd], cwd=PROJ, env=ENV, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return show(r.stdout)


def step(scene, *cmds, shown=None):
    for c in cmds:
        out = sh(c)
        RES["scenes"].setdefault(scene, []).append({"cmd": shown or c, "out": out})
        print(f"[{scene}] $ {shown or c}\n{out[-700:]}\n", flush=True)
    return out


def read(path):
    return open(path, encoding="utf-8").read()


def put(folder, *names):
    for n in names:
        text = read(os.path.join(HERE, folder, n))
        with open(os.path.join(PROJ, n), "w", encoding="utf-8") as f:
            f.write(text)
        RES["code"][f"{folder}/{n}"] = text


def write(name, text):
    with open(os.path.join(PROJ, name), "w", encoding="utf-8") as f:
        f.write(text)


FIRST_TRY = '''import sys

from fastapi import BackgroundTasks

from db import connect, pool
from models import OrderIn
from orders import create_order

order = OrderIn(menuId=int(sys.argv[1]), qty=int(sys.argv[2]))

with pool:
    with connect() as conn:
        print(create_order(order, BackgroundTasks(), {"id": 1}, conn))
'''


def main():
    shutil.copytree(os.path.join(CH, "start"), PROJ)
    write(".env", re.sub(r"SECRET_KEY=.*\n", "", read(os.path.join(PROJ, ".env.example"))).replace("여기에_비밀번호", "cafe1234"))
    for f in ("orders.py", "models.py", "menus.py", "test_orders.py", "cafe.sql", ".env.example"):
        RES["code"]["start/" + f] = read(os.path.join(CH, "start", f))
    for db in ("layers_demo", "layers_test"):
        subprocess.run(f'docker exec my-pg psql -U postgres -c "CREATE DATABASE {db}"', shell=True, capture_output=True)
        step("load", f"docker exec -i my-pg psql -U postgres -d {db} < cafe.sql")
    sh("docker exec my-redis redis-cli -n 2 FLUSHDB")
    sh("uv sync")
    step("start_tests", "uv run pytest -q")

    # 1. the phone order with yesterday's function
    write("first_try.py", FIRST_TRY)
    RES["code"]["first_try.py"] = FIRST_TRY
    step("first", "uv run first_try.py 2 1", "uv run first_try.py 3 2", 'docker exec my-pg psql -U postgres -d layers_demo -c "SELECT * FROM orders"', QUEUE)

    # 2. rules, 3. store and service: the tests after every step
    put("steps/1-rules", "order_rules.py", "orders.py")
    step("rule_alone", """uv run python -c "from order_rules import check_order; check_order({'name': '모카', 'soldOut': False}, 3)\"""", """uv run python -c "from order_rules import check_order; check_order({'name': '라떼', 'soldOut': True}, 2)\"""")
    step("t_rules", "uv run pytest -q")
    put("steps/2-store", "orders.py")
    put("end", "order_store.py")
    step("t_store", "uv run pytest -q")
    put("steps/3-service", "order_service.py")
    put("end", "orders.py")
    step("t_service", "uv run pytest -q")

    # 4. two doors
    os.remove(os.path.join(PROJ, "first_try.py"))
    put("end", "phone_order.py")
    step("phone", "uv run phone_order.py 2 1", "uv run phone_order.py 3 2", QUEUE)
    srv = subprocess.Popen([UV, "run", "fastapi", "run"], cwd=PROJ, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        for _ in range(80):
            if sh("curl -s -o /dev/null -w '%{http_code}' localhost:8000/") == "200":
                break
            time.sleep(0.25)
        J = '-H "Content-Type: application/json"'
        step("web", f"""curl -X POST -s localhost:8000/users {J} -d '{{"name": "haneul", "password": "cafe-pass-1"}}'""")
        token = json.loads(sh('curl -X POST -s localhost:8000/token -d "username=haneul" -d "password=cafe-pass-1"'))["access_token"]

        def order(scene, body):
            c = f"""curl -X POST -s localhost:8000/orders -H "Authorization: Bearer $TOKEN" {J} -d '{body}'"""
            ENV["TOKEN"] = token
            step(scene, c)

        order("web", '{"menuId": 2, "qty": 1}')
        order("web", '{"menuId": 3, "qty": 2}')
        order("web", '{"menuId": 3, "qty": 50}')
        step("web_queue", QUEUE)
    finally:
        os.killpg(srv.pid, signal.SIGINT)
        srv.wait(20)

    # 5. fifty cups by phone: only the web door looked at qty
    step("fifty", "uv run phone_order.py 3 50")
    put("end", "order_rules.py", "order_service.py", "models.py")
    step("fifty_fixed", "uv run phone_order.py 3 50")
    step("t_qty", "uv run pytest -q")

    # 6. the rule alone, and the direction
    put("end", "test_order_rules.py", "test_layers.py")
    for name, cmd in (("time_rules", "uv run pytest -q test_order_rules.py"), ("time_orders", "uv run pytest -q test_orders.py")):
        runs = [sh(cmd) for _ in range(3)]
        secs = [float(re.search(r"in ([\d.]+)s", o).group(1)) for o in runs]
        RES["scenes"][name] = [{"cmd": cmd, "out": runs[secs.index(statistics.median(secs))]}]
        RES["facts"][name] = secs
        print(name, secs)
    step("t_all", "uv run pytest -q")
    good = read(os.path.join(PROJ, "order_rules.py"))
    bad = "from fastapi import HTTPException\n\n" + good.replace(
        'raise OrderError(f"{menu[\'name\']}는 품절이에요")', 'raise HTTPException(status_code=400, detail=f"{menu[\'name\']}는 품절이에요")')
    assert bad.count("HTTPException") == 2
    write("order_rules.py", bad)
    RES["code"]["bad/order_rules.py"] = bad
    step("t_bad_orders", "uv run pytest -q test_orders.py")
    step("phone_bad", "uv run phone_order.py 2 1")
    step("t_bad_rules", "uv run pytest -q test_order_rules.py")
    step("t_bad", "uv run pytest -q test_layers.py")
    write("order_rules.py", good)
    step("t_end", "uv run pytest -q")

    # the store without the web: count of lines, and the third door
    n = lambda f: len(read(os.path.join(PROJ, f)).rstrip("\n").split("\n"))
    RES["facts"]["lines"] = {"before": len(RES["code"]["start/orders.py"].rstrip("\n").split("\n")), **{f: n(f) for f in ("orders.py", "order_rules.py", "order_service.py", "order_store.py", "phone_order.py")}}
    V = json.loads(sh("uv run python -c \"import json, platform, importlib.metadata as m; print(json.dumps({'python': platform.python_version(), **{p: m.version(p) for p in ('fastapi', 'psycopg', 'psycopg-pool', 'pydantic', 'pytest', 'redis')}}))\""))
    RES["versions"] = {**V, "uv": sh("uv --version"), "postgres": sh("docker exec my-pg psql -U postgres -tAc 'SHOW server_version'"), "redis-server": sh("docker exec my-redis redis-server --version")}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(RES["versions"], ensure_ascii=False), RES["facts"])


try:
    main()
finally:
    shutil.rmtree(WORK, ignore_errors=True)
