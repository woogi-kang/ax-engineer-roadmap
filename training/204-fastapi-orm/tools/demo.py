"""Runs every command of FastAPI 14강 (테이블 변경 기록과 ORM) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 13강 (s191 of 131's shop-api-steps, uv.lock too), is copied to
  ~/shop-orm as the README says, and ends as s204. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234). The databases orm_demo, orm_test,
  orm_new, orm_copy and orm_copy2 are DROPPED and made again; shop_test must exist and gets 13강's shop.sql. Never run it on a container with real data.
- The server is `uv run fastapi dev` in a pseudo terminal, as in 8강's demo.py. curl, psql, alembic and pytest get a pseudo terminal too.
- With API_PORT or PG_PORT set, those ports are used for real and written as 8000 and 5432.
- The revision ids are fixed (--rev-id) to those of s204, so the slides, the README and the end code agree; a student's ids differ.
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), UV, UV_PYTHON
"""
import fcntl, json, os, pty, re, select, shutil, signal, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l204-"))
API = os.path.join(WORK, "shop-api")
PROJ = os.path.join(WORK, "shop-orm")
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps")
HOME_SHOW = "/Users/haneul"
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = f"docker exec -i {PG} psql -U postgres"
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    t = t.replace(f"docker exec -it {PG} ", "docker exec -it my-pg ")
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=:])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000 and 5432."""
    return t.replace("localhost:8000", "localhost:" + API_PORT).replace("localhost:5432", "localhost:" + PG_PORT)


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


def step(ref, name):
    return open(os.path.join(STEPS, ref, name)).read()


def sh(cmd, cwd=PROJ, cols=200):
    """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
    return show(run_tty(real(cmd), cwd, cols).decode().replace("\r\n", "\n").rstrip("\n"))


def psql(db, args):
    """A psql line in the container, on a terminal (-it) as the student types it."""
    c = f"docker exec -it my-pg psql -U postgres -d {db} {args}"
    return {"cmd": c, "out": sh(c.replace("my-pg", PG, 1))}


