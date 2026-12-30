"""Runs every command of FastAPI 5강 (POST와 Pydantic) for real and saves the outputs to tools/out/res.json.

Two steps, because port 8000 is shared with other work:
    python3 tools/demo.py setup                                  # uv init + uv add in a temp folder (no server)
    flock /tmp/cafe-8000.lock python3 tools/demo.py run          # every server scene, one after another

- The project is made the way 3강 made it: `uv init --no-package shop-api`, `uv add "fastapi[standard]"`, in a temp folder
  (/tmp/shop133/shop-api). Outputs show the student's path /Users/haneul/shop-api instead.
- Each scene writes one main.py, starts `uv run fastapi dev` (a fresh server, so order numbers begin at 1), sends the
  commands through a pseudo terminal (script) the way a student's terminal shows them, and stops the server and its
  children (the whole process group) before the next scene.
- The start code is git tag s132 of the reference repo, the end code is s133. Middle steps are made from s133 by
  string replacement, so the end code stays the tag's code letter for letter (checked below).
- fetch runs with the node found on PATH (Node v22.24.0 here, the class uses 26), after Prettier 3.8.1.
"""
import fcntl, json, os, pty, re, shutil, signal, struct, subprocess, sys, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.environ.get("SHOP_REF", "/home/claude/w/shop-api")
UV = os.environ.get("UV", "/usr/local/bin/uv")
NODE = os.environ.get("NODE", shutil.which("node") or "node")
TMP = "/tmp/shop133"
PROJ = os.path.join(TMP, "shop-api")
SHOWN = "/Users/haneul/shop-api"
OUTF = os.path.join(HERE, "out", "res.json")

ENV = {**os.environ, "NO_COLOR": "1", "PYTHONUNBUFFERED": "1", "TERM": "xterm-256color", "COLUMNS": "120"}
ENV.pop("UV_NATIVE_TLS", None)
LOCAL = dict(ENV)  # curl and the server talk to localhost only: no proxy
for k in list(LOCAL):
    if "proxy" in k.lower():
        LOCAL.pop(k)


def git_show(tag):
    return subprocess.run(["git", "-C", REF, "show", f"{tag}:main.py"], capture_output=True, text=True, check=True).stdout


START = git_show("s132")
FINAL = git_show("s133")


def rep(src, a, b):
    assert a in src, a
    return src.replace(a, b, 1)


# 4강 way: take the order from the query string (a middle step, not in the end code)
QUERY = rep(START, '    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},\n]\n',
            '    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},\n]\n\norders = []\n')
QUERY += '''

@app.post("/orders")
def create_order(productId: int, qty: int = 1):
    new = {
        "id": len(orders) + 1,
        "productId": productId,
        "qty": qty,
        "status": "접수",
    }
    orders.append(new)
    return new
'''
# the smallest model: two fields, both required
STEP_A = rep(rep(FINAL, "from pydantic import BaseModel, Field", "from pydantic import BaseModel"),
             "    qty: int = Field(default=1, ge=1, le=10)", "    qty: int")
# a default value
STEP_B = rep(STEP_A, "    qty: int\n", "    qty: int = 1\n")
# the usual Python name instead of the JSON name
SNAKE = rep(rep(FINAL, "    productId: int\n", "    product_id: int\n"), "order.productId", "order.product_id")
# reading the model like a dict
BRACKET = rep(FINAL, '        "productId": order.productId,', '        "productId": order["productId"],')

CURL2 = """curl -i -X POST -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}' localhost:8000/orders"""


def post(body, i=False, ct=True, q="'"):
    h = ' -H "Content-Type: application/json"' if ct else ""
    return f"curl{' -i' if i else ''} -X POST{h} -d {q}{body}{q} localhost:8000/orders"


RES = {"versions": {}, "code": {"start": START, "query": QUERY, "a": STEP_A, "b": STEP_B, "final": FINAL, "bracket": BRACKET, "snake": SNAKE},
       "scenes": {}, "node": {}}


