"""Runs every command of FastAPI 12강 (API 테스트) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 11강 (s189 of 131's shop-api-steps, uv.lock too);
  `uv add --dev pytest` and the files of stages.py come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234). The databases
  shop_demo and shop_test must exist; every scene loads shop.sql into both (it DROPS products and orders), and the scene without
  shop_test drops that database and makes it again. Do not point this at a database with data you need.
- pytest, curl and psql run in a pseudo terminal; COLUMNS=88 sets pytest's rules (====) and NO_COLOR its plain text.
- With API_PORT or PG_PORT set, those ports are used for real and written as 8000 and 5432; the container is written my-pg.
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), UV (a uv command, may hold spaces: "uvx uv@0.14.0")
"""
import fcntl, json, os, pty, re, select, shutil, signal, struct, subprocess, sys, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import stages as X

UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l190-"))
PROJ = os.path.join(WORK, "shop-api")
HOME_SHOW = "/Users/haneul"
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color", "COLUMNS": "88", "LINES": "50"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
ANSI = re.compile(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]")
RES = {"versions": {}, "scenes": {}}


def show(t):
    """What a student on a Mac sees: home, container and ports."""
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r"/\S+?(/cpython-3)", HOME_SHOW + r"/.local/share/uv/python\1", t)
    t = t.replace(os.path.expanduser("~"), HOME_SHOW).replace(PG, "my-pg")
    return re.sub(rf"\b{API_PORT}\b", "8000", re.sub(rf"\b{PG_PORT}\b", "5432", t))


def tty():
    m, s = pty.openpty()
    fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 200, 0, 0))
    return m, s


