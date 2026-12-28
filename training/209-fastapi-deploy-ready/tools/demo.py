"""Runs every command of FastAPI 19강 (배포 준비) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/cafe-api stands at the end of 18강 (s208 of 131's cafe-api-steps, uv.lock too).
  19강's files (s209) and the versions of db.py the lesson passes through come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234) with the databases
  shop_demo and shop_test. cafe.sql is loaded first (it DROPS the tables). The container is stopped and started for the /health scenes.
- Redis is a running redis:8 container on REDIS_PORT. Numbers 0 and 1 of it are used (the tests empty number 1).
- The server is `uv run fastapi run` in a pseudo terminal. fee_server.py and ask.py are 15강's files.
- With API_PORT, PG_PORT, REDIS_PORT or FEE_PORT set, those ports are used for real and written as 8000, 5432, 6379 and 9000.
- Timings: a timed command runs TIMES times (3) and the run with the median time is kept; all times go to facts.runs.
  A load test is as fast as the computer is free: run this when nothing else is busy.
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), REDIS_PORT (6379), FEE_PORT (9000), PG_CONTAINER (my-pg), UV, UV_PYTHON
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "cafe-api-steps")
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
FEE_PORT = os.environ.get("FEE_PORT", "9000")
REDIS_PORT = os.environ.get("REDIS_PORT", "6379")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l209-"))
PROJ = os.path.join(WORK, "cafe-api")
HOME_SHOW = "/Users/haneul"
TIMES = 3
ENV = {**os.environ, "NO_COLOR": "1", "TZ": "Asia/Seoul", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {"runs": {}, "lines": {}}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(PROJ, HOME_SHOW + "/cafe-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt|root)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    t = re.sub(rf"(?<=:){FEE_PORT}\b", "9000", t)
    t = re.sub(rf"(?<=:){REDIS_PORT}\b", "6379", t).replace(PG, "my-pg")
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000, 5432 and 9000."""
    return (t.replace("localhost:8000", "localhost:" + API_PORT).replace("127.0.0.1:8000", "127.0.0.1:" + API_PORT).replace("port=5432", "port=" + PG_PORT)
            .replace("127.0.0.1:9000", "127.0.0.1:" + FEE_PORT).replace('"127.0.0.1", 9000', f'"127.0.0.1", {FEE_PORT}')
            .replace("localhost:6379", "localhost:" + REDIS_PORT).replace(" my-pg", " " + PG))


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
        r = subprocess.run(f"docker exec -i {PG} psql -U postgres -d {db} -q", shell=True, env=ENV, capture_output=True, text=True, input=step_file("s209", "cafe.sql"))
        assert r.returncode == 0, r.stderr


def port_free(port=API_PORT):
    return subprocess.run(f"curl -s -m 2 -o /dev/null 127.0.0.1:{port}/", shell=True).returncode == 7


class Server:
    """A server in the project, in a pseudo terminal. new_lines() returns the log lines written since the last call."""
    def __init__(self, cmd="uv run fastapi run", port=API_PORT):
        for _ in range(40):
            if port_free(port):
                break
            time.sleep(0.25)
        assert port_free(port), f"port {port} is busy"
        self.port = port
        self.path = os.path.join(WORK, f"srv-{port}.log")
        self.log = open(self.path, "wb")
        cmd = cmd.replace("uv ", UV + " ", 1) + (f" --port {API_PORT}" if "fastapi" in cmd and API_PORT != "8000" else "")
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


def timed(name, cmds, key=max, srv=None):
    """Runs each cmd TIMES times and keeps the run whose time (key of the seconds it printed) is the median."""
    for c in cmds:
        runs = [sh(c) for _ in range(TIMES)]
        secs = [key(float(x) for x in SEC.findall(o)) for o in runs]
        mid = runs[secs.index(statistics.median_low(secs))]
        RES["scenes"].setdefault(name, []).append({"cmd": c, "out": mid, "server": srv.new_lines() if srv else []})
        RES["facts"]["runs"][f"{name}: {c}"] = [[float(x) for x in SEC.findall(o)] for o in runs]
        print(name, "|", c, "->", secs, mid.replace("\n", " / "), flush=True)


def load(name, cmds, srv=None):
    """A load test: `걸린 시간 3.5초, 1초에 435번` is judged by its first number. Of the server's log only a count of each last line is kept."""
    timed(name, cmds, key=lambda s: next(iter(s)))