def shown(t):
    return t.replace(PROJ, SHOWN).replace(TMP, "/Users/haneul")


class Server:
    """The server runs in a pseudo terminal: fastapi-cli prints its level bar (▕) only on a terminal, "INFO:     ..." in a file."""
    def __init__(self, code):
        open(os.path.join(PROJ, "main.py"), "w").write(code)
        for d in ("__pycache__",):
            shutil.rmtree(os.path.join(PROJ, d), ignore_errors=True)
        self.logf = os.path.join(TMP, "server.log")
        self.log = open(self.logf, "wb")
        self.m, s = pty.openpty()
        fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.p = subprocess.Popen([UV, "run", "fastapi", "dev"], cwd=PROJ, env=LOCAL, stdin=s, stdout=s, stderr=s,
                                  start_new_session=True)
        os.close(s)
        self.t = threading.Thread(target=self.copy, daemon=True)
        self.t.start()
        for _ in range(80):
            time.sleep(0.25)
            if "Application startup complete" in self.text():
                break
        time.sleep(0.3)
        self.pos = len(self.text())
        self.first = shown(self.text())

    def copy(self):
        """Copies what the server prints on its terminal to the log file."""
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
        t = open(self.logf, encoding="utf-8", errors="replace").read().replace("\r", "")
        return re.sub(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]", "", t)

    def new_lines(self):
        time.sleep(0.4)
        txt = self.text()
        out = txt[self.pos:]
        self.pos = len(txt)
        return [shown(l.rstrip()) for l in out.splitlines() if l.strip()]

    def stop(self):
        try:
            os.killpg(self.p.pid, signal.SIGINT)
            self.p.wait(8)
        except (subprocess.TimeoutExpired, ProcessLookupError):
            try:
                os.killpg(self.p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        for _ in range(40):
            if subprocess.run("curl -s -o /dev/null localhost:8000/", shell=True, env=LOCAL).returncode == 7:
                break
            time.sleep(0.25)
        try:  # any child left in the group (the reloader's worker)
            os.killpg(self.p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.t.join(5)
        return [shown(l.rstrip()) for l in self.text()[self.pos:].splitlines() if l.strip()]


def sh(cmd, cwd=PROJ, env=LOCAL):
    """Runs cmd in a pseudo terminal (script), the way a student's terminal shows it."""
    r = subprocess.run(["script", "-qfec", cmd, "/dev/null"], cwd=cwd, env=env, capture_output=True)
    return shown(r.stdout.decode().replace("\r\n", "\n").rstrip("\n"))


def scene(name, code, steps):
    """steps: curl commands, or ('save', code) to save main.py while the server runs, or ('node', key, js)."""
    srv = Server(code)
    rows = [{"start": srv.first}]
    for s in steps:
        if isinstance(s, tuple) and s[0] == "save":
            open(os.path.join(PROJ, "main.py"), "w").write(s[1])
            time.sleep(3.0)
            rows.append({"save": True, "server": srv.new_lines()})
            print(name, "| save ->", rows[-1]["server"][:2])
            continue
        if isinstance(s, tuple) and s[0] == "node":
            r = node(s[1], s[2])
            r["server"] = srv.new_lines()
            RES["node"][s[1]] = r
            rows.append({"node": s[1], "server": r["server"]})
            print(name, "| node", s[1], "->", r["out"][:60].replace("\n", " / "))
            continue
        o = sh(s)
        rows.append({"cmd": s, "out": o, "server": srv.new_lines()})
        print(name, "|", s[:70], "->", o[:70].replace("\n", " / "))
    rows.append({"stopped": srv.stop()})
    RES["scenes"][name] = rows


def node(key, code):
    d = os.path.join(TMP, "web")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, "main.js")
    open(f, "w").write(code)
    subprocess.run(["prettier", "--write", f], capture_output=True)
    r = subprocess.run([NODE, "main.js"], cwd=d, env=LOCAL, capture_output=True)
    return {"code": open(f).read(), "out": (r.stdout.decode() + r.stderr.decode()).rstrip("\n").replace(d, "/Users/haneul/web")}


MANUAL = '''import json


def check_order(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("본문이 JSON 형식이 아니에요")
    if "productId" not in data:
        raise ValueError("productId가 빠졌어요")
    product_id = data["productId"]
    if type(product_id) != int:
        raise ValueError("productId는 숫자예요")
    qty = data.get("qty", 1)
    if type(qty) == str and qty.isdigit():
        qty = int(qty)
    if type(qty) != int:
        raise ValueError("qty는 숫자예요")
    if qty < 1 or qty > 10:
        raise ValueError("qty는 1부터 10까지예요")
    return {"productId": product_id, "qty": qty}


tests = [
    '{"productId": 1, "qty": 2}',
    '{"qty": 2}',
    '{"productId": 1, "qty": "두 개"}',
    '{"productId": 1, "qty": 50}',
    "{'productId': 1, 'qty': 2}",
    '{"productId": 1, "qty": "2"}',
]
for t in tests:
    try:
        print("통과", check_order(t))
    except ValueError as e:
        print("막음", e)
'''


def setup():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    log = []
    for c in ["uv init --no-package shop-api"]:
        log.append({"cmd": c, "out": sh(c.replace("uv ", UV + " ", 1), TMP, ENV)})
    log.append({"cmd": 'uv add "fastapi[standard]"', "out": sh(UV + ' add "fastapi[standard]"', PROJ, ENV)})
    RES["setup"] = log


def versions():
    py = sh(f"{UV} run python -c \"import sys, fastapi, pydantic, starlette, uvicorn, importlib.metadata as m; "
            f"print(sys.version.split()[0], fastapi.__version__, pydantic.VERSION, starlette.__version__, uvicorn.__version__, m.version('fastapi-cli'))\"")
    v = py.split()
    RES["versions"] = {"python": v[0], "fastapi": v[1], "pydantic": v[2], "starlette": v[3], "uvicorn": v[4], "fastapi-cli": v[5],
                       "uv": sh(f"{UV} --version"), "curl": sh("curl --version").splitlines()[0], "node": sh(f"{NODE} -v"),
                       "prettier": subprocess.run(["prettier", "--version"], capture_output=True, text=True).stdout.strip()}


def run():
    assert os.path.isdir(PROJ), "run `python3 tools/demo.py setup` first"
    versions()

    scene("why", START, [CURL2, "curl -i localhost:8000/orders"])
    scene("query", QUERY, ['curl -X POST "localhost:8000/orders?productId=1&qty=2"', CURL2])
    scene("a", STEP_A, [CURL2, "curl localhost:8000/orders", post('{"productId": 3, "qty": 1}'), "curl localhost:8000/orders",
                        post('{"productId": 4}')])
    scene("b", STEP_B, [post('{"productId": 4}'), post('{"productId": 1, "qty": 50}'), post('{"productId": 1, "qty": -3}'),
                        "curl localhost:8000/orders"])
    scene("final", FINAL, [post('{"productId": 1, "qty": 50}'), post('{"productId": 1, "qty": 0}'), post('{"productId": 4}'),
                           post('{"productId": 1, "qty": 10}'), "curl localhost:8000/orders"])
    scene("e422", FINAL, [post('{"qty": 2}', i=True), post('{"productId": 1, "qty": "두 개"}'),
                          post("{'productId': 1, 'qty': 2}", q='"'), post('{"productId": 1, "qty": 2}', i=True, ct=False),
                          post('{"productId": 1, "qty": "2"}'), "curl localhost:8000/orders",
                          post('{"productId": 1, "qty": 2.5}'), post('{"productId": 1, "qty": 2, "memo": "선물 포장"}'),
                          "curl -X POST localhost:8000/orders"])
    scene("params", FINAL, ["curl localhost:8000/products/abc", 'curl "localhost:8000/products?maxPrice=abc"'])
    # /docs reads openapi.json; keep both
    srv = Server(FINAL)
    RES["openapi"] = json.loads(subprocess.run("curl -s localhost:8000/openapi.json", shell=True, env=LOCAL, capture_output=True, text=True).stdout)
    RES["docs_head"] = subprocess.run("curl -s localhost:8000/docs", shell=True, env=LOCAL, capture_output=True, text=True).stdout[:3000]
    srv.new_lines()
    RES["docs_log"] = srv.stop()

    scene("fetch", FINAL, [("node", "post", """async function main() {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ productId: 3, qty: 1 }),
  });
  console.log(res.status, res.statusText);
  console.log(res.headers.get("Location"));
  const order = await res.json();
  console.log(order);
}

main();
"""), ("node", "bad", """async function main() {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ productId: 3, qty: 50 }),
  });
  console.log(res.status, res.ok);
  const data = await res.json();
  console.log(data.detail[0].msg);
}

main();
"""), "curl localhost:8000/orders"])
    scene("bracket", BRACKET, [CURL2])
    # README 실습 order, from a fresh server
    scene("practice", FINAL, [CURL2, "curl localhost:8000/orders", post('{"productId": 4}'), post('{"productId": 1, "qty": 50}')])
    scene("variant", FINAL, [post('{"productId": 1, "qty": 0}'), post('{"productId": 1, "qty": 10}')])
    scene("snake", SNAKE, [CURL2])
    scene("reload", FINAL, [CURL2, "curl localhost:8000/orders", ("save", FINAL), "curl localhost:8000/orders"])
    scene("holes", FINAL, [post('{"productId": 99, "qty": 1}'), post('{"productId": 2, "qty": 1}'), "curl localhost:8000/orders",
                           "curl localhost:8000/products/99", "curl localhost:8000/products/2"])
    scene("x_note", FINAL, ["curl localhost:8000/products/1", CURL2, "curl localhost:8000/orders"])
    scene("x_default", FINAL, [post('{"productId": 4}'), post('{"productId": 4, "qty": 1}'), "curl localhost:8000/orders"])
    scene("x_many", FINAL, ["""curl --json '{"productId": 1, "qty": 2}' localhost:8000/orders""",
                            """curl --json '{"productId": 3}' localhost:8000/orders""",
                            """curl --json '{"productId": 4, "qty": 3}' localhost:8000/orders""",
                            "curl localhost:8000/orders"])

    # 1강 way: check the body by hand (reading only); run it so the slide shows real results
    open(os.path.join(PROJ, "check_manual.py"), "w").write(MANUAL)
    RES["manual"] = {"code": MANUAL, "out": sh(f"{UV} run python check_manual.py")}
    os.remove(os.path.join(PROJ, "check_manual.py"))

    # 2강's practice server, for the comparisons (read from 130's saved real output, not run again here)
    r130 = json.load(open(os.path.join(HERE, "..", "..", "130-http-rest", "tools", "out", "res.json")))
    RES["from130"] = {"post201": r130["scenes"]["orders"][1], "no_ctype": r130["scenes"]["errors"][0], "qty_str": r130["scenes"]["errors"][6]}

    # the end code is the tag's code, letter for letter
    open(os.path.join(PROJ, "main.py"), "w").write(FINAL)
    assert open(os.path.join(PROJ, "main.py")).read() == git_show("s133")
    RES["end_matches_s133"] = True


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "run"
    if os.path.exists(OUTF):
        old = json.load(open(OUTF))
        RES = {**old, **{k: v for k, v in RES.items() if k == "code"}}
        RES.setdefault("scenes", {})
        RES.setdefault("node", {})
    if what == "setup":
        setup()
    else:
        run()
    os.makedirs(os.path.dirname(OUTF), exist_ok=True)
    json.dump(RES, open(OUTF, "w"), ensure_ascii=False, indent=1)
    print("saved", RES.get("versions"))
