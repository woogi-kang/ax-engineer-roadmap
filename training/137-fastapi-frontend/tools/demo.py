"""Runs every command of the deck "React와 Next.js에 붙이기" (FastAPI 9강) for real and saves tools/out/res.json.

Run it under the shared lock (port 8000 and the database are shared with the other FastAPI chapters):
    bash tools/setup.sh                                  # once: cafe-api, my-cafe, next-cafe in $WORK
    flock /tmp/cafe-8000.lock python3 tools/demo.py

- cafe-api: main.py is the backbone's tag s136 (start) or s137 (end), or a variant of them made here for one error
  scene. The database is made again from s136's cafe.sql (shop_demo) at the start of every scene, so ids start at 1.
  The server runs with `uv run fastapi dev` (FastAPI 0.168.3, Uvicorn 0.58.0, Python 3.15.3 that uv 0.14.0 fetched).
- my-cafe: the Vite project setup.sh made. vite.config.ts and src/ are swapped per scene; `npm run dev` serves 5173.
- next-cafe: the Next.js project setup.sh made. data/menus.ts is swapped; `npm run dev` serves 3000.
- curl runs in a pseudo terminal (script) the way a student's terminal shows it. Paths under $WORK are written as
  /Users/haneul, the home folder every deck shows. The Date header is the time of the run.
- There is no browser here: what Chrome shows (the CORS message, the screens) is drawn by gen.py from these outputs.
Also runs (outside the servers) `npx tsc -p tsconfig.app.json --noEmit` and `npm run build` on my-cafe's last shape and
`npx tsc --noEmit` on next-cafe's last shape, and saves their output.
"""
import json, os, re, shutil, signal, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.join(HERE, "front")
WORK = os.environ.get("WORK", "/tmp/l137")
API, CAFE, NEXT = (os.path.join(WORK, n) for n in ("cafe-api", "my-cafe", "next-cafe"))
NODEBIN = os.environ.get("NODEBIN", "/tmp/node-v26.15.1-linux-x64/bin")
UV = os.environ.get("UV", "/usr/local/bin/uv")
BACKBONE = os.environ.get("BACKBONE", "/home/claude/w/cafe-api")
HOME = "/Users/haneul"
ENV = {**os.environ, "PATH": NODEBIN + ":" + os.environ["PATH"], "NO_COLOR": "1", "NEXT_TELEMETRY_DISABLED": "1",
       "PGPASSWORD": "cafe1234"}
for k in list(ENV):
    if k.startswith("UV_NATIVE_TLS") or "proxy" in k.lower():
        ENV.pop(k)
RES = {"versions": {}, "scenes": {}, "files": {}, "checks": {}, "main": {}}
PROCS = []


def git_show(ref):
    return subprocess.run(["git", "-C", BACKBONE, "show", ref], capture_output=True, text=True, check=True).stdout


S136, S137, SQL = git_show("s136:main.py"), git_show("s137:main.py"), git_show("s136:cafe.sql")
CORS_BLOCK = """app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
"""
assert CORS_BLOCK in S137
MAIN = {
    "s136": S136,
    "s137": S137,
    # allow_origins with a trailing slash
    "slash": S137.replace('allow_origins=["http://localhost:5173"]', 'allow_origins=["http://localhost:5173/"]'),
    # the same middleware lines put at the very bottom of the file, below every route
    "bottom": S137.replace("\n" + CORS_BLOCK, "") + "\n\n" + CORS_BLOCK,
}
assert MAIN["bottom"].count("add_middleware") == 1 and MAIN["slash"] != S137
VITE_92 = open(os.path.join(FRONT, "start", "my-cafe", "vite.config.ts")).read()
VITE_END = open(os.path.join(FRONT, "end", "my-cafe", "vite.config.ts")).read()


def clean(s):
    s = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s).replace("\r\n", "\n").replace("\r", "")
    s = re.sub(r"[\u2800-\u28ff]", "", s)   # npx's spinner
    return s.replace(WORK, HOME)


def sh(cmd, cwd=API):
    """Runs cmd in a pseudo terminal (script), the way a student's terminal shows it."""
    r = subprocess.run(["script", "-qfec", cmd, "/dev/null"], cwd=cwd, env=ENV, capture_output=True)
    return clean(r.stdout.decode()).rstrip("\n")


def reset_db():
    open(os.path.join(API, "cafe.sql"), "w").write(SQL)
    subprocess.run(["psql", "-q", "-h", "localhost", "-U", "postgres", "-d", "shop_demo", "-f", "cafe.sql"],
                   cwd=API, env=ENV, check=True, capture_output=True)


def port_open(port):
    return subprocess.run(f"curl -s -o /dev/null localhost:{port}/", shell=True).returncode != 7


