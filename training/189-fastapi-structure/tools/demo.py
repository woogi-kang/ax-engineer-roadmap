"""Runs every command of FastAPI 11강 (파일 나누기와 설정) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 9강 (s137 of 131's shop-api-steps, uv.lock too) and is
  split one file at a time while one `uv run fastapi dev` keeps running: models, db, products, orders, settings. After every step the
  same three curl lines are sent and must answer exactly what they answered before the split. The last step must equal s189.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234, database shop_demo).
  Every scene loads 136's shop.sql first (it DROPS the tables products and orders). One scene changes the password of the user
  postgres and puts cafe1234 back at the end. Never point it at a database whose data you need.
- The server is `uv run fastapi dev` in a pseudo terminal, so its log has fastapi dev's level bar (▕).
- With API_PORT or PG_PORT set, those ports are used for real and written as 8000 and 5432. Paths become /Users/haneul.
- tools/docs.cjs (playwright) takes the two pictures of /docs: out/docs137.png and out/docs189.png. SKIP_DOCS=1 leaves them alone.
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), UV, SHOP_REPO (a repo made by make_repo.sh), NODE_PATH, SKIP_DOCS
"""
import fcntl, json, os, pty, re, select, shutil, signal, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SHOP_SQL = os.path.join(CH, "..", "136-fastapi-postgres", "shop.sql")
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l189-"))
PROJ = os.path.join(WORK, "shop-api")
LEE = os.path.join(WORK, "lee", "shop-api")     # a teammate's copy
GIT_SRC = os.environ.get("SHOP_REPO")
if not GIT_SRC:
    GIT_SRC = os.path.join(WORK, "steps")
    subprocess.run(["bash", os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps", "make_repo.sh"), GIT_SRC], check=True, capture_output=True)
HOME_SHOW = "/Users/haneul"
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
ENV.pop("VIRTUAL_ENV", None)
ENV["PATH"] = os.path.join(WORK, "bin") + ":" + ENV["PATH"]     # `uv` in every command is the uv given in UV
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}}


def show(t):
    """Paths as a student on a Mac sees them."""
    t = t.replace(LEE, "/Users/lee/shop-api").replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File "|│ )/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = t.replace(os.path.expanduser("~"), HOME_SHOW)
    t = t.replace(f"port={PG_PORT[:4]}...", "port=5432...")     # pydantic shows a long value with its middle cut out
    t = t.replace(f"docker exec -it {PG} ", "docker exec -it my-pg ")
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000 and 5432."""
    return t.replace("localhost:8000", "localhost:" + API_PORT).replace("port=5432", "port=" + PG_PORT)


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


def git_show(ref):
    return subprocess.run(["git", "-C", GIT_SRC, "show", ref], capture_output=True, text=True, check=True).stdout


def sh(cmd, cwd=None):
    """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
    return show(run_tty(real(cmd), cwd or PROJ).decode().replace("\r\n", "\n").rstrip("\n"))


