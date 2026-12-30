"""Runs every command of FastAPI 6강 (응답 모델과 상태 코드) for real and saves the outputs to tools/out/res.json.

Two steps, because port 8000 is shared with other work:
    python3 tools/demo.py setup                                  # uv init + uv add in a temp folder (no server)
    flock /tmp/cafe-8000.lock python3 tools/demo.py run          # every server scene, one after another

- The project is made the way 3강 made it: `uv init --no-package shop-api`, `uv add "fastapi[standard]"`, in a temp folder
  (/tmp/shop134/shop-api). Outputs show the student's path /Users/haneul/shop-api instead.
- Each scene writes one main.py, starts `uv run fastapi dev` (a fresh server, so order numbers begin at 1), sends the
  commands through a pseudo terminal (script) the way a student's terminal shows them, and stops the server and its
  children (the whole process group) before the next scene.
- The start code is git tag s133 of the reference repo, the end code is s134. Middle steps are made from s134 by
  string replacement (taking parts away), so the end code stays the tag's code letter for letter (checked below).
- 2강's practice server (130-http-rest/shop_server.py) is started with `uv run shop_server.py` for the error/detail
  comparison, under the same lock.
- fetch runs with Node v26.15.1 (NODE=..., the class version) after Prettier, in /Users/haneul/web like 5강.
"""
import fcntl, json, os, pty, re, shutil, signal, struct, subprocess, sys, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
REF = os.environ.get("SHOP_REF", "/home/claude/w/shop-api")
UV = os.environ.get("UV", "/usr/local/bin/uv")
NODE = os.environ.get("NODE", "/tmp/node-v26.15.1-linux-x64/bin/node")
TMP = "/tmp/shop134"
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


START = git_show("s133")
FINAL = git_show("s134")


def rep(src, a, b):
    assert a in src, a
    return src.replace(a, b, 1)


RAISE404 = '        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")'
PRODUCT_CLS = '''class Product(BaseModel):
    id: int
    name: str
    price: int
    soldOut: bool


'''
ORDER_CLS = '''class Order(BaseModel):
    id: int
    productId: int
    qty: int
    status: str


'''
CHECKS = '''    product = find_product(order.productId)
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
'''

# step 4 of the lesson, taking the models away from the end code: status_code=201 is there, no return types
S201 = FINAL
for a in (PRODUCT_CLS, ORDER_CLS, " -> list[Product]", " -> Product", " -> list[Order]", " -> Order"):
    S201 = rep(S201, a, "")
# step 3: no status_code=201 yet (the POST still answers 200)
BODY400 = rep(S201, '@app.post("/orders", status_code=201)', '@app.post("/orders")')
# step 1: only read_product raises; create_order is still 5강's
FIND = rep(BODY400, CHECKS, "")
# step 2: what runs after raise (a middle step, prints around it)
AFTER = rep(FIND, RAISE404, '        print("없는 번호:", product_id)\n' + RAISE404 + '\n        print("이 줄은 실행되지 않아요")')
# response model jobs: an extra key that the model leaves out, a typo that the model catches
MEMO_NO = rep(S201, '"price": 4500, "soldOut": False},', '"price": 4500, "soldOut": False, "memo": "원두 주문하기"},')
MEMO_YES = rep(FINAL, '"price": 4500, "soldOut": False},', '"price": 4500, "soldOut": False, "memo": "원두 주문하기"},')
PRISE = rep(FINAL, '{"id": 3, "name": "필통", "price": 5500', '{"id": 3, "name": "필통", "prise": 5500')
# pitfalls
RET_NO = rep(rep(FINAL, RAISE404, RAISE404.replace("raise", "return")), "def read_product(product_id: int) -> Product:", "def read_product(product_id: int):")
RET_YES = rep(FINAL, RAISE404, RAISE404.replace("raise", "return"))
STRCODE = rep(FINAL, "status_code=404", 'status_code="404"')
NOIMPORT = rep(FINAL, "from fastapi import FastAPI, HTTPException", "from fastapi import FastAPI")

