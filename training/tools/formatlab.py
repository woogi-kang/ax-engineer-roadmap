"""Runs the commands of FastAPI 28~31강 against real servers and keeps what they printed in the lesson's tools/out/<name>.txt.

A lesson's tools/demo.py does:

    lab = Lab(__file__)
    v0 = lab.make("start")                                   # a scratch copy of start/
    v1 = lab.make("project", ("products.py", ("old", "new")))  # project/ with an edit
    lab.sh(v0, "uv run pytest", "test_start")
    with lab.server(v0) as s:
        lab.sh(v0, "curl localhost:8000/products/2", "pen", **s.tokens())
    lab.versions(); lab.close()

Needs a PostgreSQL and a Redis of its own (seed.py drops the tables). Set up once:
  docker run --name fmt-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55428:5432 -d postgres:18
  docker run --name fmt-redis -p 127.0.0.1:56328:6379 -d redis:8
  for db in format_demo format_test; do docker exec fmt-pg createdb -U postgres $db; done
  (cd start && uv sync)
Usage: PG_PORT=55428 REDIS_PORT=56328 PG_CONTAINER=fmt-pg PYTHON=/path/to/.venv/bin/python python3 tools/demo.py
The real port, container and folder are written as a learner sees them: 8000, my-pg, /Users/haneul/practice/shop-format.
"""

import os
import re
import shutil
import subprocess
import tempfile
import time

SHOWN = "/Users/haneul/practice/shop-format"


class Lab:
    def __init__(self, demo):
        self.here = os.path.dirname(os.path.abspath(demo))
        self.ch = os.path.dirname(self.here)
        self.out = os.path.join(self.here, "out")
        os.makedirs(self.out, exist_ok=True)
        self.port = os.environ.get("API_PORT", "8228")
        self.pg, self.rd = os.environ.get("PG_PORT", "5432"), os.environ.get("REDIS_PORT", "6379")
        self.box, self.py = os.environ["PG_CONTAINER"], os.environ["PYTHON"]
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.n = 0
        self.env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
        self.env |= {"DSN": f"host=localhost port={self.pg} dbname=format_demo user=postgres password=cafe1234", "SECRET_KEY": os.urandom(32).hex(),
                     "REDIS_URL": f"redis://localhost:{self.rd}/4", "NO_COLOR": "1", "TERM": "dumb", "COLUMNS": "100", "PYTHONUNBUFFERED": "1", "TZ": "Asia/Seoul"}

    def make(self, base, *edits, add=None):
        """A scratch copy of start/ or project/. edits: (file, (old, new), …); every old text must be there exactly once. add: {file: text}."""
        self.n += 1
        d = os.path.join(self.tmp, f"s{self.n}")
        shutil.copytree(os.path.join(self.ch, base), d, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".venv"))
        for f, *pairs in [("login.py", ("localhost:8000", f"localhost:{self.port}")), ("conftest.py", ("localhost:6379/1", f"localhost:{self.rd}/1")), *edits]:
            p = os.path.join(d, f)
            with open(p, encoding="utf-8") as fh:
                s = fh.read()
            for a, b in pairs:
                if s.count(a) != 1:
                    raise SystemExit(f"{base}/{f}: {a!r} {s.count(a)}번")
                s = s.replace(a, b)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(s)
        for f, text in (add or {}).items():
            with open(os.path.join(d, f), "w", encoding="utf-8") as fh:
                fh.write(text)
        return d

    def clean(self, s):
        s = re.sub(r"\x1b\[[0-9;]*m", "", s).replace("\r", "").replace(f":{self.port}", ":8000").replace(self.box, "my-pg")
        s = re.sub(re.escape(self.tmp) + r"/s\d+", SHOWN, s)
        s = s.replace(os.path.dirname(os.path.dirname(self.py)), SHOWN + "/.venv")
        s = s.replace("/home/runner/", "/Users/haneul/")
        return re.sub(r"eyJ[\w.-]+", "…", s).rstrip() + "\n"

    def save(self, name, text):
        with open(os.path.join(self.out, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(self.clean(text))

    def sh(self, d, cmd, name=None, **env):
        """cmd is the line learners type; the first line saved is "$ cmd"."""
        real = cmd.replace("localhost:8000", f"localhost:{self.port}").replace("my-pg", self.box).replace("uv run pytest", f"{self.py} -m pytest")
        real = re.sub(r"uv run (?=\w+\.py)", f"{self.py} ", real).replace("uv run python", self.py)
        real = re.sub(r"\bcurl (?=[-l\"'])", "curl -sS ", real)
        r = subprocess.run(["bash", "-c", real], cwd=d, env={**self.env, **env}, capture_output=True, text=True)
        if name:
            self.save(name, f"$ {cmd}\n{r.stdout}{r.stderr}")
        return r.stdout + r.stderr

    def seed(self, d):
        t = self.sh(d, "uv run seed.py")
        if "만들었어요" not in t:
            raise SystemExit(t)

    def server(self, d, seed=True):
        return Server(self, d, seed)

    def sql_log(self, on):
        """Turns PostgreSQL's statement log on or off (what the server really received)."""
        for q in (f"ALTER SYSTEM SET log_statement = '{'all' if on else 'none'}'", "SELECT pg_reload_conf()"):
            subprocess.run(["docker", "exec", self.box, "psql", "-U", "postgres", "-qc", q], capture_output=True, check=True)
        time.sleep(0.5)

    def sql_lines(self, needle):
        r = subprocess.run(["docker", "logs", "--since", "20s", self.box], capture_output=True, text=True)
        return [l for l in (r.stdout + r.stderr).split("\n") if needle in l]

    def versions(self):
        names = "('fastapi', 'pydantic', 'starlette', 'uvicorn', 'psycopg', 'psycopg-pool', 'redis', 'httpx2', 'pytest')"
        t = subprocess.run([self.py, "-c", f"import sys, importlib.metadata as m; print('Python', sys.version.split()[0]); [print(n, m.version(n)) for n in {names}]"], env=self.env, capture_output=True, text=True).stdout
        pg = subprocess.run(["docker", "exec", self.box, "psql", "-U", "postgres", "-tAc", "SHOW server_version"], capture_output=True, text=True).stdout
        self.save("versions", t + "PostgreSQL " + pg + subprocess.run(["curl", "--version"], capture_output=True, text=True).stdout.split("\n")[0])

    def close(self):
        shutil.rmtree(self.tmp)


class Server:
    def __init__(self, lab, d, seed):
        self.lab, self.d, self.log = lab, d, os.path.join(d, "server.log")
        if seed:
            lab.seed(d)

    def __enter__(self):
        self.f = open(self.log, "w")
        self.p = subprocess.Popen([self.lab.py, "-m", "fastapi", "run", "--port", self.lab.port], cwd=self.d, env=self.lab.env, stdout=self.f, stderr=subprocess.STDOUT)
        for _ in range(150):
            if subprocess.run(["curl", "-s", "-o", "/dev/null", f"localhost:{self.lab.port}/"], env=self.lab.env).returncode == 0:
                return self
            time.sleep(0.1)
        raise SystemExit(open(self.log).read())

    def __exit__(self, *a):
        self.p.terminate()
        self.p.wait(10)
        self.f.close()

    def tokens(self):
        return {n: self.lab.sh(self.d, f"uv run login.py {who}").strip() for n, who in (("TOKEN", "haneul"), ("BOSS", "boss"))}

    def lines(self, needle):
        """Lines of the server's own log that hold needle."""
        self.f.flush()
        with open(self.log, encoding="utf-8") as f:
            return [l for l in self.lab.clean(f.read()).split("\n") if needle in l]
