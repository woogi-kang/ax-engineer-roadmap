"""Runs every command of 파이썬 백엔드 8강 (PostgreSQL에 저장하기) for real and saves the outputs to tools/out/res.json.

- The project is built in a scratch folder the way a student builds ~/cafe-api: `uv init --no-package cafe-api`,
  `uv add "fastapi[standard]"`, then 7강's main.py (tag s135). `uv add "psycopg[binary]"` and 8강's main.py (tag s136)
  come next. Paths in the outputs are rewritten to /Users/haneul (the home the other decks show).
- PostgreSQL: Docker Hub is closed here, so the `my-pg` container (postgres:18) cannot start. A local PostgreSQL 16 server
  listens on localhost:5432 with the same password (cafe1234) and database (shop_demo). Every psql line is run against it;
  the slides show the student's `docker exec ... psql` command. Each scene loads ../cafe.sql first, so the rows and the
  id numbers are always the same.
- The server is `uv run fastapi dev` on port 8000. Port 8000 and the database are shared with other decks, so run the
  whole script under the lock:   flock /tmp/cafe-8000.lock python3 tools/demo.py
- The cafe.sql download is served from a local copy on port 8000 (the site file does not exist before the merge); curl's
  progress table does not show the host, so the output is the same.
"""
import json, os, re, shutil, signal, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
UV = os.environ.get("UV", "/usr/local/bin/uv")
GIT_SRC = os.environ.get("CAFE_REPO", "/home/claude/w/cafe-api")
WORK = "/tmp/l136w"
PROJ = os.path.join(WORK, "cafe-api")
HOME_SHOW = "/Users/haneul"
ENV = {**os.environ, "NO_COLOR": "1", "PGPASSWORD": "cafe1234", "PSQL_PAGER": "cat", "PAGER": "cat", "COLUMNS": "120"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
PSQL = "psql -h localhost -U postgres -d shop_demo"
DOCKER_PSQL = "docker exec -it my-pg psql -U postgres -d shop_demo"
RES = {"versions": {}, "scenes": {}, "code": {}}


def show(t):
    """Paths as a student on a Mac sees them."""
    t = t.replace(PROJ, HOME_SHOW + "/cafe-api").replace(WORK, HOME_SHOW)
    t = t.replace(os.path.expanduser("~"), HOME_SHOW)
    return t


def git_show(ref):
    return subprocess.run(["git", "-C", GIT_SRC, "show", ref], capture_output=True, text=True, check=True).stdout


def sh(cmd, cwd=PROJ):
    """Runs cmd in a pseudo terminal (script), the way a student's terminal shows it."""
    r = subprocess.run(["script", "-qfec", cmd, "/dev/null"], cwd=cwd, env=ENV, capture_output=True)
    return show(r.stdout.decode().replace("\r\n", "\n").rstrip("\n"))


def psql(sql_or_flags, shown=None):
    """A psql line against the local server; shown is the docker exec line the student types."""
    out = sh(f"{PSQL} {sql_or_flags}")
    return {"cmd": shown or f"{DOCKER_PSQL} {sql_or_flags}", "out": out}


def load_sql():
    r = subprocess.run(f"{PSQL} -q -f {os.path.join(CH, 'cafe.sql')}", shell=True, env=ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def write_main(code):
    with open(os.path.join(PROJ, "main.py"), "w") as f:
        f.write(code)


def port_free():
    return subprocess.run("curl -s -o /dev/null localhost:8000/", shell=True).returncode == 7


class Server:
    """uv run fastapi dev in the project. new_lines() returns the log lines written since the last call."""
    def __init__(self, cmd="uv run fastapi dev", cwd=PROJ):
        assert port_free(), "port 8000 is busy"
        self.path = os.path.join(WORK, "srv.log")
        self.log = open(self.path, "w+")
        real = cmd.replace("uv ", UV + " ", 1) if cmd.startswith("uv ") else cmd
        self.p = subprocess.Popen(real, cwd=cwd, shell=True, env=ENV, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(80):
            time.sleep(0.25)
            if not port_free():
                break
        time.sleep(0.6)
        self.pos = 0
        self.first = self.new_lines(wait=0)

    def new_lines(self, wait=0.6):
        time.sleep(wait)
        self.log.flush()
        txt = open(self.path, encoding="utf-8", errors="replace").read()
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
    """Loads cafe.sql, writes main.py, starts the server, sends cmds. A cmd starting with 'psql:' runs psql instead."""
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
YUJA = '{"name": "유자차", "price": 5200}'


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    s135, s136 = git_show("s135:main.py"), git_show("s136:main.py")
    RES["code"] = {"s135": s135, "s136": s136, "cafe_sql": open(os.path.join(CH, "cafe.sql")).read()}

    # ---- project as 7강 left it ----
    subprocess.run([UV, "init", "--no-package", "cafe-api"], cwd=WORK, env=ENV, capture_output=True, check=True)
    subprocess.run([UV, "add", "fastapi[standard]"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    os.remove(os.path.join(PROJ, "main.py"))
    write_main(s135)
    RES["versions"] = {"uv": sh(f"{UV} --version"), "python": sh(f"{UV} run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "psql": sh("psql --version"), "server": sh(f"{PSQL} -tA -c 'SHOW server_version'")}
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"]["packages"] = {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|fastapi-cli|pydantic|starlette|uvicorn)\s+(\S+)", pk, re.M)}

    # ---- why: 7강's list server forgets everything when it reloads ----
    load_sql()
    srv = Server()
    rows = [{"start": srv.first}]
    for c in ["curl -i -X POST localhost:8000/menus " + J(YUJA),
              "curl -X POST localhost:8000/orders " + J('{"menuId": 5, "qty": 1}'),
              "curl localhost:8000/menus"]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    write_main(s135)            # saving main.py (same text) is enough for the reloader
    time.sleep(2.5)
    rows.append({"cmd": "(main.py 저장)", "out": "", "server": srv.new_lines()})
    for c in ["curl localhost:8000/menus", "curl localhost:8000/orders"]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    RES["scenes"]["why"] = rows

    # ---- setup: psycopg, cafe.sql download and load, the two tables ----
    RES["scenes"]["uv_add"] = [{"cmd": 'uv add "psycopg[binary]"', "out": sh(f'{UV} add "psycopg[binary]"')},
                               {"cmd": "cat pyproject.toml", "out": sh("cat pyproject.toml")}]
    pub = os.path.join(WORK, "pub")
    os.makedirs(os.path.join(pub, "136-fastapi-postgres"))
    shutil.copy(os.path.join(CH, "cafe.sql"), os.path.join(pub, "136-fastapi-postgres"))
    files = Server(f"python3 -m http.server 8000 --directory {pub}", pub)
    dl = sh("curl -O http://localhost:8000/136-fastapi-postgres/cafe.sql")
    files.stop()
    subprocess.run(f"{PSQL} -q -c 'DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS menus;'", shell=True, env=ENV, capture_output=True)
    first = sh(f"{PSQL} < cafe.sql")
    again = sh(f"{PSQL} < cafe.sql")
    RES["scenes"]["load"] = [
        {"cmd": "curl -O https://axroadmap.com/decks/136-fastapi-postgres/cafe.sql", "out": dl},
        {"cmd": "ls", "out": sh("ls")},
        {"cmd": "docker exec -i my-pg psql -U postgres -d shop_demo < cafe.sql", "out": first},
        {"cmd": "docker exec -i my-pg psql -U postgres -d shop_demo < cafe.sql", "out": again, "note": "second run"},
        psql('-c "SELECT * FROM menus"'),
        psql('-c "\\d orders"'),
        psql("-c 'SELECT id, sold_out AS soldOut FROM menus WHERE id = 2'"),
        psql("-c 'SELECT id, sold_out AS \"soldOut\" FROM menus WHERE id = 2'"),
    ]

    # ---- the finished 8강 server ----
    scene("final", s136, [
        "curl localhost:8000/menus",
        "curl localhost:8000/menus/2",
        "curl -i localhost:8000/menus/9",
        'curl "localhost:8000/menus?maxPrice=5000"',
        "curl -i -X POST localhost:8000/menus " + J(YUJA),
        "curl -X PUT localhost:8000/menus/5 " + J('{"name": "유자차", "price": 5500}'),
        "curl -i -X PUT localhost:8000/menus/9 " + J('{"name": "유자차", "price": 5500}'),
        "curl -i -X DELETE localhost:8000/menus/5",
        "curl -i -X DELETE localhost:8000/menus/5",
        "curl -X POST localhost:8000/orders " + J('{"menuId": 1, "qty": 2}'),
        "curl -i -X DELETE localhost:8000/menus/1",
        "curl localhost:8000/orders",
    ])

    # yield vs return: the with block closes the connection as soon as get_conn returns
    scene("return", variant(s136, ("        yield conn", "        return conn")), ["curl -i localhost:8000/menus"])

    # sold_out AS soldOut without the double quotes
    scene("noquote", variant(s136, ("""MENU_COLS = 'id, name, price, sold_out AS "soldOut"'""", "MENU_COLS = 'id, name, price, sold_out AS soldOut'")),
          ["curl -i localhost:8000/menus"])
    RES["scenes"]["noquote_psql"] = [psql("-c 'SELECT id, name, price, sold_out AS soldOut FROM menus WHERE id = 1'")]

    # values pasted with an f-string versus %s
    fstr = variant(s136, ('    INSERT INTO menus (name, price, sold_out) VALUES (%s, %s, %s)',
                          "    INSERT INTO menus (name, price, sold_out) VALUES ('{body.name}', {body.price}, {body.soldOut})"),
                   ("    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()", "    return conn.execute(sql).fetchone()"))
    RES["code"]["fstring"] = fstr
    QUOTE = '{"name": "유자\\u0027차", "price": 5200}'
    scene("fstring", fstr, ["curl -i -X POST localhost:8000/menus " + J(YUJA), "curl -i -X POST localhost:8000/menus " + J(QUOTE)])
    scene("percent", s136, ["curl -i -X POST localhost:8000/menus " + J(QUOTE), "psql:-c 'SELECT * FROM menus WHERE id = 5'"])

    # one request = one with block = one transaction: an error after the INSERT leaves no row
    txc = variant(s136, ("    return conn.execute(sql, (order.menuId, order.qty)).fetchone()",
                         "    new = conn.execute(sql, (order.menuId, order.qty)).fetchone()\n    print(\"주문 들어옴:\", new[\"menu_id\"])\n    return new"))
    RES["code"]["tx"] = txc
    scene("tx", txc, ["curl -i -X POST localhost:8000/orders " + J('{"menuId": 1, "qty": 2}'), "psql:-c 'SELECT * FROM orders'"])
    scene("tx_fixed", s136, ["curl -X POST localhost:8000/orders " + J('{"menuId": 1, "qty": 2}'), "psql:-c 'SELECT * FROM orders'"], fresh=False)

    # deleting a menu that has an order, before try/except
    nofk = variant(s136, ("""    try:
        row = conn.execute(sql, (menu_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=400, detail="주문이 있는 메뉴는 지울 수 없어요. 품절로 바꿔 주세요"
        )
""", "    row = conn.execute(sql, (menu_id,)).fetchone()\n"))
    RES["code"]["nofk"] = nofk
    scene("fk500", nofk, ["curl -X POST localhost:8000/menus " + J(YUJA), "curl -i -X DELETE localhost:8000/menus/5", "curl -i -X DELETE localhost:8000/menus/5",
                          "curl -X POST localhost:8000/orders " + J('{"menuId": 1, "qty": 2}'), "curl -i -X DELETE localhost:8000/menus/1"])
    scene("fk400", s136, ["curl -X POST localhost:8000/orders " + J('{"menuId": 1, "qty": 2}'), "curl -i -X DELETE localhost:8000/menus/1",
                          "curl -X PUT localhost:8000/menus/1 " + J('{"name": "아메리카노", "price": 4500, "soldOut": true}')])

    # errors and traps
    scene("e_port", variant(s136, ("port=5432", "port=5433")), ["curl -i localhost:8000/menus"])
    scene("e_pw", variant(s136, ("password=cafe1234", "password=cafe")), ["curl -i localhost:8000/menus"])
    drop = lambda: subprocess.run(f"{PSQL} -q -c 'DROP TABLE orders; DROP TABLE menus;'", shell=True, env=ENV, capture_output=True, check=True)
    scene("e_table", s136, ["curl -i localhost:8000/menus", "psql:-c '\\dt'"], extra=drop)

    # real situations: the data outlives the server
    load_sql()
    write_main(s136)
    srv = Server()
    rows = [{"start": srv.first}]
    for c in ["curl -X POST localhost:8000/menus " + J(YUJA), "curl -X POST localhost:8000/orders " + J('{"menuId": 5, "qty": 1}')]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    srv = Server()
    rows.append({"start": srv.first})
    for c in ["curl localhost:8000/menus", "curl localhost:8000/orders"]:
        rows.append({"cmd": c, "out": sh(c), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    rows.append(psql('-c "SELECT * FROM menus"'))
    rows.append(psql('-c "SELECT * FROM orders"'))
    RES["scenes"]["restart"] = rows

    # 2강's curl lines, sent to our server unchanged
    scene("lesson2", s136, [
        "curl localhost:8000/menus/2",
        "curl -i localhost:8000/menus/9",
        'curl -i "localhost:8000/menus?maxPrice=abc"',
        "curl -i -X POST localhost:8000/orders " + J('{"menuId": 1, "qty": 2}'),
        "curl -i -X POST localhost:8000/orders " + J('{"menuId": 2, "qty": 1}'),
        "curl -i -X POST localhost:8000/orders " + J('{"menuId": 9, "qty": 2}'),
        "curl -i -X POST localhost:8000/orders -d '{\"menuId\": 1, \"qty\": 2}'",
    ])

    load_sql()  # leave the shared database as cafe.sql makes it
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", RES["versions"])


main()
