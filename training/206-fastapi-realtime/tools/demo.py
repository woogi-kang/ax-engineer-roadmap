"""Runs every command of FastAPI 16강 (실시간으로 주고받기) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 15강 (s205 of 131's shop-api-steps, uv.lock too).
  16강's files (s206) and the versions of packing.py the lesson passes through come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234) with the databases
  shop_demo and shop_test. shop.sql is loaded first (it DROPS the tables).
- With API_PORT or PG_PORT set, those ports are used for real and written as 8000 and 5432.
- SECRET_KEY is made for the run and only passed through the environment.
- Streams (curl -N) are read line by line with the second each line arrived (facts). Timed measurements run three times; the median is kept.
- With NODE_JSDOM (a folder whose node_modules has jsdom) the two handed-out pages run against the server without a browser (tools/screens.mjs).
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), UV, UV_PYTHON, NODE_JSDOM
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps")
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l206-"))
PROJ = os.path.join(WORK, "shop-api")
HOME_SHOW = "/Users/haneul"
TIMES = 3
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {"runs": {}}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt|root)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000 and 5432."""
    return (t.replace("localhost:8000", "localhost:" + API_PORT).replace("127.0.0.1:8000", "127.0.0.1:" + API_PORT).replace("port=5432", "port=" + PG_PORT))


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
        r = subprocess.run(f"docker exec -i {PG} psql -U postgres -d {db} -q", shell=True, env=ENV, capture_output=True, text=True, input=step_file("s206", "shop.sql"))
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


KIT = step_file("s206", "packing.py")
K = {"end": KIT}
K["forever"] = KIT.replace("SECONDS = 10\n", "").replace("    for _ in range(SECONDS):\n", "    while True:\n")
K["blocking"] = (K["forever"].replace("import asyncio\n", "import time\n").replace("async def watch_orders", "def watch_orders")
                 .replace("await asyncio.to_thread(find_new_orders, last_id)", "find_new_orders(last_id)").replace("await asyncio.sleep(1)", "time.sleep(1)"))
K["inside"] = (K["end"].replace("from fastapi import APIRouter, Depends, Header\n", "from fastapi import APIRouter, Header, HTTPException\n").replace("from auth import get_admin\n", "")
               .replace('@router.get(\n    "/orders", response_class=EventSourceResponse, dependencies=[Depends(get_admin)]\n)\n', '@router.get("/orders", response_class=EventSourceResponse)\n')
               .replace("async def watch_orders(last_event_id: int = Header(default=0)):\n", 'async def watch_orders(\n    last_event_id: int = Header(default=0), authorization: str = Header(default="")\n):\n    if not authorization:\n        raise HTTPException(status_code=401, detail="로그인해 주세요")\n'))
K["plain"] = KIT.replace("response_class=EventSourceResponse, ", "")
for n, t in K.items():
    assert n == "end" or t != KIT, n
TICK = '''import asyncio

from fastapi import FastAPI
from fastapi.sse import EventSourceResponse

app = FastAPI()


@app.get("/tick", response_class=EventSourceResponse)
async def tick():
    for number in range(1, 4):
        yield {"number": number}
        await asyncio.sleep(1)
'''
ECHO = '''from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


@app.websocket("/echo")
async def echo(socket: WebSocket):
    await socket.accept()
    try:
        while True:
            text = await socket.receive_text()
            await socket.send_text(f"{text} 잘 들었어요")
    except WebSocketDisconnect:
        print("고객이 나갔어요")
'''
A = {"B": '-H "Authorization: Bearer $BOSS"', "T": '-H "Authorization: Bearer $TOKEN"', "J": '-H "Content-Type: application/json"'}
WATCH = f"curl -N localhost:8000/packing/orders {A['B']}"
ORDER = f"""curl -X POST localhost:8000/orders {A['T']} {A['J']} -d '{{"productId": 1, "qty": 2}}'"""
STAT = """docker exec -it my-pg psql -U postgres -c "SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'shop_demo' GROUP BY state\""""


def psql(sql):
    r = subprocess.run(PSQL + " -tA", shell=True, env=ENV, capture_output=True, text=True, input=sql)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def docker(cmd):
    """A docker command shown with my-pg and run on PG."""
    return {"cmd": cmd, "out": show(run_tty(cmd.replace("my-pg", PG), PROJ).decode().replace("\r\n", "\n").rstrip("\n")), "server": []}


