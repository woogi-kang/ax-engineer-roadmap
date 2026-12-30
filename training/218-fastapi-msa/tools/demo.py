"""Runs FastAPI 24강 (백엔드를 쪼갤까 말까) for real and saves the outputs to tools/out/res.json.

~/shop-msa/apps/shop-api starts as a copy of ~/shop-api at the end of 23강 (s217); the end is the folder s218. First one container with 700MB of
memory holds everything (21강's code, then 23강's), then the photo part becomes photo-api with a database of its own behind nginx.
Containers need PostgreSQL and Redis on 0.0.0.0, and the image astral/uv:python3.15-trixie-slim.
Usage: PG_CONTAINER=lab-pg3 PG_PORT=55416 REDIS_CONTAINER=lab-rd3 REDIS_PORT=56416 API_PORT=8068 PHOTO_PORT=8069 NGINX_PORT=8168 UV=… python3 tools/demo.py
"""
import json, os, re, shutil, signal, statistics, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import STEPS, Lab, edit, step_file

PH, NG = os.environ.get("PHOTO_PORT", "8069"), os.environ.get("NGINX_PORT", "8168")
lab = Lab(__file__, start="s217", end="s218", api=8068, folder="shop-msa/apps/shop-api", ports=[(8001, PH), (8080, NG)])
ROOT = os.path.dirname(os.path.dirname(lab.proj))
PHOTO = os.path.join(ROOT, "apps", "photo-api")
C_, P_ = "s218/apps/shop-api", "s218/apps/photo-api"
for f in ("knock.py", "measure.py", "more_products.sql"):
    lab.code[f] = open(os.path.join(lab.ch, f), encoding="utf-8").read()
BOARD = step_file(C_, "board.py")
lab.code["make_photos.py"] = open(os.path.join(lab.ch, "..", "216-fastapi-bulk-upload", "make_photos.py"), encoding="utf-8").read()
HEAD = '''from fastapi import APIRouter, Depends

from db import connect, wait_turn
from models import BoardLine

router = APIRouter(tags=["상품 목록"])
'''
JOIN = HEAD + '''SQL = """
SELECT id, name, ARRAY(
    SELECT photos.id FROM photos WHERE product_id = products.id ORDER BY photos.id
) AS "photoIds"
FROM products ORDER BY id
"""


@router.get("/board", dependencies=[Depends(wait_turn, scope="function")])
def read_board() -> list[BoardLine]:
    with connect() as conn:
        return conn.execute(SQL).fetchall()
'''
ONCE = edit(BOARD, ('''    try:
        res = photo_api.get("/photos", params={"productId": product_ids})
        res.raise_for_status()
    except httpx2.HTTPError as error:
        log.warning("사진을 못 받았어요 %r", error)
        return []
    return res.json()
''', '''    res = photo_api.get("/photos", params={"productId": product_ids})
    res.raise_for_status()
    return res.json()
'''), ("from logs import log\n", ""), (", timeout=0.5", ""))
EACH = edit(ONCE, ('''    found = defaultdict(list)
    for photo in ask_photos([product["id"] for product in products]):
        found[photo["productId"]].append(photo["id"])
    return [{**product, "photoIds": found[product["id"]]} for product in products]
''', '''    for product in products:
        product["photoIds"] = [photo["id"] for photo in ask_photos([product["id"]])]
    return products
'''), ("from collections import defaultdict\n\n", ""))
MAIN = step_file(P_, "main.py")
NOCHECK = edit(MAIN, ("dependencies=[Depends(get_admin), Depends(check_product)]", "dependencies=[Depends(get_admin)]"))
PATHS = """name: 사진 서버
on:
  pull_request:
    paths:
      - "apps/photo-api/**"
      - "uv.lock"
"""
lab.code["v/paths"] = PATHS
lab.code |= {"v/join": JOIN, "v/once": ONCE, "v/each": EACH, "v/nocheck": NOCHECK}
AUTH = ' -H "Authorization: Bearer $BOSS"'


def docker(cmd):
    return subprocess.run("docker " + cmd, shell=True, capture_output=True, text=True).stdout.strip()


