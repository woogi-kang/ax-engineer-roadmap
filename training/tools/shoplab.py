"""Runs the commands of a FastAPI lesson (20강 on) for real and keeps what the terminal showed in the lesson's tools/out/res.json.

A lesson's tools/demo.py does:

    from shoplab import Lab
    lab = Lab(__file__, start="s209", end="s214", api=8064)
    lab.project()                        # ~/shop-api as the lesson before left it, in a scratch folder, with uv sync
    lab.sql_file(lab.step("s214", "shop.sql"))
    srv = lab.server()                   # uv run fastapi run in a pseudo terminal
    lab.steps("first", ["curl localhost:8000/products"], srv)
    lab.psql("plan", ["EXPLAIN ANALYZE SELECT …"])
    lab.save()

- PostgreSQL and Redis are running containers: PG_CONTAINER, PG_PORT, REDIS_CONTAINER, REDIS_PORT. They are the lesson's own, never my-pg.
- The real ports and paths are written as a student sees them: 8000, 5432, 6379, my-pg, my-redis, /Users/haneul.
- The secret key is made for the run and handed over as an environment variable. It is written to no file. Tokens are masked in the results.
"""
import fcntl, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

ANSI = re.compile(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]")
SEC = re.compile(r"([\d.]+)초")
HOME_SHOW = "/Users/haneul"
STEPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "131-fastapi-first", "tools", "shop-api-steps")


def step_file(step, name):
    with open(os.path.join(STEPS, step, name), encoding="utf-8") as f:
        return f.read()


def edit(t, *pairs):
    """t with each (old, new) replaced once; an old text that is not there exactly once is an error."""
    for a, b in pairs:
        assert t.count(a) == 1, (t.count(a), a)
        t = t.replace(a, b)
    return t


def tty(cols=200):
    m, s = pty.openpty()
    fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 50, cols, 0, 0))
    return m, s


