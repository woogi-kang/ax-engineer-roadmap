"""Runs every command of FastAPI 4강 (경로와 쿼리 매개변수) for real and saves the outputs to tools/out/res.json.

- The project is made the way students make it: `uv init --no-package shop-api`, `uv add "fastapi[standard]"`,
  then main.py starts as tag s131 of the answer repo and ends as tag s132 (checked byte for byte at the end).
- One `uv run fastapi dev` server runs per scene. Between steps main.py is rewritten and the scene waits for the
  dev server's reload ("Application startup complete."), the way a student saves the file in VS Code.
- The dev server runs in a pseudo terminal too: fastapi-cli prints its level bar (▕) only on a terminal and falls back to
  "INFO:     ..." when its output is a file.
- curl runs in a pseudo terminal (script), as in 2강. The zsh scene feeds an interactive zsh 5.9 its line.
- The project lives in a temporary folder; every path in the saved text is changed to /Users/haneul/shop-api.
- Port 8000 is shared with other jobs: run the whole script under the lock, `flock /tmp/cafe-8000.lock python3 tools/demo.py`.
Usage: flock /tmp/cafe-8000.lock python3 tools/demo.py   (SHOP_API=/path/to/shop-api repo, UV=/path/to/uv override)
"""
import json, os, pty, re, shutil, signal, subprocess, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
UV = os.environ.get("UV", "/usr/local/bin/uv")
REPO = os.environ.get("SHOP_API", "/home/claude/w/shop-api")
SHOW = "/Users/haneul/shop-api"
TMP = tempfile.mkdtemp(prefix="demo132-")
PROJ = os.path.join(TMP, "shop-api")
ENV = {**os.environ, "NO_COLOR": "1", "COLUMNS": "100", "TERM": "xterm-256color"}
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
ENV.pop("UV_NATIVE_TLS", None)
RES = {"versions": {}, "code": {}, "scenes": {}}


def tagged(tag):
    return subprocess.run(["git", "-C", REPO, "show", f"{tag}:main.py"], capture_output=True, text=True, check=True).stdout


S131, S132 = tagged("s131"), tagged("s132")
HEAD = S131.split('@app.get("/products")')[0]          # imports, app, products, home()
PRODUCTS_ALL = '''@app.get("/products")
def read_products():
    return products
'''
PRODUCTS_Q = '''@app.get("/products")
def read_products(maxPrice: int | None = None):
    if maxPrice is None:
        return products
    return [m for m in products if m["price"] <= maxPrice]
'''
PRODUCTS_NOT = '''@app.get("/products")
def read_products(maxPrice: int | None = None):
    if not maxPrice:
        return products
    return [m for m in products if m["price"] <= maxPrice]
'''
PRODUCTS_REQ = '''@app.get("/products")
def read_products(maxPrice: int):
    return [m for m in products if m["price"] <= maxPrice]
'''
ONE_BY_ONE = '''

@app.get("/products/1")
def read_product_1():
    return products[0]


@app.get("/products/2")
def read_product_2():
    return products[1]
'''


def one(hint, show=False, path="{product_id}"):
    pr = '    print("product_id:", product_id, type(product_id))\n' if show else ""
    return f'''

@app.get("/products/{path}")
def read_product(product_id{hint}):
{pr}    for m in products:
        if m["id"] == product_id:
            return m
    return {{"message": f"{{product_id}}번 상품은 없어요"}}
'''


CODE = {
    "s131": S131,
    "why": HEAD + PRODUCTS_ALL + ONE_BY_ONE,
    "nohint_print": HEAD + PRODUCTS_ALL + one("", True),
    "int_print": HEAD + PRODUCTS_ALL + one(": int", True),
    "path": HEAD + PRODUCTS_ALL + one(": int"),
    "required": HEAD + PRODUCTS_REQ + one(": int"),
    "falsy": HEAD + PRODUCTS_NOT + one(": int"),
    "mismatch": HEAD + PRODUCTS_Q + one(": int", path="{id}"),
    "s132": HEAD + PRODUCTS_Q + one(": int"),
}
assert CODE["s131"] == S131 and CODE["s132"] == S132, "the end code must be tag s132 letter for letter"


def show(t):
    return t.replace(PROJ, SHOW).replace(TMP, "/Users/haneul")


