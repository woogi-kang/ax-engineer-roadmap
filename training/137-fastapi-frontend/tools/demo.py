"""Runs every command of the deck "React와 Next.js에 붙이기" (FastAPI 9강) for real and saves tools/out/res.json.

    bash tools/setup.sh        # once: shop-api, my-shop, next-shop in $WORK
    python3 tools/demo.py

- shop-api: main.py is s136 (start) or s137 (end) of 131's shop-api-steps, or a variant of them made here for one error
  scene. The database is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234, database
  shop_demo). s136's shop.sql is loaded again at the start of a scene (it DROPS products and orders), so ids start at 1.
- my-shop: the Vite project setup.sh made. vite.config.ts and src/ are swapped per scene; `npm run dev` serves 5173.
- next-shop: the Next.js project setup.sh made. data/products.ts is swapped; `npm run dev` serves 3000.
- The servers and curl run in pseudo terminals: fastapi-cli prints its level bar (▕) only on a terminal and falls back to
  "INFO:     ..." when its output is a file. Paths under $WORK are written as /Users/haneul.
- API_PORT, VITE_PORT, NEXT_PORT and PG_PORT change the real ports; the saved text still says 8000, 5173, 3000 and 5432.
- What Chrome shows (the CORS message, the screens) is drawn by gen.py from these outputs.
Also runs `npx tsc -p tsconfig.app.json --noEmit` and `npm run build` on my-shop's last shape and `npx tsc --noEmit` on
next-shop's last shape, and saves their output.
  env: WORK (/tmp/l137), UV, UV_PYTHON, SHOP_REPO (a repo made by make_repo.sh)
"""
import fcntl, json, os, pty, re, select, shutil, signal, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.join(HERE, "front")
WORK = os.environ.get("WORK", "/tmp/l137")
API, SHOP, NEXT = (os.path.join(WORK, n) for n in ("shop-api", "my-shop", "next-shop"))
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT, VITE_PORT, NEXT_PORT, PG_PORT = (os.environ.get(k, v) for k, v in (("API_PORT", "8000"), ("VITE_PORT", "5173"), ("NEXT_PORT", "3000"), ("PG_PORT", "5432")))
PORTS = [("8000", API_PORT), ("5173", VITE_PORT), ("3000", NEXT_PORT)]
PG = os.environ.get("PG_CONTAINER", "my-pg")
BACKBONE = os.environ.get("SHOP_REPO")
if not BACKBONE:
    BACKBONE = os.path.join(tempfile.mkdtemp(prefix="l137-"), "steps")
    subprocess.run(["bash", os.path.join(HERE, "..", "..", "131-fastapi-first", "tools", "shop-api-steps", "make_repo.sh"), BACKBONE], check=True, capture_output=True)
HOME = "/Users/haneul"
ENV = {**os.environ, "NO_COLOR": "1", "NEXT_TELEMETRY_DISABLED": "1", "TERM": "xterm-256color"}
for k in ("CI", "FORCE_COLOR"):
    ENV.pop(k, None)
for k in list(ENV):
    if k.startswith("UV_NATIVE_TLS") or "proxy" in k.lower():
        ENV.pop(k)
RES = {"versions": {}, "scenes": {}, "files": {}, "checks": {}, "main": {}}
PROCS = []


def git_show(ref):
    return subprocess.run(["git", "-C", BACKBONE, "show", ref], capture_output=True, text=True, check=True).stdout


S136, S137, SQL = git_show("s136:main.py"), git_show("s137:main.py"), git_show("s136:shop.sql")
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
VITE_92 = open(os.path.join(HERE, "..", "start", "my-shop", "vite.config.ts")).read()
VITE_END = open(os.path.join(FRONT, "end", "my-shop", "vite.config.ts")).read()


def clean(s):
    s = re.sub(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]", "", s).replace("\r\n", "\n").replace("\r", "")
    s = re.sub(r"[\u2800-\u28ff]", "", s)   # npx's spinner
    s = s.replace(os.path.realpath(WORK), HOME).replace(WORK, HOME)
    s = re.sub(r"(next dev|vite)( -p \d+| --port \d+ --strictPort)$", r"\1", s, flags=re.M)       # flags only this run needs
    s = re.sub(r"^- Network: .*\n", "", s, flags=re.M)                                             # this machine's address
    for shown, used in PORTS:
        s = re.sub(rf"(?<=[:\s]){used}\b", shown, s)
    return s


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000, 5173, 3000 and 5432."""
    for shown, used in PORTS:
        t = t.replace("localhost:" + shown, "localhost:" + used).replace("127.0.0.1:" + shown, "127.0.0.1:" + used)
    return t.replace("port=5432", "port=" + PG_PORT)


def tty():
    m, s = pty.openpty()
    fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 200, 0, 0))
    return m, s


def run_tty(cmd, cwd):
    """Runs cmd in a pseudo terminal of 200 columns and returns what the terminal received."""
    m, s = tty()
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


def sh(cmd, cwd=API):
    """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
    return clean(run_tty(real(cmd), cwd).decode()).rstrip("\n")