# the first step really is 5강's code plus find_product and the raise (nothing else moved)
_back = rep(rep(FIND, "from fastapi import FastAPI, HTTPException", "from fastapi import FastAPI"),
            '''def find_product(product_id: int) -> dict | None:
    for m in products:
        if m["id"] == product_id:
            return m
    return None


''', "")
_back = rep(_back, '''    product = find_product(product_id)
    if product is None:
''' + RAISE404 + '''
    return product
''', '''    for m in products:
        if m["id"] == product_id:
            return m
    return {"message": f"{product_id}번 상품은 없어요"}
''')
assert _back == START, "FIND is not s133 + find_product + raise"


def post(body, i=False, q="'"):
    return f"curl{' -i' if i else ''} -X POST -H \"Content-Type: application/json\" -d {q}{body}{q} localhost:8000/orders"


RES = {"versions": {}, "code": {"start": START, "find": FIND, "after": AFTER, "body400": BODY400, "s201": S201, "final": FINAL,
                                "memo_no": MEMO_NO, "memo_yes": MEMO_YES, "prise": PRISE, "ret_no": RET_NO, "ret_yes": RET_YES,
                                "strcode": STRCODE, "noimport": NOIMPORT},
       "scenes": {}, "node": {}}


def shown(t):
    return t.replace(PROJ, SHOWN).replace(TMP, "/Users/haneul")


class Server:
    """The server runs in a pseudo terminal: fastapi-cli prints its level bar (▕) only on a terminal, "INFO:     ..." in a file."""
    def __init__(self, code=None, cmd=None, cwd=PROJ, ready="Application startup complete"):
        if code is not None:
            open(os.path.join(PROJ, "main.py"), "w").write(code)
            shutil.rmtree(os.path.join(PROJ, "__pycache__"), ignore_errors=True)
        self.logf = os.path.join(TMP, "server.log")
        self.log = open(self.logf, "wb")
        self.m, s = pty.openpty()
        fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
        self.p = subprocess.Popen(cmd or [UV, "run", "fastapi", "dev"], cwd=cwd, env=LOCAL, stdin=s, stdout=s, stderr=s,
                                  start_new_session=True)
        os.close(s)
        self.t = threading.Thread(target=self.copy, daemon=True)
        self.t.start()
        for _ in range(80):
            time.sleep(0.25)
            if ready in self.text():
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
        time.sleep(0.5)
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


def node(key, code):
    d = os.path.join(TMP, "web")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, "main.js")
    open(f, "w").write(code)
    subprocess.run(["prettier", "--write", f], capture_output=True)
    r = subprocess.run([NODE, "main.js"], cwd=d, env=LOCAL, capture_output=True)
    return {"code": open(f).read(), "out": (r.stdout.decode() + r.stderr.decode()).rstrip("\n").replace(d, "/Users/haneul/web")}


def scene(name, code, steps, srv=None):
    """steps: curl commands, ('node', key, js), or ('openapi', key) to keep /openapi.json."""
    srv = srv or Server(code)
    rows = [{"start": srv.first}]
    for s in steps:
        if isinstance(s, tuple) and s[0] == "node":
            r = node(s[1], s[2])
            r["server"] = srv.new_lines()
            RES["node"][s[1]] = r
            rows.append({"node": s[1], "server": r["server"]})
            print(name, "| node", s[1], "->", r["out"][:70].replace("\n", " / "))
            continue
        if isinstance(s, tuple) and s[0] == "openapi":
            txt = subprocess.run("curl -s localhost:8000/openapi.json", shell=True, env=LOCAL, capture_output=True, text=True).stdout
            RES.setdefault("openapi", {})[s[1]] = json.loads(txt)
            rows.append({"openapi": s[1], "server": srv.new_lines()})
            continue
        o = sh(s, srv_cwd(srv))
        rows.append({"cmd": s, "out": o, "server": srv.new_lines()})
        print(name, "|", s[:70], "->", o[:70].replace("\n", " / "))
    rows.append({"stopped": srv.stop()})
    RES["scenes"][name] = rows


def srv_cwd(srv):
    return getattr(srv, "cwd", PROJ)