def counts(srv, pattern):
    """How many log lines hold pattern since the last look."""
    return sum(pattern in l for l in srv.new_lines(wait=1.5))


def used():
    """Connections the server holds on the database right now."""
    return int(sh("docker exec my-pg psql -U postgres -tAc \"SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_demo'\"").strip())


def pg(what):
    subprocess.run(["docker", what] + (["-t", "2"] if what != "start" else []) + [PG], check=True, capture_output=True)
    if what != "stop":
        while subprocess.run(f"docker exec {PG} psql -U postgres -d shop_demo -c 'SELECT 1'", shell=True, capture_output=True).returncode:
            time.sleep(0.3)
        time.sleep(1)


DB = step_file("s209", "db.py")
D = {}
D["pool_only"] = (DB.replace("import asyncio\n\nfrom fastapi import Depends\n", "").replace("turns = asyncio.Semaphore(SIZE)\n", "")
                  .replace("async def wait_turn():\n    async with turns:\n        yield\n\n\n", "").replace('turn=Depends(wait_turn, scope="function")', ""))
D["no_check"] = DB.replace("    check=ConnectionPool.check_connection,\n", "")
MAIN8, MAIN9 = step_file("s208", "main.py"), step_file("s209", "main.py")
D["main_pool"] = (MAIN8.replace("from fastapi import FastAPI", "from fastapi import Depends, FastAPI").replace("import report\n", "import report\nfrom db import open_pool\n")
                  .replace("app = FastAPI()", 'app = FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])'))
D["main_log"] = MAIN9.replace("import health\n", "").replace("app.include_router(health.router)\n", "")
D["main_no_scope"] = MAIN9.replace('Depends(open_pool, scope="lifespan")', "Depends(open_pool)")
D["main_no_open"] = MAIN9.replace('FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])', "FastAPI()").replace("from db import open_pool\n", "")
D["main_outside"] = MAIN9.replace('app.middleware("http")(write_log)\n\n', "").replace("app.include_router(auth", 'app.middleware("http")(write_log)\n\napp.include_router(auth')
D["delivery_default"] = step_file("s209", "delivery.py").replace("    limits = httpx2.Limits(max_connections=300)\n", "").replace(
    "httpx2.AsyncClient(\n        base_url=settings.fee_url, timeout=2, limits=limits\n    ) as client", "httpx2.AsyncClient(base_url=settings.fee_url, timeout=2) as client")
D["delivery_old"] = D["delivery_default"].replace('Depends(get_client, scope="lifespan")', "Depends(get_client)")
CHANGED = ("conftest.py", "db.py", "delivery.py", "health.py", "logs.py", "main.py", "menus.py", "test_delivery.py", "test_health.py", "worker.py")
COUNT = "docker exec my-pg psql -U postgres -c 'SHOW max_connections'"


def errors(srv):
    return sorted({l for l in srv.new_lines() if re.match(r"(psycopg|httpx2)[\w.]*: ", l)})