class Lab:
    def __init__(self, demo, start, end, api, folder="shop-api", ports=()):
        """ports: more (shown, real) pairs, such as (8001, 8165)."""
        self.here = os.path.dirname(os.path.abspath(demo))
        self.ch = os.path.dirname(self.here)
        self.start, self.end = start, end
        self.uv = os.environ.get("UV") or shutil.which("uv")
        self.api = str(os.environ.get("API_PORT", api))
        self.pg_port, self.pg = os.environ.get("PG_PORT", "5432"), os.environ["PG_CONTAINER"]
        self.rd_port, self.rd = os.environ.get("REDIS_PORT", "6379"), os.environ["REDIS_CONTAINER"]
        self.ports = [("8000", self.api), ("5432", self.pg_port), ("6379", self.rd_port)] + [(str(a), str(b)) for a, b in ports]
        self.work = os.path.realpath(tempfile.mkdtemp(prefix="shoplab-"))
        self.home = os.path.join(self.work, "home")
        self.proj = os.path.join(self.home, folder)
        self.env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower() and k not in ("VIRTUAL_ENV", "UV_NATIVE_TLS")}
        self.env |= {"NO_COLOR": "1", "TZ": "Asia/Seoul", "TERM": "xterm-256color", "SECRET_KEY": os.urandom(32).hex()}
        self.res = {"versions": {}, "scenes": {}, "code": {}, "facts": {"runs": {}}}
        self.sc, self.facts, self.code = self.res["scenes"], self.res["facts"], self.res["code"]
        self.servers = []

    # ---------- names and ports ----------
    def real(self, t):
        """The ports and containers this run uses, in a command or a file the lesson writes."""
        for shown, r in self.ports:
            t = re.sub(rf"(?<=localhost:){shown}\b|(?<=127\.0\.0\.1:){shown}\b|(?<=port=){shown}\b|(?<=--port ){shown}\b", r, t)
        return t.replace("my-pg", self.pg).replace("my-redis", self.rd)

    def show(self, t):
        """Paths, ports and names as a student sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
        t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
        t = t.replace(self.home, HOME_SHOW).replace(self.work, HOME_SHOW)
        t = re.sub(r"pytest-of-\w+", "pytest-of-haneul", t)
        t = re.sub(r"eyJ[\w-]+\.[\w-]+\.[\w-]+", "(가려 둔 출입증)", t)
        t = re.sub(r"/(?:private|Users|home|var|opt|root)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
        t = t.replace(self.uv, "uv").replace(os.path.expanduser("~"), HOME_SHOW).replace(self.pg, "my-pg").replace(self.rd, "my-redis")
        for shown, r in self.ports:
            if shown != r:
                t = re.sub(rf"(?<![\d.\w]){r}\b", shown, t)
        return t

    # ---------- the project ----------
    def step(self, step, name):
        return step_file(step, name)

    def write(self, name, text):
        path = os.path.join(self.proj, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.real(text))

    def put(self, *names, step=None):
        """The lesson's end version of these files; their text is kept in code under step/name."""
        for n in names:
            t = step_file(step or self.end, n)
            self.code[f"{step or self.end}/{n}"] = t
            self.write(n, t)

    def project(self, env_more=""):
        os.makedirs(self.proj)
        for f in os.listdir(os.path.join(STEPS, self.start)):
            if not f.startswith("__") and os.path.isfile(os.path.join(STEPS, self.start, f)):
                self.write(f, step_file(self.start, f))
        self.write("README.md", "")
        self.write(".env", 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:5173\n'
                   "REDIS_URL=redis://localhost:6379/0\n" + env_more)
        subprocess.run([self.uv, "sync", "-q"], cwd=self.proj, env=os.environ | {"VIRTUAL_ENV": ""}, check=True)

    def add(self, *packages):
        """uv add with this machine's own network settings; the scene shows what uv printed."""
        r = subprocess.run([self.uv, "add", *packages], cwd=self.proj, env=os.environ | {"VIRTUAL_ENV": "", "NO_COLOR": "1"}, capture_output=True, text=True, check=True)
        return self.show(r.stderr.rstrip("\n"))

    def sql_file(self, text, dbs=("shop_demo", "shop_test")):
        for db in dbs:
            r = subprocess.run(["docker", "exec", "-i", self.pg, "psql", "-U", "postgres", "-d", db, "-q", "-v", "ON_ERROR_STOP=1"], input=text, capture_output=True, text=True)
            assert r.returncode == 0, r.stderr

    # ---------- commands ----------
    def run_tty(self, cmd, cwd=None, cols=200):
        m, s = tty(cols)
        p = subprocess.Popen(["bash", "-c", cmd], cwd=cwd or self.proj, env=self.env, stdin=s, stdout=s, stderr=s, start_new_session=True)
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
        self.code_ = p.returncode
        return out.decode(errors="replace").replace("\r\n", "\n").rstrip("\n")

    def sh(self, cmd, cwd=None, cols=200):
        """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
        c = re.sub(r"(^|[ (;&|])uv (?=run|sync|add|--version|tree)", rf"\1{self.uv} ", self.real(cmd))
        return self.show(self.run_tty(c, cwd, cols))

    def raw(self, cmd):
        """What cmd printed, with nothing hidden (a token we need)."""
        return subprocess.run(["bash", "-c", self.real(cmd)], cwd=self.proj, env=self.env, capture_output=True, text=True).stdout

    def keep(self, name, cmd, out, server=(), **more):
        self.sc.setdefault(name, []).append({"cmd": cmd, "out": out, "server": list(server), **more})
        print(name, "|", cmd[:90].replace("\n", " "), "->", ANSI.sub("", out)[:130].replace("\n", " / "), flush=True)
        return self.sc[name][-1]

    def steps(self, name, cmds, srv=None, wait=1.0, cols=200):
        """Runs cmds one by one; with srv the server's new log lines go next to each."""
        return [self.keep(name, c, self.sh(c, cols=cols), srv.new_lines(wait) if srv else []) for c in cmds]

    def psql(self, name, queries, db="shop_demo", keep=True):
        """SQL typed at the prompt of `docker exec -it my-pg psql -U postgres -d shop_demo`."""
        rows = []
        for q in queries:
            r = subprocess.run(["docker", "exec", "-i", self.pg, "psql", "-U", "postgres", "-d", db, "-c", q], capture_output=True, text=True)
            out = (r.stdout + r.stderr).rstrip("\n")
            rows.append(self.keep(name, q, out, psql=True) if keep else out)
        return rows

    def plan_times(self, name, query, times=5):
        """Runs EXPLAIN ANALYZE query a few times, keeps the run with the middle time as scene name and all times in facts.runs."""
        outs = self.psql(name, ["EXPLAIN ANALYZE " + query] * times, keep=False)
        ms = [float(re.search(r"Execution Time: ([\d.]+) ms", o)[1]) for o in outs]
        mid = statistics.median_low(ms)
        self.keep(name, "EXPLAIN ANALYZE " + query, outs[ms.index(mid)], psql=True)
        self.facts["runs"][name] = ms
        return mid

    def timed(self, name, cmds, times=3, key=max, srv=None):
        """Runs each cmd a few times and keeps the run whose time (key of the seconds it printed) is the median."""
        for c in cmds:
            runs = [self.sh(c) for _ in range(times)]
            secs = [key(float(x) for x in SEC.findall(o)) for o in runs]
            self.keep(name, c, runs[secs.index(statistics.median_low(secs))], srv.new_lines() if srv else [])
            self.facts["runs"][f"{name}: {c}"] = secs

    # ---------- servers ----------
    def port_free(self, port):
        return subprocess.run(f"curl -s -m 2 -o /dev/null 127.0.0.1:{port}/", shell=True).returncode == 7

    def server(self, cmd="uv run fastapi run", port=None, cwd=None, ready="Application startup complete", env=None):
        s = Server(self, cmd, str(port or self.api), cwd, ready, env)
        self.servers.append(s)
        return s

    def people(self):
        """Makes haneul and the admin boss (password shop-pass-1) and puts their tokens in CUSTOMER and BOSS."""
        for n in ("haneul", "boss"):
            self.sh("curl -s -X POST localhost:8000/users -H 'Content-Type: application/json' -d '" + '{"name": "%s", "password": "shop-pass-1"}' % n + "'")
        self.psql("", ["UPDATE users SET is_admin = true WHERE name = 'boss'"], keep=False)
        self.tokens()

    def tokens(self):
        for var, n in (("CUSTOMER", "haneul"), ("BOSS", "boss")):
            self.env[var] = json.loads(self.raw(f'curl -s -X POST localhost:8000/token -d "username={n}" -d "password=shop-pass-1"'))["access_token"]

    def versions(self, *names):
        pk = subprocess.run([self.uv, "pip", "list"], cwd=self.proj, env=self.env, capture_output=True, text=True).stdout
        self.res["versions"] = {"uv": self.sh("uv --version"), "python": self.sh("uv run python --version"),
                                "server": subprocess.run(["docker", "exec", self.pg, "psql", "-U", "postgres", "-tAc", "SHOW server_version"], capture_output=True, text=True).stdout.strip(),
                                "packages": {m[1]: m[2] for m in re.finditer(r"^(\S+)\s+(\S+)", pk, re.M) if m[1] in ("fastapi", "starlette", "uvicorn", "psycopg", "psycopg-pool", "redis", "pytest", "httpx2") + names}}

    def save(self):
        for s in self.servers:
            s.stop()
        os.makedirs(os.path.join(self.here, "out"), exist_ok=True)
        with open(os.path.join(self.here, "out", "res.json"), "w", encoding="utf-8") as f:
            json.dump(self.res, f, ensure_ascii=False, indent=1)
        shutil.rmtree(self.work, ignore_errors=True)
        print("saved", self.res["versions"])