class Stream:
    """curl -N in the background: lines holds (seconds since the start, line)."""
    def __init__(self, cmd=WATCH):
        self.t0 = time.time()
        self.p = subprocess.Popen(["bash", "-c", "exec " + real(cmd).replace("curl ", "curl -s ", 1)], env=ENV, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.lines = []
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for l in self.p.stdout:
            self.lines.append((round(time.time() - self.t0, 2), l.rstrip("\n")))

    def stop(self):
        self.p.terminate()
        self.p.wait()
        return self.lines


class Talk:
    """The websockets command (it comes with fastapi[standard]) in a pseudo terminal. rows: what was typed (>), what came (<), and notices."""
    def __init__(self, url):
        self.m, s = tty(120)
        self.p = subprocess.Popen(["bash", "-c", real(f"{UV} run websockets {url}")], cwd=PROJ, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        self.raw = b""
        threading.Thread(target=self.read, daemon=True).start()
        time.sleep(1.5)

    def read(self):
        while True:
            try:
                d = os.read(self.m, 65536)
            except OSError:
                return
            if not d:
                return
            self.raw += d

    def say(self, text):
        os.write(self.m, (text + "\n").encode())
        time.sleep(0.6)

    def stop(self):
        if self.p.poll() is None:
            os.write(self.m, b"\x04")
        try:
            self.p.wait(3)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
        time.sleep(0.2)
        return self.raw.decode(errors="replace")


def times(cmd, limit=8):
    """Seconds curl needed for one request; limit seconds without an answer count as None."""
    r = subprocess.run(["bash", "-c", real(cmd).replace("curl ", f"curl -s -o /dev/null -m {limit} -w '%{{http_code}} %{{time_total}}' ", 1)], env=ENV, capture_output=True, text=True).stdout.split()
    return None if r[0] == "000" else round(float(r[1]), 3)


def middle(name, f):
    runs = [f() for _ in range(TIMES)]
    RES["facts"]["runs"][name] = runs
    mid = sorted(runs, key=lambda v: 99 if v is None else v)[TIMES // 2]
    print("measured", name, runs, flush=True)
    return mid


def restart_after_save(srv):
    """Seconds from saving products.py until the restarted server answers, with one screen open; 12 at most."""
    st = Stream()
    time.sleep(1.5)
    n = srv.text().count("Application startup complete")
    srv.new_lines(wait=0)
    text = open(os.path.join(PROJ, "products.py"), encoding="utf-8").read()
    t = time.time()
    with open(os.path.join(PROJ, "products.py"), "w", encoding="utf-8") as f:
        f.write(text.rstrip("\n") + "\n" * (2 if text.endswith("\n") and not text.endswith("\n\n") else 1))
    got = None
    while time.time() - t < 12.5:
        if srv.text().count("Application startup complete") > n:
            got = round(time.time() - t, 1); break
        time.sleep(0.1)
    lines = srv.new_lines(wait=0)
    st.stop()
    if got is None:
        srv.started(n + 1)
    time.sleep(1)
    return got, lines


def main():
    os.makedirs(PROJ)
    for f in os.listdir(os.path.join(STEPS, "s205")):
        if not f.startswith("__"):
            write(f, step_file("s205", f))
    write("README.md", "")
    ENV["SECRET_KEY"] = os.urandom(32).hex()   # only in this process, never in a file
    write(".env", 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:5173\n')
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh("uv --version"), "python": sh("uv run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"),
                       "packages": {x.group(1): x.group(2) for x in re.finditer(r"^(fastapi|starlette|uvicorn|websockets|anyio|pytest|psycopg)\s+(\S+)", pk, re.M)}}
    for f in ("packing.py", "chat.py", "db.py", "models.py", "orders.py", "main.py", "auth.py", "products.py", "conftest.py", "test_packing.py", "test_chat.py", "packing.html", "chat.html"):
        RES["code"]["s206/" + f] = step_file("s206", f)
    for f in ("orders.py", "db.py", "conftest.py"):
        RES["code"]["s205/" + f] = step_file("s205", f)
    RES["code"].update({"k/" + n: t for n, t in K.items()})
    RES["code"].update({"tick.py": TICK, "echo.py": ECHO})
    load_sql()

    # ---- 13강's two people ----
    srv = Server()
    for n in ("haneul", "boss"):
        sh("curl -s -X POST localhost:8000/users " + A["J"] + f""" -d '{{"name": "{n}", "password": "shop-pass-1"}}'""")
    psql("UPDATE users SET is_admin = true WHERE name = 'boss'")
    tok = lambda n: json.loads(sh(f'curl -s -X POST localhost:8000/token -d "username={n}" -d "password=shop-pass-1"'))["access_token"]
    ENV["TOKEN"], ENV["BOSS"] = tok("haneul"), tok("boss")

    # ---- part 1: the packing asks again and again ----
    LIST = f"curl localhost:8000/orders {A['B']}"
    steps("still", [LIST, ORDER, LIST])
    srv.new_lines()
    POLL = f"for i in {{1..10}}; do curl -s -o /dev/null localhost:8000/orders {A['B']}; sleep 1; done"
    steps("poll", [POLL], srv)
    srv.stop()

    # ---- part 2: the smallest stream ----
    write("tick.py", TICK)
    srv = Server("uv run fastapi dev tick.py")
    st = Stream("curl -N localhost:8000/tick")
    time.sleep(4.5)
    RES["facts"]["tick"] = st.stop()
    steps("tick", ["curl -N localhost:8000/tick", "curl -i -N localhost:8000/tick"])
    srv.stop()
    os.remove(os.path.join(PROJ, "tick.py"))

    # ---- the packing's stream, written the first way: endless, and get_conn as in 15강 ----
    old_auth = {f: step_file("s205", f) for f in ("auth.py", "products.py")}
    put("s206", ("db.py", "models.py", "main.py", "chat.py", "packing.html", "chat.html"))
    RES["code"]["o/patch"] = step_file("s206", "orders.py").replace(', scope="function"', "")
    write("orders.py", RES["code"]["o/patch"])
    write("packing.py", K["forever"])
    psql("DELETE FROM orders")
    srv = Server()
    st = Stream()
    time.sleep(3)
    t = time.time() - st.t0
    new = steps("packing_order", [ORDER])
    time.sleep(2.5)
    RES["facts"]["packing"] = {"sent": round(t, 2), "lines": st.stop()}
    RES["scenes"]["packing"] = [{"cmd": WATCH, "out": "\n".join(l for _, l in RES["facts"]["packing"]["lines"]), "server": []}]
    oid = json.loads(new[0]["out"])["id"]
    steps("no_token", ["curl -i localhost:8000/packing/orders"], srv)
    steps("customer_watch", [f"curl -i localhost:8000/packing/orders {A['T']}"], srv)
    PATCH = f"curl -X PATCH localhost:8000/orders/{oid} {A['B']} {A['J']} -d "
    steps("patch", [PATCH + """'{"status": "완료"}'""", PATCH + """'{"status": "다 됨"}'""", PATCH.replace("$BOSS", "$TOKEN") + """'{"status": "완료"}'"""], srv)

    # ---- resume: two orders came while the screen was off ----
    ids = [json.loads(r["out"])["id"] for r in steps("resume_orders", [ORDER, ORDER.replace('"productId": 1, "qty": 2', '"productId": 3'), ORDER.replace('"productId": 1, "qty": 2', '"productId": 4')])]
    for name, extra in (("all", ""), ("last", f' -H "Last-Event-ID: {ids[0]}"')):
        st = Stream(WATCH + extra)
        time.sleep(1.5)
        RES["scenes"]["resume_" + name] = [{"cmd": WATCH + extra, "out": "\n".join(l for _, l in st.stop()), "server": []}]
    psql("DELETE FROM orders")

    # ---- part 4: 20 screens and the database's connections, before and after scope="function" ----
    def screens(n, name):
        ss = [Stream() for _ in range(n)]
        time.sleep(3 if n < 50 else 5)
        for _ in range(12):   # a connection that looks for new orders at this very moment shows up too: wait for a quiet one
            RES["scenes"][name] = [docker(STAT)]
            if n >= 50 or re.findall(r"^\s*(idle|active|idle in transaction)?\s*\|\s*(\d+)", RES["scenes"][name][0]["out"], re.M) == ([("idle in transaction", str(n))] if name == "held" else []):
                break
            time.sleep(0.3)
        RES["facts"][name] = [int(x) for x in re.findall(r"^\s*idle in transaction\s*\|\s*(\d+)", RES["scenes"][name][0]["out"], re.M)] or [0]
        if n >= 50:   # what other customers get meanwhile: 20 requests for one product, one after another
            c = real("curl -s -o /dev/null -m 8 -w '%{http_code}' localhost:8000/products/1")
            codes = [subprocess.run(["bash", "-c", c], env=ENV, capture_output=True, text=True).stdout for _ in range(20)]
            RES["facts"][name + "_products"] = codes
            RES["facts"].setdefault(name + "_dead", []).append(sum(s.p.poll() is not None for s in ss))   # screens whose stream broke off
            RES["scenes"][name + "_log"] = [{"cmd": "uv run fastapi dev", "out": "", "server": [l for l in srv.new_lines() if "OperationalError" in l or "too many" in l][-3:]}]
            print(name, codes, RES["facts"][name + "_dead"], RES["scenes"][name + "_log"][0]["server"], flush=True)
        for s in ss:
            s.p.terminate()
        time.sleep(2)
        print(name, RES["scenes"][name][0]["out"].replace("\n", " / "), flush=True)
    screens(20, "held")
    for _ in range(TIMES):
        screens(100, "held100")
    srv.new_lines()
    # a save that fails at the very end: a trigger that raises when the transaction commits
    psql("""CREATE FUNCTION stop_save() RETURNS trigger AS $$ BEGIN RAISE EXCEPTION '저장을 막았어요'; END $$ LANGUAGE plpgsql;
CREATE CONSTRAINT TRIGGER stop_save AFTER INSERT ON orders DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION stop_save();""")
    COUNT = "docker exec -it my-pg psql -U postgres -d shop_demo -c 'SELECT count(*) FROM orders'"
    ORDER_I = ORDER.replace("curl ", "curl -i ", 1)
    steps("commit_before", [ORDER_I], srv)
    RES["scenes"]["commit_before"].append(docker(COUNT))
    srv.stop()
    put("s206", ("auth.py", "products.py", "orders.py"))
    srv = Server()
    steps("commit_after", [ORDER_I], srv)
    psql("DROP TRIGGER stop_save ON orders; DROP FUNCTION stop_save();")
    screens(20, "freed")
    for _ in range(TIMES):
        screens(100, "freed100")

    # ---- saving while a screen is open ----
    def saved(name):
        runs, lines = [], []
        for _ in range(TIMES if name == "ten" else 1):
            g, lines = restart_after_save(srv)
            runs.append(g)
        RES["facts"]["runs"]["restart " + name] = runs
        RES["scenes"]["reload_" + name] = [{"cmd": "uv run fastapi dev", "out": "", "server": lines}]
        print("restart", name, runs, lines[-4:], flush=True)
    saved("forever")
    srv.stop()

    # ---- 40 screens written with def ----
    def blocked(name):
        write("packing.py", K[name])
        srv = Server()
        ss = [Stream() for _ in range(40)]
        time.sleep(3)
        v = times("curl localhost:8000/products/1", 6)
        for s in ss:
            s.p.terminate()
        time.sleep(2)
        RES["facts"]["runs"].setdefault(name + " 40, screens closed", []).append(times("curl localhost:8000/products/1", 6))
        srv.stop()
        return v
    middle("def 40", lambda: blocked("blocking"))
    middle("async 40", lambda: blocked("end"))
    srv = Server()
    saved("ten")

    # ---- the pages, without a browser ----
    if os.environ.get("NODE_JSDOM"):
        psql("DELETE FROM orders")
        r = subprocess.run(["node", os.path.join(HERE, "screens.mjs"), f"http://127.0.0.1:{API_PORT}"], env=ENV, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        RES["facts"]["screens"] = json.loads(r.stdout)
        print("screens", r.stdout, flush=True)

    # ---- part 5: the smallest WebSocket, then the room ----
    srv.new_lines()
    customer = json.loads(sh(f"curl -s localhost:8000/users/me {A['T']}"))["id"]
    url = f"ws://localhost:8000/chat/{customer}"
    g, s = Talk(url), Talk(url)
    g.say(ENV["TOKEN"]); s.say(ENV["BOSS"])
    g.say("몇 시까지 해요?"); s.say("9시까지요"); time.sleep(0.5)
    talk = {"customer": g.stop(), "shop": s.stop()}
    RES["scenes"]["talk"] = [{"cmd": f"uv run websockets {url}", "out": show(talk[w]), "server": srv.new_lines() if w == "customer" else []} for w in ("customer", "shop")]
    for name, where, first in (("other", f"ws://localhost:8000/chat/{customer + 1}", ENV["TOKEN"]), ("wrong", url, "틀린 토큰")):
        x = Talk(where); x.say(first); time.sleep(0.5)
        RES["scenes"]["closed_" + name] = [{"cmd": f"uv run websockets {where}", "out": show(x.stop()), "server": srv.new_lines()}]
    x = Talk(f"ws://localhost:8000/chats/{customer}")
    RES["scenes"]["e_path"] = [{"cmd": f"uv run websockets ws://localhost:8000/chats/{customer}", "out": show(x.stop()), "server": srv.new_lines()}]

    # ---- mistakes ----
    psql("DELETE FROM orders")
    steps("e_setup", [ORDER])
    swap(srv, "packing.py", K["inside"])
    steps("e_inside", ["curl -i -N localhost:8000/packing/orders"], srv)
    swap(srv, "packing.py", K["end"])
    steps("e_outside", ["curl -i -N localhost:8000/packing/orders"], srv)
    swap(srv, "packing.py", K["plain"])
    steps("e_plain", [f"curl -i -N localhost:8000/packing/orders {A['B']}"], srv)
    srv.stop()
    write("echo.py", ECHO)
    srv = Server("uv run fastapi dev echo.py")
    x = Talk("ws://localhost:8000/echo"); x.say("안녕하세요"); x.say("여기 와이파이 있어요?")
    RES["scenes"]["echo"] = [{"cmd": "uv run websockets ws://localhost:8000/echo", "out": show(x.stop()), "server": srv.new_lines()}]
    srv.stop()
    os.remove(os.path.join(PROJ, "echo.py"))

    # ---- tests ----
    put("s206", ("packing.py", "test_packing.py", "test_chat.py", "conftest.py"))

    def pyt(name, args=""):
        c = "uv run pytest" + args
        RES["scenes"][name] = [{"cmd": c, "out": sh(c, cols=100), "server": []}]
        print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1], flush=True)
    pyt("t_all")
    pyt("t_new", " test_packing.py test_chat.py -v")
    RES["code"]["k/no_status"] = KIT.replace(" AND status = '접수'", "")
    assert RES["code"]["k/no_status"] != KIT
    write("packing.py", RES["code"]["k/no_status"])
    pyt("t_mut")
    write("packing.py", KIT)
    # without the room check nobody closes the stranger's socket: the test waits for ever instead of failing
    write("chat.py", re.sub(r'        if not user\["isAdmin"\] and .*?return\n', "", step_file("s206", "chat.py"), flags=re.S))
    assert open(os.path.join(PROJ, "chat.py"), encoding="utf-8").read() != step_file("s206", "chat.py")
    r = subprocess.run(["timeout", "-k", "2", "20", UV, "run", "pytest", "test_chat.py"], cwd=PROJ, env=ENV, capture_output=True)
    RES["facts"]["no_check_hangs"] = r.returncode in (124, 137)
    print("without the room check the test hangs:", r.returncode, flush=True)
    load_sql()
    text = json.dumps(RES, ensure_ascii=False, indent=1).replace(ENV["TOKEN"], "고객_토큰").replace(ENV["BOSS"], "관리자_토큰").replace(ENV["SECRET_KEY"], "")
    text = re.sub(r"eyJ[\w-]+(?:\.[\w-]+)*", "테스트_토큰", text)   # pytest prints the test users' tokens when a test fails
    with open(os.path.join(HERE, "out", "res.json"), "w", encoding="utf-8") as f:
        f.write(text)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
