"""Runs every request of deck 135 (FastAPI 7강, 상품 CRUD와 REST) for real and saves tools/out/res.json.

- The project is made the way 3강 made it: `uv init --no-package shop-api`, `uv add "fastapi[standard]"`, in a scratch
  folder (WORK). Outputs show that folder as /Users/haneul (the home path every deck shows).
- main.py starts as ../start/main.py (shop-api tag s134) and ends as code/end.py (tag s135). The steps in between
  (len(products) + 1, prints, a 204 that tries to return a body) are made from end.py below and checked with asserts.
- The server is `uv run fastapi dev` (auto reload on). A scene writes main.py the way saving in VS Code does, and the
  server log shows the reload. Ctrl+C is SIGINT to the server's process group, like a terminal does.
- Port 8000 is shared with other jobs: run this whole script inside `flock /tmp/cafe-8000.lock`.
Usage: flock /tmp/cafe-8000.lock python3 tools/demo.py
"""
import fcntl, json, os, pty, re, shutil, signal, socket, struct, subprocess, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("WORK", "/tmp/l135demo")
PROJ = os.path.join(WORK, "shop-api")
HOME_SHOWN = "/Users/haneul"
UV = os.environ.get("UV", "/usr/local/bin/uv")
ENV = {**os.environ, "NO_COLOR": "1", "TERM": "xterm-256color", "COLUMNS": "100"}
ENV.pop("UV_NATIVE_TLS", None)
RES = {"versions": {}, "scenes": {}, "code": {}}

START = open(os.path.join(HERE, "..", "start", "main.py")).read()
END = open(os.path.join(HERE, "code", "end.py")).read()


def cut(src, start, end_marker):
    """src without the block that begins at start and ends right before end_marker."""
    i = src.index(start)
    j = src.index(end_marker, i)
    return src[:i] + src[j:]


NEXT_DEF = "def next_product_id() -> int:\n"
# 3~5파트: the product number comes from len(products) + 1, like the orders of 5강
LENID = cut(END, NEXT_DEF, '@app.get("/")\n').replace("new[\"id\"] = next_product_id()", "new[\"id\"] = len(products) + 1")
STAGE_PUT = cut(LENID, '@app.delete("/products/{product_id}", status_code=204)\n', '@app.get("/orders")\n')
STAGE_POST = cut(STAGE_PUT, '@app.put("/products/{product_id}")\n', '@app.get("/orders")\n')
assert "next_product_id" not in LENID and "len(products) + 1" in LENID
assert "@app.put" in STAGE_PUT and "@app.delete" not in STAGE_PUT
assert "@app.put" not in STAGE_POST and "class ProductIn" in STAGE_POST
# 3파트: print what the route gets
PEEK = STAGE_POST.replace(
    '    new = body.model_dump()\n    new["id"] = len(products) + 1\n',
    '    print("body:", body)\n    new = body.model_dump()\n    print("dict:", new)\n    new["id"] = len(products) + 1\n    print("id 붙인 뒤:", new)\n')
NODUMP = STAGE_POST.replace("    new = body.model_dump()\n", "    new = body\n")
assert PEEK != STAGE_POST and NODUMP != STAGE_POST
# 1파트: the admin's three wishes, done by hand in main.py
WHY_EDIT = START.replace('    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": True},\n',
                         '    {"id": 2, "name": "볼펜", "price": 5000, "soldOut": False},\n') \
    .replace('    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},\n',
             '    {"id": 5, "name": "지우개", "price": 5200, "soldOut": False},\n')
assert WHY_EDIT.count("지우개") == 1 and "가위" not in WHY_EDIT
# 6파트: a 204 route that tries to send a body back
E204A = END.replace("    products.remove(product)\n", '    products.remove(product)\n    return {"message": f"{product_id}번 상품을 내렸어요"}\n')
E204B = END.replace("def delete_product(product_id: int):", "def delete_product(product_id: int) -> Product:") \
    .replace("    products.remove(product)\n", "    products.remove(product)\n    return product\n")
assert E204A != END and E204B != END
RES["code"] = {"start": START, "end": END, "lenid": LENID, "stage_put": STAGE_PUT, "stage_post": STAGE_POST, "peek": PEEK,
               "nodump": NODUMP, "why_edit": WHY_EDIT, "e204a": E204A, "e204b": E204B}


def shown(s):
    """Paths as a student's Mac shows them."""
    return s.replace(WORK, HOME_SHOWN)


