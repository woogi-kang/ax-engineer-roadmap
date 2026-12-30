"""Runs every command of FastAPI 17강 (Redis로 캐시와 요청 제한) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 16강 (s206 of 131's shop-api-steps, uv.lock too).
  17강's files (s207) and the versions of cache.py, products.py and auth.py the lesson passes through come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234) with the databases
  shop_demo and shop_test. shop.sql is loaded first (it DROPS the tables).
- Redis is a running redis:8 container (REDIS_CONTAINER, REDIS_PORT). It is FLUSHED, stopped and started again.
  The docker run scene starts and removes a container of its own (l207-first).
- The servers are `uv run fastapi dev` in pseudo terminals. redis-cli runs in a pseudo terminal too, line by line.
- With API_PORT, API2_PORT, PG_PORT or REDIS_PORT set, those ports are used for real and written as 8000, 8001, 5432 and 6379.
- Timings: a timed command runs TIMES times (3) and the run with the median time is kept; all times go to facts.runs.
- The secret key is made for the run and handed to the server as an environment variable. It is written to no file.
Usage: python3 tools/demo.py
  env: API_PORT (8000), API2_PORT (8001), PG_PORT (5432), REDIS_PORT (6379), PG_CONTAINER (my-pg), REDIS_CONTAINER (my-redis), UV, UV_PYTHON
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps")
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
API2_PORT = os.environ.get("API2_PORT", "8001")
REDIS_PORT = os.environ.get("REDIS_PORT", "6379")
PG = os.environ.get("PG_CONTAINER", "my-pg")
RDS = os.environ.get("REDIS_CONTAINER", "my-redis")
FIRST = "l207-first"
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l207-"))
PROJ = os.path.join(WORK, "shop-api")
HOME_SHOW = "/Users/haneul"
TIMES = 3
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
ENV["SECRET_KEY"] = os.urandom(32).hex()
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {"runs": {}}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r"eyJ[\w-]+\.[\w-]+\.[\w-]+", "(가려 둔 출입증)", t)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt|root)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    t = t.replace(FIRST, "my-redis").replace(RDS, "my-redis").replace(PG, "my-pg")
    for a, b in ((API2_PORT, "8001"), (REDIS_PORT, "6379"), (API_PORT, "8000"), (PG_PORT, "5432")):
        t = re.sub(rf"(?<![\d.]){a}\b", b, t)
    return t


def real(t):
    """The ports and containers this run uses, in a command or a file the lesson writes with 8000, 8001, 5432, 6379, my-pg and my-redis."""
    for h in ("localhost:", "127.0.0.1:", "--port "):
        t = t.replace(h + "8000", h + API_PORT).replace(h + "8001", h + API2_PORT).replace(h + "6379", h + REDIS_PORT)
    return t.replace("port=5432", "port=" + PG_PORT).replace("port=6379", "port=" + REDIS_PORT).replace("my-redis", RDS).replace("my-pg", PG)


def tty(cols=200):
    m, s = pty.openpty()
    fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 50, cols, 0, 0))
    return m, s


def run_tty(cmd, cwd, cols=200):
    """Runs cmd in a pseudo terminal and returns what the terminal received."""
    m, s = tty(cols)
    p = subprocess.Popen(["bash", "-c", cmd], cwd=cwd, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
    os.close(s)
    out = b""
    while True:
        if select.select([m], [], [], 0.2)[0]:
            try:
                d = os.read(m, 65536)
            except OSError:
                break
            if not d:
                break
            out += d
        elif p.poll() is not None:
            break
    p.wait()
    os.close(m)
    return out


def sh(cmd, cwd=PROJ, cols=200):
    """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
    c = real(cmd)
    if c.startswith("uv "):
        c = UV + c[2:]
    c = c.replace(" uv run", f" {UV} run")
    return show(run_tty(c, cwd, cols).decode().replace("\r\n", "\n").rstrip("\n"))


