"""Runs every command of FastAPI 3강 (첫 FastAPI 서버) for real and saves the outputs to tools/out/res.json.

- Each program runs on its own pseudo terminal (100 columns, colors on as in a student's terminal), the way a student's terminal shows it. Ctrl+C is the byte
  0x03 written to that terminal, so the program gets SIGINT the same way as from the keyboard.
- The home folder is a stand-in of the same length as /Users/haneul (/tmp/q131/hnl), so rich's line wrapping is the same;
  every path is written back as /Users/haneul before saving. uv's cache and the Python it installed are the machine's own.
- ~/cafe-server/api/products.json is React 13강's file (served by `uv run python -m http.server 8000`) and ~/http-lab/shop_server.py
  is 2강's practice server (copied from ../../130-http-rest).
- main.py goes through the stages the deck shows and ends exactly as tag s131 of the shop-api answer repository
  (git show s131:main.py); the script checks that and stores the result under "final".
- Port 8000 is shared with other lessons' scripts: run the whole script under the lock.
Usage: flock /tmp/cafe-8000.lock python3 tools/demo.py
"""
import fcntl, json, os, re, shutil, signal, struct, subprocess, termios, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
REPO = os.environ.get("SHOP_API_REPO", "/home/claude/w/shop-api")
FAKE = "/tmp/q131/hnl"          # same length as the path shown on the slides
SHOWN = "/Users/haneul"
assert len(FAKE) == len(SHOWN)
H = FAKE
SHOP = os.path.join(H, "cafe-server")
LAB = os.path.join(H, "http-lab")
C = os.path.join(H, "shop-api")
UV = "/usr/local/bin/uv"
ENV = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
ENV.pop("UV_NATIVE_TLS", None)
ENV.update(HOME=H, TERM="xterm-256color", LANG="C.UTF-8", UV_CACHE_DIR="/root/.cache/uv",
           UV_PYTHON_INSTALL_DIR="/root/.local/share/uv/python", PATH="/usr/local/bin:/usr/bin:/bin")
RES = {"versions": {}, "scenes": {}, "files": {}}
LIVE = []

PRODUCTS_92 = """[
  { "id": 1, "name": "스프링노트", "price": 4500, "soldOut": false },
  { "id": 2, "name": "볼펜", "price": 5000, "soldOut": true },
  { "id": 3, "name": "필통", "price": 5500, "soldOut": false },
  { "id": 4, "name": "가위", "price": 4800, "soldOut": false }
]
"""


def git_show(path):
    return subprocess.run(["git", "-C", REPO, "show", "s131:" + path], capture_output=True, text=True, check=True).stdout


S131 = git_show("main.py")
HOME_ONLY = """from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}
"""
ERASER = S131.replace('    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},\n',
                    '    {"id": 4, "name": "가위", "price": 4800, "soldOut": False},\n    {"id": 5, "name": "지우개", "price": 5200, "soldOut": False},\n')
PEN = S131.replace('"name": "볼펜", "price": 5000, "soldOut": True', '"name": "볼펜", "price": 5000, "soldOut": False')
NORET = S131.replace("def read_products():\n    return products", "def read_products():\n    products")
SYNTAX = S131.replace("def read_products():", "def read_products()")
RENAMED = S131.replace("app = FastAPI()", "shop = FastAPI()").replace("@app.get", "@shop.get")
for a, b in ((ERASER, S131), (PEN, S131), (NORET, S131), (SYNTAX, S131), (RENAMED, S131)):
    assert a != b