def reset_db():
    open(os.path.join(API, "shop.sql"), "w").write(SQL)
    subprocess.run(f"docker exec -i {PG} psql -q -U postgres -d shop_demo < shop.sql", shell=True, cwd=API, env=ENV, check=True, capture_output=True)


def port_open(port):
    return subprocess.run(f"curl -s -o /dev/null localhost:{port}/", shell=True).returncode != 7


class Proc:
    """A server in its own process group; on a pseudo terminal copied to a log file."""
    def __init__(self, name, cmd, cwd, port, wait=60):
        self.name, self.port = name, port
        self.path = os.path.join(WORK, f"{name}.log")
        self.log = open(self.path, "wb")
        self.m, s = tty()
        self.p = subprocess.Popen(cmd, cwd=cwd, shell=True, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        threading.Thread(target=self.copy, daemon=True).start()
        PROCS.append(self)
        for _ in range(wait * 4):
            time.sleep(0.25)
            if port_open(port):
                break
        if name == "api":
            self.started(1)
        time.sleep(1)
        self.pos = 0
        self.first = self.new()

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
        return clean(open(self.path, errors="replace").read())

    def started(self, n):
        """Waits until the app has started n times in all (a saved main.py starts it once more)."""
        for _ in range(120):
            if self.text().count("Application startup complete") >= n:
                return
            time.sleep(0.25)
        raise RuntimeError(self.text()[-800:])

    def new(self, settle=1.0):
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
    open(os.path.join(API, "main.py"), "w").write(real(MAIN[variant]))
    return Proc("api", f"{UV} run fastapi dev" + ("" if API_PORT == "8000" else f" --port {API_PORT}"), API, API_PORT)


def vite(config):
    open(os.path.join(SHOP, "vite.config.ts"), "w").write(real(config))
    return Proc("vite", "npm run dev" + ("" if VITE_PORT == "5173" else f" -- --port {VITE_PORT} --strictPort"), SHOP, VITE_PORT)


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
    for port in (API_PORT, VITE_PORT, NEXT_PORT):
        assert not port_open(port), f"port {port} is busy"
    RES["versions"] = {
        "uv": sh(f"{UV} --version"), "python": sh(f"{UV} run python --version"), "curl": sh("curl --version").splitlines()[0],
        "node": sh("node -v"), "packages": sh(f"{UV} run python -c \"import fastapi,pydantic,starlette,uvicorn,psycopg;"
                                              "print(fastapi.__version__,pydantic.VERSION,starlette.__version__,uvicorn.__version__,psycopg.__version__)\""),
        "fastapi_cli": sh(f"{UV} run fastapi --version"),
        "vite": json.load(open(os.path.join(SHOP, "node_modules/vite/package.json")))["version"],
        "react": json.load(open(os.path.join(SHOP, "node_modules/react/package.json")))["version"],
        "tailwind": json.load(open(os.path.join(SHOP, "node_modules/tailwindcss/package.json")))["version"],
        "typescript_vite": json.load(open(os.path.join(SHOP, "node_modules/typescript/package.json")))["version"],
        "next": json.load(open(os.path.join(NEXT, "node_modules/next/package.json")))["version"],
        "typescript_next": json.load(open(os.path.join(NEXT, "node_modules/typescript/package.json")))["version"],
        "postgres": subprocess.run(["docker", "exec", PG, "psql", "-U", "postgres", "-d", "shop_demo", "-tAc", "SHOW server_version"],
                                   env=ENV, capture_output=True, text=True).stdout.strip(),
    }
    print(RES["versions"])
    origin = lambda o: f"-H 'Origin: {o}'"

    # ---- 1. why: s136 has no CORS. The browser's request carries Origin: http://localhost:5173; the server answers 200
    reset_db()
    api = fastapi("s136")
    RES["scenes"]["api_start_136"] = api.first
    run("why", ["curl -i localhost:8000/products " + origin("http://localhost:5173")], [api])

    # ---- 2. path 1, Vite proxy (the server is still s136). First 92's proxy (no rewrite), then the rewrite.
    v = vite(VITE_92)
    RES["scenes"]["vite_start"] = v.first
    run("e_rewrite", ["curl -i localhost:5173/api/products"], [api, v])

    def to_end():
        open(os.path.join(SHOP, "vite.config.ts"), "w").write(real(VITE_END))
        time.sleep(2.5)
        return "vite.config.ts: rewrite"
    run("proxy", [to_end, "curl localhost:5173/api/products", "curl -i localhost:5173/api/products"], [api, v])

    # ---- 2b. Next.js, while the server is still s136 (no CORS): the server component asks FastAPI. No Origin, no check.
    nx = Proc("next", "npm run dev" + ("" if NEXT_PORT == "3000" else f" -- -p {NEXT_PORT}"), NEXT, NEXT_PORT)
    RES["scenes"]["next_start"] = nx.first
    run("next", ["curl -s localhost:3000/products | grep -o \"가위\"",
                 "curl -s localhost:3000/products | grep -o \"스프링노트\""], [api, v, nx])

    # ---- 3. path 2, CORSMiddleware: save s137 over s136 while the server runs (fastapi dev reloads)
    def to_137():
        open(os.path.join(API, "main.py"), "w").write(real(S137))
        api.started(2)
        return "main.py: s137"
    run("cors", [to_137,
                 "curl -i localhost:8000/products " + origin("http://localhost:5173"),
                 "curl -i localhost:8000/products " + origin("http://localhost:3000"),
                 "curl -i localhost:8000/products",
                 "curl -i -X OPTIONS localhost:8000/orders " + origin("http://localhost:5173")
                 + " -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type'",
                 "curl -i -X OPTIONS localhost:8000/orders " + origin("http://localhost:3000")
                 + " -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type'",
                 "curl -i -X POST localhost:8000/orders " + origin("http://localhost:5173") + " " + J + "'{\"productId\": 1, \"qty\": 1}'",
                 "curl -i localhost:8000/products " + origin("http://127.0.0.1:5173"),
                 ], [api, v, nx])

    # ---- 4. orders through the proxy (what ProductCard's fetch sends)
    reset_db()
    run("order", ["curl -i -X POST localhost:5173/api/orders " + J + "'{\"productId\": 1, \"qty\": 1}'",
                  "curl -i -X POST localhost:5173/api/orders " + J + "'{\"productId\": 2, \"qty\": 1}'",
                  "curl -i -X POST localhost:5173/api/orders -d '{\"productId\": 1, \"qty\": 1}'",
                  "curl -i -X POST localhost:5173/api/orders -H \"Content-Type: text/plain;charset=UTF-8\" -d '{\"productId\": 1, \"qty\": 1}'",
                  "curl localhost:5173/api/orders"], [api, v, nx])

    # ---- 6. real situations (one database for the three, the way a class runs them in a row)
    reset_db()
    run("x_eraser", ["curl -i -X POST localhost:8000/products " + J + "'{\"name\": \"지우개\", \"price\": 5200}'",
                   "curl localhost:5173/api/products"], [api, v, nx])
    run("x_pen", ["curl -i -X PUT localhost:8000/products/2 " + J + "'{\"name\": \"볼펜\", \"price\": 5000, \"soldOut\": false}'",
                    "curl localhost:5173/api/products",
                    "curl -i -X POST localhost:5173/api/orders " + J + "'{\"productId\": 2, \"qty\": 1}'",
                    "curl -i -X POST localhost:5173/api/orders " + J + "'{\"productId\": 5, \"qty\": 1}'",
                    "curl localhost:8000/orders"], [api, v, nx])
    run("x_stale", ["curl -X PUT localhost:8000/products/2 " + J + "'{\"name\": \"볼펜\", \"price\": 5000, \"soldOut\": true}'",
                    "curl -i -X POST localhost:5173/api/orders " + J + "'{\"productId\": 2, \"qty\": 1}'",
                    "curl localhost:8000/orders"], [api, v, nx])

    # ---- 7. errors on the server side: trailing slash, the middleware at the bottom
    RES["scenes"]["api_stop_137"] = api.stop()
    for variant in ("slash", "bottom"):
        reset_db()
        a2 = fastapi(variant)
        run("e_" + variant, ["curl -i localhost:8000/products " + origin("http://localhost:5173")], [a2])
        a2.stop()

    # ---- 8. FastAPI off: Vite proxy, Next server, curl
    run("e_off", ["curl -i localhost:5173/api/products",
                  "curl localhost:8000/products",
                  "curl -s -o /dev/null -w \"%{http_code}\\n\" localhost:3000/products"], [v, nx])
    RES["scenes"]["vite_stop"] = v.stop()
    RES["scenes"]["next_stop"] = nx.stop()
    open(os.path.join(API, "main.py"), "w").write(real(S137))

    # ---- type checks and build of the last shapes (no servers)
    RES["checks"]["my_shop_tsc"] = sh("npx tsc -p tsconfig.app.json --noEmit; echo exit=$?", SHOP)
    RES["checks"]["my_shop_build"] = sh("npm run build; echo exit=$?", SHOP)
    RES["checks"]["next_tsc"] = sh("npx tsc --noEmit; echo exit=$?", NEXT)
    for rel in ("vite.config.ts", "src/components/ProductList.tsx", "src/components/ProductCard.tsx"):
        RES["files"]["my-shop/" + rel] = open(os.path.join(FRONT, "end", "my-shop", rel)).read()
    RES["files"]["next-shop/data/products.ts"] = open(os.path.join(FRONT, "end", "next-shop", "data", "products.ts")).read()

    RES["main"] = MAIN
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", RES["checks"])


if __name__ == "__main__":
    # the projects get the deck's last shapes before the run (the scenes swap only vite.config.ts and main.py)
    shutil.copytree(os.path.join(FRONT, "end", "my-shop"), SHOP, dirs_exist_ok=True)
    open(os.path.join(NEXT, "data", "products.ts"), "w").write(real(open(os.path.join(FRONT, "end", "next-shop", "data", "products.ts")).read()))
    try:
        main()
    finally:
        for pr in PROCS:   # only the process groups this script started
            if pr.p.poll() is None:
                pr.stop()
