"""Runs every command of FastAPI 13강 (로그인과 권한) for real and saves the outputs to tools/out/res.json.

- The project starts in a scratch folder as ~/shop-api stands at the end of 12강 (s190 of 131's shop-api-steps, uv.lock too).
  The new shop.sql, `uv add "pwdlib[argon2]" pyjwt` and 13강's files (s191) come next. Paths are rewritten to /Users/haneul.
- PostgreSQL is a running postgres:18 container (PG_CONTAINER, PG_PORT; user postgres, password cafe1234) with the databases
  shop_demo and shop_test. Each scene loads a shop.sql first (it DROPS the tables), so the rows and the ids are always the same.
- The server is `uv run fastapi dev` in a pseudo terminal, as in 8강's demo.py. curl, psql and pytest get a pseudo terminal too.
- With API_PORT or PG_PORT set, those ports are used for real and written as 8000 and 5432.
- The server's SECRET_KEY is made on every run and lives only in this process's environment, never in a file. The key the lesson
  shows from `openssl rand -hex 32` is a sample of that command, and no server here uses it.
- The expired token and the changed token are made here with the run's own key (the notes say so).
Usage: python3 tools/demo.py
  env: API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), UV, UV_PYTHON, SHOP_REPO (a repo made by make_repo.sh),
       NODE_PATH (site/node_modules, for the /docs pictures)
"""
import base64, fcntl, http.client, json, os, pty, re, select, shutil, signal, statistics, struct, subprocess, tempfile, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
UV = os.environ.get("UV") or shutil.which("uv")
API_PORT = os.environ.get("API_PORT", "8000")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG = os.environ.get("PG_CONTAINER", "my-pg")
WORK = os.path.realpath(tempfile.mkdtemp(prefix="l191-"))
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
RES = {"versions": {}, "scenes": {}, "code": {}, "facts": {}}


def show(t):
    """Paths as a student on a Mac sees them. uv redraws its progress line, so only the last drawing of a line is kept."""
    t = "\n".join(re.split(r"\r\x1b\[2K", l)[-1].rstrip() for l in t.split("\n"))
    t = t.replace(PROJ, HOME_SHOW + "/shop-api").replace(WORK, HOME_SHOW)
    t = re.sub(r'(File ")/\S+?(/cpython-3)', r"\1" + HOME_SHOW + r"/.local/share/uv/python\2", t)
    t = re.sub(r"/(?:private|Users|home|var|opt)/[^\s\"]*?/(cpython-3)", HOME_SHOW + r"/.local/share/uv/python/\1", t)
    t = t.replace(UV, "uv").replace(os.path.expanduser("~"), HOME_SHOW)
    t = t.replace(f"docker exec -it {PG} ", "docker exec -it my-pg ")
    return re.sub(rf"(?<=[:\s]){API_PORT}\b", "8000", re.sub(rf"(?<=[\s'=])" + PG_PORT + r"\b", "5432", t))


def real(t):
    """The ports this run uses, in a command or a file the lesson writes with 8000 and 5432."""
    return t.replace("localhost:8000", "localhost:" + API_PORT).replace("port=5432", "port=" + PG_PORT)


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


def git_show(ref):
    return subprocess.run(["git", "-C", GIT_SRC, "show", ref], capture_output=True, text=True, check=True).stdout


def sh(cmd, cwd=PROJ, cols=200):
    """Runs cmd in a pseudo terminal, the way a student's terminal shows it."""
    return show(run_tty(real(cmd), cwd, cols).decode().replace("\r\n", "\n").rstrip("\n"))


def psql(sql_or_flags, shown=None):
    """A psql line in the container, on a terminal (-it) as the student types it."""
    out = sh(f"{PSQL.replace(' -i ', ' -it ')} {sql_or_flags}")
    return {"cmd": shown or f"{DOCKER_PSQL} {sql_or_flags}", "out": out}


def load_sql(ref="s191", dbs=("shop_demo", "shop_test")):
    for db in dbs:
        r = subprocess.run(f"docker exec -i {PG} psql -U postgres -d {db} -q", shell=True, env=ENV, capture_output=True, text=True,
                           input=("DROP TABLE IF EXISTS orders, users CASCADE;" if ref == "s190" else "") + git_show(ref + ":shop.sql"))
        assert r.returncode == 0, r.stderr


CODE_FILES = ("auth.py", "db.py", "main.py", "products.py", "models.py", "orders.py", "settings.py")
TEST_FILES = ("conftest.py", "test_products.py", "test_orders.py")


def write(name, text):
    with open(os.path.join(PROJ, name), "w") as f:
        f.write(text)


