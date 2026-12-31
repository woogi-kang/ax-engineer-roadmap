"""Runs every command of FastAPI 15강 (동시 처리와 병렬 처리) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 13강 (s191 of 131's shop-api-steps, uv.lock too).
  15강's files (s205) and the versions of delivery.py and report.py the lesson passes through come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234) with the databases
  shop_demo and shop_test. shop.sql is loaded first (it DROPS the tables).
- The server is `uv run fastapi dev` in a pseudo terminal, as in 13강's demo.py. The fee server is the handed-out fee_server.py.
- With API_PORT, PG_PORT or FEE_PORT set, those ports are used for real and written as 8000, 5432 and 9000.
- Timings: a timed command runs TIMES times (3) and the run with the median time is kept; all times go to facts.runs.
- The bars of the timelines are measured by a copy of fee_server.py that also writes when each answer started and ended (facts.lines).
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), FEE_PORT (9000), PG_CONTAINER (my-pg), UV, UV_PYTHON, SHOP_REPO (a repo made by make_repo.sh)
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps")
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
FEE_PORT = os.environ.get("FEE_PORT", "9000")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l205-"))
PROJ = os.path.join(WORK, "shop-api")
HOME_SHOW = "/Users/haneul"
TIMES = 3
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {"runs": {}, "lines": {}}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt|root)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    t = re.sub(rf"(?<=:){FEE_PORT}\b", "9000", t)
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000, 5432 and 9000."""
    return (t.replace("localhost:8000", "localhost:" + API_PORT).replace("127.0.0.1:8000", "127.0.0.1:" + API_PORT).replace("port=5432", "port=" + PG_PORT)
            .replace("127.0.0.1:9000", "127.0.0.1:" + FEE_PORT).replace('"127.0.0.1", 9000', f'"127.0.0.1", {FEE_PORT}'))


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
        r = subprocess.run(f"docker exec -i {PG} psql -U postgres -d {db} -q", shell=True, env=ENV, capture_output=True, text=True, input=step_file("s205", "shop.sql"))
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


def timed(name, cmds, key=max):
    """Runs each cmd TIMES times and keeps the run whose time (key of the seconds it printed) is the median."""
    for c in cmds:
        runs = [sh(c) for _ in range(TIMES)]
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


HEAD = 'router = APIRouter(prefix="/delivery-fees", tags=["배송"])\n\n\n@router.get("")\n'
D = {}
D["sleep_async"] = "import time\n\nfrom fastapi import APIRouter\n\n" + HEAD + '''async def read_fees():
    time.sleep(1)
    return [{"company": "빠른배송", "fee": 3500}]
'''
D["sleep_def"] = D["sleep_async"].replace("async def", "def")
D["seq_def"] = "import httpx2\nfrom fastapi import APIRouter\n\nfrom settings import settings\n\n" + HEAD + '''def read_fees():
    fees = []
    for path in ["/quick", "/town", "/dawn"]:
        res = httpx2.get(settings.fee_url + path)
        fees.append(res.json())
    return fees
'''
D["seq_async"] = "import httpx2\nfrom fastapi import APIRouter\n\nfrom settings import settings\n\n" + HEAD + '''async def read_fees():
    fees = []
    async with httpx2.AsyncClient(base_url=settings.fee_url) as client:
        for path in ["/quick", "/town", "/dawn"]:
            res = await client.get(path)
            fees.append(res.json())
    return fees
'''
D["gather"] = "import asyncio\n\nimport httpx2\nfrom fastapi import APIRouter\n\nfrom settings import settings\n\n" + HEAD.split("@router")[0] + '''async def ask(client, path):
    res = await client.get(path)
    return res.json()


@router.get("")
async def read_fees():
    async with httpx2.AsyncClient(base_url=settings.fee_url) as client:
        return await asyncio.gather(
            ask(client, "/quick"),
            ask(client, "/town"),
            ask(client, "/dawn"),
        )
'''
D["no_await"] = D["seq_async"].replace("await client", "client")
D["await_in_def"] = D["seq_async"].replace("async def", "def")
D["sync_in_async"] = D["seq_def"].replace("def read", "async def read")
R = {}
REND = step_file("s205", "report.py")
R["block"] = REND.replace("from concurrent.futures import ProcessPoolExecutor\n\n", "").replace("def read_sales", "async def read_sales").replace(
    "    with ProcessPoolExecutor(max_workers=4) as pool:\n        return list(pool.map(total_sales, ORDER_COUNTS))", "    return list(map(total_sales, ORDER_COUNTS))")
R["thread"] = R["block"].replace("async def", "def")
MAIN1 = step_file("s205", "main.py").replace("import report\n", "").replace("app.include_router(report.router)\n", "")
HANDED = ("fee_server.py", "ask.py", "compare.py")

CLOCK = '''
LOG = open("clock.txt", "a")
_get = FeeHandler.do_GET
def do_GET(self):
    a = time.time(); _get(self); print(self.path, a, time.time(), file=LOG, flush=True)
FeeHandler.do_GET = do_GET
'''