def run_tty(cmd):
    m, s = tty()
    p = subprocess.Popen(["bash", "-c", cmd], cwd=PROJ, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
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
    return out.decode(errors="replace")


def sh(cmd):
    """Runs the student's command line with this run's ports, container and uv."""
    real = cmd.replace("localhost:8000", "localhost:" + API_PORT).replace("my-pg", PG)
    real = re.sub(r"(^|\s)uv ", lambda m: m.group(1) + UV + " ", real, count=1)
    t = ANSI.sub("", run_tty(real).replace("\r\n", "\n"))
    return show("\n".join(l.rstrip("\r").split("\r")[-1].rstrip() for l in t.rstrip("\n").split("\n")))


def do(rows, cmd, srv=None, **k):
    r = {"cmd": cmd, "out": sh(cmd), **k}
    if srv:
        r["server"] = srv.new_lines()
    rows.append(r)
    print("  $", cmd[:90], "->", r["out"].split("\n")[-1][:90], flush=True)
    return r


def write(name, text):
    with open(os.path.join(PROJ, name), "w", encoding="utf-8") as f:
        f.write(text)


def admin(args, stdin=None):
    r = subprocess.run(["docker", "exec", "-i", PG, "psql", "-U", "postgres", *args], stdin=stdin, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def reset():
    """Both databases as shop.sql makes them, the API as 11강 left it, no test files."""
    for db in ("shop_demo", "shop_test"):
        admin(["-q", "-d", db], open(os.path.join(PROJ, "shop.sql")))
    for f in os.listdir(PROJ):
        if f.startswith("test_") or f == "conftest.py":
            os.remove(os.path.join(PROJ, f))
    for f in ("products.py", "orders.py", "db.py"):
        write(f, X.step("s189", f))


def final():
    reset()
    write("conftest.py", X.CONFTEST)
    write("test_products.py", X.T_PRODUCTS)
    write("test_orders.py", X.T_ORDERS)


def port_free():
    return subprocess.run(f"curl -s -o /dev/null localhost:{API_PORT}/", shell=True).returncode == 7


class Server:
    """uv run fastapi dev in a pseudo terminal, as in 136's demo.py."""
    def __init__(self):
        assert port_free(), f"port {API_PORT} is busy"
        self.buf, self.pos = b"", 0
        self.m, s = tty()
        cmd = f"{UV} run fastapi dev" + ("" if API_PORT == "8000" else f" --port {API_PORT}")
        self.p = subprocess.Popen(cmd, cwd=PROJ, shell=True, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        threading.Thread(target=self.copy, daemon=True).start()
        for _ in range(240):
            if "Application startup complete" in self.text():
                break
            time.sleep(0.25)
        else:
            raise RuntimeError(self.text()[-800:])
        self.new_lines()

    def copy(self):
        while True:
            try:
                b = os.read(self.m, 65536)
            except OSError:
                return
            if not b:
                return
            self.buf += b

    def text(self):
        return ANSI.sub("", self.buf.decode(errors="replace").replace("\r", ""))

    def new_lines(self, wait=1.0):
        time.sleep(wait)
        t = self.text()
        out, self.pos = t[self.pos:], len(t)
        return [show(l.rstrip()) for l in out.split("\n") if l.strip()]

    def stop(self):
        os.killpg(self.p.pid, signal.SIGINT)
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
        for _ in range(40):
            if port_free():
                return
            time.sleep(0.25)


def psql(db, sql):
    return f'docker exec -it my-pg psql -U postgres -d {db} -c "{sql}"'


def scene(name):
    print(name, flush=True)
    RES["scenes"][name] = []
    return RES["scenes"][name]


T = "uv run pytest -q"
J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
ERASER = '{"name": "지우개", "price": 5200}'
ALL = "SELECT * FROM products"


def main():
    os.makedirs(PROJ)
    for f in os.listdir(os.path.join(X.STEPS, "s189")):
        shutil.copy(os.path.join(X.STEPS, "s189", f), PROJ)
    write("README.md", "")
    write(".env", X.step("s189", ".env.example").replace("여기에_비밀번호", "cafe1234").replace("port=5432", "port=" + PG_PORT))
    subprocess.run(f"{UV} sync", shell=True, cwd=PROJ, env=ENV, capture_output=True, check=True)
    reset()

    # the four curls of every change
    s = scene("curls")
    srv = Server()
    for c in ["curl localhost:8000/products", "curl -i localhost:8000/products/999", "curl -i -X POST localhost:8000/products " + J(ERASER),
              "curl -i -X POST localhost:8000/orders " + J('{"productId": 2}')]:
        do(s, c, srv)
    srv.stop()

    # the real database, twice
    reset()
    s = scene("first")
    do(s, "uv add --dev pytest")
    write("test_first.py", X.FIRST)
    do(s, T); do(s, T)
    do(s, psql("shop_demo", ALL))
    s = scene("missing")
    write("test_first.py", X.FIRST + X.MISSING)
    do(s, T + " test_first.py::test_missing_product_is_404"); do(s, T + " test_first.py::test_missing_product_is_404")

    # shop_test: made for real, then swapped in
    s = scene("mkdb")
    reset()
    admin(["-c", "DROP DATABASE shop_test"])
    do(s, 'docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_test"')
    do(s, "docker exec -i my-pg psql -U postgres -d shop_test < shop.sql")
    do(s, psql("shop_test", "SELECT count(*) FROM products"))
    s = scene("swap")
    write("test_first.py", X.SWAP)
    do(s, T); do(s, T)
    do(s, psql("shop_demo", "SELECT count(*) FROM products")); do(s, psql("shop_test", "SELECT count(*) FROM products"))

    # ROLLBACK
    s = scene("roll")
    reset()
    write("test_first.py", X.ROLL)
    for _ in range(3):
        do(s, T)
    do(s, psql("shop_test", "SELECT count(*) FROM products"))

    # fixtures
    s = scene("fixture")
    reset()
    write("test_first.py", X.FIXTURE)
    do(s, T)
    s = scene("setup_show")
    final()
    do(s, "uv run pytest -q --setup-show test_products.py::test_create_product")
    write("test_products.py", X.WRONG_201)
    do(s, "uv run pytest -q --setup-show test_products.py::test_create_product")
    s = scene("which_db")
    final()
    write("test_which.py", X.WHICH_DB)
    do(s, T + " test_which.py")

    # the finished files
    s = scene("final")
    final()
    do(s, "ls"); do(s, T + " test_products.py"); do(s, T + " test_orders.py"); do(s, "uv run pytest -v"); do(s, T); do(s, T)
    do(s, psql("shop_demo", "SELECT count(*) FROM products")); do(s, psql("shop_test", "SELECT count(*) FROM products"))
    s = scene("id_trap")
    final()
    write("test_products.py", X.ID_TRAP)
    do(s, T + " test_products.py"); do(s, T + " test_products.py")

    # errors
    for name, text in (("e_name", X.NO_ARG), ("e_typo", X.TYPO)):
        s = scene(name)
        final()
        write("test_products.py", text)
        do(s, T + " test_products.py::test_read_products")
    s = scene("e_nodb")
    final()
    admin(["-c", "DROP DATABASE shop_test"])
    do(s, T)
    admin(["-c", "CREATE DATABASE shop_test"])
    s = scene("e_clear")
    final()
    write("test_real.py", X.REAL)
    do(s, T)
    write("conftest.py", X.NO_CLEAR)
    do(s, T)

    # real situations
    s = scene("x_change")
    final()
    write("products.py", X.BAD_PRODUCTS); write("orders.py", X.BAD_ORDERS)
    srv = Server()
    for c in ['curl "localhost:8000/products?maxPrice=4900"', "curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'), "curl -i -X POST localhost:8000/orders " + J('{"productId": 2}')]:
        do(s, c, srv)
    srv.stop()
    do(s, T)
    write("products.py", X.PRODUCTS)
    do(s, T)
    write("orders.py", X.ORDERS)
    do(s, T)
    s = scene("x_put")
    final()
    write("products.py", X.BAD_PUT)
    do(s, T)
    write("test_put.py", X.T_PUT)
    do(s, T + " test_put.py")
    write("products.py", X.PRODUCTS)
    do(s, T)
    s = scene("x_commit")
    final()
    write("db.py", X.NO_COMMIT)
    do(s, T)
    srv = Server()
    for c in ["curl -X POST localhost:8000/products " + J(ERASER), "curl localhost:8000/products/5"]:
        do(s, c, srv)
    srv.stop()
    s = scene("aborted")
    final()
    write("test_aborted.py", X.ABORTED)
    do(s, T + " test_aborted.py")

    v = RES["versions"]
    v.update(uv=sh("uv --version"), python=sh("uv run python --version"), curl=sh("curl --version").split("\n")[0],
             psql=sh("docker exec my-pg psql --version"))
    pk = sh("uv pip list")
    v["packages"] = {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|fastapi-cli|pydantic|pydantic-settings|starlette|uvicorn|psycopg|pytest|httpx2?)\s+(\S+)", pk, re.M)}
    reset()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "res.json"), "w", encoding="utf-8") as f:
        json.dump(RES, f, ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", v)


main()