def put(ref, names):
    """Writes files of one step into the project; a file the step does not have is removed."""
    for n in names:
        r = subprocess.run(["git", "-C", GIT_SRC, "show", f"{ref}:{n}"], capture_output=True, text=True)
        if r.returncode == 0:
            write(n, r.stdout)
        elif os.path.exists(os.path.join(PROJ, n)):
            os.remove(os.path.join(PROJ, n))


def write_env(extra=""):
    """The project's .env. extra is a line the lesson adds. The key of the run is never written here (see ENV["SECRET_KEY"])."""
    dsn = real('DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"')
    write(".env", dsn + "\n" + extra + "ALLOW_ORIGIN=http://localhost:5173\n")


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
    """Runs cmds one by one; with srv the server's new log lines go next to each. 'psql:' runs psql in the container."""
    rows = []
    for c in cmds:
        if c.startswith("psql:"):
            r = {**psql(c[5:]), "server": []}
        else:
            r = {"cmd": c, "out": sh(c), "server": srv.new_lines() if srv else []}
        rows.append(r)
        print(name, "|", r["cmd"][:80], "->", r["out"][:80].replace("\n", " / "), flush=True)
    RES["scenes"][name] = rows
    return rows


def variant(base, *pairs):
    s = base
    for a, b in pairs:
        assert a in s, a
        s = s.replace(a, b, 1)
    return s


J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
PW = "shop-pass-1"
SIGNUP = lambda n: "curl -i -X POST localhost:8000/users " + J('{"name": "' + n + '", "password": "' + PW + '"}')
LOGIN = lambda n, p=PW: f'curl -i -X POST localhost:8000/token -d "username={n}" -d "password={p}"'
AUTH = lambda v="TOKEN": f'-H "Authorization: Bearer ${v}"'


def token_of(rows, i):
    return re.search(r'"access_token":"([^"]+)"', rows[i]["out"]).group(1)


def b64(d):
    return base64.urlsafe_b64encode(json.dumps(d, separators=(",", ":")).encode()).rstrip(b"=").decode()


def unb64(t):
    return json.loads(base64.urlsafe_b64decode(t + "=" * (-len(t) % 4)))


def login_ms(name, n=15):
    """Median time of n wrong logins with this name, in milliseconds."""
    out = []
    for _ in range(n):
        c = http.client.HTTPConnection("localhost", int(API_PORT))
        t = time.perf_counter()
        c.request("POST", "/token", f"username={name}&password=wrong-pass", {"Content-Type": "application/x-www-form-urlencoded"})
        assert c.getresponse().status == 401
        out.append((time.perf_counter() - t) * 1000)
        c.close()
    return round(statistics.median(out), 1)


