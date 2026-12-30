"""Follows the README's 실습 with nothing but the README's own code, from 9강's end code (s137) to 11강's (s189), then step 8 on top.

Whole files are written as printed. Classes and functions the README says to cut and paste are moved from main.py by this script,
and the before/after tables are applied to them. One `uv run fastapi dev` runs from step 1 to step 6, and the three curl lines of step 1
must answer the README's printed output after every step.
Usage: python3 tools/replay.py   env: UV, API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg)
"""
import json, os, re, shutil, signal, subprocess, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
STEPS = os.path.join(CH, "..", "131-fastapi-first", "tools", "shop-api-steps")
UV = os.environ.get("UV") or shutil.which("uv")
API, PG_PORT, PG = os.environ.get("API_PORT", "8000"), os.environ.get("PG_PORT", "5432"), os.environ.get("PG_CONTAINER", "my-pg")
W = os.path.realpath(tempfile.mkdtemp(prefix="r189-"))
P = os.path.join(W, "shop-api")
shutil.copytree(os.path.join(STEPS, "s137"), P)
open(os.path.join(P, "README.md"), "w").close()
real = lambda t: t.replace("localhost:8000", "localhost:" + API).replace("port=5432", "port=" + PG_PORT)
env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
lab = open(os.path.join(CH, "README.md")).read().split("## 실습")[1].split("## 명령어 요약")[0]
SEC = {int(s[0]): s for s in re.split(r"\n### (?=\d)", lab)[1:]}
SEC[8] = SEC[8].split("\n### ")[0]
blocks = lambda n, lang: re.findall(r"```" + lang + r"\n(.*?)```", SEC[n], re.S)
code = {}


def read(f):
    return open(os.path.join(P, f)).read()


def save(f, text):
    open(os.path.join(P, f), "w").write(real(text))
    time.sleep(2)


def cut(t, a, b):
    """t without the part from a up to b."""
    i = t.index(a)
    return t[:i] + t[t.index(b, i):]


def move(t, a, b):
    """The part from a up to b (or the end), and the text without it."""
    i = t.index(a)
    j = t.index(b, i) if b else len(t)
    return t[i:j].rstrip() + "\n", t[:i] + t[j:]


def edits(n, t):
    """Applies the before/after table of step n; every row must hit exactly one line."""
    for old, new in re.findall(r"^\| `(@app[^`]*)` \| `([^`]*)` \|$", SEC[n], re.M):
        assert t.count(old + "\n") == 1, old
        t = t.replace(old + "\n", new + "\n")
    assert "@app" not in t
    return t


def top(t, new):
    """Everything above the first constant or app line becomes the README's block."""
    i = min(t.index(x) for x in ("DSN = ", "app = FastAPI()") if x in t)
    return new + "\n" + t[i:]


def wait_up():
    for _ in range(240):
        if subprocess.run(["curl", "-s", "-m", "2", "-o", "/dev/null", f"localhost:{API}/"]).returncode == 0:
            return
        time.sleep(0.5)
    raise SystemExit("server is not up:\n" + open(log).read()[-1500:])


CURLS = blocks(1, "bash")[1]
WANT = re.search(r"```\n(\[\{.*?)```", SEC[1], re.S).group(1).split()


def check(step):
    time.sleep(4)
    wait_up()
    got = "\n".join(subprocess.run(c, shell=True, capture_output=True, text=True).stdout for c in real(CURLS).strip().split("\n")).split()
    assert got == WANT, (step, got)
    print("step", step, "ok: 3 answers as printed")


with open(os.path.join(P, "shop.sql")) as f:
    subprocess.run(["docker", "exec", "-i", PG, "psql", "-q", "-U", "postgres", "-d", "shop_demo"], stdin=f, check=True, capture_output=True)