def quiet(db, sql):
    r = subprocess.run(["docker", "exec", "-i", PG, "psql", "-q", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", db], input=sql, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stderr


def new_db(name, template=None):
    quiet("postgres", f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")
    quiet("postgres", f"CREATE DATABASE {name}" + (f" TEMPLATE {template}" if template else ""))


def write(name, text):
    with open(os.path.join(PROJ, name), "w") as f:
        f.write(text)


def port_free():
    return subprocess.run(f"curl -s -o /dev/null localhost:{API_PORT}/", shell=True).returncode == 7


class Server:
    """uv run fastapi dev in the project. new_lines() returns the log lines written since the last call."""
    def __init__(self, cmd="uv run fastapi dev", cwd=PROJ):
        assert port_free(), f"port {API_PORT} is busy"
        self.path = os.path.join(WORK, "srv.log")
        self.log = open(self.path, "wb")
        if cmd.startswith("uv "):
            cmd = cmd.replace("uv ", UV + " ", 1) + ("" if API_PORT == "8000" else f" --port {API_PORT}")
        self.m, s = tty()
        self.p = subprocess.Popen(cmd, cwd=cwd, shell=True, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        self.t = threading.Thread(target=self.copy, daemon=True)
        self.t.start()
        for _ in range(80):
            time.sleep(0.25)
            if not port_free():
                break
        if "fastapi" in cmd:
            self.started(1)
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
        """Waits until the app has started n times in all (a saved main.py starts it once more)."""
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
            if port_free():
                break
            time.sleep(0.25)
        time.sleep(0.3)
        return self.new_lines(wait=0)


def steps(name, cmds, srv=None):
    """Runs cmds one by one; with srv the server's new log lines go next to each. ("db", args) runs psql in the container."""
    rows = []
    for c in cmds:
        if isinstance(c, tuple):
            r = {**psql(*c), "server": []}
        else:
            run = c.replace("docker exec -i my-pg", f"docker exec -i {PG}").replace("docker exec -it my-pg", f"docker exec -it {PG}")
            r = {"cmd": c, "out": sh(re.sub(r"(^|\s)uv ", rf"\1{UV} ", run, count=1)), "server": srv.new_lines() if srv else []}
        rows.append(r)
        print(name, "|", r["cmd"][:90], "->", r["out"][-90:].replace("\n", " / "), flush=True)
    RES["scenes"][name] = rows
    return rows


def variant(base, *pairs):
    s = base
    for a, b in pairs:
        assert a in s, a
        s = s.replace(a, b, 1)
    return s


J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
AUTH = lambda v="TOKEN": f'-H "Authorization: Bearer ${v}"'
LOGIN = lambda n: f'curl -s -X POST localhost:8000/token -d "username={n}" -d "password=shop-pass-1"'
REV1, REV2, REV3 = "86887ad32c57", "ace397a3e6e1", "94d4d23a9dfb"
S204 = ("auth.py", "conftest.py", "db.py", "products.py", "models.py", "orders.py", "tables.py", "test_auth.py", "test_products.py", "test_orders.py")
DSN = "postgresql+psycopg://postgres:cafe1234@localhost:5432/"
TRY = """from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from settings import settings


class Base(DeclarativeBase):
    pass


class ProductRow(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[int]


engine = create_engine(settings.dsn, echo=True)

with Session(engine) as session:
    product = session.get(ProductRow, 1)
    print(product.name, product.price)
"""


def alembic(name, args, rev=None, test=False, dsn=None):
    """One alembic line; --rev-id is added for real only (see the top)."""
    pre = "DSN=$TEST_DSN " if test else (f"DSN={dsn} " if dsn else "")
    shown = pre + "uv run alembic " + args
    out = sh(pre + f"{UV} run alembic " + args + (f" --rev-id {rev}" if rev else ""))
    r = {"cmd": shown, "out": out}
    RES["scenes"].setdefault(name, []).append(r)
    print(name, "|", shown, "->", out.split("\n")[-1][:110], flush=True)
    return r


def pyt(name, args=""):
    c = f"uv run pytest{args}"
    RES["scenes"][name] = [{"cmd": c, "out": sh(c.replace("uv ", UV + " ", 1), cols=100)}]
    print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1], flush=True)


def token(name):
    return json.loads(subprocess.run(real(LOGIN(name)), shell=True, capture_output=True, text=True, env=ENV).stdout)["access_token"]


def main():
    ENV["TEST_DSN"] = real(DSN + "orm_test")
    end = {f: step("s204", f) for f in S204}
    for f in S204 + (".env.example", "orm.sql", "products.sql", "migrations/env.py", f"migrations/versions/{REV1}_create_tables.py", f"migrations/versions/{REV2}_add_memo.py"):
        RES["code"]["s204/" + f] = step("s204", f)
    for f in ("auth.py", "conftest.py", "db.py", "products.py", "models.py", "orders.py", "test_auth.py", "shop.sql"):
        RES["code"]["s191/" + f] = step("s191", f)
    first = {**end, "tables.py": open(os.path.join(CH, "tables.py")).read(),
             "models.py": step("s191", "models.py"), "test_orders.py": step("s191", "test_orders.py"),
             "orders.py": variant(end["orders.py"], (", memo=order.memo", ""))}
    RES["code"]["first/tables.py"], RES["code"]["first/orders.py"], RES["code"]["try_orm.py"] = first["tables.py"], first["orders.py"], TRY
    put = lambda files: [write(k, v) for k, v in files.items()]

    # ---- ~/shop-api as it stands after 13강, with its own .venv ----
    shutil.copytree(os.path.join(STEPS, "s191"), API)
    open(os.path.join(API, "README.md"), "w").close()
    ENV["SECRET_KEY"] = subprocess.run(["openssl", "rand", "-hex", "32"], capture_output=True, text=True).stdout.strip()   # only in this process, never in a file
    with open(os.path.join(API, ".env"), "w") as f:
        f.write(f'DSN="host=localhost port={PG_PORT} dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:5173\n')
    subprocess.run([UV, "sync"], cwd=API, env=ENV, capture_output=True, check=True)

    # ---- why: shop.sql again wipes the orders; ALTER TABLE by hand reaches one database only ----
    new_db("orm_demo")
    quiet("shop_test", step("s191", "shop.sql"))
    os.makedirs(PROJ)
    for f in ("orm.sql", "shop.sql", "products.sql"):
        write(f, step("s204", f))
    COUNT = '-c "SELECT count(*) FROM orders"'
    steps("wipe", ["docker exec -i my-pg psql -U postgres -d orm_demo < orm.sql", ("orm_demo", "-c 'SELECT * FROM orders'"),
                   "docker exec -i my-pg psql -U postgres -d orm_demo < shop.sql", ("orm_demo", "-c 'SELECT * FROM orders'")])
    quiet("orm_demo", step("s204", "orm.sql"))
    steps("alter", [("orm_demo", "-c \"ALTER TABLE orders ADD COLUMN memo text NOT NULL DEFAULT ''\""), ("orm_demo", "-c 'SELECT id, qty, memo FROM orders'"),
                    ("shop_test", "-c 'SELECT id, qty, memo FROM orders'")])
    quiet("orm_demo", step("s204", "orm.sql"))
    shutil.rmtree(PROJ)

    # ---- the copy: its .venv still points at ~/shop-api ----
    sh("cp -r shop-api shop-orm", cwd=WORK)
    RES["scenes"]["uv_add_old"] = [{"cmd": "uv add sqlalchemy alembic", "out": sh(f"{UV} add sqlalchemy alembic")}]
    write("main.py", "import sqlalchemy\n" + step("s191", "main.py"))
    RES["scenes"]["oldvenv"] = [{"cmd": "head -1 .venv/bin/fastapi", "out": sh("head -1 .venv/bin/fastapi")},
                                {"cmd": "uv run fastapi dev", "out": sh(f"timeout 15 {UV} run fastapi dev --port {API_PORT}")}]
    print("oldvenv", RES["scenes"]["oldvenv"][1]["out"][-160:])
    shutil.rmtree(PROJ)
    sh("cp -r shop-api shop-orm", cwd=WORK)
    steps("newvenv", ["rm -rf .venv", "uv sync"])
    steps("uv_add", ["uv add sqlalchemy alembic"])
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh(f"{UV} --version"), "python": sh(f"{UV} run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"),
                       "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|pydantic|starlette|uvicorn|psycopg|sqlalchemy|alembic|pytest)\s+(\S+)", pk, re.M)}}
    env = real(f"DSN={DSN}orm_demo\nALLOW_ORIGIN=http://localhost:5173\n")
    write(".env", env)

    # ---- the smallest ORM program ----
    write("try_orm.py", TRY)
    steps("try", ["uv run try_orm.py"])
    os.remove(os.path.join(PROJ, "try_orm.py"))

    # ---- the converted server, with echo=True to see its SQL ----
    put(first)
    for f in ("orm.sql", "products.sql"):
        write(f, step("s204", f))
    write("db.py", variant(end["db.py"], ("create_engine(settings.dsn)", "create_engine(settings.dsn, echo=True)")))
    srv = Server()
    ENV["TOKEN"], ENV["BOSS"] = token("haneul"), token("boss")
    srv.new_lines()
    steps("api", ["curl localhost:8000/products", 'curl "localhost:8000/products?maxPrice=4800"', "curl localhost:8000/products/3", "curl -i localhost:8000/products/9",
                  "curl -X POST localhost:8000/products " + AUTH("BOSS") + " " + J('{"name": "지우개", "price": 5200}'),
                  "curl -X PUT localhost:8000/products/3 " + AUTH("BOSS") + " " + J('{"name": "필통", "price": 5800}'),
                  "curl -i -X DELETE localhost:8000/products/1 " + AUTH("BOSS"), "curl -i -X DELETE localhost:8000/products/5 " + AUTH("BOSS"),
                  "curl localhost:8000/orders " + AUTH(), "curl -X POST localhost:8000/orders " + AUTH() + " " + J('{"productId": 1, "qty": 2}')], srv)
    srv.stop()

    # ---- commit left out of PUT: the answer looks right, the table is not changed ----
    put(first)
    quiet("orm_demo", step("s204", "orm.sql"))
    write("products.py", variant(end["products.py"], ("    product.soldOut = body.soldOut\n    session.commit()\n    session.refresh(product)\n", "    product.soldOut = body.soldOut\n")))
    srv = Server()
    steps("nocommit", ["curl -X PUT localhost:8000/products/3 " + AUTH("BOSS") + " " + J('{"name": "필통", "price": 5800}'), "curl localhost:8000/products/3"], srv)
    srv.stop()
    put(first)

    # ---- Alembic: the folder, the check, the first file, an empty database, a database that already has the tables ----
    RES["scenes"]["init"] = [{"cmd": "uv run alembic init migrations", "out": sh(f"{UV} run alembic init migrations")}]
    write("migrations/env.py", step("s204", "migrations/env.py"))
    alembic("check", "check")
    new_db("orm_test")
    alembic("rev1", 'revision --autogenerate -m "create tables"', REV1, test=True)
    made = open(os.path.join(PROJ, f"migrations/versions/{REV1}_create_tables.py")).read()
    body = lambda t: t[t.index("def upgrade"):]
    assert body(made) == body(step("s204", f"migrations/versions/{REV1}_create_tables.py"))
    write(f"migrations/versions/{REV1}_create_tables.py", step("s204", f"migrations/versions/{REV1}_create_tables.py"))
    alembic("up_test", "upgrade head", test=True)
    steps("dt", [("orm_test", "-c '\\dt'"), ("orm_test", "-c 'SELECT * FROM alembic_version'"), "docker exec -i my-pg psql -U postgres -d orm_test < products.sql"])
    pyt("t23")
    alembic("dup", "upgrade head")
    alembic("stamp", "stamp head")
    alembic("stamp", "current")
    dump = lambda db: [l for l in subprocess.run(["docker", "exec", PG, "pg_dump", "-U", "postgres", "-s", "-d", db], capture_output=True, text=True, check=True).stdout.splitlines()
                       if l and not l.startswith(("--", "\\"))]
    RES["facts"]["same_schema"] = dump("orm_demo") == dump("orm_test")
    assert RES["facts"]["same_schema"]

    # ---- memo: made without a default, fine on an empty table, refused where orders exist ----
    bad = variant(end["tables.py"], ('mapped_column(Text, server_default="")', 'mapped_column(Text, default="")'))
    RES["code"]["bad/tables.py"] = bad
    put({**end, "tables.py": bad})
    f2 = f"migrations/versions/{REV2}_add_memo.py"
    alembic("rev2", 'revision --autogenerate -m "add memo"', REV2)
    RES["code"]["bad/add_memo.py"] = open(os.path.join(PROJ, f2)).read()
    # the code is ahead of the table
    srv = Server()
    steps("behind", ["curl -i localhost:8000/orders " + AUTH()], srv)
    srv.stop()
    alembic("notnull", "upgrade head", test=True)
    alembic("notnull", "upgrade head")
    alembic("notnull", "current")
    alembic("behind_rev", 'revision --autogenerate -m "add phone"')
    alembic("down", "downgrade -1", test=True)
    write("tables.py", end["tables.py"])
    write(f2, step("s204", f2))
    assert body(RES["code"]["bad/add_memo.py"]).replace("sa.Text(), nullable", "sa.Text(), server_default='', nullable") == body(step("s204", f2))
    alembic("up_both", "upgrade head", test=True)
    alembic("up_both", "upgrade head")
    steps("rows", [("orm_demo", "-c 'SELECT * FROM orders'")])
    alembic("history", "history")
    alembic("history", "current")
    alembic("history", "check")
    pyt("t24")
    srv = Server()
    steps("memo", ["curl -X POST localhost:8000/orders " + AUTH() + " " + J('{"productId": 1, "memo": "문 앞에 놓아 주세요"}'), "curl localhost:8000/orders " + AUTH()], srv)
    srv.stop()

    # ---- a new teammate: an empty database, one line ----
    new_db("orm_new")
    alembic("fresh", "upgrade head", dsn=DSN + "orm_new")
    steps("fresh_dt", [("orm_new", "-c '\\dt'")])

    # ---- renaming a column: the made file drops the old one ----
    quiet("orm_demo", "UPDATE orders SET memo = '경비실에 맡겨 주세요' WHERE id = 2")
    new_db("orm_copy", "orm_demo")
    new_db("orm_copy2", "orm_demo")
    write("tables.py", variant(end["tables.py"], ("    memo: Mapped", "    request: Mapped")))
    alembic("rename", 'revision --autogenerate -m "rename memo"', REV3)
    f3 = f"migrations/versions/{REV3}_rename_memo.py"
    made = open(os.path.join(PROJ, f3)).read()
    RES["code"]["bad/rename.py"] = made
    alembic("rename_lost", "upgrade head", dsn=DSN + "orm_copy")
    steps("rename_lost2", [("orm_copy", "-c 'SELECT * FROM orders'")])
    i, j = made.index("def upgrade"), made.index("def downgrade")
    good = made[:i] + """def upgrade() -> None:
    op.alter_column('orders', 'memo', new_column_name='request')


def downgrade() -> None:
    op.alter_column('orders', 'request', new_column_name='memo')
"""
    RES["code"]["good/rename.py"] = good
    write(f3, good)
    alembic("rename_ok", "upgrade head", dsn=DSN + "orm_copy2")
    alembic("rename_ok", "check", dsn=DSN + "orm_copy2")
    steps("rename_ok2", [("orm_copy2", "-c 'SELECT * FROM orders'")])
    # the file was deleted after it had been applied
    os.remove(os.path.join(PROJ, f3))
    write("tables.py", end["tables.py"])
    alembic("lost", "current", dsn=DSN + "orm_copy2")

    for db in ("orm_new", "orm_copy", "orm_copy2"):
        quiet("postgres", f"DROP DATABASE {db} WITH (FORCE)")
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


if __name__ == "__main__":
    main()
