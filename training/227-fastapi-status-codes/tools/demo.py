"""Runs every command of FastAPI 27강 against real servers and saves what they printed to tools/out/*.txt (and shop_*.json).

Needs its own database and Redis, because it stops the database (README, 강사용). Takes about a minute and a half.
Setup, from the lesson folder:
  docker run --name codes-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55427:5432 -d postgres:18
  docker run --name codes-redis -p 127.0.0.1:56327:6379 -d redis:8
  for db in codes_demo codes_test; do docker exec codes-pg createdb -U postgres $db; docker exec -i codes-pg psql -U postgres -d $db < start/shop.sql; done
  (cd start && uv sync)
  npm install --prefix /tmp/shop jsdom
Usage: PG_PORT=55427 REDIS_PORT=56327 PG_CONTAINER=codes-pg PYTHON=/path/to/.venv/bin/python NODE_PATH=/path/node_modules python3 tools/demo.py
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
PORT = int(os.environ.get("API_PORT", 8227))
PG, RD, BOX = os.environ["PG_PORT"], os.environ["REDIS_PORT"], os.environ["PG_CONTAINER"]
PY = os.environ["PYTHON"]
TMP = tempfile.mkdtemp()
ENV = {**os.environ, "DSN": f"host=localhost port={PG} dbname=codes_demo user=postgres password=cafe1234", "SECRET_KEY": "0123456789abcdef" * 4,
       "REDIS_URL": f"redis://localhost:{RD}/3", "NO_COLOR": "1", "TERM": "dumb", "COLUMNS": "100", "PYTHONUNBUFFERED": "1"}
for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy", "NO_PROXY", "no_proxy"):
    ENV.pop(k, None)


def edit(path, *pairs):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    for a, b in pairs:
        if s.count(a) != 1:
            raise SystemExit(f"{path}: {a!r} {s.count(a)}번")
        s = s.replace(a, b)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def make(name, base, *edits):
    d = os.path.join(TMP, name)
    shutil.copytree(os.path.join(CH, base), d, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    for p in ("cards.py",):
        edit(os.path.join(d, p), ("http://localhost:8000", f"http://localhost:{PORT}"))
    edit(os.path.join(d, "conftest.py"), ("localhost:6379/1", f"localhost:{RD}/1"))
    for f, *pairs in edits:
        edit(os.path.join(d, f), *pairs)
    return d


def clean(s):
    s = re.sub(r"\x1b\[[0-9;]*m", "", s).replace("\r", "").replace(f":{PORT}", ":8000").replace(TMP + "/", "/Users/haneul/practice/")
    s = re.sub(r"/Users/haneul/practice/s\d+", "/Users/haneul/practice/shop-codes", s)
    return re.sub(r"eyJ[\w.-]+", "…", s).rstrip() + "\n"


def save(name, text):
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as f:
        f.write(clean(text))


class Server:
    def __init__(self, d):
        self.d, self.log = d, open(os.path.join(TMP, "server.log"), "w+")

    def __enter__(self):
        self.p = subprocess.Popen([PY, "-m", "fastapi", "run", "--port", str(PORT)], cwd=self.d, env=ENV, stdout=self.log, stderr=subprocess.STDOUT)
        for _ in range(100):
            if subprocess.run(["curl", "-s", "-o", "/dev/null", f"localhost:{PORT}/"], env=ENV).returncode == 0:
                return self
            time.sleep(0.1)
        raise SystemExit(open(self.log.name).read())

    def __exit__(self, *a):
        self.p.terminate()
        self.p.wait(10)

    def token(self, name):
        r = subprocess.run(["curl", "-s", f"localhost:{PORT}/token", "-d", f"username={name}", "-d", "password=shop-pass-1"], env=ENV, capture_output=True, text=True)
        return json.loads(r.stdout)["access_token"]


def sh(d, cmd, name=None, **env):
    """cmd is the line learners type (port 8000, my-pg); the real port and container go in here."""
    real = cmd.replace("localhost:8000", f"localhost:{PORT}").replace("my-pg", BOX).replace("uv run pytest", f"{PY} -m pytest").replace("uv run cards.py", f"{PY} cards.py").replace("uv run python", PY).replace("curl -", "curl -sS -").replace("curl localhost", "curl -sS localhost")
    r = subprocess.run(["bash", "-c", real], cwd=d, env={**ENV, **env}, capture_output=True, text=True)
    text = r.stdout + r.stderr
    if name:
        save(name, f"$ {cmd}\n{text}")
    return text


def db_up():
    subprocess.run(["docker", "start", BOX], capture_output=True)
    for _ in range(60):
        if subprocess.run(["docker", "exec", BOX, "pg_isready", "-U", "postgres", "-h", "127.0.0.1"], capture_output=True).returncode == 0:
            return
        time.sleep(0.3)


ORDER = """curl -i localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json '{"productId": %d}'"""
LINES409 = [("auth.py", ('status_code=400, detail="이미 있는 이름이에요"', 'status_code=409, detail="이미 있는 이름이에요"')),
            ("products.py", ('status_code=400, detail="주문이', 'status_code=409, detail="주문이')),
            ("orders.py", ("status_code=400, detail=f\"{product['name']}", "status_code=409, detail=f\"{product['name']}"))]

FETCH = """node -e 'fetch("http://localhost:8000/order", {method: "POST", headers: {Authorization: "Bearer " + process.env.TOKEN, "Content-Type": "application/json"}, body: JSON.stringify({productId: 1})}).then(async (r) => console.log(r.status, r.url, await r.text()))'"""


def main():
    os.makedirs(OUT, exist_ok=True)
    db_up()
    v0, v1, v3 = make("s0", "start"), make("s1", "start", *LINES409), make("s3", "project")
    fixed = [("test_auth.py", ("test_same_name_is_400", "test_same_name_is_409"), ('"shop-pass-1"})\n    assert res.status_code == 400', '"shop-pass-1"})\n    assert res.status_code == 409')),
             ("test_orders.py", ("test_sold_out_is_400", "test_sold_out_is_409"), ('400\n    assert res.json()["detail"]', '409\n    assert res.json()["detail"]'),
              ('client.delete("/products/1", headers=admin)\n    assert res.status_code == 400', 'client.delete("/products/1", headers=admin)\n    assert res.status_code == 409'))]
    v2 = make("s2", "start", *LINES409, *fixed)
    front = ("from fastapi.middleware.cors import CORSMiddleware\n", "from fastapi.middleware.cors import CORSMiddleware\nfrom fastapi.responses import RedirectResponse\n")
    old = '@app.post("/order", include_in_schema=False)\ndef moved():\n    return RedirectResponse("/orders", status_code=%d)\n\n\n@app.get("/")'
    v302, v308 = (make(f"s{n}", "start", ("main.py", front, ('@app.get("/")', old % n))) for n in (302, 308))
    v204 = make("s204", "project", ("orders.py", ('raise HTTPException(status_code=409, detail="이미 완료된 주문은 취소할 수 없어요")\n', 'raise HTTPException(status_code=409, detail="이미 완료된 주문은 취소할 수 없어요")\n    return {"message": "취소했어요"}\n')))
    for d, name in ((v0, "test_start"), (v1, "test_409"), (v2, "test_fixed"), (v3, "test_project")):
        sh(d, "uv run pytest", name)
    sh(v3, "uv run python -c \"from fastapi import status; print(status.HTTP_422_UNPROCESSABLE_ENTITY)\"", "old_name")
    sh(v3, "uv run python -c \"from fastapi import status; print(status.HTTP_409_CONFLICT)\"", "name")

    with Server(v0) as s:
        sh(v0, "uv run cards.py", "cards_start")
        t = {"TOKEN": s.token("haneul"), "BOSS": s.token("boss")}
        sh(v0, ORDER % 2, "sold_400", **t)
        sh(v0, ORDER % 99, "none_400", **t)
        sh(v0, """curl -i localhost:8000/users --json '{"name": "haneul", "password": "shop-pass-1"}'""", "name_400", **t)
        sh(v0, """curl -i -X DELETE localhost:8000/products/1 -H "Authorization: Bearer $BOSS\"""", "product_400", **t)
        sh(v0, "curl -i localhost:8000/products/", "slash_307")
        sh(v0, "curl localhost:8000/openapi.json | uv run python -c \"import json, sys; print(list(json.load(sys.stdin)['paths']['/orders']['post']['responses']))\"", "docs_start")
        shop(v0, "shop_start")
        sh(v0, "docker stop my-pg")
        sh(v0, "curl -i -w '\\n%{time_total}초\\n' localhost:8000/products/1", "down_500")
        db_up()
    with Server(v302) as s:
        sh(v302, "uv run cards.py")
        t = {"TOKEN": s.token("haneul")}
        sh(v302, """curl localhost:8000/orders -H "Authorization: Bearer $TOKEN\"""", "before_302", **t)
        sh(v302, """curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""", "moved_302", **t)
        sh(v302, """curl -i -L -X POST localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""", "moved_302_x", **t)
        sh(v302, """curl -L -v localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""", "moved_302_v", **t)
        sh(v302, """curl localhost:8000/orders -H "Authorization: Bearer $TOKEN\"""", "after_302", **t)
        sh(v302, FETCH, "fetch_302", **t)
    with Server(v308) as s:
        t = {"TOKEN": s.token("haneul")}
        sh(v308, """curl -i -L localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""", "moved_308", **t)
        sh(v308, """curl -L -v localhost:8000/order -H "Authorization: Bearer $TOKEN" --json '{"productId": 1}'""", "moved_308_v", **t)
        sh(v308, FETCH, "fetch_308", **t)
    with Server(v204) as s:
        sh(v204, "uv run cards.py")
        t = {"TOKEN": s.token("haneul")}
        sh(v204, """curl -i -X DELETE localhost:8000/orders/3 -H "Authorization: Bearer $TOKEN\"""", "lost_204", **t)
    with Server(v3) as s:
        sh(v3, "uv run cards.py", "cards_project")
        t = {"TOKEN": s.token("haneul"), "BOSS": s.token("boss")}
        sh(v3, ORDER % 2, "sold_409", **t)
        sh(v3, ORDER % 2, "sold_409_again", **t)
        sh(v3, ORDER % 1, "order_201", **t)
        sh(v3, """curl -i -X DELETE localhost:8000/products/4 -H "Authorization: Bearer $TOKEN\"""", "customer_403", **t)
        sh(v3, """curl -i -X POST localhost:8000/reports -H "Authorization: Bearer $BOSS\"""", "report_202", **t)
        for n, name in ((3, "get_200"), (99, "get_404"), ("abc", "get_422")):
            sh(v3, f"""curl -i localhost:8000/orders/{n} -H "Authorization: Bearer $TOKEN\"""", name, **t)
        sh(v3, "curl -i localhost:8000/orders/3", "get_401")
        for n, name in ((3, "cancel_204"), (3, "cancel_404"), (2, "cancel_409")):
            sh(v3, f"""curl -i -X DELETE localhost:8000/orders/{n} -H "Authorization: Bearer $TOKEN\"""", name, **t)
        sh(v3, "curl localhost:8000/openapi.json | uv run python -c \"import json, sys; print(list(json.load(sys.stdin)['paths']['/orders']['post']['responses']))\"", "docs_409")
        shop(v3, "shop_project", True)
        sh(v3, "docker stop my-pg")
        sh(v3, "curl -i -w '\\n%{time_total}초\\n' localhost:8000/products/1", "down_503")
        sh(v3, "curl -i -w '\\n%{time_total}초\\n' localhost:8000/health", "down_health")
        db_up()
    versions()
    shutil.rmtree(TMP)


def shop(d, name, off=False):
    sh(d, "uv run cards.py")
    r = subprocess.run(["node", os.path.join(HERE, "shop.js")] + (["1"] if off else []), env={**ENV, "BASE": f"http://localhost:{PORT}", "PG_CONTAINER": BOX}, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(r.stdout.strip().split("\n")) + "\n]\n")


def versions():
    t = subprocess.run([PY, "-c", "import sys, importlib.metadata as m; print('Python', sys.version.split()[0]); [print(n, m.version(n)) for n in ('fastapi', 'starlette', 'uvicorn', 'psycopg', 'psycopg-pool', 'redis', 'httpx2', 'pytest')]"], env=ENV, capture_output=True, text=True).stdout
    pg = subprocess.run(["docker", "exec", BOX, "psql", "-U", "postgres", "-tAc", "SHOW server_version"], capture_output=True, text=True).stdout
    save("versions", t + "PostgreSQL " + pg + subprocess.run(["curl", "--version"], capture_output=True, text=True).stdout.split("\n")[0])


if __name__ == "__main__":
    main()
