"""Runs every command of deck 105 for real and saves the outputs to tools/out/res.json.

- The practice server is ../shop_server.py, started with `uv run shop_server.py` in /Users/haneul/http-lab
  (the same home path the other decks show). Each scene starts a fresh server so the order numbers begin at 1.
- The why scene uses 92's folder: /Users/haneul/cafe-server/api/products.json served by `uv run python -m http.server 8000`.
- curl is the system curl; node is Node 26.15.1 (the class version), run as `node main.js` after Prettier.
- The download scene serves shop_server.py from a local copy (the GitHub Pages file does not exist before the merge);
  curl's progress table does not show the host, so the output is the same.
Usage: python3 tools/demo.py   (NODE=/path/to/node26 overrides the node binary)
"""
import json, os, re, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
HOME = "/Users/haneul"
LAB = os.path.join(HOME, "http-lab")
SHOP = os.path.join(HOME, "cafe-server")
NODE = os.environ.get("NODE", "/tmp/node-v26.15.1-linux-x64/bin/node")
ENV = {**os.environ, "HOME": HOME, "NO_COLOR": "1"}
ENV.pop("UV_NATIVE_TLS", None)
for k in list(ENV):
    if "proxy" in k.lower():
        ENV.pop(k)
RES = {"versions": {}, "scenes": {}}

PRODUCTS_92 = """[
  { "id": 1, "name": "스프링노트", "price": 4500, "soldOut": false },
  { "id": 2, "name": "볼펜", "price": 5000, "soldOut": true },
  { "id": 3, "name": "필통", "price": 5500, "soldOut": false },
  { "id": 4, "name": "가위", "price": 4800, "soldOut": false }
]
"""


class Server:
    def __init__(self, cmd, cwd):
        self.log = open(os.path.join("/tmp", "srv105.log"), "w+")
        self.p = subprocess.Popen(cmd, cwd=cwd, shell=True, env=ENV, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(60):
            time.sleep(0.25)
            if subprocess.run("curl -s -o /dev/null localhost:8000/", shell=True).returncode != 7:
                break
        self.pos = self.size()
        self.first = self.read_all()

    def size(self):
        self.log.flush()
        return os.path.getsize(self.log.name)

    def read_all(self):
        return [l for l in open(self.log.name).read().splitlines() if "UV_" not in l]

    def new_lines(self):
        time.sleep(0.3)
        txt = open(self.log.name).read()
        out = txt[self.pos:]
        self.pos = len(txt.encode()) if False else len(txt)
        return [l for l in out.splitlines() if l.strip()]

    def stop(self):
        os.killpg(self.p.pid, signal.SIGINT)
        try:
            self.p.wait(5)
        except subprocess.TimeoutExpired:
            os.killpg(self.p.pid, signal.SIGKILL)
        subprocess.run("pkill -INT -f 'shop_server.py|http.server 8000'", shell=True)
        for _ in range(20):
            if subprocess.run("curl -s -o /dev/null localhost:8000/", shell=True, env=ENV).returncode == 7:
                break
            time.sleep(0.25)
        time.sleep(0.3)
        return self.read_all()


def sh(cmd, cwd=LAB):
    """Runs cmd in a pseudo terminal (script), the way a student's terminal shows it."""
    r = subprocess.run(["script", "-qfec", cmd, "/dev/null"], cwd=cwd, env=ENV, capture_output=True)
    return r.stdout.decode().replace("\r\n", "\n").rstrip("\n")


def scene(name, cmds, server=True, cwd=LAB):
    srv = Server("uv run shop_server.py", LAB) if server else None
    srv and srv.new_lines()
    out = []
    for c in cmds:
        o = sh(c, cwd)
        out.append({"cmd": c, "out": o, "server": srv.new_lines() if srv else []})
        print(name, "|", c[:70], "->", o[:60].replace("\n", " / "))
    if srv:
        out.append({"stopped": srv.stop()})
    RES["scenes"][name] = out


def node(name, code):
    d = os.path.join(LAB, "node")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, "main.js")
    open(f, "w").write(code)
    subprocess.run(["prettier", "--write", f], capture_output=True)
    r = subprocess.run([NODE, "main.js"], cwd=d, env=ENV, capture_output=True)
    out = (r.stdout.decode() + r.stderr.decode()).rstrip("\n").replace(d, LAB)
    return {"code": open(f).read(), "out": out}


