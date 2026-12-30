"""Runs every command of FastAPI 8강 (PostgreSQL에 저장하기) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 7강 (s135 of 131's shop-api-steps, uv.lock too).
  `uv add "psycopg[binary]"` and 8강's main.py (s136) come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234, database shop_demo).
  psql lines really run as `docker exec -it <container> psql ...`; the container's name is written as my-pg.
  Each scene loads ../shop.sql first (it DROPS the tables products and orders), so the rows and the ids are always the same.
- The server is `uv run fastapi dev` in a pseudo terminal: fastapi-cli prints its level bar (▕) only on a terminal and falls
  back to "INFO:     ..." when its output is a file. curl and psql get a pseudo terminal too.
- With API_PORT or PG_PORT set, those ports are used for real and written as 8000 and 5432.
- The shop.sql download is served from a local copy (curl's progress table does not show the host).
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), UV, UV_PYTHON, SHOP_REPO (a repo made by make_repo.sh)
"""
import fcntl, json, os, pty, re, select, shutil, signal, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l136-"))
PROJ = os.path.join(WORK, "shop-api")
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
PSQL = f"docker exec -i {PG} psql -U postgres -d shop_demo"
DOCKER_PSQL = "docker exec -it my-pg psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}}


def show(t):
    """Paths as a student on a Mac sees them."""
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = t.replace(os.path.expanduser("~"), HOME_SHOW)
    t = t.replace(f"docker exec -it {PG} ", "docker exec -it my-pg ")
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'])" + PG_PORT + r"\b", "5432", t))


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


