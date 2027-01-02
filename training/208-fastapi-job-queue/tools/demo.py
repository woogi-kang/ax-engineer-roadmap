"""Runs every command of FastAPI 18강 (오래 걸리는 일 맡기기) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 17강 (s207 of 131's shop-api-steps, uv.lock too).
  The versions of orders.py, receipt.py and worker.py the lesson passes through are cut from s208. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234) with the databases
  shop_demo and shop_test. shop.sql is loaded first (it DROPS the tables). Redis is a running redis:8 container (REDIS_CONTAINER,
  REDIS_PORT); it is FLUSHED, stopped and started again.
- Every server, the mail server and the worker run in pseudo terminals. Kills are the handed-out crash.py, for real.
- With other ports set, those are used for real and written as 8000, 5432, 6379 and 9100.
- Timings: a timed command runs TIMES times (3) and the run with the median time is kept; all times go to facts.runs.
Usage: python3 tools/demo.py
  containers of its own:
    docker run --name fastapi-lab-208 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:5432:5432 -d postgres:18
    for db in shop_demo shop_test; do docker exec fastapi-lab-208 createdb -U postgres $db; done
    docker run --name redis-lab-208 -p 127.0.0.1:6379:6379 -d redis:8
  env: API_PORT (8000), PG_PORT (5432), REDIS_PORT (6379), MAIL_PORT (9100), PG_CONTAINER (my-pg), REDIS_CONTAINER (my-redis), UV, UV_PYTHON
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps")
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
MAIL_PORT = os.environ.get("MAIL_PORT", "9100")
REDIS_PORT = os.environ.get("REDIS_PORT", "6379")
PG = os.environ.get("PG_CONTAINER", "my-pg")
RD = os.environ.get("REDIS_CONTAINER", "my-redis")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l208-"))
PROJ = os.path.join(WORK, "shop-api")
HOME_SHOW = "/Users/haneul"
TIMES = 3
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {"runs": {}, "times": {}}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt|root)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = re.sub(r"eyJ[\w-]+\.[\w-]+(?:\.[\w-]+)?", "(토큰)", t)   # a login token in a failed test's output
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    t = re.sub(rf"(?<=:){MAIL_PORT}\b", "9100", t)
    t = re.sub(rf"(?<=:){REDIS_PORT}\b", "6379", t).replace(RD, "my-redis").replace(PG, "my-pg")
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports and containers this run uses, in a command or a file the lesson writes with 8000, 5432, 6379 and 9100."""
    return (t.replace("localhost:8000", "localhost:" + API_PORT).replace("port=5432", "port=" + PG_PORT).replace("localhost:6379", "localhost:" + REDIS_PORT)
            .replace("127.0.0.1:9100", "127.0.0.1:" + MAIL_PORT).replace('"127.0.0.1", 9100', f'"127.0.0.1", {MAIL_PORT}')
            .replace("docker exec my-redis", "docker exec " + RD).replace("docker stop my-redis", "docker stop " + RD).replace("docker start my-redis", "docker start " + RD)
            .replace("docker exec my-pg", "docker exec " + PG))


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
        r = subprocess.run(f"docker exec -i {PG} psql -U postgres -d {db} -q", shell=True, env=ENV, capture_output=True, text=True, input=step_file("s208", "shop.sql"))
        assert r.returncode == 0, r.stderr


def port_free(port=API_PORT):
    return subprocess.run(f"curl -s -m 2 -o /dev/null 127.0.0.1:{port}/", shell=True).returncode == 7