def main():
    shutil.rmtree(LAB, ignore_errors=True)
    shutil.rmtree(SHOP, ignore_errors=True)
    os.makedirs(LAB)
    os.makedirs(os.path.join(SHOP, "api"))
    open(os.path.join(SHOP, "api", "products.json"), "w").write(PRODUCTS_92)
    RES["versions"] = {"curl": sh("curl --version").splitlines()[0], "python": sh("uv run python --version"), "uv": sh("uv --version"),
                       "zsh": subprocess.run("zsh --version", shell=True, capture_output=True, text=True).stdout.strip(),
        "node": sh(f"{NODE} -v")}

    # ---- why: 92's file server cannot take an order ----
    srv = Server("uv run python -m http.server 8000", SHOP)
    srv.new_lines()
    rows = []
    for c in ["curl localhost:8000/api/products.json",
              """curl -i -X POST localhost:8000/api/products.json -H "Content-Type: application/json" -d '{"name": "딸기볼펜", "price": 6000}'"""]:
        rows.append({"cmd": c, "out": sh(c, SHOP), "server": srv.new_lines()})
    rows.append({"stopped": srv.stop()})
    RES["scenes"]["why"] = rows

    # ---- download and start ----
    pub = "/tmp/pub105"
    shutil.rmtree(pub, ignore_errors=True)
    os.makedirs(os.path.join(pub, "130-http-rest"))
    shutil.copy(os.path.join(CH, "shop_server.py"), os.path.join(pub, "130-http-rest"))
    files = Server(f"python3 -m http.server 8000 --directory {pub}", pub)
    dl = sh("curl -O http://localhost:8000/130-http-rest/shop_server.py", LAB)
    files.stop()
    RES["scenes"]["download"] = [{"cmd": "curl -O https://axroadmap.com/decks/130-http-rest/shop_server.py", "out": dl},
                                 {"cmd": "ls", "out": sh("ls", LAB)}]
    srv = Server("uv run shop_server.py", LAB)
    first = srv.read_all()
    srv.new_lines()
    sh("curl -s localhost:8000/products")
    log = srv.new_lines()
    RES["scenes"]["start"] = [{"cmd": "uv run shop_server.py", "out": "\n".join(first), "server": log}, {"stopped": srv.stop()}]

    J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
    scene("read", [
        "curl localhost:8000/products",
        "curl localhost:8000/products/2",
        "curl -i localhost:8000/products/2",
        "curl -v localhost:8000/products/2",
        "curl -i localhost:8000/products/9",
        'curl "localhost:8000/products?maxPrice=5000"',
        'curl -i "localhost:8000/products?maxPrice=abc"',
        "curl localhost:8000/products?maxPrice=5000",
    ])
    scene("orders", [
        "curl localhost:8000/orders",
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        "curl localhost:8000/orders",
        "curl localhost:8000/orders/1",
        "curl -i -X PATCH localhost:8000/orders/1 " + J('{"status": "완료"}'),
        "curl -i -X PUT localhost:8000/orders/1 " + J('{"productId": 3}'),
        "curl -i -X PUT localhost:8000/orders/1 " + J('{"productId": 3, "qty": 1}'),
        "curl -i -X DELETE localhost:8000/orders/1",
        "curl -i -X DELETE localhost:8000/orders/1",
        "curl -i -X DELETE localhost:8000/products",
        "curl localhost:8000/orders",
    ])
    scene("verbose", [
        "curl -v -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        """curl --json '{"productId": 3, "qty": 1}' localhost:8000/orders""",
        """curl -v --json '{"productId": 4, "qty": 1}' localhost:8000/orders""",
    ])
    scene("errors", [
        """curl -i -X POST localhost:8000/orders -d '{"productId": 1, "qty": 2}'""",
        "curl -i -X POST localhost:8000/orders -H \"Content-Type: application/json\" -d \"{'productId': 1, 'qty': 2}\"",
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2,}'),
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 9, "qty": 2}'),
        "curl localhost:8001/products",
        "curl -i localhost:8000/products",
        "curl -i -X POST localhost:8000/orders " + J('{"productId": 1, "qty": "2"}'),
    ])
    scene("twice", [
        "curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        "curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        "curl localhost:8000/orders",
        "curl -X PATCH localhost:8000/orders/1 " + J('{"status": "완료"}'),
        "curl -X PATCH localhost:8000/orders/1 " + J('{"status": "완료"}'),
        "curl -i -X DELETE localhost:8000/orders/2",
        "curl -i -X DELETE localhost:8000/orders/2",
        "curl localhost:8000/orders",
    ])
    scene("flow", [
        "curl -X POST localhost:8000/orders " + J('{"productId": 1, "qty": 2}'),
        "curl -X POST localhost:8000/orders " + J('{"productId": 3, "qty": 1}'),
        "curl -X POST localhost:8000/orders " + J('{"productId": 4, "qty": 1}'),
        "curl -X PATCH localhost:8000/orders/1 " + J('{"status": "완료"}'),
        "curl -i -X DELETE localhost:8000/orders/3",
        "curl localhost:8000/orders",
    ])

    # zsh (the Mac default shell) reads ? as a file pattern; bash leaves it alone
    srv = Server("uv run shop_server.py", LAB)
    srv.new_lines()
    zr = []
    for c in ["curl localhost:8000/products?maxPrice=5000", 'curl "localhost:8000/products?maxPrice=5000"']:
        # an interactive zsh (zsh -i), fed the line on stdin, prints what the student sees; keep the lines after the echo
        r = subprocess.run(["script", "-qfec", "zsh -f -i", "/dev/null"], cwd=LAB, env=ENV, capture_output=True, input=(c + "\nexit\n").encode())
        raw = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x0f|\x08", "", r.stdout.decode()).replace("\r", "")
        body = raw.split(c, 2)[-1].split("exit")[0]
        lines = [l for l in body.split("\n") if l.strip() and "#" not in l.split()[0]]
        zr.append({"cmd": c, "out": "\n".join(lines), "server": srv.new_lines()})
    srv.stop()
    RES["scenes"]["zsh"] = zr

    # ---- node fetch ----
    srv = Server("uv run shop_server.py", LAB)
    srv.new_lines()
    nr = {}
    nr["get"] = node("get", """async function main() {
  const res = await fetch("http://localhost:8000/products/2");
  console.log(res.status, res.ok);
  const product = await res.json();
  console.log(product);
}

main();
""")
    nr["post"] = node("post", """async function main() {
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
""")
    nr["post_server"] = srv.new_lines()
    nr["nostr"] = node("nostr", """async function main() {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: { productId: 3, qty: 1 },
  });
  console.log(res.status, res.statusText);
  console.log(await res.json());
}

main();
""")
    nr["noheader"] = node("noheader", """async function main() {
  const res = await fetch("http://localhost:8000/orders", {
    method: "POST",
    body: JSON.stringify({ productId: 3, qty: 1 }),
  });
  console.log(res.status, res.statusText);
  console.log(await res.json());
}

main();
""")
    nr["notfound"] = node("notfound", """async function main() {
  const res = await fetch("http://localhost:8000/orders/9", {
    method: "DELETE",
  });
  console.log("여기까지 왔어요");
  console.log(res.status, res.ok);
  console.log(await res.json());
}

main();
""")
    nr["patch"] = node("patch", """async function main() {
  const res = await fetch("http://localhost:8000/orders/1", {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: "완료" }),
  });
  console.log(res.status, await res.json());
}

main();
""")
    nr["server_log"] = srv.new_lines()
    srv.stop()
    nr["off"] = node("off", """async function main() {
  const res = await fetch("http://localhost:8000/products");
  console.log(res.status);
}

main();
""")
    RES["node"] = nr

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(RES, open(os.path.join(HERE, "out", "res.json"), "w"), ensure_ascii=False, indent=1)
    print("saved", RES["versions"])


main()