def sh(cmd, cwd=PROJ):
    """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
    return show(run_tty(real(cmd), cwd).decode().replace("\r\n", "\n").rstrip("\n"))


def psql(sql_or_flags, shown=None):
    """A psql line in the container, on a terminal (-it) as the student types it."""
    out = sh(f"{PSQL.replace(' -i ', ' -it ')} {sql_or_flags}")
    return {"cmd": shown or f"{DOCKER_PSQL} {sql_or_flags}", "out": out}


def load_sql():
    r = subprocess.run(f"{PSQL} -q < '{os.path.join(CH, 'shop.sql')}'", shell=True, env=ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def write_main(code):
    with open(os.path.join(PROJ, "main.py"), "w") as f:
        f.write(real(code))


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


def scene(name, code, cmds, fresh=True, extra=None):
    """Loads shop.sql, writes main.py, starts the server, sends cmds. A cmd starting with 'psql:' runs psql instead."""
    if fresh:
        load_sql()
    if extra:
        extra()
    write_main(code)
    srv = Server()
    rows = [{"start": srv.first}]
    for c in cmds:
        if c.startswith("psql:"):
            r = psql(c[5:])
            rows.append({**r, "server": []})
        else:
            o = sh(c)
            rows.append({"cmd": c, "out": o, "server": srv.new_lines()})
        print(name, "|", rows[-1]["cmd"][:70], "->", rows[-1]["out"][:70].replace("\n", " / "))
    rows.append({"stopped": srv.stop()})
    RES["scenes"][name] = rows
    return rows


def variant(base, *pairs):
    s = base
    for a, b in pairs:
        assert a in s, a
        s = s.replace(a, b, 1)
    return s


J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
ERASER = '{"name": "지우개", "price": 5200}'


def main():
    s135, s136 = git_show("s135:main.py"), git_show("s136:main.py")
    RES["code"] = {"s135": s135, "s136": s136, "shop_sql": open(os.path.join(CH, "shop.sql")).read()}

    # ---- project as 7강 left it ----
    os.makedirs(PROJ)
    for f in ("pyproject.toml", "uv.lock"):
        open(os.path.join(PROJ, f), "w").write(git_show("s135:" + f))
    open(os.path.join(PROJ, "README.md"), "w").close()
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    write_main(s135)
    RES["versions"] = {"uv": sh(f"{UV} --version"), "python": sh(f"{UV} run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "psql": sh(f"docker exec {PG} psql --version"), "server": sh(f"{PSQL} -tA -c 'SHOW server_version'")}
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"]["packages"] = {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|fastapi-cli|pydantic|starlette|uvicorn)\s+(\S+)", pk, re.M)}

    # ---- why: 7강's list server forgets everything when it reloads ----
    load_sql()
    srv = Server()
    rows = [{"start": srv.first}]
    for c in ["curl -i -X POST localhost:8000/products " + J(ERASER),
              "curl -X POST localhost:8000/orders " + J('{"productId": 5, "qty": 1}'),
              "curl localhost:8000/products"]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    write_main(s135)            # saving main.py (same text) is enough for the reloader
    time.sleep(4)
    srv.started(2)
    rows.append({"cmd": "(main.py 저장)", "out": "", "server": srv.new_lines()})
    for c in ["curl localhost:8000/products", "curl localhost:8000/orders"]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    RES["scenes"]["why"] = rows

    # ---- setup: psycopg, shop.sql download and load, the two tables ----
    RES["scenes"]["uv_add"] = [{"cmd": 'uv add "psycopg[binary]"', "out": sh(f'{UV} add "psycopg[binary]"')},
                               {"cmd": "cat pyproject.toml", "out": sh("cat pyproject.toml")}]
    pub = os.path.join(WORK, "pub")
    os.makedirs(os.path.join(pub, "136-fastapi-postgres"))
    shutil.copy(os.path.join(CH, "shop.sql"), os.path.join(pub, "136-fastapi-postgres"))
    files = Server(f"python3 -m http.server {API_PORT} --directory {pub}", pub)
    dl = sh("curl -O http://localhost:8000/136-fastapi-postgres/shop.sql")
    files.stop()
    subprocess.run(f"{PSQL} -q -c 'DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS products;'", shell=True, env=ENV, capture_output=True)
    first = sh(f"{PSQL} < shop.sql")
    again = sh(f"{PSQL} < shop.sql")
    RES["scenes"]["load"] = [
        {"cmd": "curl -O https://axroadmap.com/decks/136-fastapi-postgres/shop.sql", "out": dl},
        {"cmd": "ls", "out": sh("ls")},
        {"cmd": "docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql", "out": first},
        {"cmd": "docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql", "out": again, "note": "second run"},
        psql('-c "SELECT * FROM products"'),
        psql('-c "\\d orders"'),
        psql("-c 'SELECT id, sold_out AS soldOut FROM products WHERE id = 2'"),
        psql("-c 'SELECT id, sold_out AS \"soldOut\" FROM products WHERE id = 2'"),
    ]

    # ---- the finished 8강 server ----
    scene("final", s136, [
        "curl localhost:8000/products",
        "curl localhost:8000/products/2",
        "curl -i localhost:8000/products/9",
        'curl "localhost:8000/products?maxPrice=5000"',
        "curl -i -X POST localhost:8000/products " + J(ERASER),
        "curl -X PUT localhost:8000/products/5 " + J('{"name": "지우개", "price": 5500}'),
        "curl -i -X PUT localhost:8000/products/9 " + J('{"name": "지우개", "price": 5500}'),
        "curl -i -X DELETE localhost:8000/products/5",
        "curl -i -X DELETE localhost:8000/products/5",
        "curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        "curl -i -X DELETE localhost:8000/products/1",
        "curl localhost:8000/orders",
    ])

    # yield vs return: the with block closes the connection as soon as get_conn returns
    scene("return", variant(s136, ("        yield conn", "        return conn")), ["curl -i localhost:8000/products"])

    # sold_out AS soldOut without the double quotes
    scene("noquote", variant(s136, ("""PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'""", "PRODUCT_COLS = 'id, name, price, sold_out AS soldOut'")),
          ["curl -i localhost:8000/products"])
    RES["scenes"]["noquote_psql"] = [psql("-c 'SELECT id, name, price, sold_out AS soldOut FROM products WHERE id = 1'")]

    # values pasted with an f-string versus %s
    fstr = variant(s136, ('    INSERT INTO products (name, price, sold_out) VALUES (%s, %s, %s)',
                          "    INSERT INTO products (name, price, sold_out) VALUES ('{body.name}', {body.price}, {body.soldOut})"),
                   ("    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()", "    return conn.execute(sql).fetchone()"))
    RES["code"]["fstring"] = fstr
    QUOTE = '{"name": "유자\\u0027차", "price": 5200}'
    scene("fstring", fstr, ["curl -i -X POST localhost:8000/products " + J(ERASER), "curl -i -X POST localhost:8000/products " + J(QUOTE)])
    scene("percent", s136, ["curl -i -X POST localhost:8000/products " + J(QUOTE), "psql:-c 'SELECT * FROM products WHERE id = 5'"])

    # one request = one with block = one transaction: an error after the INSERT leaves no row
    txc = variant(s136, ("    return conn.execute(sql, (order.productId, order.qty)).fetchone()",
                         "    new = conn.execute(sql, (order.productId, order.qty)).fetchone()\n    print(\"주문 들어옴:\", new[\"product_id\"])\n    return new"))
    RES["code"]["tx"] = txc
    scene("tx", txc, ["curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'), "psql:-c 'SELECT * FROM orders'"])
    scene("tx_fixed", s136, ["curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'), "psql:-c 'SELECT * FROM orders'"], fresh=False)

    # deleting a product that has an order, before try/except
    nofk = variant(s136, ("""    try:
        row = conn.execute(sql, (product_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=400, detail="주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"
        )
""", "    row = conn.execute(sql, (product_id,)).fetchone()\n"))
    RES["code"]["nofk"] = nofk
    scene("fk500", nofk, ["curl -X POST localhost:8000/products " + J(ERASER), "curl -i -X DELETE localhost:8000/products/5", "curl -i -X DELETE localhost:8000/products/5",
                          "curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'), "curl -i -X DELETE localhost:8000/products/1"])
    scene("fk400", s136, ["curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'), "curl -i -X DELETE localhost:8000/products/1",
                          "curl -X PUT localhost:8000/products/1 " + J('{"name": "스프링노트", "price": 4500, "soldOut": true}')])

    # errors and traps
    scene("e_port", variant(s136, ("port=5432", "port=5433")), ["curl -i localhost:8000/products"])
    scene("e_pw", variant(s136, ("password=cafe1234", "password=shop")), ["curl -i localhost:8000/products"])
    drop = lambda: subprocess.run(f"{PSQL} -q -c 'DROP TABLE orders; DROP TABLE products;'", shell=True, env=ENV, capture_output=True, check=True)
    scene("e_table", s136, ["curl -i localhost:8000/products", "psql:-c '\\dt'"], extra=drop)

    # real situations: the data outlives the server
    load_sql()
    write_main(s136)
    srv = Server()
    rows = [{"start": srv.first}]
    for c in ["curl -X POST localhost:8000/products " + J(ERASER), "curl -X POST localhost:8000/orders " + J('{"productId": 5, "qty": 1}')]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    srv = Server()
    rows.append({"start": srv.first})
    for c in ["curl localhost:8000/products", "curl localhost:8000/orders"]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    rows.append(psql('-c "SELECT * FROM products"'))
    rows.append(psql('-c "SELECT * FROM orders"'))
    RES["scenes"]["restart"] = rows

    # 2강's curl lines, sent to our server unchanged
    scene("lesson2", s136, [
        "curl localhost:8000/products/2",
        "curl -i localhost:8000/products/9",
        'curl -i "localhost:8000/products?maxPrice=abc"',
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 2, "qty": 1}'),
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 9, "qty": 2}'),
        "curl -i -X POST localhost:8000/orders -d '{\"productId\": 1, \"qty\": 2}'",
    ])

    load_sql()  # leave the database as shop.sql makes it
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