def main():
    global PROJ
    os.makedirs(PROJ)
    put("s190", CODE_FILES + TEST_FILES + ("pyproject.toml", "uv.lock", ".python-version", ".gitignore", ".env.example", "shop.sql"))
    write("README.md", "")
    write_env()
    subprocess.run([UV, "sync"], cwd=PROJ, env=ENV, capture_output=True, check=True)
    for f in CODE_FILES + TEST_FILES + ("test_auth.py", "shop.sql", ".env.example"):
        RES["code"]["s191/" + f] = git_show("s191:" + f)
        if f not in ("auth.py", "test_auth.py"):
            RES["code"]["s190/" + f] = git_show("s190:" + f)
    auth = RES["code"]["s191/auth.py"]

    # ---- why: 12강's server lets anyone in ----
    load_sql("s190")
    srv = Server()
    steps("open", ["curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
                   "curl -i -X DELETE localhost:8000/products/4",
                   "curl -X PUT localhost:8000/products/1 " + J('{"name": "스프링노트", "price": 100}'),
                   "curl localhost:8000/products", "curl localhost:8000/orders"], srv)
    srv.stop()

    # ---- the new tables, the two packages, the key ----
    load_sql("s190")
    pub = os.path.join(WORK, "pub")
    os.makedirs(os.path.join(pub, "191-fastapi-auth"))
    shutil.copy(os.path.join(CH, "shop.sql"), os.path.join(pub, "191-fastapi-auth"))
    shutil.copy(os.path.join(CH, "test_auth.py"), os.path.join(pub, "191-fastapi-auth"))
    files = Server(f"python3 -m http.server {API_PORT} --directory {pub}", pub)
    dl = sh("curl -O http://localhost:8000/191-fastapi-auth/shop.sql")
    files.stop()
    RES["scenes"]["load"] = [{"cmd": "curl -O https://axroadmap.com/decks/191-fastapi-auth/shop.sql", "out": dl}]
    for db in ("shop_demo", "shop_test"):
        RES["scenes"]["load"].append({"cmd": f"docker exec -i my-pg psql -U postgres -d {db} < shop.sql", "out": sh(f"docker exec -i {PG} psql -U postgres -d {db} < shop.sql")})
    # 12강's code on the new tables: orders.user_id must not be empty
    srv = Server()
    steps("old_code", ["curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}')], srv)
    srv.stop()
    RES["scenes"]["uv_add"] = [{"cmd": 'uv add "pwdlib[argon2]" pyjwt', "out": sh(f'{UV} add "pwdlib[argon2]" pyjwt')}]
    RES["scenes"]["secret"] = [{"cmd": "openssl rand -hex 32", "out": sh("openssl rand -hex 32")}]
    pk = subprocess.run([UV, "pip", "list"], cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
    RES["versions"] = {"uv": sh(f"{UV} --version"), "python": sh(f"{UV} run python --version"), "curl": sh("curl --version").splitlines()[0],
                       "openssl": sh("openssl version"), "server": sh(f"{PSQL} -tA -c 'SHOW server_version'"),
                       "packages": {m.group(1): m.group(2) for m in re.finditer(r"^(fastapi|fastapi-cli|pydantic|pydantic-settings|starlette|uvicorn|psycopg|pwdlib|argon2-cffi|pyjwt|pytest|python-multipart)\s+(\S+)", pk, re.M)}}

    # ---- no SECRET_KEY, a short one ----
    put("s191", CODE_FILES)
    write_env()
    RES["scenes"]["e_key"] = [{"cmd": "uv run fastapi dev", "out": sh(f"{UV} run fastapi dev --port {API_PORT}")}]
    write_env("SECRET_KEY=cafe1234\n")
    RES["scenes"]["e_short"] = [{"cmd": "uv run fastapi dev", "out": sh(f"{UV} run fastapi dev --port {API_PORT}")}]
    write_env()
    ENV["SECRET_KEY"] = os.urandom(32).hex()   # only in this process, never in a file

    # ---- the password stored as it is ----
    write("auth.py", variant(auth, ("password_hash.hash(body.password)", "body.password")))
    load_sql()
    srv = Server()
    steps("plain", [SIGNUP("haneul"), SIGNUP("bada"), "psql:-c 'SELECT id, name, password_hash FROM users'"], srv)
    srv.stop()

    # ---- a hash made twice ----
    RES["code"]["try_hash"] = """from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()
first = password_hash.hash("shop-pass-1")
second = password_hash.hash("shop-pass-1")
print(first)
print(second)
print(first == second)
print(password_hash.verify("shop-pass-1", first))
print(password_hash.verify("shop-pass-2", first))
"""
    write("try_hash.py", RES["code"]["try_hash"])
    steps("hash", [f"{UV} run try_hash.py"])
    RES["scenes"]["hash"][0]["cmd"] = "uv run try_hash.py"

    # ---- the finished server ----
    write("auth.py", auth)
    load_sql()
    srv = Server()
    steps("signup", [SIGNUP("haneul"), SIGNUP("bada"), "psql:-c 'SELECT id, name, password_hash, is_admin FROM users'", SIGNUP("haneul"),
                     "curl -i -X POST localhost:8000/users " + J('{"name": "sora", "password": "short"}'),
                     "curl -i -X POST localhost:8000/users " + J('{"name": "sora", "password": "' + "a" * 129 + '"}')], srv)
    r = steps("login", [LOGIN("haneul"), LOGIN("haneul", "shop-pass-2"), LOGIN("nobody"),
                        "curl -i -X POST localhost:8000/token " + J('{"username": "haneul", "password": "' + PW + '"}')], srv)
    tok = token_of(r, 0)
    ENV["TOKEN"] = tok
    RES["code"]["try_token"] = f"""import jwt

token = "{tok}"
print(jwt.decode(token, options={{"verify_signature": False}}))
"""
    write("try_token.py", RES["code"]["try_token"])
    steps("peek", [f"{UV} run try_token.py"])
    RES["scenes"]["peek"][0]["cmd"] = "uv run try_token.py"
    h_, p_, s_ = tok.split(".")
    pay = unb64(p_)
    fake = ".".join([h_, b64({**pay, "sub": "2"}), s_])
    old = json.loads(subprocess.run([UV, "run", "python", "-c", f"import jwt, json, os; print(json.dumps(jwt.encode({{'sub': '1', 'exp': {int(time.time()) - 60}}}, os.environ['SECRET_KEY'], algorithm='HS256')))"],
                                    cwd=PROJ, env=ENV, capture_output=True, text=True, check=True).stdout)
    RES["facts"]["token"] = {"token": tok, "header": unb64(h_), "payload": pay, "fake": fake, "fake_payload": unb64(fake.split(".")[1]), "old": old, "old_payload": unb64(old.split(".")[1])}
    ENV["FAKE"], ENV["OLD"] = fake, old
    ENV["NOEXP"] = subprocess.run([UV, "run", "python", "-c", "import jwt, os; print(jwt.encode({'sub': '1'}, os.environ['SECRET_KEY'], algorithm='HS256'))"],
                                  cwd=PROJ, env=ENV, capture_output=True, text=True, check=True).stdout.strip()
    steps("me", ["curl -i localhost:8000/users/me", "curl -i localhost:8000/users/me " + AUTH(), "curl -i localhost:8000/users/me " + AUTH("FAKE"),
                 "curl -i localhost:8000/users/me " + AUTH("OLD"), 'curl -i localhost:8000/users/me -H "Authorization: $TOKEN"',
                 "curl -i localhost:8000/users/me " + AUTH("NOEXP")], srv)

    # the admin: signing up cannot make one, psql does, and the token stays the same
    steps("admin1", ["curl -i -X DELETE localhost:8000/products/4", "curl -i -X DELETE localhost:8000/products/4 " + AUTH(),
                     "curl -X POST localhost:8000/users " + J('{"name": "boss", "password": "' + PW + '", "isAdmin": true}')], srv)
    r = steps("admin2", [LOGIN("boss")], srv)
    ENV["BOSS"] = token_of(r, 0)
    steps("admin3", ["curl -i -X DELETE localhost:8000/products/4 " + AUTH("BOSS"),
                     "psql:-c \"UPDATE users SET is_admin = true WHERE name = 'boss'\"",
                     "curl -i -X DELETE localhost:8000/products/4 " + AUTH("BOSS"), "curl localhost:8000/products"], srv)

    # my orders only; a userId in the body is ignored
    r = steps("login2", [LOGIN("bada")], srv)
    ENV["BADA"] = token_of(r, 0)
    steps("orders", ["curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
                     "curl -X POST localhost:8000/orders " + AUTH() + " " + J('{"productId": 1, "qty": 2}'),
                     "curl -X POST localhost:8000/orders " + AUTH("BADA") + " " + J('{"productId": 3, "qty": 1, "userId": 1}'),
                     "curl localhost:8000/orders " + AUTH(), "curl localhost:8000/orders " + AUTH("BADA"), "curl localhost:8000/orders " + AUTH("BOSS"),
                     "psql:-c 'SELECT * FROM orders'"], srv)

    # what this server does not stop: a hundred guesses in a row
    steps("brute", ["for i in $(seq 1 100); do curl -s -o /dev/null -w \"%{http_code}\\n\" localhost:8000/token -d \"username=haneul\" -d \"password=guess-$i\"; done | sort | uniq -c",
                    LOGIN("haneul")], srv)
    RES["facts"]["ms_dummy"] = {"known": login_ms("haneul"), "unknown": login_ms("nobody")}
    shots = os.path.join(HERE, "out")
    subprocess.run(["node", os.path.join(HERE, "docs_shot.js"), API_PORT, shots], check=True, env={**os.environ})
    srv.stop()
    nod = variant(auth, ("""    saved = DUMMY_HASH if row is None else row["password_hash"]
    ok = password_hash.verify(form.password, saved)
    if row is None or not ok:""", """    if row is None or not password_hash.verify(form.password, row["password_hash"]):"""))
    RES["code"]["nodummy"] = nod
    write("auth.py", nod)
    srv = Server()
    RES["facts"]["ms_plain"] = {"known": login_ms("haneul"), "unknown": login_ms("nobody")}
    srv.stop()
    write("auth.py", auth)
    print("login ms", RES["facts"]["ms_dummy"], RES["facts"]["ms_plain"])

    # ---- 12강's tests against the new code, then fixed, then the nine new ones ----
    def pyt(name, args=""):
        c = f"uv run pytest{args}"
        RES["scenes"][name] = [{"cmd": c, "out": sh(c.replace("uv ", UV + " ", 1), cols=100)}]
        print(name, "|", RES["scenes"][name][0]["out"].splitlines()[-1])
    load_sql()
    pyt("t_broken")
    put("s191", TEST_FILES)
    pyt("t_fixed")
    put("s191", ("test_auth.py",))
    pyt("t_all")
    pyt("t_auth", " test_auth.py -v")
    products = RES["code"]["s191/products.py"]
    write("products.py", variant(products, ('@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_admin)])', '@router.delete("/{product_id}", status_code=204)')))
    pyt("t_hole")
    write("products.py", products)
    load_sql("s190", ("shop_test",))
    pyt("t_oldsql")

    load_sql()
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved", RES["versions"])


main()