def image(tag, step, sub=""):
    """An image made with 23강's six-line Dockerfile from a step's code. photo-api gets a lock of its own here."""
    b = os.path.join(lab.work, "build-" + tag)
    shutil.copytree(os.path.join(STEPS, step), b)
    for f in ("Dockerfile", ".dockerignore"):
        open(os.path.join(b, f), "w").write(step_file("s217", f))
    if not os.path.exists(os.path.join(b, "uv.lock")):
        subprocess.run([lab.uv, "lock", "-q"], cwd=b, env=os.environ | {"VIRTUAL_ENV": ""}, check=True)
    r = subprocess.run(["docker", "build", "-q", "-t", "msa-lab:" + tag, b], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]


def box(name, tag, port, db, more="", cmd=""):
    """A container with 700MB of memory and no swap."""
    docker(f"rm -f {name}")
    docker(f"run -d --name {name} -m 700m --memory-swap 700m -p {port}:8000 --add-host host.docker.internal:host-gateway "
           f'-e DSN="host=host.docker.internal port={lab.pg_port} dbname={db} user=postgres password=cafe1234" -e SECRET_KEY={lab.env["SECRET_KEY"]} '
           f"-e REDIS_URL=redis://host.docker.internal:{lab.rd_port}/0 {more} msa-lab:{tag} {cmd}")
    for _ in range(60):
        if not cmd and subprocess.run(f"curl -s -m 2 -o /dev/null 127.0.0.1:{port}/openapi.json", shell=True).returncode == 0:
            return
        if cmd:
            return
        time.sleep(0.25)
    raise RuntimeError(docker(f"logs {name}"))


def state(name, scene):
    fmt = "table {{.Names}}\t{{.Status}}"
    out = docker(f"ps -a --filter name=^{name}$ --format '{fmt}'")
    lab.keep(scene, f"docker ps -a --filter name={name} --format '{fmt}'", re.sub(r"(ago|Up) .*|(\d+ seconds) ago", lambda m: m[0], out))
    lab.facts.setdefault("oom", {})[scene] = docker(f"inspect -f '{{{{.State.OOMKilled}}}} {{{{.State.ExitCode}}}}' {name}")


lab.project()
for f in ("knock.py", "measure.py", "make_photos.py"):
    lab.write(f, lab.code[f])
lab.sh("uv run make_photos.py 20")
lab.sql_file("DROP TABLE IF EXISTS photos;")
lab.sql_file("".join(step_file("s217", f) for f in ("shop.sql", "indexes.sql", "photos.sql", "photos_status.sql")))
subprocess.run(f"docker exec {lab.rd} redis-cli FLUSHALL", shell=True, capture_output=True)
for db in ("photo_demo", "photo_test"):
    docker(f"exec {lab.pg} dropdb -U postgres --if-exists {db}")
lab.versions("pillow")
image("one21", "s215"); image("one23", "s217"); image("photo", P_)

# ---- part 1: one server with 700MB ----
KNOCK = "uv run knock.py http://localhost:8000 8 20"
box("shop", "one21", lab.api, "shop_demo")
lab.people()
lab.steps("crash", [KNOCK])
state("shop", "crash")
lab.steps("crash", ["curl localhost:8000/products"])
box("shop", "one23", lab.api, "shop_demo", f"-v {lab.work}/inbox:/app/inbox -v {lab.work}/files:/app/files")
box("worker", "one23", 1, "shop_demo", f"-v {lab.work}/inbox:/app/inbox -v {lab.work}/files:/app/files", "uv run --no-dev worker.py a")
time.sleep(2)
lab.steps("solved", [KNOCK])
state("shop", "solved")
docker("rm -f shop worker")

# ---- part 4 first half: one database, one question ----
lab.sql_file("TRUNCATE photos RESTART IDENTITY;" + lab.code["more_products.sql"], dbs=("shop_demo",))
main0 = step_file("s217", "main.py")
lab.write("main.py", edit(main0, ("import auth\n", "import auth\nimport board\n"), ("app.include_router(photos.router)\n", "app.include_router(photos.router)\napp.include_router(board.router)\n")))
lab.write("models.py", step_file("s217", "models.py") + "\n\nclass BoardLine(BaseModel):\n    id: int\n    name: str\n    photoIds: list[int]\n")
lab.write("board.py", JOIN)
srv = lab.server()
TIME = "uv run measure.py http://localhost:8000/board"
runs = {}