def main():
    os.makedirs(PROJ)
    for f in os.listdir(os.path.join(STEPS, "s208")):
        if not f.startswith("__"):
            write(f, step_file("s208", f))
    write("README.md", "")
    ENV["SECRET_KEY"] = os.urandom(32).hex()
    write(".env", 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:5173\nFEE_URL=http://127.0.0.1:9000\nREDIS_URL=redis://localhost:6379/0\n')
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    for f in ("ask.py", "fee_server.py"):
        write(f, open(os.path.join(CH, "..", "205-fastapi-concurrency", f), encoding="utf-8").read())
    RES["code"]["load.py"] = open(os.path.join(CH, "load.py"), encoding="utf-8").read()
    write("load.py", RES["code"]["load.py"])
    for f in CHANGED:
        RES["code"]["s209/" + f] = step_file("s209", f)
    for f in ("db.py", "main.py", "conftest.py", "menus.py", "worker.py"):
        RES["code"]["s208/" + f] = step_file("s208", f)
    RES["code"].update({"d/" + k: v for k, v in D.items()})
    load_sql()
    if ONLY and "load" not in ONLY:
        subprocess.run([UV, "add", "psycopg[binary,pool]"], cwd=PROJ, env=ENV, capture_output=True, check=True)

    if want("load"):
        # ---- part 1: many guests, a connection for each ----
        srv = Server("uv run fastapi dev")
        RES["scenes"]["dev_on"] = [{"cmd": "uv run fastapi dev", "out": "\n".join(srv.first), "server": []}]
        srv.stop()
        srv = Server()
        RES["scenes"]["run_on"] = [{"cmd": "uv run fastapi run", "out": "\n".join(srv.first), "server": []}]
        load("before", ["uv run load.py 1 10 /menus/1", "uv run load.py 50 1500 /menus/1"])
        srv.new_lines()
        load("before", ["uv run load.py 150 1500 /menus/1"])
        RES["facts"]["many_log"] = errors(srv)
        steps("max", [COUNT])
        srv.stop()
        out = sh(PY_MS)
        RES["facts"]["connect_ms"], RES["facts"]["query_ms"] = [float(x) for x in out.split()]

    if want("load"):
        # ---- part 2: a pool, then a turn in front of it ----
        steps("uv_add", ['uv add "psycopg[binary,pool]"'])
        write("db.py", D["pool_only"])
        write("main.py", D["main_pool"])
        out = sh(PY_POOL)
        RES["facts"]["pool_ms"] = float(out.split()[-1])
        srv = Server()
        load("pool_only", ["uv run load.py 10 10 /menus/1", "uv run load.py 40 40 /menus/1", "uv run load.py 60 60 /menus/1"])
        RES["facts"]["stuck_log"] = errors(srv)
        srv.stop()
        write("db.py", DB)
        write("menus.py", step_file("s209", "menus.py"))
        srv = Server()
        load("turn", ["uv run load.py 60 60 /menus/1", "uv run load.py 50 1500 /menus/1", "uv run load.py 150 1500 /menus/1"])
        RES["facts"]["used_one"] = used()
        srv.stop()
    write("db.py", DB)
    write("menus.py", step_file("s209", "menus.py"))
    write("logs.py", step_file("s209", "logs.py"))
    write("main.py", D["main_log"])

    if want("shared"):
        # ---- part 3: one client for every request ----
        fee = Server("uv run fee_server.py", FEE_PORT)
        for name, code in (("client_each", D["delivery_old"]), ("client_default", D["delivery_default"]), ("client_one", step_file("s209", "delivery.py"))):
            write("delivery.py", code)
            srv = Server()
            timed(name, ["uv run ask.py 50 /delivery-fees", "uv run ask.py 100 /delivery-fees"])
            srv.stop()
        fee.stop()
    write("delivery.py", step_file("s209", "delivery.py"))

    if want("logs"):
        # ---- part 4: what stays on the server ----
        srv = Server()
        steps("log", ["curl localhost:8000/menus/1", "curl -i localhost:8000/menus/99", "curl localhost:8000/delivery-fees"], srv)
        pg("stop")
        steps("e500", ["curl -i localhost:8000/menus/1 -H 'Origin: http://localhost:5173'"], srv)
        pg("start")
        srv.stop()
        write("main.py", D["main_outside"])
        put("s209", ("health.py",))
        srv = Server()
        pg("stop")
        steps("e_outside", ["curl -i localhost:8000/menus/1 -H 'Origin: http://localhost:5173'"], srv)
        pg("start")
        srv.stop()

    put("s209", ("health.py", "main.py", "worker.py"))
    if want("health"):
        # ---- part 5: /health, and a database that comes back ----
        srv = Server()
        steps("health", ["curl -i localhost:8000/health"], srv)
        pg("stop")
        steps("health", ["curl -i localhost:8000/health", "curl -i localhost:8000/"], srv)
        pg("start")
        time.sleep(6)
        steps("health", ["curl -i localhost:8000/health"], srv)
        srv.stop()
        for name, code in (("no_check", D["no_check"]), ("check", DB)):
            write("db.py", code)
            srv = Server()
            sh("uv run load.py 20 200 /menus/1")
            pg("restart")
            steps("back_" + name, ["uv run load.py 20 200 /menus/1"])
            RES["facts"]["back_" + name] = errors(srv)
            srv.stop()
        write("db.py", DB)

    if want("away"):
        # ---- part 6: behind a proxy, being turned off, several workers ----
        srv = Server()
        PX = " -H 'X-Forwarded-For: 203.0.113.7' -H 'X-Forwarded-Proto: https'"
        steps("proxy", ["curl -i localhost:8000/menus/", "curl -i localhost:8000/menus/" + PX], srv)
        srv.stop()
        srv = Server("uv run fastapi run --forwarded-allow-ips 10.0.0.9")
        steps("proxy_no", ["curl -i localhost:8000/menus/" + PX], srv)
        srv.stop()
        fee = Server("uv run fee_server.py 10", FEE_PORT)
        for name, sig in (("off_int", signal.SIGINT), ("off_term", signal.SIGTERM), ("off_kill", signal.SIGKILL)):
            srv = Server()
            srv.new_lines()
            got = {}
            th = threading.Thread(target=lambda: got.update(out=sh("curl -s -S localhost:8000/delivery-fees")))
            th.start()
            time.sleep(0.8)
            os.killpg(srv.p.pid, sig)
            th.join()
            RES["scenes"][name] = [{"cmd": "curl localhost:8000/delivery-fees", "out": got["out"], "server": srv.new_lines()}]
            print(name, RES["scenes"][name], flush=True)
            srv.p.wait(10)
        fee.stop()
    if want("workers"):
        srv = Server("uv run fastapi run --workers 4")
        time.sleep(2)
        RES["scenes"]["workers_on"] = [{"cmd": "uv run fastapi run --workers 4", "out": "\n".join(srv.first + srv.new_lines()), "server": []}]
        load("workers", ["uv run load.py 150 1500 /menus/1"])
        RES["facts"]["used_four"] = used()
        steps("workers_used", ["docker exec my-pg psql -U postgres -c \"SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_demo'\""])
        srv.stop()

    if want("errors"):
        # ---- mistakes ----
        for name in ("main_no_scope", "main_no_open"):
            write("main.py", D[name])
            srv = Server()
            sh("curl -s localhost:8000/menus/1")
            srv.new_lines()
            steps("e_" + name[5:], ["curl localhost:8000/menus/1"], srv)
            srv.stop()
        put("s209", ("main.py",))

    if want("tests"):
        # ---- tests ----
        def pyt(name, args=""):
            c = "uv run pytest" + args
            RES["scenes"][name] = [{"cmd": c, "out": sh(c, cols=100), "server": []}]
            print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1], flush=True)
        pyt("t_old")
        put("s209", ("conftest.py", "test_delivery.py", "test_health.py"))
        write("conftest.py", step_file("s209", "conftest.py").replace("    app.dependency_overrides[open_pool] = lambda: None\n", ""))
        pyt("t_twice", " -q test_menus.py")
        put("s209", ("conftest.py",))
        pyt("t_all")
        pyt("t_new", " test_health.py test_delivery.py -v")
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh("uv --version"), "python": sh("uv run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "server": sh(f"docker exec {PG} psql -U postgres -tAc 'SHOW server_version'"), "cpus": sh("uv run python -c 'import os; print(os.process_cpu_count())'"),
                       "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|starlette|uvicorn|httpx2|anyio|pytest|psycopg|psycopg-pool|redis)\s+(\S+)", pk, re.M)}}
    load_sql()
    json.dump(RES, open(OUTFILE, "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


# DEMO=load,workers records only those parts again and keeps the rest of res.json
ONLY = [x for x in os.environ.get("DEMO", "").split(",") if x]
OUTFILE = os.path.join(HERE, "out", "res.json")
PY_MS = """uv run python -c 'import psycopg, statistics, time
from settings import settings
def ms(f):
    t = []
    for _ in range(50):
        a = time.perf_counter(); f(); t.append((time.perf_counter() - a) * 1000)
    return round(statistics.median(t), 1)
c = psycopg.connect(settings.dsn)
print(ms(lambda: psycopg.connect(settings.dsn).close()), ms(lambda: c.execute("SELECT * FROM menus WHERE id = 1").fetchone()))'"""
PY_POOL = """uv run python -c 'import statistics, time
from db import pool
t = []
with pool:
    pool.wait()
    for _ in range(50):
        a = time.perf_counter()
        with pool.connection() as c: c.execute("SELECT * FROM menus WHERE id = 1").fetchone()
        t.append((time.perf_counter() - a) * 1000)
print(round(statistics.median(t), 1))'"""


def want(part):
    return not ONLY or part in ONLY


if ONLY:
    old = json.load(open(OUTFILE))
    RES["scenes"], RES["facts"], RES["versions"] = {}, {"runs": {}}, old["versions"]
try:
    main()
finally:
    subprocess.run(["docker", "start", PG], capture_output=True)
if ONLY:
    new = json.load(open(OUTFILE))
    for k in ("scenes", "facts"):
        runs = {**old[k].get("runs", {}), **new[k].get("runs", {})} if k == "facts" else None
        old[k].update(new[k])
        if runs is not None:
            old[k]["runs"] = runs
    old["code"] = new["code"]
    json.dump(old, open(OUTFILE, "w"), ensure_ascii=False, indent=1)