def sh(cmd, cwd=None):
    """Runs cmd in a pseudo terminal (script), the way a student's terminal shows it."""
    r = subprocess.run(["script", "-qfec", cmd, "/dev/null"], cwd=cwd or PROJ, env=ENV, capture_output=True)
    return show(r.stdout.decode().replace("\r\n", "\n").rstrip("\n"))


def port_free():
    return subprocess.run("curl -s -o /dev/null localhost:8000/", shell=True, env=ENV).returncode == 7


class Server:
    """`uv run fastapi dev` in the project, on a pseudo terminal whose output is copied to a file. new_lines() gives the lines since the last call."""
    def __init__(self):
        assert port_free(), "port 8000 is busy: run under flock /tmp/cafe-8000.lock and wait for the other job"
        self.log = os.path.join(TMP, "server.log")
        self.f = open(self.log, "wb")
        self.m, s = pty.openpty()
        self.p = subprocess.Popen([UV, "run", "fastapi", "dev"], cwd=PROJ, env=ENV, stdin=s, stdout=s, stderr=s, start_new_session=True)
        os.close(s)
        self.t = threading.Thread(target=self.copy, daemon=True)
        self.t.start()
        for _ in range(120):
            time.sleep(0.25)
            if "Application startup complete." in self.text():
                break
        self.pos = 0
        self.first = self.new_lines(0)

    def copy(self):
        while True:
            try:
                b = os.read(self.m, 65536)
            except OSError:
                return
            if not b:
                return
            self.f.write(b)
            self.f.flush()

    def text(self):
        t = open(self.log, encoding="utf-8", errors="replace").read().replace("\r", "")
        return show(re.sub(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]", "", t))

    def new_lines(self, wait=0.4):
        time.sleep(wait)
        t = self.text()
        out, self.pos = t[self.pos:], len(t)
        return [l.rstrip() for l in out.split("\n") if l.strip() and '"GET / HTTP' not in l]

    def swap(self, code):
        """Saves main.py and waits for the dev server to come back (WatchFiles reloads it)."""
        n = self.text().count("Application startup complete.")
        open(os.path.join(PROJ, "main.py"), "w").write(code)
        for _ in range(120):
            time.sleep(0.25)
            if self.text().count("Application startup complete.") > n:
                break
        time.sleep(0.3)
        return self.new_lines(0)

    def stop(self):
        os.killpg(self.p.pid, signal.SIGINT)
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
            self.p.wait(5)
        for _ in range(40):
            if port_free():
                break
            time.sleep(0.25)
        self.t.join(5)
        lines = self.new_lines(0.2)
        self.f.close()
        return lines


def scene(name, start, steps):
    """steps: list of curl lines or ("code", state) to save main.py as CODE[state] while the server runs."""
    open(os.path.join(PROJ, "main.py"), "w").write(CODE[start])
    srv = Server()
    rows = [{"start": start, "server": srv.first}]
    for st in steps:
        if isinstance(st, tuple):
            rows.append({"code": st[1], "server": srv.swap(CODE[st[1]])})
            continue
        o = sh(st)
        rows.append({"cmd": st, "out": o, "server": srv.new_lines()})
        print(name, "|", st[:70], "->", o[:70].replace("\n", " / "))
    rows.append({"stopped": srv.stop()})
    RES["scenes"][name] = rows


def zsh_lines(cmds):
    """An interactive zsh (zsh -f -i) fed each line on stdin prints what the student sees; keep the lines after the echo."""
    out = []
    for c in cmds:
        r = subprocess.run(["script", "-qfec", "zsh -f -i", "/dev/null"], cwd=PROJ, env=ENV, capture_output=True, input=(c + "\nexit\n").encode())
        raw = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x0f|\x08", "", r.stdout.decode()).replace("\r", "")
        body = raw.split(c, 2)[-1].split("exit")[0]
        lines = [re.sub(r"[#%]\s{20,}.*$", "", l).rstrip() for l in body.split("\n")]
        lines = [l for l in lines if l.strip() and "#" not in l.split()[0]]
        out.append({"cmd": c, "out": show("\n".join(lines))})
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    init = sh(f"{UV} init --no-package shop-api", TMP)
    add = sh(f'{UV} add "fastapi[standard]"')
    pyv = sh(f"{UV} run python --version")
    pkgs = sh(f"{UV} pip list")
    keep = ("fastapi ", "fastapi-cli ", "pydantic ", "starlette ", "uvicorn ")
    RES["versions"] = {"uv": sh(f"{UV} --version"), "python": pyv, "curl": sh("curl --version").splitlines()[0],
                       "zsh": subprocess.run("zsh --version", shell=True, capture_output=True, text=True).stdout.strip(),
                       "packages": [l for l in pkgs.splitlines() if l.startswith(keep)]}
    RES["setup"] = {"init": init, "add_tail": add.splitlines()[-3:]}
    RES["code"] = CODE

    # 1. why: s131 has no address for one product, then one function per product
    scene("why", "s131", [
        "curl localhost:8000/products/1",
        ("code", "why"),
        "curl localhost:8000/products/1",
        "curl localhost:8000/products/2",
        "curl localhost:8000/products/3",
        "curl -i localhost:8000/products/3",
    ])
    # 2. a path parameter, first without a type hint (the str trap), then with : int
    scene("hint", "nohint_print", [
        "curl localhost:8000/products/3",
        "curl localhost:8000/products/1",
        ("code", "int_print"),
        "curl localhost:8000/products/3",
        "curl localhost:8000/products/9",
        "curl localhost:8000/products/abc",
        ("code", "path"),
        "curl localhost:8000/products/3",
        "curl -i localhost:8000/products/9",
        "curl -i localhost:8000/products/abc",
        "curl localhost:8000/products/abc",
        "curl -i localhost:8000/products/2.5",
    ])
    # 3. the query parameter (end code s132)
    scene("query", "path", [
        ("code", "s132"),
        "curl localhost:8000/products",
        'curl "localhost:8000/products?maxPrice=5000"',
        'curl "localhost:8000/products?maxPrice=4500"',
        'curl -i "localhost:8000/products?maxPrice=abc"',
        'curl "localhost:8000/products?maxPrice=abc"',
        'curl "localhost:8000/products?maxprice=5000"',
        'curl "localhost:8000/products/3?maxPrice=5000"',
        "curl localhost:8000/products/4",
        'curl "localhost:8000/products?maxPrice=5000&maxPrice=4500"',
        "curl -i localhost:8000/products/",
        "curl localhost:8000/products/",
        "curl -L localhost:8000/products/",
        "curl -i localhost:8000/products/9",
        "curl -i localhost:8000/products/2",
        'curl "localhost:8000/products?maxPrice=0"',
        ("code", "falsy"),
        'curl "localhost:8000/products?maxPrice=0"',
        ("code", "s132"),
    ])
    # 4. a required query parameter (no default), then back to s132
    scene("required", "required", [
        "curl -i localhost:8000/products",
        "curl localhost:8000/products",
        'curl "localhost:8000/products?maxPrice=5000"',
        ("code", "s132"),
        "curl localhost:8000/products",
    ])
    # 5. the path says {id}, the function says product_id
    scene("mismatch", "mismatch", [
        "curl -i localhost:8000/products/3",
        "curl localhost:8000/products/3",
        'curl "localhost:8000/products/3?product_id=3"',
        ("code", "s132"),
        "curl localhost:8000/products/3",
    ])

    # 6. zsh and the question mark, and the docs schema, against the end code
    open(os.path.join(PROJ, "main.py"), "w").write(CODE["s132"])
    srv = Server()
    z = zsh_lines(["curl localhost:8000/products?maxPrice=5000", 'curl "localhost:8000/products?maxPrice=5000"'])
    z_log = srv.new_lines()
    api = subprocess.run("curl -s localhost:8000/openapi.json", shell=True, env=ENV, capture_output=True, text=True).stdout
    srv.stop()
    RES["scenes"]["zsh"] = {"rows": z, "server": z_log}
    RES["openapi"] = json.loads(api)

    # the openapi of the mismatch code (product_id becomes a query parameter)
    open(os.path.join(PROJ, "main.py"), "w").write(CODE["mismatch"])
    srv = Server()
    RES["openapi_mismatch"] = json.loads(subprocess.run("curl -s localhost:8000/openapi.json", shell=True, env=ENV, capture_output=True, text=True).stdout)
    srv.stop()

    # the end of the lesson: main.py is s132 letter for letter
    open(os.path.join(PROJ, "main.py"), "w").write(CODE["s132"])
    RES["end_matches_s132"] = open(os.path.join(PROJ, "main.py")).read() == S132

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", RES["versions"])
    shutil.rmtree(TMP, ignore_errors=True)


main()
