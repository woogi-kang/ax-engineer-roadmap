"""Runs every command of FastAPI 26강 (부하 테스트) for real and saves the outputs to tools/out/res.json.

The project starts as ~/shop-api stands at the end of 25강 (s224) and ends as s225. The load goes only to the server this script starts on
this computer, with the shop_e2e database and Redis database 2 of 25강. Every load run starts from fresh tables and a fresh server.
Usage: PG_CONTAINER=my-pg REDIS_CONTAINER=my-redis UV=… APP=<my-shop as 25강 left it> python3 tools/demo.py [scene group …]
Groups (all when none is given): basic load fix tickets many soak e2e. A group run alone keeps the other scenes already in res.json.
"""
import json, os, re, shutil, statistics, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import Lab, edit, step_file

lab = Lab(__file__, start="s224", end="s225", api=8000)
want = sys.argv[1:] or ["basic", "load", "fix", "tickets", "many", "soak", "e2e"]
RES = os.path.join(lab.here, "out", "res.json")
if sys.argv[1:] and os.path.exists(RES):
    old = json.load(open(RES, encoding="utf-8"))
    lab.sc.update(old["scenes"]); lab.facts.update(old["facts"]); lab.code.update(old["code"])

FULL, NEW, OLD = step_file("s225", "locustfile.py"), step_file("s225", "auth.py"), step_file("s224", "auth.py")
DB = step_file("s224", "db.py")
CHECK = FULL[FULL.index("@events.quitting"):]
VIEWER = FULL[FULL.index("class Viewer"):FULL.index("@events.quitting")]
V = {"first": FULL.replace(VIEWER, "").replace(CHECK, "").rstrip().replace("between, events, task", "between, task") + "\n"}
V["check"] = FULL.replace(VIEWER, "")
V["pool40"] = edit(DB, ("SIZE = 10", "SIZE = 40"))
lab.code |= {"v/" + k: v for k, v in V.items()} | {"s225/locustfile.py": FULL, "s225/auth.py": NEW, "s224/auth.py": OLD, "s224/db.py": DB}

ENV = ["sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load", "echo 'REDIS_URL=redis://localhost:6379/2' >> .env.load"]
RESET, SERVE = "uv run --env-file .env.load e2e_reset.py", "uv run --env-file .env.load fastapi run"


def locust(users, rate, seconds):
    return f"uv run locust --headless -u {users} -r {rate} -t {seconds}s --only-summary"


def table(out):
    """The two tables of a summary as {name: {...}}."""
    o = {}
    for l in out.split("\n"):
        if m := re.match(r"(GET|POST)?\s+(\S+)\s+(\d+)\s+(\d+)\([\d.]+%\) \|\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+) \|\s+([\d.]+)", l):
            o[f"{m[1] or ''} {m[2]}".strip()] = dict(zip(("reqs", "fails", "avg", "min", "max", "med"), map(int, m.groups()[2:8]))) | {"rps": float(m[9])}
        elif m := re.match(r"(GET|POST)?\s+(\S+)((?:\s+\d+){12})\s*$", l):
            o[f"{m[1] or ''} {m[2]}".strip()] |= dict(zip(("p50", "p66", "p75", "p80", "p90", "p95", "p98", "p99", "p999", "p9999", "p100"), map(int, m[3].split())))
    return o