class P:
    """A command on its own pseudo terminal, read in the background."""
    def __init__(self, cmd, cwd, cols=100, rows=40, argv=None):
        self.m, s = os.openpty()
        fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

        def pre():
            fcntl.ioctl(0, termios.TIOCSCTTY, 0)
        self.p = subprocess.Popen(argv or ["bash", "-c", cmd], cwd=cwd, env=ENV, stdin=s, stdout=s, stderr=s,
                                  start_new_session=True, preexec_fn=pre)
        os.close(s)
        self.buf, self.lock, self.mark = b"", threading.Lock(), 0
        self.t = threading.Thread(target=self._read, daemon=True)
        self.t.start()
        LIVE.append(self)

    def _read(self):
        while True:
            try:
                d = os.read(self.m, 65536)
            except OSError:
                break
            if not d:
                break
            with self.lock:
                self.buf += d

    def text(self):
        with self.lock:
            return self.buf.decode("utf-8", "replace")

    def wait_for(self, s, timeout=30):
        end = time.time() + timeout
        while time.time() < end:
            if s in self.text()[self.mark:]:
                return True
            if self.p.poll() is not None:
                time.sleep(0.3)
                return s in self.text()[self.mark:]
            time.sleep(0.05)
        print("  ! timed out waiting for", repr(s))
        return False

    def new(self, settle=0.6):
        time.sleep(settle)
        t = self.text()
        out = t[self.mark:]
        self.mark = len(t)
        return fix(out)

    def write(self, b):
        os.write(self.m, b)

    def ctrl_c(self):
        self.write(b"\x03")

    def done(self, timeout=15):
        try:
            self.p.wait(timeout)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
            self.p.wait()
        self.t.join(2)
        LIVE.remove(self)
        return fix(self.text())

    def rest(self, timeout=15):
        self.done(timeout)
        t = self.text()
        return fix(t[self.mark:])


def fix(t):
    return t.replace("\r\n", "\n").replace(FAKE, SHOWN)


def once(cmd, cwd=C):
    r = P(cmd, cwd)
    out = r.done(60)
    print("   $", cmd[:90], "->", out.strip().replace("\n", " / ")[:90])
    return out


def save(name, text):
    with open(os.path.join(C, name), "w") as f:
        f.write(text)


def port_free():
    for _ in range(80):
        if subprocess.run("curl -s -o /dev/null localhost:8000/", shell=True, env=ENV).returncode == 7:
            return True
        time.sleep(0.25)
    return False


def server(cmd, cwd, ready):
    srv = P(cmd, cwd)
    ok = srv.wait_for(ready, 60)
    first = srv.new(0.4)
    return srv, first, ok


def step(srv, cmd, cwd=C):
    out = once(cmd, cwd)
    return {"cmd": cmd, "out": out, "server": srv.new(0.5) if srv else ""}


def reload(srv, text, ready="Application startup complete"):
    """Saves main.py while the server runs and returns what the server terminal printed."""
    srv.new(0.2)
    save("main.py", text)
    srv.wait_for(ready, 30)
    return srv.new(0.8)


def stop(srv):
    srv.new(0.1)
    srv.ctrl_c()
    out = srv.rest(20)
    port_free()
    return out


def zsh_line(line, cwd):
    """An interactive zsh (zsh -f -i) fed one line; keeps what the terminal shows after the typed line."""
    z = P(None, cwd, argv=["zsh", "-f", "-i"])
    time.sleep(0.8)
    z.write((line + "\n").encode())
    time.sleep(2.5)
    z.write(b"exit\n")
    raw = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b[=>]|\x0f|\x08", "", z.done(20)).replace("\r", "")
    body = raw.split(line, 1)[-1].split("exit")[0]
    return "\n".join(l for l in body.split("\n") if l.strip() and not re.match(r"^\S+[%#] ?$", l.strip()))