def timed(name):
    outs = [lab.sh(TIME) for _ in range(3)]
    ms = [float(re.search(r"([\d.]+)ms", o)[1]) for o in outs]
    lab.keep(name, TIME, outs[ms.index(statistics.median(ms))])
    runs[name] = ms


timed("join")
lab.steps("board", ["curl -s localhost:8000/board | head -c 170"])
srv.stop()

# ---- part 3: two apps in one repository ----
shutil.copytree(os.path.join(STEPS, P_), PHOTO)
for f in ("pyproject.toml", "uv.lock", "nginx.conf", ".gitignore"):
    shutil.copy(os.path.join(STEPS, "s218", f), os.path.join(ROOT, f))
    lab.code["s218/" + f] = step_file("s218", f)
for f in ("photos.py", "shrink.py", "sweep.py", "test_photos.py", "upload.html", "photos.sql", "photos_status.sql", "uv.lock", "Dockerfile", "compose.yml"):
    p = os.path.join(lab.proj, f)
    os.path.exists(p) and os.remove(p)
lab.put("main.py", "models.py", "db.py", "worker.py", "settings.py", "conftest.py", "test_board.py", "pyproject.toml", step=C_)
for f in ("main.py", "photos.sql", "test_main.py", "orphans.py", "pyproject.toml"):
    lab.code[f"{P_}/{f}"] = lab.code["photo-api/" + f] = step_file(P_, f)
with open(os.path.join(PHOTO, ".env"), "w") as f:
    f.write(lab.real('DSN="host=localhost port=5432 dbname=photo_demo user=postgres password=cafe1234"\nSHOP_URL=http://127.0.0.1:8000\n'))
with open(os.path.join(lab.proj, ".env"), "a") as f:
    f.write(lab.real("PHOTO_URL=http://127.0.0.1:8001\n"))
subprocess.run([lab.uv, "sync", "-q", "--all-packages"], cwd=ROOT, env=os.environ | {"VIRTUAL_ENV": ""}, check=True)
lab.steps("move", ["docker exec my-pg createdb -U postgres photo_demo"])
subprocess.run(["docker", "exec", lab.pg, "createdb", "-U", "postgres", "photo_test"], check=True)
lab.keep("move", "docker exec -i my-pg psql -U postgres -d photo_demo < apps/photo-api/photos.sql",
         lab.sh("docker exec -i my-pg psql -U postgres -d photo_demo < apps/photo-api/photos.sql", cwd=ROOT))
lab.sh("docker exec -i my-pg psql -U postgres -d photo_test < apps/photo-api/photos.sql", cwd=ROOT)
lab.steps("move", ["docker exec my-pg pg_dump -U postgres -d shop_demo -t photos --data-only | docker exec -i my-pg psql -q -U postgres -d photo_demo",
                   "docker exec my-pg psql -U postgres -d photo_demo -c 'SELECT count(*), max(id) FROM photos'"])


def photo(code=MAIN):
    open(os.path.join(PHOTO, "main.py"), "w", encoding="utf-8").write(lab.real(code))
    return lab.server("uv run fastapi run --port 8001", port=int(PH), cwd=PHOTO, env={"PATH": lab.env["PATH"]})


def shop(code=BOARD):
    lab.write("board.py", code)
    return lab.server()