class Proc:
    """A server in its own process group; its output goes to a log file we read from as it grows."""
    def __init__(self, name, cmd, cwd, port, wait=60):
        self.name, self.port = name, port
        self.path = f"/tmp/l137-{name}.log"
        self.log = open(self.path, "w")
        self.p = subprocess.Popen(cmd, cwd=cwd, shell=True, env=ENV, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        PROCS.append(self)
        for _ in range(wait * 4):
            time.sleep(0.25)
            if port_open(port):
                break
        time.sleep(0.6)
        self.pos = 0
        self.first = self.new()

    def text(self):
        return clean(open(self.path, errors="replace").read())

    def new(self, settle=0.4):
        time.sleep(settle)
        t = self.text()
        out = t[self.pos:]
        self.pos = len(t)
        return [l for l in out.split("\n") if l.strip()]

    def stop(self):
        try:
            os.killpg(self.p.pid, signal.SIGINT)
            self.p.wait(8)
        except Exception:
            try:
                os.killpg(self.p.pid, signal.SIGKILL)
            except Exception:
                pass
        for _ in range(40):
            if not port_open(self.port):
                break
            time.sleep(0.25)
        return self.new(0.3)


def fastapi(variant):
    open(os.path.join(API, "main.py"), "w").write(MAIN[variant])
    return Proc("api", f"{UV} run fastapi dev", API, 8000)


def vite(config):
    open(os.path.join(CAFE, "vite.config.ts"), "w").write(config)
    return Proc("vite", "npm run dev", CAFE, 5173)


def run(name, steps, procs):
    """steps: commands (run in the client terminal) or callables (a change made between commands)."""
    rows = []
    for st in steps:
        if callable(st):
            note = st()
            rows.append({"do": note, **{p.name: p.new(1.5) for p in procs if p}})
            continue
        cwd = API
        o = sh(st, cwd)
        rows.append({"cmd": st, "out": o, **{p.name: p.new() for p in procs if p}})
        print(name, "|", st[:80], "->", o[:70].replace("\n", " / "))
    RES["scenes"].setdefault(name, []).extend(rows)


J = "-H \"Content-Type: application/json\" -d "


def main():
    for port in (8000, 5173, 3000):
        assert not port_open(port), f"port {port} is busy"
    RES["versions"] = {
        "uv": sh(f"{UV} --version"), "python": sh(f"{UV} run python --version"), "curl": sh("curl --version").splitlines()[0],
        "node": sh("node -v"), "packages": sh(f"{UV} run python -c \"import fastapi,pydantic,starlette,uvicorn,psycopg;"
                                              "print(fastapi.__version__,pydantic.VERSION,starlette.__version__,uvicorn.__version__,psycopg.__version__)\""),
        "fastapi_cli": sh(f"{UV} run fastapi --version"),
        "vite": json.load(open(os.path.join(CAFE, "node_modules/vite/package.json")))["version"],
        "react": json.load(open(os.path.join(CAFE, "node_modules/react/package.json")))["version"],
        "tailwind": json.load(open(os.path.join(CAFE, "node_modules/tailwindcss/package.json")))["version"],
        "typescript_vite": json.load(open(os.path.join(CAFE, "node_modules/typescript/package.json")))["version"],
        "next": json.load(open(os.path.join(NEXT, "node_modules/next/package.json")))["version"],
        "typescript_next": json.load(open(os.path.join(NEXT, "node_modules/typescript/package.json")))["version"],
        "postgres": subprocess.run(["psql", "-h", "localhost", "-U", "postgres", "-d", "shop_demo", "-tAc", "SHOW server_version"],
                                   env=ENV, capture_output=True, text=True).stdout.strip(),
    }
    print(RES["versions"])
    origin = lambda o: f"-H 'Origin: {o}'"

    # ---- 1. why: s136 has no CORS. The browser's request carries Origin: http://localhost:5173; the server answers 200
    reset_db()
    api = fastapi("s136")
    RES["scenes"]["api_start_136"] = api.first
    run("why", ["curl -i localhost:8000/menus " + origin("http://localhost:5173")], [api])

    # ---- 2. path 1, Vite proxy (the server is still s136). First 92's proxy (no rewrite), then the rewrite.
    v = vite(VITE_92)
    RES["scenes"]["vite_start"] = v.first
    run("e_rewrite", ["curl -i localhost:5173/api/menus"], [api, v])

    def to_end():
        open(os.path.join(CAFE, "vite.config.ts"), "w").write(VITE_END)
        time.sleep(2.5)
        return "vite.config.ts: rewrite"
    run("proxy", [to_end, "curl localhost:5173/api/menus", "curl -i localhost:5173/api/menus"], [api, v])

    # ---- 2b. Next.js, while the server is still s136 (no CORS): the server component asks FastAPI. No Origin, no check.
    nx = Proc("next", "npm run dev", NEXT, 3000)
    RES["scenes"]["next_start"] = nx.first
    run("next", ["curl -s localhost:3000/menu | grep -o \"녹차\"",
                 "curl -s localhost:3000/menu | grep -o \"아메리카노\""], [api, v, nx])

    # ---- 3. path 2, CORSMiddleware: save s137 over s136 while the server runs (fastapi dev reloads)
    def to_137():
        open(os.path.join(API, "main.py"), "w").write(S137)
        time.sleep(3)
        return "main.py: s137"
    run("cors", [to_137,
                 "curl -i localhost:8000/menus " + origin("http://localhost:5173"),
                 "curl -i localhost:8000/menus " + origin("http://localhost:3000"),
                 "curl -i localhost:8000/menus",
                 "curl -i -X OPTIONS localhost:8000/orders " + origin("http://localhost:5173")
                 + " -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type'",
                 "curl -i -X OPTIONS localhost:8000/orders " + origin("http://localhost:3000")
                 + " -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type'",
                 "curl -i -X POST localhost:8000/orders " + origin("http://localhost:5173") + " " + J + "'{\"menuId\": 1, \"qty\": 1}'",
                 "curl -i localhost:8000/menus " + origin("http://127.0.0.1:5173"),
                 ], [api, v, nx])

    # ---- 4. orders through the proxy (what MenuCard's fetch sends)
    reset_db()
    run("order", ["curl -i -X POST localhost:5173/api/orders " + J + "'{\"menuId\": 1, \"qty\": 1}'",
                  "curl -i -X POST localhost:5173/api/orders " + J + "'{\"menuId\": 2, \"qty\": 1}'",
                  "curl -i -X POST localhost:5173/api/orders -d '{\"menuId\": 1, \"qty\": 1}'",
                  "curl -i -X POST localhost:5173/api/orders -H \"Content-Type: text/plain;charset=UTF-8\" -d '{\"menuId\": 1, \"qty\": 1}'",
                  "curl localhost:5173/api/orders"], [api, v, nx])

    # ---- 6. real situations (one database for the three, the way a class runs them in a row)
    reset_db()
    run("x_yuja", ["curl -i -X POST localhost:8000/menus " + J + "'{\"name\": \"유자차\", \"price\": 5200}'",
                   "curl localhost:5173/api/menus"], [api, v, nx])
    run("x_latte", ["curl -i -X PUT localhost:8000/menus/2 " + J + "'{\"name\": \"라떼\", \"price\": 5000, \"soldOut\": false}'",
                    "curl localhost:5173/api/menus",
                    "curl -i -X POST localhost:5173/api/orders " + J + "'{\"menuId\": 2, \"qty\": 1}'",
                    "curl -i -X POST localhost:5173/api/orders " + J + "'{\"menuId\": 5, \"qty\": 1}'",
                    "curl localhost:8000/orders"], [api, v, nx])
    run("x_stale", ["curl -X PUT localhost:8000/menus/2 " + J + "'{\"name\": \"라떼\", \"price\": 5000, \"soldOut\": true}'",
                    "curl -i -X POST localhost:5173/api/orders " + J + "'{\"menuId\": 2, \"qty\": 1}'",
                    "curl localhost:8000/orders"], [api, v, nx])

    # ---- 7. errors on the server side: trailing slash, the middleware at the bottom
    RES["scenes"]["api_stop_137"] = api.stop()
    for variant in ("slash", "bottom"):
        reset_db()
        a2 = fastapi(variant)
        run("e_" + variant, ["curl -i localhost:8000/menus " + origin("http://localhost:5173")], [a2])
        a2.stop()

    # ---- 8. FastAPI off: Vite proxy, Next server, curl
    run("e_off", ["curl -i localhost:5173/api/menus",
                  "curl localhost:8000/menus",
                  "curl -s -o /dev/null -w \"%{http_code}\\n\" localhost:3000/menu"], [v, nx])
    RES["scenes"]["vite_stop"] = v.stop()
    RES["scenes"]["next_stop"] = nx.stop()
    open(os.path.join(API, "main.py"), "w").write(S137)

    # ---- type checks and build of the last shapes (no servers)
    RES["checks"]["my_cafe_tsc"] = sh("npx tsc -p tsconfig.app.json --noEmit; echo exit=$?", CAFE)
    RES["checks"]["my_cafe_build"] = sh("npm run build; echo exit=$?", CAFE)
    nmenus = os.path.join(NEXT, "data", "menus.ts")
    RES["checks"]["next_tsc"] = sh("npx tsc --noEmit; echo exit=$?", NEXT)
    for rel in ("vite.config.ts", "src/components/MenuList.tsx", "src/components/MenuCard.tsx"):
        RES["files"]["my-cafe/" + rel] = open(os.path.join(CAFE, rel)).read()
    RES["files"]["next-cafe/data/menus.ts"] = open(nmenus).read()

    RES["main"] = MAIN
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", RES["checks"])


if __name__ == "__main__":
    # the projects get the deck's last shapes before the run (the scenes swap only vite.config.ts and main.py)
    shutil.copytree(os.path.join(FRONT, "end", "my-cafe"), CAFE, dirs_exist_ok=True)
    shutil.copy(os.path.join(FRONT, "end", "next-cafe", "data", "menus.ts"), os.path.join(NEXT, "data", "menus.ts"))
    try:
        main()
    finally:
        for pr in PROCS:   # only the process groups this script started
            if pr.p.poll() is None:
                pr.stop()