def main():
    shutil.rmtree(H, ignore_errors=True)
    os.makedirs(os.path.join(SHOP, "api"))
    os.makedirs(LAB)
    open(os.path.join(SHOP, "api", "products.json"), "w").write(PRODUCTS_92)
    shutil.copy(os.path.join(CH, "..", "130-http-rest", "shop_server.py"), LAB)
    assert port_free(), "port 8000 is busy"
    SC = RES["scenes"]
    J = "-H \"Content-Type: application/json\" -d '{\"productId\": 1, \"qty\": 2}'"

    # ---- why: React 13강's file server cannot take an order ----
    srv, first, _ = server("uv run python -m http.server 8000", SHOP, "Serving HTTP")
    SC["why"] = {"start": first, "steps": [step(srv, "curl localhost:8000/api/products.json", SHOP),
                                           step(srv, "curl -i -X POST localhost:8000/orders " + J, SHOP)]}
    SC["why"]["stopped"] = stop(srv)

    # ---- 2강's practice server: it works, but it is a long file nobody read ----
    srv, first, _ = server("uv run shop_server.py", LAB, "켰어요")
    SC["practice"] = {"start": first, "steps": [step(srv, "curl -i localhost:8000/products", LAB), step(srv, "curl localhost:8000/products", LAB),
                                                step(srv, 'curl "localhost:8000/products?maxPrice=5000"', LAB), step(srv, "curl localhost:8000/products/2", LAB),
                                                step(srv, "curl -i localhost:8000/products/9", LAB),
                                                step(srv, "curl -i -X POST localhost:8000/products", LAB), step(srv, "curl -i -X POST localhost:8000/orders " + J, LAB)]}
    SC["practice"]["stopped"] = stop(srv)
    SC["wc_practice"] = {"cmd": "wc -l shop_server.py", "out": once("wc -l shop_server.py", LAB)}

    # ---- the project ----
    SC["init"] = {"cmd": "uv init --no-package shop-api", "out": once("uv init --no-package shop-api", H)}
    SC["ls"] = {"cmd": "ls", "out": once("ls", C)}
    SC["ls_a"] = {"cmd": "ls -a", "out": once("ls -a", C)}
    SC["cat_main0"] = {"cmd": "cat main.py", "out": once("cat main.py", C)}
    SC["cat_toml0"] = {"cmd": "cat pyproject.toml", "out": once("cat pyproject.toml", C)}
    SC["zsh"] = [{"cmd": "uv add fastapi[standard]", "out": zsh_line("uv add fastapi[standard]", C)}]
    SC["bash_echo"] = {"cmd": "echo fastapi[standard]", "out": once("echo fastapi[standard]", C),
                       "zsh": zsh_line("echo fastapi[standard]", C)}
    SC["add"] = {"cmd": 'uv add "fastapi[standard]"', "out": once('uv add "fastapi[standard]"', C)}
    SC["cat_toml"] = {"cmd": "cat pyproject.toml", "out": once("cat pyproject.toml", C)}
    SC["cat_pyver"] = {"cmd": "cat .python-version", "out": once("cat .python-version", C)}
    SC["ls2"] = {"cmd": "ls", "out": once("ls", C)}
    RES["versions"] = {
        "uv": once("uv --version", C).strip(),
        "python": once("uv run python --version", C).strip(),
        "fastapi_cli": once("uv run fastapi --version", C).strip(),
        "packages": once("uv run python -c \"import fastapi, pydantic, starlette, uvicorn; print(fastapi.__version__, pydantic.VERSION, starlette.__version__, uvicorn.__version__)\"", C).strip(),
        "curl": once("curl --version", C).splitlines()[0],
        "zsh": subprocess.run(["zsh", "--version"], capture_output=True, text=True).stdout.strip(),
    }

    # ---- the smallest app, then the lesson's main.py, while the server keeps running ----
    save("main.py", HOME_ONLY)
    RES["files"]["home_only"] = HOME_ONLY
    srv, first, _ = server("uv run fastapi dev", C, "Application startup complete")
    dev = {"start": first}
    dev["home"] = [step(srv, "curl localhost:8000/"), step(srv, "curl -i localhost:8000/")]
    dev["to131"] = reload(srv, S131)
    dev["s131"] = [step(srv, c) for c in (
        "curl localhost:8000/products", "curl localhost:8000/", "curl -i localhost:8000/products", "curl -v localhost:8000/products",
        "curl -i localhost:8000/products/2", "curl -i localhost:8000/orders", "curl -i -X POST localhost:8000/products",
        'curl "localhost:8000/products?maxPrice=5000"', "curl localhost:8000/products/2", "curl -X POST localhost:8000/orders " + J,
        "curl localhost:8000/openapi.json", "curl -i localhost:8000/docs", "curl -i localhost:8000/openapi.json")]
    # save and the server restarts by itself
    dev["eraser_reload"] = reload(srv, ERASER)
    dev["eraser"] = [step(srv, "curl localhost:8000/products")]
    dev["eraser_back"] = reload(srv, S131)
    dev["eraser_back_curl"] = [step(srv, "curl localhost:8000/products")]
    dev["pen_reload"] = reload(srv, PEN)
    dev["pen"] = [step(srv, "curl localhost:8000/products")]
    dev["pen_back"] = reload(srv, S131)
    dev["pen_back_curl"] = [step(srv, "curl localhost:8000/products")]
    dev["noret_reload"] = reload(srv, NORET)
    dev["noret"] = [step(srv, "curl -i localhost:8000/products"), step(srv, "curl localhost:8000/")]
    dev["noret_back"] = reload(srv, S131)
    dev["syntax_reload"] = reload(srv, SYNTAX, "SyntaxError")
    time.sleep(1.5)
    dev["syntax_reload"] += srv.new(0.5)
    # the reloader still holds port 8000 but no app answers: curl waits until Ctrl+C (or -m seconds)
    hang = P("curl localhost:8000/products", C)
    time.sleep(4)
    hang.ctrl_c()
    dev["syntax"] = [{"cmd": "curl localhost:8000/products", "out": hang.done(10), "waited": "4 s, then Ctrl+C", "server": srv.new(0.3)},
                     step(srv, "curl -m 5 localhost:8000/products")]
    dev["syntax_back"] = reload(srv, S131)
    dev["syntax_back_curl"] = [step(srv, "curl localhost:8000/products")]
    # the same command in a second terminal while the first server runs
    two = P("uv run fastapi dev", C)
    two.wait_for("rror", 40)
    dev["second"] = two.rest(30)
    dev["after_second"] = srv.new(0.5)
    dev["stopped"] = stop(srv)
    SC["dev"] = dev
    SC["off"] = [{"cmd": "curl localhost:8000/products", "out": once("curl localhost:8000/products")},
                 {"cmd": "curl -i localhost:8000/", "out": once("curl -i localhost:8000/")}]

    # ---- fastapi dev cannot find the file / still finds a renamed app ----
    os.rename(os.path.join(C, "main.py"), os.path.join(C, "server.py"))
    SC["no_main"] = {"cmd": "uv run fastapi dev", "out": once("uv run fastapi dev")}
    srv, first, _ = server("uv run fastapi dev server.py", C, "Application startup complete")
    SC["server_py"] = {"start": first, "steps": [step(srv, "curl localhost:8000/")]}
    SC["server_py"]["stopped"] = stop(srv)
    os.rename(os.path.join(C, "server.py"), os.path.join(C, "main.py"))
    save("main.py", RENAMED)
    srv, first, _ = server("uv run fastapi dev", C, "Application startup complete")
    SC["renamed_app"] = {"start": first, "steps": [step(srv, "curl localhost:8000/")]}
    SC["renamed_app"]["stopped"] = stop(srv)
    save("main.py", S131)

    # ---- the end state is tag s131 ----
    SC["wc_main"] = {"cmd": "wc -l main.py", "out": once("wc -l main.py")}
    final = {f: open(os.path.join(C, f)).read() == git_show(f) for f in ("main.py", "pyproject.toml", ".python-version")}
    RES["final"] = final
    RES["files"]["s131"] = S131
    RES["files"]["pyproject"] = open(os.path.join(C, "pyproject.toml")).read()
    print("final matches s131:", final)


try:
    main()
finally:
    for r in list(LIVE):
        try:
            os.killpg(r.p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    RES["ran_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(HERE, "out", "res.json"), "w") as f:
        json.dump(RES, f, ensure_ascii=False, indent=1)
    print("saved", RES["versions"])