save("main.py", read("main.py"))
subprocess.run([UV, "sync", "-q"], cwd=P, env=env, check=True)
log = os.path.join(W, "srv.log")
start = lambda: subprocess.Popen([UV, "run", "fastapi", "dev", "--port", API], cwd=P, env=env, stdout=open(log, "a"), stderr=subprocess.STDOUT, start_new_session=True)
srv = start()
try:
    check(1)
    b = blocks(2, "python")
    models, rest = move(read("main.py"), "class ProductIn", '@app.get("/")')
    save("models.py", b[0] + "\n\n" + models)
    save("main.py", top(rest, b[1]))
    check(2)
    b = blocks(3, "python")
    save("db.py", b[0])
    m = cut(cut(read("main.py"), "def get_conn", '@app.get("/")'), "DSN = ", "app = FastAPI()")
    save("main.py", top(m, b[1]))
    check(3)
    b = blocks(4, "python")
    funcs, rest = move(read("main.py"), '@app.get("/products")', '@app.get("/orders")')
    save("products.py", b[0] + "\n\n" + edits(4, funcs))
    m = top(rest, b[1])
    save("main.py", m.replace('    allow_headers=["*"],\n)\n', '    allow_headers=["*"],\n)\n\n' + b[2]))
    check(4)
    b = blocks(5, "python")
    save("orders.py", b[0] + "\n\n" + edits(5, move(read("main.py") + "\n", '@app.get("/orders")', None)[0]))
    save("main.py", b[1])
    check(5)
    subprocess.run([UV, "add", "-q", "pydantic-settings"], cwd=P, env=env, check=True)
    b = blocks(6, "python")
    save(".env", blocks(6, "dotenv")[0])
    save("settings.py", b[0])
    imp = "from settings import settings\n"
    d = cut(read("db.py"), "DSN = ", "PRODUCT_COLS").replace("import dict_row\n", "import dict_row\n\n" + imp)
    for f, t in (("db.py", d), ("main.py", read("main.py").replace("import orders\n", "import orders\n" + imp))):
        old, new = re.search(r"^\| `" + f + r"` \| `(.*?)` \| `(.*?)` \|$", SEC[6], re.M).groups()
        assert t.count(old) == 1, old
        save(f, t.replace(old, new))
    check(6)
    assert open(log).read().count("Traceback") == 0, "the server stopped on the way"
    save(".env.example", blocks(7, "dotenv")[0])
    END = {f: read(f) for f in ("products.py", "models.py")}     # s189 ends here: step 8 only adds what /docs shows
    fields, body, deco = blocks(8, "python")
    m = END["models.py"]
    for new in fields.rstrip("\n").split("\n"):
        old = re.search(r"^" + re.escape(new.split(":")[0]) + r":.*$", m, re.M).group(0)
        m = m.replace(old, new, 1)
    save("models.py", m + "\n\n" + body)
    imp = re.search(r"\(`(from models import [^`]*)`\)", SEC[8]).group(1)
    line = re.search(r"`(@router[^`]*)` 한 줄을", SEC[8]).group(1)
    t = END["products.py"]
    assert t.count(line + "\n") == 1
    save("products.py", re.sub(r"^from models import .*$", imp, t, flags=re.M).replace(line + "\n", deco))
    check(8)
    api = json.loads(subprocess.run(real("curl -s localhost:8000/openapi.json"), shell=True, capture_output=True, text=True).stdout)
    one = api["paths"]["/products/{product_id}"]["get"]
    print("step 8 /docs:", one["summary"], sorted(one["responses"]), api["components"]["schemas"]["ProductIn"]["properties"]["name"]["examples"])
    POL = json.load(open(os.path.join(HERE, "out", "polish.json")))["code"]["errors"]
    print("same as the slides" if {f: read(f) for f in POL} == POL else "DIFFERENT from the slides")
    for f, text in END.items():
        save(f, text)
finally:
    os.killpg(srv.pid, signal.SIGINT)
    srv.wait(30)
for f in ("main.py", "products.py", "orders.py", "models.py", "db.py", "settings.py", ".env.example", "pyproject.toml", "shop.sql", "uv.lock"):
    want = open(os.path.join(STEPS, "s189", f)).read()
    print("same" if open(os.path.join(P, f)).read() in (want, real(want)) else "DIFFERENT", f)
shutil.rmtree(W, ignore_errors=True)