def load_sql():
    r = subprocess.run(f"{PSQL} -q < '{SHOP_SQL}'", shell=True, env=ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def port_free():
    return subprocess.run(f"curl -s -m 2 -o /dev/null localhost:{API_PORT}/", shell=True).returncode == 7


class Server:
    """uv run fastapi dev in the project. new_lines() returns the log lines written since the last call."""
    def __init__(self, cmd="uv run fastapi dev", cwd=None, ok=True, env=None):
        assert port_free(), f"port {API_PORT} is busy"
        self.path = os.path.join(WORK, "srv.log")
        self.log = open(self.path, "wb")
        if "fastapi dev" in cmd:
            cmd = cmd + ("" if API_PORT == "8000" else f" --port {API_PORT}")
        self.m, s = tty()
        self.p = subprocess.Popen(cmd, cwd=cwd or PROJ, shell=True, executable="/bin/bash", env={**ENV, **(env or {})}, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        self.t = threading.Thread(target=self.copy, daemon=True)
        self.t.start()
        for _ in range(360):
            time.sleep(0.25)
            if (not port_free()) if ok else re.search(r"^[\w.]*Error: |validation errors? for", self.text(), re.M):
                break
        if ok:
            self.started(1)
        self.settle()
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

    def settle(self):
        """Waits until nothing new has been written for a second."""
        old = None
        while old != (new := len(self.text())):
            old = new
            time.sleep(1)

    def failed(self):
        """Waits for the traceback of a reload that cannot start."""
        for _ in range(360):
            if re.search(r"^\w*Error: ", self.text(), re.M):
                break
            time.sleep(0.25)
        self.settle()

    def starts(self):
        return self.text().count("Application startup complete")

    def started(self, n):
        """Waits until the app has started n times in all (a saved main.py starts it once more)."""
        for _ in range(360):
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
        except (ProcessLookupError, PermissionError):     # it already ended by itself
            pass
        try:
            self.p.wait(20)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
        for _ in range(40):
            if port_free():
                break
            time.sleep(0.25)
        time.sleep(0.3)
        return self.new_lines(wait=0)




def psql(flags):
    """A psql line in the container, on a terminal (-it) as the student types it."""
    return {"cmd": f"docker exec -it my-pg psql -U postgres {flags}", "out": sh(f"docker exec -it {PG} psql -U postgres {flags}")}


def write(files, folder=None):
    """Writes the files (name -> text; None deletes) with this run's port."""
    for name, text in files.items():
        path = os.path.join(folder or PROJ, name)
        if text is None:
            if os.path.exists(path):
                os.remove(path)
        else:
            with open(path, "w") as f:
                f.write(real(text))


def swap(base, *pairs):
    for a, b in pairs:
        assert base.count(a) == 1, (base.count(a), a)
        base = base.replace(a, b)
    return base


def between(text, a, b):
    """The part of text from the first a up to the next b."""
    i = text.index(a)
    return text[i:text.index(b, i)]


J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
CHECK = ["curl localhost:8000/products", "curl localhost:8000/products/9",
         "curl -X POST localhost:8000/orders " + J('{"productId": 2, "qty": 1}')]
CORS_CHECK = "curl -i localhost:8000/products/1 -H 'Origin: http://localhost:%s'"


def ask(srv, cmds):
    rows = []
    for c in cmds:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
        print("   ", c[:70], "->", rows[-1]["out"].replace("\n", " / ")[-90:])
    return rows


def save(srv, name, text):
    """Saves one file while the server runs and waits until it has started again."""
    n = srv.starts()
    write({name: text})
    srv.started(n + 1)
    srv.settle()
    return {"saved": name, "server": srv.new_lines(wait=0)}


def fails(files, cmd="uv run fastapi dev", cwd=None):
    """Starts a server that cannot start, and returns what the terminal showed."""
    write(files)
    srv = Server(cmd, cwd=cwd, ok=False)
    rows = srv.first
    srv.stop()
    return rows


def scene(name, files, cmds):
    """Loads shop.sql, writes the files, starts the server, sends cmds."""
    print(name)
    load_sql()
    write(files)
    srv = Server()
    rows = [{"start": srv.first}] + ask(srv, cmds)
    rows.append({"stopped": srv.stop()})
    RES["scenes"][name] = rows


def docs(name):
    if not os.environ.get("SKIP_DOCS"):
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        subprocess.run(["node", os.path.join(HERE, "docs.cjs"), f"http://localhost:{API_PORT}/docs", os.path.join(HERE, "out", name)], check=True)


def main():
    s137 = git_show("s137:main.py")
    END = {f: git_show("s189:" + f) for f in ("main.py", "products.py", "orders.py", "models.py", "db.py", "settings.py", ".env.example")}
    ENVF = END[".env.example"].replace("여기에_비밀번호", "cafe1234")

    # ---- the code between the steps, cut out of the s137 and s189 files ----
    MODELS = between(s137, "class ProductIn(BaseModel):", '@app.get("/")')
    m1 = swap(s137, (MODELS, ""), ("from pydantic import BaseModel, Field\n", "\nfrom models import Product, ProductIn, Order, OrderIn\n"))
    CONN = between(m1, "def get_conn():", '@app.get("/")')
    m2 = swap(m1, (between(m1, "DSN = ", "app = FastAPI()"), ""), (CONN, ""), ("from psycopg.rows import dict_row\n", ""),
              ("from models import Product, ProductIn", "from db import PRODUCT_COLS, ORDER_COLS, get_conn\nfrom models import Product, ProductIn"))
    db1 = swap(END["db.py"], ("from settings import settings\n", between(s137, "DSN = ", "\nPRODUCT_COLS")), ("settings.dsn", "DSN"))
    m3 = swap(m2, (between(m2, '@app.get("/products")', '@app.get("/orders")'), ""), ("import psycopg\n", ""),
              ("from db import", "import products\nfrom db import"), ("import Product, ProductIn, Order, OrderIn", "import Order, OrderIn"),
              ('    allow_headers=["*"],\n)\n', '    allow_headers=["*"],\n)\n\napp.include_router(products.router)\n'))
    m4 = swap(END["main.py"], ("from settings import settings\n", ""), ("settings.allow_origin", '"http://localhost:5173"'))
    assert m3.split("@app.get(\"/orders\")")[0].endswith("\n\n\n")
    # a first try with what 17강 taught: the five product functions, moved as they are
    asis = between(s137, '@app.get("/products")', '@app.get("/orders")').rstrip("\n") + "\n"
    try_products = "import psycopg\nfrom fastapi import Depends, HTTPException\n\n\n" + asis
    try_main = swap(s137, (between(s137, '@app.get("/products")', '@app.get("/orders")'), ""), ("from pydantic import BaseModel, Field\n", "from pydantic import BaseModel, Field\n\nimport products\n"))
    circ_products = swap(try_products, ("HTTPException\n\n\n", "HTTPException\n\nfrom main import PRODUCT_COLS, Product, ProductIn, app, get_conn\n\n\n"))
    STEPS = [("models", {"models.py": END["models.py"], "main.py": m1}), ("db", {"db.py": db1, "main.py": m2}),
             ("products", {"products.py": END["products.py"], "main.py": m3}), ("orders", {"orders.py": END["orders.py"], "main.py": m4}),
             ("settings", {".env": ENVF, "settings.py": END["settings.py"], "db.py": END["db.py"], "main.py": END["main.py"]})]
    RES["code"] = {"s137": s137, "end": END, "env": ENVF, "try_products": try_products, "try_main": try_main, "circ_products": circ_products,
                   "steps": {k: f for k, f in STEPS}}

    # ---- project as 9강 left it ----
    os.makedirs(os.path.join(WORK, "bin"))
    os.symlink(UV, os.path.join(WORK, "bin", "uv"))
    os.makedirs(PROJ)
    for f in ("pyproject.toml", "uv.lock", ".python-version"):
        open(os.path.join(PROJ, f), "w").write(git_show("s137:" + f))
    open(os.path.join(PROJ, "README.md"), "w").close()
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    write({"main.py": s137})
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh("uv --version"), "python": sh("uv run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"),
                       "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|fastapi-cli|pydantic|pydantic-settings|python-dotenv|psycopg|starlette|uvicorn)\s+(\S+)", pk, re.M)}}
    print(RES["versions"])

    # ---- the first try: the product functions moved as they are, while the server runs ----
    load_sql()
    srv = Server()
    write({"products.py": try_products, "main.py": try_main})
    srv.failed()
    r1 = {"server": srv.new_lines(), "cmd": "curl --max-time 3 localhost:8000/products", "out": sh("curl --max-time 3 localhost:8000/products")}
    srv.stop()
    RES["scenes"]["try_name"] = [r1]
    write({"products.py": None, "main.py": s137})
    srv = Server()
    write({"products.py": circ_products, "main.py": try_main})
    srv.failed()
    RES["scenes"]["try_circular"] = [{"server": srv.new_lines()}]
    srv.stop()
    RES["scenes"]["try_circular"].append({"server": fails({})})     # the same files, but the server is started again: Python words it differently
    print(r1["server"][-1], "|", RES["scenes"]["try_circular"][0]["server"][-1])
    write({"products.py": None, "main.py": s137})
    # main.py saved before models.py exists, then models.py: the reloader waits and starts again
    srv = Server()
    write({"main.py": m1})
    srv.failed()
    rows = [{"saved": "main.py", "server": srv.new_lines()}]
    rows.append(save(srv, "models.py", END["models.py"]))
    srv.stop()
    RES["scenes"]["try_order"] = rows
    write({"models.py": None, "main.py": s137})

    # ---- the split, one step at a time, with one server running ----
    load_sql()
    srv = Server()
    docs("docs137.png")
    before = ask(srv, CHECK)
    paths = lambda: {(p, m, json.dumps(o.get("parameters"))) for p, v in json.loads(sh("curl -s localhost:8000/openapi.json"))["paths"].items() for m, o in v.items()}
    api = paths()
    RES["scenes"]["before"] = [{"start": srv.first}] + before
    for name, files in STEPS:
        print("step", name)
        rows = []
        if name == "settings":
            rows.append({"cmd": "uv add pydantic-settings", "out": sh("uv add pydantic-settings")})
            RES["scenes"]["pyproject"] = [{"cmd": "cat pyproject.toml", "out": sh("cat pyproject.toml")}]
            time.sleep(2)
            rows[-1]["server"] = srv.new_lines()
        for f, text in files.items():
            if f == ".env":
                write({f: text})
                time.sleep(3)
                rows.append({"saved": f, "server": srv.new_lines(wait=0)})
            else:
                rows.append(save(srv, f, text))
        after = ask(srv, CHECK)
        assert [r["out"] for r in after] == [r["out"] for r in before], name
        assert paths() == api, name
        RES["scenes"]["step_" + name] = rows + after
    docs("docs189.png")
    RES["scenes"]["step_settings"].append({"stopped": srv.stop()})
    for f, text in END.items():
        if f != ".env.example":
            assert open(os.path.join(PROJ, f)).read() == real(text), f
    assert open(os.path.join(PROJ, "pyproject.toml")).read() == git_show("s189:pyproject.toml")
    write({".env.example": END[".env.example"], ".gitignore": git_show("s189:.gitignore")})
    ORDER2 = "curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}')

    # ---- the smallest router, in a file of its own ----
    tiny = """from fastapi import APIRouter, FastAPI

router = APIRouter()


@router.get("/products")
def read_products():
    return ["스프링노트", "볼펜"]


app = FastAPI()

app.include_router(router)
"""
    RES["code"]["tiny"] = tiny
    for name, text in (("tiny", tiny), ("tiny_off", swap(tiny, ("\napp.include_router(router)\n", "")))):
        write({"hello_router.py": text})
        srv = Server("uv run fastapi dev hello_router.py")
        RES["scenes"][name] = ask(srv, ["curl -i localhost:8000/products"])
        srv.stop()
    write({"hello_router.py": None})

    # ---- "" and "/" ----
    scene("slash", {"products.py": swap(END["products.py"], ('@router.get("")', '@router.get("/")'), ('@router.post("",', '@router.post("/",'))}, ["curl -i localhost:8000/products"])
    # ---- errors ----
    scene("e_include", {"products.py": END["products.py"], "main.py": swap(END["main.py"], ("app.include_router(orders.router)\n", ""))},
          ["curl localhost:8000/products/1", "curl -i localhost:8000/orders"])
    twice = END["products.py"].replace('("",', '("/products",').replace('("")', '("/products")').replace('("/{product_id}"', '("/products/{product_id}"')
    RES["code"]["twice"] = twice
    scene("e_prefix", {"main.py": END["main.py"], "products.py": twice}, ["curl -i localhost:8000/products", "curl localhost:8000/products/products"])
    write({"products.py": END["products.py"]})

    # ---- settings ----
    one = 'uv run python -c "from settings import settings; print(settings.allow_origin)"'
    RES["scenes"]["override"] = [{"cmd": c, "out": sh(c)} for c in (one, "ALLOW_ORIGIN=http://localhost:3000 " + one)]
    RES["scenes"]["e_missing"] = [{"server": fails({".env": None})}]
    RES["scenes"]["e_name"] = [{"server": fails({".env": ENVF.replace("DSN=", "DB_DSN=")})}]
    RES["scenes"]["e_extra"] = [{"server": fails({".env": ENVF + "SHOP_NAME=우리 문구\n"})}]
    write({".env": ENVF})
    up = "source shop-api/.venv/bin/activate && fastapi dev shop-api/main.py"
    RES["scenes"]["e_folder"] = [{"server": fails({}, up, WORK)}]
    for k in ("e_missing", "e_name", "e_extra", "e_folder"):
        print(k, "|", RES["scenes"][k][0]["server"][-6:])

    # ---- a new address for the screen: .env changes only when the server starts again ----
    print("origin")
    load_sql()
    srv = Server()
    rows = ask(srv, [CORS_CHECK % 5173, CORS_CHECK % 5174])
    write({".env": ENVF.replace("5173", "5174")})
    time.sleep(4)
    rows.append({"saved": ".env", "server": srv.new_lines(wait=0)})
    rows += ask(srv, [CORS_CHECK % 5174])
    rows.append({"stopped": srv.stop()})
    srv = Server()
    rows.append({"start": srv.first})
    rows += ask(srv, [CORS_CHECK % 5174])
    srv.stop()
    write({".env": ENVF})
    RES["scenes"]["origin"] = rows

    # ---- Git: the password stays in the first commit; .env does not show up; a teammate's copy ----
    git = "git -c user.name=kim -c user.email=kim@example.com "
    s189_files = {f: open(os.path.join(PROJ, f)).read() for f in ("main.py", "products.py", "orders.py", "models.py", "db.py", "settings.py", ".gitignore", ".env.example", "pyproject.toml", "uv.lock")}
    hist = os.path.join(WORK, "hist")
    os.makedirs(hist)
    os.rename(PROJ, PROJ + "-keep")
    os.rename(hist, PROJ)
    G = {}
    for f in ("pyproject.toml", "uv.lock", ".python-version"):
        open(os.path.join(PROJ, f), "w").write(git_show("s137:" + f))
    write({"main.py": s137, ".gitignore": "__pycache__/\n.venv/\n"})
    sh("git init -q -b main && git add . && " + git + "commit -q -m 'feat: 상품과 주문 API'")
    write({**END, ".env": ENVF})
    open(os.path.join(PROJ, "pyproject.toml"), "w").write(s189_files["pyproject.toml"])
    open(os.path.join(PROJ, "uv.lock"), "w").write(s189_files["uv.lock"])
    G["status_before"] = {"cmd": "git status --short", "out": sh("git status --short")}
    write({".gitignore": s189_files[".gitignore"]})
    G["status_after"] = {"cmd": "git status --short", "out": sh("git status --short")}
    sh("git add . && " + git + "commit -q -m 'refactor: 파일을 나누고 비밀번호를 .env로 옮기기'")
    G["log"] = {"cmd": "git log --oneline", "out": sh("git log --oneline | cat")}
    first = G["log"]["out"].split("\n")[-1].split()[0]
    G["grep_now"] = {"cmd": "grep cafe1234 *.py", "out": sh("grep cafe1234 *.py")}
    G["show"] = {"cmd": f"git show {first} | grep cafe1234", "out": sh(f"git show {first} | grep cafe1234")}
    sh(f"git clone -q . {LEE}")
    os.rename(PROJ, hist)
    os.rename(PROJ + "-keep", PROJ)
    G["ls"] = {"cmd": "ls -a", "out": sh("ls -aC", LEE)}
    subprocess.run([UV, "sync"], cwd=LEE, env=ENV, capture_output=True, check=True)
    G["lee_fail"] = {"cmd": "uv run fastapi dev", "server": fails({}, cwd=LEE)}
    G["cp"] = {"cmd": "cp .env.example .env", "out": sh("cp .env.example .env", LEE)}
    write({".env": END[".env.example"]}, LEE)
    load_sql()
    srv = Server(cwd=LEE)
    G["lee_nopw"] = ask(srv, ["curl -i localhost:8000/products/1"])
    srv.stop()
    write({".env": ENVF}, LEE)
    srv = Server(cwd=LEE)
    G["lee_ok"] = ask(srv, ["curl localhost:8000/products/1"])
    srv.stop()
    RES["scenes"]["git"] = G
    print({k: v.get("out", "")[:200] for k, v in G.items() if isinstance(v, dict)})

    # ---- a new password: the database and .env change, the code does not ----
    print("rotate")
    NEW = "lab-only-7391"
    load_sql()
    try:
        rows = [psql(f"-c \"ALTER USER postgres PASSWORD '{NEW}'\"")]
        srv = Server()
        rows += ask(srv, ["curl -i localhost:8000/products/1"])
        srv.stop()
        write({".env": ENVF.replace("cafe1234", NEW)})
        srv = Server()
        rows += ask(srv, ["curl -i localhost:8000/products/1"])
        srv.stop()
    finally:
        psql("-c \"ALTER USER postgres PASSWORD 'cafe1234'\"")
    write({".env": ENVF})
    RES["scenes"]["rotate"] = rows

    scene("order", END, [ORDER2, "curl localhost:8000/orders"])
    load_sql()  # leave the database as shop.sql makes it
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    text = json.dumps(RES, ensure_ascii=False, indent=1)
    assert os.path.basename(os.path.expanduser("~")) not in text and WORK not in text
    open(os.path.join(HERE, "out", "res.json"), "w").write(text)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