def load(name, users, rate, seconds, serve=SERVE, times=1, echo=False):
    """Fresh tables, fresh server, one load run. Of several runs the one with the middle /products p95 is kept; all are in facts.load."""
    runs = []
    cmd = locust(users, rate, seconds)
    for _ in range(times):
        lab.sh(RESET)
        srv = lab.server(serve)
        srv.new_lines()
        out = re.sub(r"\] \S+/(INFO|WARNING|ERROR)/", r"] haneul/\1/", lab.sh(cmd))
        code = lab.code_
        t = table(out)
        time.sleep(1)
        log = srv.new_lines()
        srv.stop()
        runs.append((t.get("GET /products", {}).get("p95", 0), out, code, t, log))
        print("  ", name, "p95", runs[-1][0], "exit", code, "rps", t["Aggregated"]["rps"], flush=True)
    runs.sort(key=lambda r: r[0])
    p95, out, code, t, log = runs[(len(runs) - 1) // 2]
    slow = [l for l in log if "GET /products 200" in l and int(re.search(r"(\d+)ms", l)[1]) > 300][:3]
    lab.keep(name, cmd, out, slow, exit=code)
    lab.facts.setdefault("load", {})[name] = {"p95s": [r[0] for r in runs], "table": t, "exit": code}
    lab.facts["load"][name]["statuses"] = {s: sum(f" {s} " in l for l in log) for s in ("200", "201", "429", "500", "503")}
    dump()


def dump():
    """What is measured so far, so that a stop on the way loses nothing."""
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    json.dump(lab.res, open(RES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


lab.project()
for q in ("DROP DATABASE IF EXISTS shop_e2e", "CREATE DATABASE shop_e2e"):
    subprocess.run(["docker", "exec", lab.pg, "psql", "-U", "postgres", "-qc", q], check=True)
for f in ("shop.sql", "indexes.sql", "photos.sql", "photos_status.sql"):
    lab.psql("", ["DROP TABLE IF EXISTS photos"], db="shop_test", keep=False) if f == "shop.sql" else 0
    lab.sql_file(step_file("s224", f), dbs=("shop_test",))
added = lab.add("--dev", "locust")
lab.write("pyproject.toml", step_file("s225", "pyproject.toml"))
lab.write("uv.lock", step_file("s225", "uv.lock"))
subprocess.run([lab.uv, "sync", "-q", "--locked"], cwd=lab.proj, env=os.environ | {"VIRTUAL_ENV": ""}, check=True)
for c in ENV:
    lab.sh(c)
lab.write("load.py", open(os.path.join(lab.ch, "..", "214-fastapi-slow-query", "load.py"), encoding="utf-8").read())
lab.versions("locust")

if "basic" in want:
    for s in ("install", "env", "version", "api", "loadpy", "alone", "wrong_db"):
        lab.sc.pop(s, None)
    lab.keep("install", "uv add --dev locust", added)
    lab.steps("version", ["uv run locust --version"])
    lab.steps("env", ["sed 's/password=.*\"/password=…\"/' .env.load | grep -v SECRET"])
    lab.steps("api", ["uv run pytest -q"])
    lab.sh(RESET)
    srv = lab.server(SERVE)
    lab.timed("loadpy", ["uv run load.py 50 1500 /products"], key=lambda s: next(iter(s)))
    LOGIN = 'curl -s -o /dev/null -w "%{time_total}초\\n" localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"'
    PRODUCTS = 'curl -s -o /dev/null -w "%{time_total}초\\n" localhost:8000/products'
    lab.timed("alone", [PRODUCTS, LOGIN], times=5)
    srv.stop()

if "load" in want:
    lab.write("locustfile.py", V["first"])
    load("before", 50, 50, 15, times=5)
    load("before30", 50, 50, 30, times=3)
    load("one", 1, 1, 15)
    lab.write("locustfile.py", V["check"])
    load("check", 50, 50, 15, times=3)

if "fix" in want:
    lab.write("locustfile.py", V["check"])
    lab.write("db.py", V["pool40"])
    load("pool40", 50, 50, 15, times=3)
    lab.write("db.py", DB)
    load("workers4", 50, 50, 15, serve=SERVE + " --workers 4", times=3)
    lab.write("auth.py", NEW)
    load("after", 50, 50, 15, times=5)
    lab.sc.pop("api_after", None)
    lab.steps("api_after", ["uv run pytest -q"])

if "tickets" in want:
    # how many login tickets: the same run with 1, 4 and 8, and four server processes with 200 customers
    lab.write("locustfile.py", V["check"])
    for n in (1, 4, 8):
        lab.write("auth.py", edit(NEW, ("Semaphore(2)", f"Semaphore({n})")))
        load(f"tickets{n}", 50, 50, 15, times=3)
    lab.write("auth.py", OLD)
    lab.write("locustfile.py", FULL)
    load("spike_workers4", 200, 200, 20, serve=SERVE + " --workers 4")

if "many" in want:
    lab.write("locustfile.py", V["check"])
    lab.write("auth.py", OLD)
    load("empty", 200, 200, 8)
    lab.write("locustfile.py", FULL)
    load("spike_before", 200, 200, 20)
    lab.write("db.py", V["pool40"])
    load("spike_pool40", 200, 200, 20)
    lab.write("db.py", DB)
    lab.write("auth.py", NEW)
    load("spike_after", 200, 200, 20)
    for n in (50, 100, 200, 400):
        load(f"up{n}", n, n, 30)

if "soak" in want:
    lab.write("locustfile.py", FULL)
    lab.write("auth.py", NEW)
    lab.sh(RESET)
    srv = lab.server(SERVE)
    who = subprocess.run(["pgrep", "-f", "bin/fastapi run"], capture_output=True, text=True).stdout.split()[-1]
    rss = lambda: int(re.search(r"VmRSS:\s+(\d+)", open(f"/proc/{who}/status").read())[1]) // 1024
    conns = lambda: int(lab.psql("", ["SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_e2e' AND application_name NOT LIKE 'psql%'"], keep=False)[0].split("\n")[2])
    p = subprocess.Popen(["bash", "-c", lab.real(locust(50, 50, 300)).replace("uv run", f"{lab.uv} run")], cwd=lab.proj, env=lab.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    marks = []
    for k in range(6):
        time.sleep(20 if k == 0 else 54)
        marks.append((20 + 54 * k, rss(), conns()))
        print("  soak", marks[-1], flush=True)
    out = p.communicate()[0]
    lab.keep("soak", locust(50, 50, 300), re.sub(r"\] \S+/(INFO|WARNING|ERROR)/", r"] haneul/\1/", out.rstrip("\n")), exit=p.returncode)
    lab.facts.setdefault("load", {})["soak"] = {"table": table(out), "marks": marks, "exit": p.returncode}
    srv.stop()
    dump()

if "e2e" in want:
    lab.write("auth.py", NEW)
    app = os.path.join(lab.home, "my-shop")
    subprocess.run(["cp", "-a", os.environ["APP"], app], check=True)
    if os.environ.get("CHROMIUM"):
        with open(os.path.join(app, "pw.local.ts"), "w") as f:
            f.write('import c from "./playwright.config";\nexport default { ...c, use: { ...c.use, launchOptions: { executablePath: "%s", args: ["--no-sandbox"] } } };\n' % os.environ["CHROMIUM"])
    lab.sc.pop("e2e_after", None)
    o = lab.sh("npx playwright test" + (" -c pw.local.ts" if os.environ.get("CHROMIUM") else ""), cwd=app)
    lab.keep("e2e_after", "npx playwright test", "\n".join(re.sub(r"(\(\d+(?:\.\d+)?m?s\))\s+\d+ e2e/.*", r"\1", l) for l in o.split("\n") if re.match(r"\s+(✓|✘|\d+ (passed|failed))", l)))

lab.save()