def port_open():
    s = socket.socket()
    s.settimeout(0.2)
    try:
        return s.connect_ex(("127.0.0.1", 8000)) == 0
    finally:
        s.close()


def write_main(code):
    with open(os.path.join(PROJ, "main.py"), "w") as f:
        f.write(code)


class Server:
    """`uv run fastapi dev` in PROJ, its terminal output collected in a log file.
    The server runs in a pseudo terminal: fastapi-cli prints its level bar (▕) only on a terminal, "INFO:     ..." in a file."""
    def __init__(self, code=None):
        if code is not None:
            write_main(code)
        assert not port_open(), "port 8000 is busy"
        self.logname = os.path.join(WORK, "server.log")
        self.log = open(self.logname, "wb")
        self.m, s = pty.openpty()
        fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 100, 0, 0))
        self.p = subprocess.Popen([UV, "run", "fastapi", "dev"], cwd=PROJ, env=ENV, stdin=s, stdout=s, stderr=s,
                                  start_new_session=True)
        os.close(s)
        self.t = threading.Thread(target=self.copy, daemon=True)
        self.t.start()
        for _ in range(120):
            time.sleep(0.25)
            if port_open() and "Application startup complete." in self.text():
                break
        time.sleep(0.3)
        self.pos = 0
        self.first = self.new_lines(wait=0)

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
        t = open(self.logname, encoding="utf-8", errors="replace").read().replace("\r", "")
        return re.sub(r"\x1b\][^\x1b\x07]*(?:\x1b\\|\x07)|\x1b\[[0-9;?]*[A-Za-z]", "", t)

    def new_lines(self, wait=0.35):
        time.sleep(wait)
        t = self.text()
        out, self.pos = t[self.pos:], len(t)
        return [shown(l.rstrip()) for l in out.splitlines()]

    def save(self, code, expect="Application startup complete."):
        """Saves main.py and waits for the reload to finish (or to fail)."""
        before = self.text().count(expect)
        write_main(code)
        for _ in range(80):
            time.sleep(0.25)
            if self.text().count(expect) > before:
                break
        return self.new_lines(0.6)

    def stop(self):
        os.killpg(self.p.pid, signal.SIGINT)
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
            self.p.wait(5)
        for _ in range(40):
            if not port_open():
                break
            time.sleep(0.25)
        return self.new_lines(0.3)


def sh(cmd, cwd=None):
    """Runs cmd in a pseudo terminal (script), the way a student's terminal shows it."""
    r = subprocess.run(["script", "-qfec", cmd, "/dev/null"], cwd=cwd or PROJ, env=ENV, capture_output=True)
    return shown(r.stdout.decode().replace("\r\n", "\n").rstrip("\n"))


def req(srv, cmd):
    o = sh(cmd)
    row = {"cmd": cmd, "out": o, "server": srv.new_lines()}
    print("  ", cmd[:80], "->", o[:70].replace("\n", " / "))
    return row


J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
ERASER = '{"name": "지우개", "price": 5200}'
JAMONG = '{"name": "마스킹테이프", "price": 5500}'
PEN = '{"name": "볼펜", "price": 5000, "soldOut": false}'