def raw(cmd):
    """What cmd printed, with nothing hidden: show() would mask the token we need."""
    return subprocess.run(["bash", "-c", real(cmd)], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout


def step_file(step, name):
    return open(os.path.join(STEPS, step, name), encoding="utf-8").read()


def write(name, text):
    with open(os.path.join(PROJ, name), "w", encoding="utf-8") as f:
        f.write(real(text))


def put(step, names):
    for n in names:
        write(n, step_file(step, n))


def load_sql():
    for db in ("shop_demo", "shop_test"):
        r = subprocess.run(f"docker exec -i {PG} psql -U postgres -d {db} -q", shell=True, env=ENV, capture_output=True, text=True, input=step_file("s207", "shop.sql"))
        assert r.returncode == 0, r.stderr


def port_free(port=API_PORT):
    return subprocess.run(f"curl -s -m 2 -o /dev/null 127.0.0.1:{port}/", shell=True).returncode == 7


class Server:
    """A server in the project, in a pseudo terminal. new_lines() returns the log lines written since the last call."""
    def __init__(self, cmd="uv run fastapi dev", port=API_PORT):
        for _ in range(40):
            if port_free(port):
                break
            time.sleep(0.25)
        assert port_free(port), f"port {port} is busy"
        self.port = port
        self.path = os.path.join(WORK, f"srv-{port}.log")
        self.log = open(self.path, "wb")
        cmd = real(cmd).replace("uv ", UV + " ", 1) + (f" --port {API_PORT}" if "--port" not in cmd and API_PORT != "8000" else "")
        self.m, s = tty()
        self.p = subprocess.Popen(cmd, cwd=PROJ, shell=True, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        threading.Thread(target=self.copy, daemon=True).start()
        if "fastapi" in cmd:
            self.started(1)
        for _ in range(80):
            if not port_free(port):
                break
            time.sleep(0.25)
        time.sleep(0.5)
        self.pos = 0
        self.first = self.new_lines(wait=0)

    def copy(self):
        while True:
            try:
                b = os.read(self.m, 65536)
            except OSError:
                return
            if not b:
                return
            self.log.write(b)
            self.log.flush()

    def text(self):
        txt = open(self.path, encoding="utf-8", errors="replace").read().replace("\r", "")
        return re.sub(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]", "", txt)

    def started(self, n):
        for _ in range(120):
            if self.text().count("Application startup complete") >= n:
                return
            time.sleep(0.25)
        raise RuntimeError(self.text()[-800:])

    def new_lines(self, wait=1.0):
        time.sleep(wait)
        txt = self.text()
        out = txt[self.pos:]
        self.pos = len(txt)
        return [show(l.rstrip()) for l in out.split("\n") if l.strip() and '"GET / HTTP' not in l]

    def stop(self):
        os.killpg(self.p.pid, signal.SIGINT)
        try:
            self.p.wait(8)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
        for _ in range(40):
            if port_free(self.port):
                break
            time.sleep(0.25)
        time.sleep(0.3)
        return self.new_lines(wait=0)


def steps(name, cmds, srv=None):
    """Runs cmds one by one; with srv the server's new log lines go next to each."""
    rows = []
    for c in cmds:
        r = {"cmd": c, "out": sh(c), "server": srv.new_lines() if srv else []}
        rows.append(r)
        print(name, "|", r["cmd"][:80], "->", r["out"][:100].replace("\n", " / "), flush=True)
    RES["scenes"].setdefault(name, []).extend(rows)
    return rows


SEC = re.compile(r"([\d.]+)초")


def timed(name, cmds, key=max, before=None):
    """Runs each cmd TIMES times (after before(), if given) and keeps the run whose time (key of the seconds it printed) is the median."""
    for c in cmds:
        runs = [(before and before(), sh(c))[1] for _ in range(TIMES)]
        secs = [key(float(x) for x in SEC.findall(o)) for o in runs]
        mid = runs[secs.index(statistics.median_low(secs))]
        RES["scenes"].setdefault(name, []).append({"cmd": c, "out": mid, "server": []})
        RES["facts"]["runs"][f"{name}: {c}"] = [[float(x) for x in SEC.findall(o)] for o in runs]
        print(name, "|", c, "->", secs, mid.replace("\n", " / "), flush=True)


def swap(srv, name, text):
    """Saves a new version of a file while fastapi dev runs, and waits for its restart."""
    n = srv.text().count("Application startup complete")
    write(name, text)
    RES["code"].setdefault("versions", {})
    srv.started(n + 1)
    time.sleep(0.6)
    srv.new_lines(wait=0)


class Cli:
    """redis-cli in a pseudo terminal inside the container, the way `docker exec -it my-redis redis-cli` shows it."""
    PROMPT = "127.0.0.1:6379> "

    def __init__(self):
        self.m, s = tty(120)
        self.p = subprocess.Popen(["docker", "exec", "-e", "TERM=dumb", "-it", RDS, "redis-cli"], stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        self.read(1.5)

    def read(self, wait=0.5):
        out = b""
        while select.select([self.m], [], [], wait)[0]:
            try:
                d = os.read(self.m, 65536)
            except OSError:
                break
            if not d:
                break
            out += d
        return out.decode()

    def ask(self, cmd, wait=0.5):
        """One command and its answer; the echo and the next prompt are cut off."""
        os.write(self.m, cmd.encode() + b"\n")
        rows = self.read(wait).replace("\r", "").split("\n")
        return "\n".join(rows[1:]).removesuffix(self.PROMPT).rstrip("\n")

    def close(self):
        try:
            os.write(self.m, b"exit\n")
            self.p.wait(3)
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
        os.close(self.m)


def cli(name, cmds):
    """Types cmds into one redis-cli. A number in cmds is a pause in seconds."""
    c = Cli()
    for q in cmds:
        if isinstance(q, (int, float)):
            time.sleep(q)
            continue
        out = c.ask(q, 0.3)
        RES["scenes"].setdefault(name, []).append({"cmd": q, "out": out, "server": [], "redis": True})
        print(name, "| redis>", q, "->", out[:90].replace("\n", " / "), flush=True)
    c.close()


def flush():
    subprocess.run(["docker", "exec", RDS, "redis-cli", "flushall"], check=True, capture_output=True)


def redis(on):
    subprocess.run(["docker", "start" if on else "stop", RDS], check=True, capture_output=True)
    if on:
        for _ in range(40):
            if subprocess.run(["docker", "exec", RDS, "redis-cli", "ping"], capture_output=True, text=True).stdout.strip() == "PONG":
                return
            time.sleep(0.25)
        raise RuntimeError("redis did not start")


def edit(t, *pairs):
    """t with each (old, new) replaced; an old text that is not there is an error."""
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    return t


END = {n: step_file("s207", n) for n in ("cache.py", "products.py", "auth.py", "chat.py", "settings.py", "conftest.py", "test_cache.py")}
OLD = {n: step_file("s206", n) for n in ("products.py", "auth.py", "chat.py")}
HANDED = ("count.py", "race.py", "two_rooms.py")
V = {}
# cache.py: load, save and forget with no except; then count_up; the except comes in part 6 (s207)
V["cache1"] = '''import json

import redis

from settings import settings

store = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def load(key):
    saved = store.get(key)
    return None if saved is None else json.loads(saved)


def save(key, value, seconds):
    store.set(key, json.dumps(value), ex=seconds)


def forget(key):
    store.delete(key)
'''
V["cache2"] = V["cache1"] + '''

def count_up(key, seconds):
    with store.pipeline() as pipe:
        pipe.incr(key)
        pipe.expire(key, seconds, nx=True)
        return pipe.execute()[0]
'''
# the same file made with redis.Redis(…), which tries again 10 times by default (from_url does not in redis-py 8.2.1), and with no time limit
V["cache_slow"] = edit(END["cache.py"], ("redis.Redis.from_url(\n    settings.redis_url, decode_responses=True, socket_timeout=1, retry=None\n)", 'redis.Redis(host="localhost", port=6379, decode_responses=True)'))
V["cache_wait"] = edit(END["cache.py"], (", socket_timeout=1, retry=None", ", retry=None"))
CHANGE = 'change = [Depends(clear_products, scope="function"), Depends(get_admin)]'
SWAPPED = 'change = [Depends(get_admin), Depends(clear_products, scope="function")]'
CLEAR = END["products.py"][END["products.py"].index("def clear_products"):END["products.py"].index('@router.get("")')]
ONE = "    product = conn.execute(sql, values).fetchone()\n"
READ_DB = '        with connect() as conn:\n            products = conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()\n'


def in_replace(t, new):
    i = t.index("def replace_product")
    return t[:i] + edit(t[i:], (ONE, new))


# products.py: the list is kept 60 seconds and nothing clears it
V["products_keep"] = edit(END["products.py"], (CLEAR, ""), ("dependencies=change", "dependencies=[Depends(get_admin)]"), ("import forget, load, save", "import load, save"))
# the same, cleared inside the function (before the commit); and the two dependencies in the wrong order
V["products_early"] = in_replace(edit(V["products_keep"], ("import load, save", "import forget, load, save")), ONE + '    forget("products")\n')
V["products_swapped"] = edit(END["products.py"], (CHANGE, SWAPPED))
# db.py on a day when saving takes a second longer
V["db_slow"] = "import time\n\n" + edit(step_file("s207", "db.py"), ("        yield conn\n", "        yield conn\n        time.sleep(1)\n"))
# the list is kept, but the function still asks for a connection
V["products_conn"] = edit(V["products_keep"], ("def read_products(maxPrice: int | None = None)", 'def read_products(maxPrice: int | None = None, conn=Depends(get_conn, scope="function"))'),
                       (READ_DB, '        products = conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()\n'))
# the list in a Python variable instead of Redis
V["products_var"] = in_replace(edit(OLD["products.py"], ('router = APIRouter(prefix="/products", tags=["상품"])\n', 'router = APIRouter(prefix="/products", tags=["상품"])\nsaved = {}\n'),
                                 ('        return conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()\n',
                                  '        if "products" not in saved:\n            saved["products"] = conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()\n        return saved["products"]\n')),
                            ONE + "    saved.clear()\n")
V["try_redis"] = '''import redis

store = redis.Redis(decode_responses=True)
store.set("note", 4500, ex=60)
print(repr(store.get("note")))
print(store.ttl("note"))
'''
V["try_list"] = '''import json

import redis

products = [{"name": "스프링노트", "price": 4500}]
store = redis.Redis(decode_responses=True)
store.set("products", json.dumps(products), ex=60)
print(json.loads(store.get("products")))
'''
V["try_list_bad"] = edit(V["try_list"], ("import json\n\n", ""), ("json.dumps(products)", "products"), ('print(json.loads(store.get("products")))\n', ""))

LIST = ["curl localhost:8000/products", "curl localhost:8001/products"]
WRONG = 'curl -s -o /dev/null -w "%{http_code}\\n" -X POST localhost:8000/token -d "username=haneul" -d "password=wrong"'
RIGHT = WRONG.replace("password=wrong", "password=shop-pass-1")
TIMED = 'curl -s -o /dev/null -w "%{http_code}  %{time_total}초\\n" localhost:8000/products'
RACE = "TOKEN=$BOSS uv run race.py "


def price(won):
    return ('curl -X PUT localhost:8000/products/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '
            + "'" + '{"name": "스프링노트", "price": %d}' % won + "'")


def loop(n):
    return f"for n in $(seq {n}); do {WRONG}; done"


def token(name):
    return json.loads(raw(f'curl -s -X POST localhost:8000/token -d "username={name}" -d "password=shop-pass-1"'))["access_token"]


def main():
    os.makedirs(PROJ)
    for f in os.listdir(os.path.join(STEPS, "s206")):
        if not f.startswith("__"):
            write(f, step_file("s206", f))
    write("README.md", "")
    write(".env", 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:5173\nREDIS_URL=redis://localhost:6379/0\n')
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    for f in HANDED:
        t = open(os.path.join(CH, f), encoding="utf-8").read()
        RES["code"][f] = t
        write(f, t)
    RES["code"].update({"s207/" + f: t for f, t in END.items()})
    RES["code"].update({"s206/" + f: t for f, t in OLD.items()})
    RES["code"].update({"v/" + k: v for k, v in V.items()})
    # 16강's settings.py forbids names it does not know in .env, so REDIS_URL needs the new settings.py from the start
    write("settings.py", END["settings.py"])
    load_sql()
    flush()

    # ---- part 1: every product list asks the database ----
    srv = Server()
    for n in ("haneul", "boss"):
        sh("curl -s -X POST localhost:8000/users -H 'Content-Type: application/json' -d '" + '{"name": "%s", "password": "shop-pass-1"}' % n + "'")
    subprocess.run(PSQL + " -c \"UPDATE users SET is_admin = true WHERE name = 'boss'\"", shell=True, check=True, capture_output=True)
    ENV["CUSTOMER"], ENV["BOSS"] = token("haneul"), token("boss")
    timed("count_db", ["uv run count.py 100"])
    steps("guess_free", [loop(10)], srv)
    # two servers with 16강's chat: one room, split in two
    two = Server("uv run fastapi dev --port 8001", API2_PORT)
    steps("two_old", ["uv run two_rooms.py $CUSTOMER $BOSS"])
    # a Python variable keeps the list: each server has its own
    n2 = two.text().count("Application startup complete")
    swap(srv, "products.py", V["products_var"])
    two.started(n2 + 1)
    time.sleep(1)
    for c in LIST:
        sh(c)
    steps("var", [price(4900)] + LIST)
    sh(price(4500))
    two.stop()

    # ---- part 2: redis itself ----
    subprocess.run(["docker", "rm", "-f", FIRST], capture_output=True)
    out = subprocess.run(["docker", "run", "--name", FIRST, "-p", "127.0.0.1:0:6379", "-d", "redis:8"], capture_output=True, text=True, check=True).stdout
    time.sleep(1)
    r = subprocess.run(["docker", "exec", FIRST, "redis-cli", "ping"], capture_output=True, text=True).stdout.strip()
    RES["scenes"]["run"] = [{"cmd": "docker run --name my-redis -p 6379:6379 -d redis:8", "out": out.strip(), "server": []}, {"cmd": "docker exec my-redis redis-cli ping", "out": r, "server": []}]
    RES["versions"]["redis"] = subprocess.run(["docker", "exec", FIRST, "redis-server", "--version"], capture_output=True, text=True).stdout.split()[2].removeprefix("v=")
    subprocess.run(["docker", "rm", "-f", FIRST], capture_output=True)
    cli("hello", ["set note 4500", "get note", "set note 4900", "get note", "del note", "get note"])
    cli("life", ["set note 4500 ex 5", "ttl note", 2, "ttl note", 4, "get note"])
    cli("incr", ["incr visits", "incr visits", "incr visits", "expire visits 60", "ttl visits"])
    steps("uv_add", ["uv add redis"])
    for name, f in (("try_redis", "try_redis.py"), ("try_list_bad", "try_list.py"), ("try_list", "try_list.py")):
        write(f, V[name].replace("redis.Redis(", f"redis.Redis(port={REDIS_PORT}, "))
        steps(name, ["uv run " + f])
        RES["scenes"][name][0]["out"] = RES["scenes"][name][0]["out"].replace("port=6379, ", "")
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] |= {"uv": sh("uv --version"), "python": sh("uv run python --version"), "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"),
                        "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|starlette|uvicorn|redis|websockets|pytest|psycopg)\s+(\S+)", pk, re.M)}}

    # ---- part 3: keep the list for 60 seconds ----
    flush()
    write("cache.py", V["cache1"])
    swap(srv, "products.py", V["products_keep"])
    steps("hit", ["curl localhost:8000/products"], srv)
    cli("hit_redis", ["ttl products", "get products"])
    timed("count_redis", ["uv run count.py 100"], before=flush)
    swap(srv, "products.py", V["products_conn"])
    sh("curl -s localhost:8000/products")
    timed("count_conn", ["uv run count.py 100"])

    # ---- part 4: the old price ----
    swap(srv, "products.py", V["products_keep"])
    flush()
    sh("curl -s localhost:8000/products")
    time.sleep(8)
    steps("stale", [price(4900), LIST[0]], srv)
    cli("stale_redis", ["ttl products"])
    sh(price(4500))
    db0 = open(os.path.join(PROJ, "db.py")).read()
    for name, code, n in (("race_early", V["products_early"], 200), ("race_early_slow", V["products_early"], 5), ("race_swapped", V["products_swapped"], 5), ("race_end_slow", END["products.py"], 5)):
        write("db.py", V["db_slow"] if n == 5 else db0)
        time.sleep(2)
        swap(srv, "products.py", code + "\n")
        flush()
        runs = [sh(RACE + str(n)) for _ in range(3)]
        RES["scenes"][name] = [{"cmd": RACE + str(n), "out": runs[0], "server": []}]
        RES["facts"][name] = [int(re.findall(r"(\d+)번", o)[-1]) for o in runs]
        print(name, RES["facts"][name], flush=True)
    # the order in which the dependencies start and end, printed by a copy of db.py and products.py
    write("db.py", edit(db0, ("    with connect() as conn:\n        yield conn\n", '    print("ORDER get_conn 시작", flush=True)\n    with connect() as conn:\n        yield conn\n    print("ORDER get_conn 저장", flush=True)\n')))
    RES["facts"]["order"] = {}
    for k, code in (("right", END["products.py"]), ("swapped", V["products_swapped"])):
        swap(srv, "products.py", edit(code, ('    yield\n    forget("products")\n', '    print("ORDER clear_products 시작", flush=True)\n    yield\n    forget("products")\n    print("ORDER clear_products 지움", flush=True)\n')))
        sh(price(4500))
        RES["facts"]["order"][k] = [l.split("ORDER ")[1] for l in srv.new_lines() if "ORDER" in l]
        print("order", k, RES["facts"]["order"][k], flush=True)
    write("db.py", db0)
    swap(srv, "products.py", END["products.py"])
    sh("curl -s localhost:8000/products")
    steps("fresh", [price(4900), LIST[0]], srv)
    sh(price(4500))

    # ---- part 5: counting logins ----
    write("cache.py", V["cache2"])
    swap(srv, "auth.py", END["auth.py"])
    flush()
    steps("limit", [loop(7)], srv)
    cli("limit_redis", ["get login:haneul", "ttl login:haneul"])
    steps("limit_right", ['curl -i -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"'], srv)
    flush()
    steps("reset", [loop(4), RIGHT], srv)
    cli("reset_redis", ["get login:haneul"])

    # ---- part 6: redis is off ----
    redis(False)
    srv.new_lines()
    steps("off500", ["curl -i localhost:8000/products", RIGHT], srv)
    swap(srv, "cache.py", V["cache_slow"])
    RES["facts"]["retry_default"], RES["facts"]["retry_none"] = [], []
    for name, code, fact in (("retry", None, "retry_default"), ("guard", END["cache.py"], "retry_none")):
        if code:
            swap(srv, "cache.py", code)
        for _ in range(5):
            r = steps(name, [TIMED])[0]
            RES["facts"][fact].append(float(SEC.findall(r["out"])[0]))
    steps("guard", [RIGHT, loop(7)], srv)
    redis(True)
    # Redis is on but does not answer: docker pause
    for name, code in (("pause_default", V["cache_wait"]), ("pause_ours", END["cache.py"])):
        swap(srv, "cache.py", code)
        flush()
        subprocess.run(["docker", "pause", RDS], check=True, capture_output=True)
        steps(name, [TIMED])
        subprocess.run(["docker", "unpause", RDS], check=True, capture_output=True)
    RES["facts"]["retries"] = int(sh("""uv run python -c 'import redis; print(redis.Redis().connection_pool.connection_kwargs["retry"]._retries)'"""))
    # the model gets a new field while the old list is still kept
    sh("curl -s localhost:8000/products")
    m0 = open(os.path.join(PROJ, "models.py")).read()
    m1 = edit(m0, ("class Product(BaseModel):\n    id: int\n    name: str\n    price: int\n    soldOut: bool\n", "class Product(BaseModel):\n    id: int\n    name: str\n    price: int\n    soldOut: bool\n    isNew: bool\n"))
    d1 = edit(db0, ("""sold_out AS "soldOut"'""", """sold_out AS "soldOut", id > 3 AS "isNew"'"""))
    RES["code"]["v/models_new"], RES["code"]["v/db_new"] = m1, d1
    write("db.py", d1)
    swap(srv, "models.py", m1)
    time.sleep(1)
    subprocess.run(["docker", "exec", RDS, "redis-cli", "expire", "products", "60"], check=True, capture_output=True)
    steps("shape", ["curl -i localhost:8000/products"], srv)
    cli("shape_redis", ["del products"])
    steps("shape", ["curl localhost:8000/products"], srv)
    write("db.py", db0)
    swap(srv, "models.py", m0)
    flush()

    # ---- part 7: two servers ----
    a, b_ = Cli(), Cli()
    first = a.ask("subscribe chat:1", 1)
    said = b_.ask("publish chat:1 hello")
    heard = a.read(1).replace("\r", "").strip("\n")
    RES["scenes"]["pubsub"] = [{"cmd": "subscribe chat:1", "out": first, "heard": heard, "server": []}, {"cmd": "publish chat:1 hello", "out": said, "server": []},
                               {"cmd": "publish chat:2 hello", "out": b_.ask("publish chat:2 hello"), "server": []}]
    b_.close()
    a.p.kill()
    os.close(a.m)
    print("pubsub", RES["scenes"]["pubsub"], flush=True)
    swap(srv, "chat.py", END["chat.py"])
    two = Server("uv run fastapi dev --port 8001", API2_PORT)
    steps("two_new", ["uv run two_rooms.py $CUSTOMER $BOSS"])
    for c in LIST:
        sh(c)
    steps("two_product", [price(4900)] + LIST)
    sh(price(4500))
    flush()
    sh(loop(3))
    sh(loop(2).replace(":8000", ":8001"))
    RES["facts"]["two_login"] = subprocess.run(["docker", "exec", RDS, "redis-cli", "get", "login:haneul"], capture_output=True, text=True).stdout.strip()
    print("two_login", RES["facts"]["two_login"], flush=True)
    two.stop()
    srv.stop()

    # ---- tests ----
    for f in ("conftest.py", "test_cache.py"):
        write(f, END[f])

    def pyt(name, args=""):
        c = "uv run pytest" + args
        RES["scenes"][name] = [{"cmd": c, "out": sh(c, cols=100), "server": []}]
        print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1], flush=True)
    subprocess.run(["docker", "exec", RDS, "redis-cli", "set", "keep", "me"], check=True, capture_output=True)
    pyt("t_new", " test_cache.py -v")
    pyt("t_all")
    RES["facts"]["db0_after_tests"] = subprocess.run(["docker", "exec", RDS, "redis-cli", "get", "keep"], capture_output=True, text=True).stdout.strip()
    write("products.py", edit(END["products.py"], ('    yield\n    forget("products")\n', "    yield\n")))
    pyt("t_mut")
    flush()
    load_sql()
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