# ---- part 4: what gets worse ----
ph = photo()
srv = shop(EACH)
timed("each")
srv.stop(); srv = shop(ONCE)
timed("once")
lab.facts["board_ms"] = runs
print(runs)
ph.stop()
srv.new_lines()
lab.steps("off", ["curl -i localhost:8000/board"], srv)
srv.stop(); srv = shop()
lab.steps("safe", ["curl -s localhost:8000/board | head -c 170"], srv)
ph = photo()
SLOW = 'curl -s -o /dev/null -w "%{http_code}  %{time_total}초\\n" localhost:8000/board'
os.killpg(ph.p.pid, signal.SIGSTOP)
lab.steps("slow", [SLOW], srv)
srv.stop(); srv = shop(ONCE)
lab.steps("slow", [SLOW], srv)
os.killpg(ph.p.pid, signal.SIGCONT)
srv.stop(); srv = shop()
time.sleep(1)
lab.write("board.py", BOARD)
lab.tokens()
ph.stop(); ph = photo(NOCHECK)
UP = "curl -F file=@samples/product01.jpg localhost:8001/products/{}/photos" + AUTH
lab.steps("nocheck", [UP.format(999)])
lab.sh("docker exec my-pg psql -U postgres -d photo_demo -c 'DELETE FROM photos WHERE product_id = 999'")
ph.stop(); ph = photo()
lab.steps("check", [UP.format(999), UP.format(1)], ph)
new = json.loads(lab.raw("curl -s localhost:8000/products -H 'Content-Type: application/json' -d '{\"name\": \"딸기 라테\", \"price\": 5500}'" + AUTH))["id"]
lab.sh(UP.format(new)); lab.sh(UP.format(new))
lab.facts["new_product"] = new
lab.steps("orphan", [f"curl -i -X DELETE localhost:8000/products/{new}" + AUTH])
lab.keep("orphan", "uv run orphans.py", lab.sh("uv run orphans.py", cwd=PHOTO))

# ---- part 5: what gets better ----
conf = step_file("s218", "nginx.conf").replace("internal:8000", "internal:" + lab.api).replace("internal:8001", "internal:" + PH)
open(os.path.join(ROOT, "nginx.conf"), "w").write(conf)
docker("rm -f msa-nginx")
docker(f"run -d --name msa-nginx -p {NG}:80 --add-host host.docker.internal:host-gateway -v {ROOT}/nginx.conf:/etc/nginx/conf.d/default.conf:ro {os.environ.get('NGINX_IMAGE', 'nginx')}")
time.sleep(1.5)
lab.steps("nginx", ["curl localhost:8080/products/1", "curl 'localhost:8080/photos?productId=1'"])
ph.stop()
box("photo", "photo", PH, "photo_demo", f"-e SHOP_URL=http://host.docker.internal:{lab.api}")
lab.steps("apart", ["uv run knock.py http://localhost:8080 8 20"])
state("photo", "apart")
lab.steps("apart", ["curl -s localhost:8080/board | head -c 100"])
THREE = edit(MAIN, ("max_size=10", "min_size=1, max_size=3"))
lab.code["v/three"] = THREE
open(os.path.join(lab.work, "three.py"), "w").write(THREE)
box("photo", "photo", PH, "photo_demo", f"-e SHOP_URL=http://host.docker.internal:{lab.api} -v {lab.work}/three.py:/app/main.py:ro")
lab.steps("three", ["uv run knock.py http://localhost:8080 8 20"])
state("photo", "three")


def restart(scene, name, url):
    p = subprocess.Popen(["bash", "-c", lab.real(f"{lab.uv} run knock.py {url} 10")], cwd=lab.proj, env=lab.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(2)
    docker(f"restart {name}")
    lab.keep(scene, f"uv run knock.py {url} 10", p.communicate()[0].strip())


box("photo", "photo", PH, "photo_demo", f"-e SHOP_URL=http://host.docker.internal:{lab.api}")
restart("deploy_apart", "photo", "http://localhost:8080")
srv.stop()
lab.steps("shop_off", ["curl 'localhost:8080/photos?productId=1'", UP.format(1).replace("8001", "8080")])
docker("rm -f photo msa-nginx")
box("shop", "one23", lab.api, "shop_demo")
restart("deploy_one", "shop", "http://localhost:8000")
docker("rm -f shop")

# ---- tests ----
lab.keep("tests", "uv run pytest", lab.sh("uv run pytest", cols=100))
lab.keep("tests", "uv run pytest", lab.show(subprocess.run([lab.uv, "run", "pytest"], cwd=PHOTO, env={k: v for k, v in lab.env.items() if k != "SECRET_KEY"} | {"COLUMNS": "100"}, capture_output=True, text=True).stdout))
lab.save()