def scene(name, code, steps):
    """steps: curl strings, ("save", code, label[, expect]), ("restart",) or ("ctrl_c",)."""
    print(name)
    srv = Server(code)
    rows = [{"start": srv.first}]
    for s in steps:
        if isinstance(s, str):
            rows.append(req(srv, s))
        elif s[0] == "save":
            rows.append({"save": s[2], "server": srv.save(s[1], *(s[3:]))})
        elif s[0] == "restart":
            rows.append({"ctrl_c": srv.stop()})
            srv = Server()
            rows.append({"start": srv.first})
    rows.append({"stopped": srv.stop()})
    RES["scenes"][name] = rows


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    init = subprocess.run([UV, "init", "--no-package", "shop-api"], cwd=WORK, env=ENV, capture_output=True, text=True)
    add = subprocess.run([UV, "add", "fastapi[standard]"], cwd=PROJ, env=ENV, capture_output=True, text=True)
    assert add.returncode == 0, add.stderr
    pv = lambda pkg: subprocess.run([UV, "run", "python", "-c", f"import importlib.metadata as m; print(m.version('{pkg}'))"],
                                    cwd=PROJ, env=ENV, capture_output=True, text=True).stdout.strip()
    RES["versions"] = {"fastapi": pv("fastapi"), "fastapi-cli": pv("fastapi-cli"), "pydantic": pv("pydantic"), "starlette": pv("starlette"),
                       "uvicorn": pv("uvicorn"), "python": sh(f"{UV} run python --version"), "uv": sh(f"{UV} --version"),
                       "curl": sh("curl --version").splitlines()[0]}
    print(RES["versions"])

    # 1파트: the admin wants three changes; done by editing main.py and saving
    scene("why", START, [
        "curl localhost:8000/products",
        ("save", WHY_EDIT, "상품 리스트를 손으로 고쳐서 저장"),
        "curl localhost:8000/products",
    ])
    # 3파트: POST with len(products) + 1, prints in the route, then an id sent by the client
    scene("peek", PEEK, [
        "curl -i -X POST localhost:8000/products " + J(ERASER),
        "curl -X POST localhost:8000/products " + J('{"id": 99, "name": "마스킹테이프", "price": 5500}'),
        "curl localhost:8000/products",
    ])
    scene("post", STAGE_POST, [
        "curl -i -X POST localhost:8000/products " + J(ERASER),
        "curl localhost:8000/products",
        "curl localhost:8000/products/5",
    ])
    scene("nodump", NODUMP, [
        "curl -i -X POST localhost:8000/products " + J(ERASER),
    ])
    # 4파트: PUT
    scene("put", STAGE_PUT, [
        "curl localhost:8000/products/2",
        "curl -i -X PUT localhost:8000/products/2 " + J(PEN),
        "curl localhost:8000/products/2",
        "curl -i -X PUT localhost:8000/products/2 " + J('{"soldOut": false}'),
        "curl -i -X PATCH localhost:8000/products/2 " + J('{"soldOut": false}'),
    ])
    # 5파트: DELETE, then the number clash of len(products) + 1, then next_product_id
    scene("delete", LENID, [
        "curl -i -X DELETE localhost:8000/products/4",
        "curl -i -X DELETE localhost:8000/products/4",
        "curl localhost:8000/products",
    ])
    scene("dup", LENID, [
        "curl -X POST localhost:8000/products " + J(ERASER),
        "curl -X DELETE localhost:8000/products/4",
        "curl -X POST localhost:8000/products " + J(JAMONG),
        "curl localhost:8000/products",
        "curl localhost:8000/products/5",
        ("save", END, "next_product_id로 고쳐서 저장"),
        "curl -X POST localhost:8000/products " + J(ERASER),
        "curl -X DELETE localhost:8000/products/4",
        "curl -X POST localhost:8000/products " + J(JAMONG),
        "curl localhost:8000/products",
    ])
    # /docs: the address table FastAPI keeps
    srv = Server(END)
    RES["openapi"] = json.loads(sh("curl -s localhost:8000/openapi.json"))
    srv.stop()
    # 6파트: errors and traps
    scene("errors", END, [
        "curl -i -X POST localhost:8000/products " + J('{"name": "지우개", "price": 0}'),
        "curl -X POST localhost:8000/products " + J(ERASER),
        "curl -X POST localhost:8000/products " + J(ERASER),
        "curl localhost:8000/products",
        "curl -i -X PUT localhost:8000/products/9 " + J(PEN),
        "curl -i -X DELETE localhost:8000/products/9",
        "curl -i -X DELETE localhost:8000/products",
        "curl -i localhost:8000/products/4",
    ])
    scene("e204", END, [
        ("save", E204A, "return으로 안내 글을 돌려주게 고쳐서 저장"),
        "curl -i -X DELETE localhost:8000/products/4",
        "curl localhost:8000/products",
        ("save", E204B, "-> Product를 붙이고 return product로 고쳐서 저장", "AssertionError"),
        ("save", END, "되돌려 저장"),
    ])
    # 7파트: the admin's day, then the server restarts
    scene("admin", END, [
        "curl -X POST localhost:8000/products " + J(ERASER),
        "curl -X PUT localhost:8000/products/2 " + J(PEN),
        "curl -i -X DELETE localhost:8000/products/4",
        "curl localhost:8000/products",
        "curl -X POST localhost:8000/orders " + J('{"productId": 2, "qty": 1}'),
        "curl -X POST localhost:8000/orders " + J('{"productId": 4, "qty": 1}'),
        ("save", END, "main.py를 다시 저장"),
        "curl localhost:8000/products",
        "curl -X POST localhost:8000/products " + J(ERASER),
        "curl -X PUT localhost:8000/products/2 " + J(PEN),
        ("restart",),
        "curl localhost:8000/products",
    ])

    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    shutil.rmtree(WORK, ignore_errors=True)
    print("saved")


main()