class Server:
    """A server in the project, in a pseudo terminal. new_lines() returns the log lines written since the last call."""
    def __init__(self, cmd="uv run fastapi dev", port=API_PORT):
        for _ in range(40):
            if not port or port_free(port):
                break
            time.sleep(0.25)
        assert not port or port_free(port), f"port {port} is busy"
        self.port = port
        self.path = os.path.join(WORK, f"srv-{port or time.time()}.log")
        self.log = open(self.path, "wb")
        cmd = cmd.replace("uv ", UV + " ", 1) + (f" --port {API_PORT}" if "fastapi" in cmd and API_PORT != "8000" else "")
        self.m, s = tty()
        self.p = subprocess.Popen(cmd, cwd=PROJ, shell=True, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        threading.Thread(target=self.copy, daemon=True).start()
        if "fastapi" in cmd:
            self.started(1)
        for _ in range(80):
            if not port or not port_free(port):
                break
            time.sleep(0.25)
        time.sleep(0.5 if port else 0)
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
        try:
            os.killpg(self.p.pid, signal.SIGINT)
        except ProcessLookupError:
            pass
        try:
            self.p.wait(8)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
        for _ in range(40):
            if not self.port or port_free(self.port):
                break
            time.sleep(0.25)
        time.sleep(0.3)
        return self.new_lines(wait=0)


def steps(name, cmds, wait=1.0, **logs):
    """Runs cmds one by one. logs: api=, mail=, work= servers, whose new lines go next to each command after `wait` seconds."""
    rows = []
    for c in cmds:
        r = {"cmd": c, "out": sh(c)}
        time.sleep(wait if logs else 0)
        r.update({k: v.new_lines(wait=0) for k, v in logs.items()})
        rows.append(r)
        print(name, "|", r["cmd"][:80], "->", r["out"][:140].replace("\n", " / "), {k: r[k][-3:] for k in logs}, flush=True)
    RES["scenes"].setdefault(name, []).extend(rows)
    return rows


def note(name, **logs):
    """Lines the servers printed without a command of ours."""
    r = {"cmd": "", "out": "", **{k: v.new_lines(wait=0) for k, v in logs.items()}}
    RES["scenes"].setdefault(name, []).append(r)
    print(name, "|", {k: r[k] for k in logs}, flush=True)


def until(srv, text, secs=20):
    """Waits until srv prints text (after what was already read)."""
    for _ in range(int(secs * 20)):
        if text in srv.text()[srv.pos:]:
            return
        time.sleep(0.05)
    raise RuntimeError(f"no {text!r}: " + srv.text()[-600:])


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




def cut(text, *pairs):
    """text with every (old, new) replaced; each old must be there exactly once."""
    for old, new in pairs:
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    return text


OEND, REND, WEND = step_file("s208", "orders.py"), step_file("s208", "receipt.py"), step_file("s208", "worker.py")
O = {}
O["bg"] = cut(OEND, ("from jobs import add_job\nfrom models import Order, OrderIn, OrderPatch\n", "from models import Order, OrderIn, OrderPatch\nfrom receipt import send_receipt\n"),
              ('tasks.add_task(add_job, "receipt", saved["id"])', 'tasks.add_task(send_receipt, saved["id"])'))
O["wait"] = cut(O["bg"], ("APIRouter, BackgroundTasks, Depends", "APIRouter, Depends"),
                ('    order: OrderIn,\n    tasks: BackgroundTasks,\n    user=Depends(get_user),\n    conn=Depends(get_conn, scope="function"),\n',
                 '    order: OrderIn, user=Depends(get_user), conn=Depends(get_conn, scope="function")\n'),
                ('    tasks.add_task(send_receipt, saved["id"])\n', '    conn.commit()\n    send_receipt(saved["id"])\n'))
O["early"] = cut(O["bg"], ('    user=Depends(get_user),\n    conn=Depends(get_conn, scope="function"),\n', "    user=Depends(get_user),\n    conn=Depends(get_conn),\n"))
O["direct"] = cut(OEND, ('tasks.add_task(add_job, "receipt", saved["id"])', 'add_job("receipt", saved["id"])'))
RC1 = cut(REND, ('        headers={"Idempotency-Key": f"receipt-{order_id}"},\n', ""))
BACK = WEND[WEND.index("def bring_back"):WEND.index("if __name__")]
W = {"first": cut(WEND, (BACK, ""), ("    bring_back()\n", ""))}
W["zero"] = cut(W["first"], ('jobs.WORKING, 1, "RIGHT"', 'jobs.WORKING, 0, "RIGHT"'))

ORDER = """curl localhost:8000/orders -H "$AUTH" --json "$ORDER\""""
ORDER_T = """curl -w '\\n%{time_total}초\\n' localhost:8000/orders -H "$AUTH" --json "$ORDER\""""
THREE = f"for i in 1 2 3; do {ORDER}; echo; done"
CLI = "docker exec my-redis redis-cli "
SQL3 = """docker exec my-pg psql -U postgres -d shop_demo -c "SELECT id, product_id, qty FROM orders ORDER BY id DESC LIMIT 3\""""


def job(n):
    return f'curl localhost:8000/jobs/{n} -H "$AUTH"'


def last_job():
    return sh(CLI + "GET jobs:last").strip().strip('"')


def worker(text=None):
    if text:
        write("worker.py", text)
    s = Server("uv run worker.py", None)
    s.pos = 0
    until(s, "작업을 기다려요")
    return s


RUSH = """import json, os, sys, time, threading, urllib.request as u
n = []
def one():
    a = time.time()
    r = u.Request("http://127.0.0.1:%s/orders", data=os.environ["ORDER"].encode(), headers={"Content-Type": "application/json", "Authorization": os.environ["AUTH"][15:]})
    u.urlopen(r).read(); n.append(round(time.time() - a, 2))
t = [threading.Thread(target=one) for _ in range(60)]
[x.start() for x in t]; [x.join() for x in t]
print(json.dumps(sorted(n)))
""" % API_PORT


def rush(name):
    """60 customers order at the same moment; the seconds each waited, sorted. Three runs, the one with the median last answer first."""
    path = os.path.join(WORK, "rush.py")
    open(path, "w").write(RUSH)
    runs = []
    for _ in range(TIMES):
        runs.append(json.loads(subprocess.run(["python3", path], env=ENV, capture_output=True, text=True, check=True).stdout))
        time.sleep(7.5 if name == "rush_bg" else 1)
    RES["facts"][name] = sorted(runs, key=lambda r: r[-1])
    print(name, [(r[0], r[30], r[-1]) for r in RES["facts"][name]], flush=True)


def main():
    os.makedirs(PROJ)
    for f in os.listdir(os.path.join(STEPS, "s207")):
        if not f.startswith("__"):
            write(f, step_file("s207", f))
    write("README.md", "")
    ENV["SECRET_KEY"] = os.urandom(32).hex()
    write(".env", 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nREDIS_URL=redis://localhost:6379/0\n')
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh("uv --version"), "python": sh("uv run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"), "redis": sh(CLI + "INFO server").split("redis_version:")[1].split()[0],
                       "cpus": sh("uv run python -c 'import os; print(os.process_cpu_count())'"),
                       "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|starlette|uvicorn|httpx2|redis|pytest|psycopg)\s+(\S+)", pk, re.M)}}
    for f in sorted(os.listdir(os.path.join(STEPS, "s208"))):
        if f.endswith(".py"):
            RES["code"]["s208/" + f] = step_file("s208", f)
    for f in ("mail_server.py", "crash.py"):
        t = open(os.path.join(CH, f), encoding="utf-8").read()
        RES["code"][f] = t
        write(f, t)
    RES["code"].update({"o/" + k: v for k, v in O.items()})
    RES["code"].update({"w/" + k: v for k, v in W.items()})
    RES["code"]["receipt1"] = RC1
    load_sql()
    subprocess.run(f"docker exec {RD} redis-cli FLUSHALL", shell=True, check=True, capture_output=True)
    ENV["ORDER"] = '{"productId": 1, "qty": 2}'

    # ---- before: 15강's report makes the admin wait ----
    api = Server()
    sh("curl -s localhost:8000/users " + """--json '{"name": "boss", "password": "shop-pass-1"}'""")
    subprocess.run(PSQL + " -c \"UPDATE users SET is_admin = true WHERE name = 'boss'\"", shell=True, check=True, capture_output=True)
    ENV["AUTH"] = "Authorization: Bearer " + json.loads(raw('curl -s localhost:8000/token -d "username=boss" -d "password=shop-pass-1"'))["access_token"]
    timed("old_sales", ["""curl -w '\\n%{time_total}초\\n' localhost:8000/reports/sales -H "$AUTH\""""])
    api.stop()

    # ---- part 1: the customer waits for the mail ----
    put("s208", ("settings.py",))
    write("receipt.py", RC1)
    write("orders.py", O["wait"])
    mail = Server("uv run mail_server.py", MAIL_PORT)
    RES["scenes"]["mail_on"] = [{"cmd": "uv run mail_server.py", "out": "\n".join(mail.first)}]
    print(mail.first)
    api = Server()
    timed("wait", [ORDER_T])
    note("wait", mail=mail)

    # ---- part 2: BackgroundTasks, then a power cut ----
    swap(api, "orders.py", O["bg"])
    timed("bg", [ORDER_T])
    time.sleep(3.5)
    note("bg", mail=mail, api=api)
    steps("lost", [ORDER, "uv run crash.py fastapi"], wait=0, mail=mail)
    time.sleep(3)
    note("lost", mail=mail, api=api)
    api.stop()
    api = Server()
    steps("lost3", [THREE, "uv run crash.py fastapi"], wait=0, mail=mail)
    time.sleep(3)
    note("lost3", mail=mail)
    api.stop()
    steps("lost3", [SQL3])
    # Ctrl+C instead: does the server finish the mail?
    api = Server()
    steps("ctrlc", [ORDER], wait=0, mail=mail)
    t = time.time()
    api.stop()
    RES["facts"]["ctrlc_seconds"] = round(time.time() - t, 1)
    time.sleep(1)
    note("ctrlc", mail=mail)
    api = Server()
    swap(api, "orders.py", O["early"])
    steps("early", [ORDER.replace("curl ", "curl -i ")], wait=1.5, api=api, mail=mail)

    # ---- part 3: the line in Redis, first by hand, then by the server ----
    steps("hand", [CLI + "LPUSH todo A", CLI + "LPUSH todo B", CLI + "LRANGE todo 0 -1", CLI + "BLMOVE todo doing RIGHT LEFT 1", CLI + "LRANGE todo 0 -1",
                   CLI + "LRANGE doing 0 -1", CLI + "LREM doing 1 A", CLI + "LRANGE doing 0 -1", CLI + "BLMOVE todo doing RIGHT LEFT 1", CLI + "BLMOVE todo doing RIGHT LEFT 1", CLI + "DEL todo doing"])
    put("s208", ("jobs.py", "models.py"))
    swap(api, "orders.py", OEND)
    subprocess.run(f"docker exec {RD} redis-cli FLUSHDB", shell=True, check=True, capture_output=True)
    steps("queue", [ORDER_T, ORDER_T], mail=mail, api=api)
    steps("queue", [CLI + "LRANGE jobs:waiting 0 -1", CLI + "HGETALL job:1"])

    # ---- part 4: the worker ----
    w = worker(W["first"])
    until(w, "2번 작업 끝")
    note("work", work=w, mail=mail)
    steps("work", [CLI + "LRANGE jobs:waiting 0 -1", CLI + "HGETALL job:1"])
    steps("work", [ORDER_T], wait=4, work=w, mail=mail)
    timed("q_order", [ORDER_T])
    until(w, "6번 작업 끝")
    w.stop()
    mail.new_lines()
    write("worker.py", W["zero"])
    t = time.time()
    RES["scenes"]["zero"] = [{"cmd": "uv run worker.py", "out": sh("uv run worker.py")}]
    RES["facts"]["zero_seconds"] = round(time.time() - t, 1)
    print("zero", RES["scenes"]["zero"][0]["out"][-300:])
    mail.stop()
    w = worker(W["first"])
    w.new_lines(wait=0)
    steps("failed", [ORDER], wait=2, work=w)
    steps("failed", [CLI + "HGETALL job:" + last_job()])
    w.stop()
    mail = Server("uv run mail_server.py", MAIL_PORT)

    # ---- part 5: 202, then ask for the state ----
    put("s208", ("report.py",))
    api.started(2)
    time.sleep(2)
    api.new_lines(wait=0)
    steps("report", ['curl -i -X POST localhost:8000/reports -H "$AUTH"'])
    n = last_job()
    steps("report", [job(n)])
    w = worker()
    time.sleep(0.7)
    steps("report", [job(n), "curl -w '\\n%{time_total}초\\n' localhost:8000/products"])
    until(w, f"{n}번 작업 끝")
    steps("report", [job(n), job(99), f"curl localhost:8000/jobs/{n}"])
    note("report", work=w)
    timed("post_report", ["""curl -w '\\n%{time_total}초\\n' -X POST localhost:8000/reports -H "$AUTH\""""])
    until(w, f"{int(n) + 3}번 작업 끝", 40)
    w.new_lines(wait=0)

    # ---- part 6: the worker dies ----
    mail.new_lines(wait=0)
    steps("die", [ORDER], wait=0.3, work=w)
    n = last_job()
    steps("die", ["uv run crash.py worker.py"], wait=0.5, mail=mail, work=w)
    steps("die", [CLI + "LRANGE jobs:working 0 -1", job(n)])
    w.stop()
    w = worker()
    time.sleep(3)
    note("die", work=w, mail=mail)
    steps("die", [job(n)])
    w.stop()
    w = worker(WEND)
    until(w, f"{n}번 작업 끝")
    note("back", work=w, mail=mail)
    steps("back", [job(n)])
    steps("back3", [THREE, "uv run crash.py worker.py"], wait=0.3, work=w, mail=mail)
    w.stop()
    w = worker()
    until(w, f"{int(n) + 3}번 작업 끝")
    note("back3", work=w, mail=mail)
    for name, text in (("twice", RC1), ("key", REND)):
        w.stop()
        mail.stop()
        write("receipt.py", text)
        time.sleep(2.5)
        w = worker()
        mail = Server("uv run mail_server.py 8", MAIL_PORT)
        w.new_lines(wait=0)
        mail.new_lines(wait=0)
        steps(name, [ORDER], wait=0)
        until(mail, "메일을 보냈어요")
        steps(name, ["uv run crash.py worker.py"], wait=0.3, mail=mail, work=w)
        w.stop()
        w = worker()
        until(w, f"{last_job()}번 작업 끝")
        note(name, work=w, mail=mail)
        steps(name, [job(last_job())])
    mail.stop()
    mail = Server("uv run mail_server.py", MAIL_PORT)

    # ---- part 7: two workers, no Redis, the job put in line too early ----
    w.new_lines(wait=0)
    steps("two", ['curl -X POST localhost:8000/reports -H "$AUTH"'], wait=1)
    w2 = worker()
    until(w2, f"{last_job()}번 작업 끝")
    RES["scenes"]["two"] += [{"cmd": "", "out": "", "work": w.new_lines(wait=0), "work2": w2.new_lines(wait=0)}]
    print("two", RES["scenes"]["two"][-1])
    w2.stop()
    w.stop()
    time.sleep(1)
    api.new_lines(wait=0)
    steps("no_redis", ["docker stop my-redis"])
    steps("no_redis", [ORDER.replace("curl ", "curl -i ")], wait=6, api=api)
    steps("no_redis", ["docker start my-redis"])
    time.sleep(2)
    steps("no_redis", [CLI + "LRANGE jobs:waiting 0 -1", SQL3.replace("LIMIT 3", "LIMIT 1")])
    swap(api, "orders.py", O["direct"])
    w = worker()
    w.new_lines(wait=0)
    bad = 0
    for _ in range(10):
        sh(ORDER)
        until(w, f"{last_job()}번 작업", 30)
        l = w.new_lines(wait=0)
        bad += any("실패" in x for x in l)
    RES["facts"]["direct_failed"] = [bad, 10, l]
    print("direct", RES["facts"]["direct_failed"])
    w.stop()

    # ---- 60 customers at once: with BackgroundTasks 40 threads are all sending mail; with the line they only write a note ----
    swap(api, "orders.py", O["bg"])
    rush("rush_bg")
    swap(api, "orders.py", OEND)
    rush("rush_queue")
    subprocess.run(f"docker exec {RD} redis-cli FLUSHALL", shell=True, check=True, capture_output=True)
    api.stop()
    mail.stop()

    # ---- tests ----
    put("s208", ("conftest.py", "test_jobs.py", "test_report.py"))
    def pyt(name, args=""):
        c = "uv run pytest" + args
        RES["scenes"][name] = [{"cmd": c, "out": sh(c, cols=100)}]
        print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1], flush=True)
    pyt("t_all")
    pyt("t_new", " test_jobs.py test_report.py -v")
    M = {"m_order": ("orders.py", cut(OEND, ('    tasks.add_task(add_job, "receipt", saved["id"])\n', ""))),
         "m_try": ("worker.py", cut(WEND, ('    try:\n        done = {"status": "끝", "result": run(jobs.find_job(job_id))}\n    except Exception as error:\n        done = {"status": "실패", "result": str(error)}\n',
                                          '    done = {"status": "끝", "result": run(jobs.find_job(job_id))}\n')))}
    for k, (f, text) in M.items():
        RES["code"][k] = text
        write(f, text)
        pyt("t_" + k)
        put("s208", (f,))
    pyt("t_end")
    load_sql()
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