PRODUCT9 = """async function main() {
  const res = await fetch("http://localhost:8000/products/9");
  console.log(res.status, res.ok);
  const data = await res.json();
  console.log(data);
}

main();
"""
ORDER_JS = """async function order(productId, qty) {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ productId: productId, qty: qty }),
  });
  const data = await res.json();
  if (res.ok) {
    console.log(res.status, "주문 번호", data.id);
  } else if (res.status === 400) {
    console.log(res.status, data.detail);
  } else {
    console.log(res.status, "수량을 다시 봐 주세요");
  }
}

async function main() {
  await order(1, 2);
  await order(2, 1);
  await order(99, 1);
  await order(1, 0);
}

main();
"""


def setup():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    log = [{"cmd": "uv init --no-package shop-api", "out": sh(UV + " init --no-package shop-api", TMP, ENV)},
           {"cmd": 'uv add "fastapi[standard]"', "out": sh(UV + ' add "fastapi[standard]"', PROJ, ENV)}]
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
    P99, P2, P1, P0 = post('{"productId": 99, "qty": 1}', True), post('{"productId": 2, "qty": 1}', True), post('{"productId": 1, "qty": 2}', True), post('{"productId": 1, "qty": 0}', True)

    # ---- why: 5강's end code says 200 to everything ----
    scene("start", START, [P99, P2, "curl -i localhost:8000/products/9", P1, "curl localhost:8000/orders", ("openapi", "start")])
    scene("start_js", START, [("node", "product9_start", PRODUCT9), ("node", "order_start", ORDER_JS)])   # a fresh server: orders from 1
    # ---- part 2: raise HTTPException ----
    scene("find", FIND, ["curl -i localhost:8000/products/9", "curl -i localhost:8000/products/2"])
    scene("after", AFTER, ["curl -i localhost:8000/products/9", "curl -i localhost:8000/products/1"])
    scene("body400", BODY400, [P99, P2, P1, P0])
    scene("s201", S201, [P1, "curl localhost:8000/orders"])
    # ---- part 3: response models ----
    scene("memo_no", MEMO_NO, ["curl localhost:8000/products/1", "curl localhost:8000/products"])
    scene("memo_yes", MEMO_YES, ["curl localhost:8000/products/1", "curl localhost:8000/products"])
    scene("prise", PRISE, ["curl -i localhost:8000/products/3", "curl -i localhost:8000/products/1", "curl -i localhost:8000/products"])
    # ---- the end code, every request of the deck ----
    scene("final", FINAL, ["curl -i localhost:8000/products/9", "curl -i localhost:8000/products/2", "curl -i localhost:8000/products/abc",
                           "curl -i localhost:8000/products/9", P99, P2, P1, P0, "curl localhost:8000/orders",
                           'curl "localhost:8000/products?maxPrice=5000"', "curl -i -X DELETE localhost:8000/products/1",
                           """curl -i -X POST -d '{"productId": 1, "qty": 2}' localhost:8000/orders""", ("openapi", "final")])
    scene("final_js", FINAL, [("node", "product9_final", PRODUCT9), ("node", "order_final", ORDER_JS), "curl localhost:8000/orders"])
    # ---- pitfalls ----
    scene("ret_no", RET_NO, ["curl -i localhost:8000/products/9"])
    scene("ret_yes", RET_YES, ["curl -i localhost:8000/products/9"])
    scene("strcode", STRCODE, ["curl -i localhost:8000/products/9", "curl -i localhost:8000/products/1"])
    scene("noimport", NOIMPORT, ["curl -i localhost:8000/products/9", "curl -i localhost:8000/products/1"])

    # ---- 2강's practice server: the same requests, error instead of detail ----
    lab = os.path.join(TMP, "http-lab")
    shutil.rmtree(lab, ignore_errors=True)
    os.makedirs(lab)
    shutil.copy(os.path.join(CH, "..", "130-http-rest", "shop_server.py"), lab)
    srv = Server(cmd=[UV, "run", "shop_server.py"], cwd=lab, ready="쇼핑몰 연습 서버를 켰어요")
    srv.cwd = lab
    scene("practice", None, ["curl -i localhost:8000/products/9", post('{"productId": 99, "qty": 1}', True), post('{"productId": 2, "qty": 1}', True)], srv=srv)

    # the end code is the tag's code, letter for letter
    open(os.path.join(PROJ, "main.py"), "w").write(FINAL)
    assert open(os.path.join(PROJ, "main.py")).read() == git_show("s134")
    RES["end_matches_s134"] = True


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