class Server:
    """A server in the project, in a pseudo terminal. new_lines() returns the log lines written since the last call."""
    def __init__(self, lab, cmd, port, cwd, ready, env):
        self.lab, self.port = lab, port
        for _ in range(40):
            if lab.port_free(port):
                break
            time.sleep(0.25)
        assert lab.port_free(port), f"port {port} is busy"
        self.path = os.path.join(lab.work, f"srv-{port}.log")
        self.log = open(self.path, "wb")
        cmd = re.sub(r"^uv ", lab.uv + " ", lab.real(cmd)) + (f" --port {port}" if "fastapi" in cmd and "--port" not in cmd and port != "8000" else "")
        self.m, s = tty()
        self.p = subprocess.Popen(cmd, cwd=cwd or lab.proj, shell=True, env=lab.env | (env or {}), stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        threading.Thread(target=self.copy, daemon=True).start()
        for _ in range(160):
            if ready in self.text():
                break
            time.sleep(0.25)
        else:
            raise RuntimeError(self.text()[-1500:])
        time.sleep(0.4)
        self.pos = 0
        self.first = self.new_lines(0)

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
        with open(self.path, encoding="utf-8", errors="replace") as f:
            return ANSI.sub("", f.read().replace("\r", ""))

    def new_lines(self, wait=1.0):
        time.sleep(wait)
        txt = self.text()
        out, self.pos = txt[self.pos:], len(txt)
        return [self.lab.show(l.rstrip()) for l in out.split("\n") if l.strip()]

    def stop(self, sig=signal.SIGINT):
        if self.p.poll() is None:
            os.killpg(self.p.pid, sig)
            try:
                self.p.wait(8)
            except subprocess.TimeoutExpired:
                os.killpg(self.p.pid, signal.SIGKILL)
                self.p.wait()
        time.sleep(0.3)
        return self.new_lines(0)