def line(name):
    """When one customer's three questions reached the fee server and were answered, in seconds from the request."""
    clock = os.path.join(PROJ, "clock.txt")
    open(clock, "w").close()
    t = time.time()
    subprocess.run(f"curl -s -o /dev/null 127.0.0.1:{API_PORT}/delivery-fees", shell=True)
    end = time.time() - t
    time.sleep(0.3)
    rows = [l.split() for l in open(clock).read().splitlines()]
    RES["facts"]["lines"][name] = {"end": round(end, 2), "asks": [[p, round(float(a) - t, 2), round(float(b) - t, 2)] for p, a, b in rows]}
    print("line", name, RES["facts"]["lines"][name], flush=True)


def main():
    os.makedirs(PROJ)
    for f in os.listdir(os.path.join(STEPS, "s191")):
        if not f.startswith("__"):
            write(f, step_file("s191", f))
    write("README.md", "")
    ENV["SECRET_KEY"] = os.urandom(32).hex()   # only in this process, never in a file
    write(".env", 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:5173\nFEE_URL=http://127.0.0.1:9000\n')
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    steps("uv_add", ["uv add httpx2"])
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh("uv --version"), "python": sh("uv run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"), "cpus": sh("uv run python -c 'import os; print(os.process_cpu_count())'"),
                       "gil": sh("uv run python -c 'import sys; print(sys._is_gil_enabled())'"),
                       "start": sh("uv run python -c 'import multiprocessing as m; print(m.get_start_method())'"),
                       "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|starlette|uvicorn|httpx2|anyio|pytest|psycopg)\s+(\S+)", pk, re.M)}}
    for f in ("delivery.py", "report.py", "sales.py", "main.py", "models.py", "settings.py", "test_delivery.py", "test_report.py"):
        RES["code"]["s205/" + f] = step_file("s205", f)
    for f in HANDED:
        t = open(os.path.join(CH, f), encoding="utf-8").read()
        RES["code"][f] = t
        write(f, t)
    RES["code"].update({"d/" + k: v for k, v in D.items()})
    RES["code"].update({"r/" + k: v for k, v in R.items()})
    load_sql()
    put("s205", ("models.py", "settings.py"))

    # ---- part 1 and 2: one second of waiting, async def against def ----
    write("delivery.py", D["sleep_async"])
    write("main.py", MAIN1)
    srv = Server()
    timed("sleep_async", ["uv run ask.py 1 /delivery-fees", "uv run ask.py 3 /delivery-fees", "uv run ask.py 3 /delivery-fees /products"])
    swap(srv, "delivery.py", D["sleep_def"])
    timed("sleep_def", ["uv run ask.py 3 /delivery-fees", "uv run ask.py 3 /delivery-fees /products", "uv run ask.py 40 /delivery-fees", "uv run ask.py 50 /delivery-fees"])

    # ---- part 3 and 4: three companies, one after another, then together ----
    fee = Server("uv run fee_server.py", FEE_PORT)
    RES["scenes"]["fee_on"] = [{"cmd": "uv run fee_server.py", "out": "\n".join(fee.first), "server": []}]
    steps("fee_curl", ["curl http://127.0.0.1:9000/quick", "curl http://127.0.0.1:9000/town", "curl http://127.0.0.1:9000/dawn"])
    swap(srv, "delivery.py", D["seq_def"])
    timed("seq_def", ["uv run ask.py 1 /delivery-fees", "uv run ask.py 50 /delivery-fees"])
    swap(srv, "delivery.py", D["seq_async"])
    timed("seq_async", ["uv run ask.py 1 /delivery-fees", "uv run ask.py 3 /delivery-fees /products"])
    swap(srv, "delivery.py", D["sync_in_async"])
    timed("sync_in_async", ["uv run ask.py 1 /delivery-fees", "uv run ask.py 3 /delivery-fees /products"])
    swap(srv, "delivery.py", D["gather"])
    timed("gather", ["uv run ask.py 1 /delivery-fees", "uv run ask.py 3 /delivery-fees"])
    steps("gather", ["curl localhost:8000/delivery-fees"], srv)
    fee.stop()

    # ---- one slow company, then a time limit, then nobody ----
    fee = Server("uv run fee_server.py 10", FEE_PORT)
    srv.new_lines(wait=0)
    timed("slow", ["uv run ask.py 1 /delivery-fees"])
    srv.new_lines()
    steps("slow", ["curl -i localhost:8000/delivery-fees"], srv)
    swap(srv, "delivery.py", step_file("s205", "delivery.py"))
    timed("limit", ["uv run ask.py 1 /delivery-fees"])
    steps("limit", ["curl localhost:8000/delivery-fees"], srv)
    fee.stop()
    steps("nobody", ["curl -i localhost:8000/delivery-fees"], srv)
    swap(srv, "delivery.py", D["gather"])
    steps("e_connect", ["curl -i localhost:8000/delivery-fees"], srv)

    # ---- the bars of the timelines ----
    write("fee_clock.py", RES["code"]["fee_server.py"].replace('\nif __name__ == "__main__":', CLOCK + '\nif __name__ == "__main__":'))
    for name, wait, code in (("seq", "", D["seq_async"]), ("gather", "", D["gather"]), ("slow", " 10", D["gather"]), ("limit", " 10", step_file("s205", "delivery.py"))):
        fee = Server("uv run fee_clock.py" + wait, FEE_PORT)
        if name != "gather":
            swap(srv, "delivery.py", code)
        else:
            swap(srv, "delivery.py", code)
        line(name)
        fee.stop()

    # ---- the finished endpoint with 50 customers, and mistakes ----
    fee = Server("uv run fee_server.py", FEE_PORT)
    swap(srv, "delivery.py", step_file("s205", "delivery.py"))
    timed("done", ["uv run ask.py 1 /delivery-fees", "uv run ask.py 50 /delivery-fees"])
    steps("done", ["curl localhost:8000/delivery-fees"], srv)
    out = sh("""uv run python -c 'import httpx2, time, statistics
t = []
for _ in range(20):
    a = time.perf_counter(); httpx2.AsyncClient(); t.append((time.perf_counter() - a) * 1000)
print(round(statistics.median(t), 1))'""")
    RES["facts"]["client_ms"] = float(out)
    swap(srv, "delivery.py", D["no_await"])
    steps("e_await", ["curl -i localhost:8000/delivery-fees"], srv)
    srv.new_lines()
    write("delivery.py", D["await_in_def"])
    time.sleep(2.5)
    RES["scenes"]["e_def"] = [{"cmd": "uv run fastapi dev", "out": "", "server": srv.new_lines()}]
    print("e_def", RES["scenes"]["e_def"][0]["server"][-4:])
    srv.stop()
    fee.stop()

    # ---- part 5: computing ----
    write("sales.py", step_file("s205", "sales.py"))
    timed("compare", ["uv run compare.py", "uv run compare.py 1000"], key=sum)
    write("compare_bad.py", RES["code"]["compare.py"].split("\n\ndef one_by_one")[0] + "\n\nwith ProcessPoolExecutor(max_workers=4) as pool:\n    print(list(pool.map(total_sales, [1000] * 4)))\n")
    RES["code"]["compare_bad.py"] = open(os.path.join(PROJ, "compare_bad.py")).read()
    steps("e_guard", ["uv run compare_bad.py"])
    write("delivery.py", step_file("s205", "delivery.py"))
    write("report.py", R["block"])
    put("s205", ("main.py",))
    srv = Server()
    J = "-H 'Content-Type: application/json' -d "
    sh("curl -s -X POST localhost:8000/users " + J + """'{"name": "boss", "password": "shop-pass-1"}'""")
    subprocess.run(PSQL + " -c \"UPDATE users SET is_admin = true WHERE name = 'boss'\"", shell=True, check=True, capture_output=True)
    ENV["BOSS"] = json.loads(sh('curl -s -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"'))["access_token"]
    ASK = "TOKEN=$BOSS uv run ask.py 1 /reports/sales /products"
    timed("r_block", [ASK])
    swap(srv, "report.py", R["thread"])
    timed("r_thread", [ASK])
    swap(srv, "report.py", REND)
    timed("r_process", [ASK])
    steps("r_process", ['curl localhost:8000/reports/sales -H "Authorization: Bearer $BOSS"', "curl localhost:8000/reports/sales"], srv)
    # the same endpoint with the start method of Windows and macOS (spawn), saved again while the server runs
    spawn = REND.replace("ProcessPoolExecutor(max_workers=4)", 'ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn"))').replace("from fastapi", "from multiprocessing import get_context\n\nfrom fastapi", 1)
    swap(srv, "report.py", spawn)
    timed("r_spawn", [ASK])
    swap(srv, "report.py", REND)
    timed("r_again", [ASK])
    srv.stop()

    # ---- tests ----
    put("s205", ("test_delivery.py", "test_report.py"))
    write(".env", open(os.path.join(PROJ, ".env")).read())
    def pyt(name, args=""):
        c = "uv run pytest" + args
        RES["scenes"][name] = [{"cmd": c, "out": sh(c, cols=100), "server": []}]
        print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1], flush=True)
    pyt("t_all")
    pyt("t_new", " test_delivery.py test_report.py -v")
    D["no_try"] = step_file("s205", "delivery.py").replace("    try:\n        res = await client.get(path)\n        res.raise_for_status()\n    except httpx2.HTTPError:\n        return None\n", "    res = await client.get(path)\n    res.raise_for_status()\n")
    RES["code"]["d/no_try"] = D["no_try"]
    write("delivery.py", D["no_try"])
    pyt("t_mut")
    load_sql()
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
