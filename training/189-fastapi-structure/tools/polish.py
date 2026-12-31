"""Runs the last part of FastAPI 11강 (/docs 다듬기) for real and saves it to tools/out/polish.json.

It starts from the lesson's end code (s189), adds only what the docs show (a summary, a description, examples, the 404) and checks
that every answer stays the same. What /docs shows is read by tools/swagger.cjs from the real Swagger UI bundle; no browser is used.
s189 itself does not change: the added lines never touch a line that a later lesson edits, so a student may keep them.
Never point it at a database whose data you need: it loads 136's shop.sql, which DROPS the tables products and orders.
Usage: python3 tools/polish.py   env: UV, API_PORT (8000), PG_PORT (5432), PG_CONTAINER (my-pg), NODE_PATH (swagger-ui-dist, jsdom)
"""
import json, os, shutil, signal, subprocess, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
S189 = os.path.join(HERE, "..", "..", "131-fastapi-first", "tools", "shop-api-steps", "s189")
UV = os.environ.get("UV") or shutil.which("uv")
API, PG_PORT, PG = os.environ.get("API_PORT", "8000"), os.environ.get("PG_PORT", "5432"), os.environ.get("PG_CONTAINER", "my-pg")
W = os.path.realpath(tempfile.mkdtemp(prefix="p189-"))
P = os.path.join(W, "shop-api")
real = lambda t: t.replace("localhost:8000", "localhost:" + API).replace("port=5432", "port=" + PG_PORT)
ENV = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
J = lambda d: "-H \"Content-Type: application/json\" -d '" + d + "'"
SAME = ["curl localhost:8000/products", "curl localhost:8000/products/9", "curl -X POST localhost:8000/orders " + J('{"productId": 2, "qty": 1}'),
        "curl localhost:8000/products/2"]
NO_NAME = "curl -i -X POST localhost:8000/products " + J('{"price": 5500}')
OPS = {"read_product": "read_product_products__product_id__get", "create_product": "create_product_products_post"}


def read(f):
    return open(os.path.join(P, f)).read()


def swap(text, *pairs):
    for a, b in pairs:
        assert text.count(a) == 1, (text.count(a), a)
        text = text.replace(a, b)
    return text


def ask(cmd):
    return subprocess.run(real(cmd), shell=True, capture_output=True, text=True).stdout.replace("\r\n", "\n").rstrip("\n")


def shows():
    """What /docs shows for the two operations, as the real Swagger UI writes it."""
    f = os.path.join(W, "openapi.json")
    open(f, "w").write(ask("curl -s localhost:8000/openapi.json"))
    return {k: json.loads(subprocess.run(["node", os.path.join(HERE, "swagger.cjs"), f, op], capture_output=True, text=True, check=True).stdout.splitlines()[-1])
            for k, op in OPS.items()}


class Server:
    def __enter__(self):
        self.log = open(os.path.join(W, "srv.log"), "w+")
        self.p = subprocess.Popen([UV, "run", "fastapi", "dev", "--port", API], cwd=P, env=ENV, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(240):
            if ask("curl -s -m 2 localhost:8000/"):
                return self
            time.sleep(0.5)
        raise SystemExit(self.text()[-1500:])

    def text(self):
        return open(self.log.name).read()

    def __exit__(self, *a):
        os.killpg(self.p.pid, signal.SIGINT)
        self.p.wait(30)


def save(files):
    for f, t in files.items():
        open(os.path.join(P, f), "w").write(t)


shutil.copytree(S189, P)
open(os.path.join(P, "README.md"), "w").close()
save({".env": real(read(".env.example").replace("여기에_비밀번호", "cafe1234"))})
with open(os.path.join(P, "shop.sql")) as f:
    subprocess.run(["docker", "exec", "-i", PG, "psql", "-q", "-U", "postgres", "-d", "shop_demo"], stdin=f, check=True, capture_output=True)
subprocess.run([UV, "sync", "-q"], cwd=P, env=ENV, check=True)

GET = '@router.get("/{product_id}")\n'
words = ('@router.get(\n    "/{product_id}",\n    summary="상품 하나 보기",\n'
         '    description="목록에서 받은 id를 주소에 넣어요. 품절인 상품도 보여 줘요.",\n')
products1 = swap(read("products.py"), (GET, words + ")\n"))
products2 = swap(read("products.py"), (GET, words + '    responses={404: {"model": ErrorBody, "description": "그 번호의 상품이 없어요"}},\n)\n'),
              ("from models import Product, ProductIn", "from models import ErrorBody, Product, ProductIn"))
models1 = swap(read("models.py"), ("class ProductIn(BaseModel):\n    name: str\n    price: int = Field(gt=0)\n",
                                   'class ProductIn(BaseModel):\n    name: str = Field(examples=["젤펜세트"])\n    price: int = Field(gt=0, examples=[5500])\n'))
models2 = models1 + '\n\nclass ErrorBody(BaseModel):\n    detail: str = Field(examples=["9번 상품은 없어요"])\n'
RES = {"code": {"words": {"products.py": products1}, "examples": {"models.py": models1}, "errors": {"products.py": products2, "models.py": models2}}, "docs": {}}

for step, files in (("before", {}), ("words", {"products.py": products1}), ("examples", {"models.py": models1}), ("errors", {"models.py": models2, "products.py": products2})):
    save(files)
    with Server() as srv:
        got = [{"cmd": c, "out": ask(c)} for c in SAME]
        assert step == "before" or got == RES["same"], (step, got)
        RES["same"] = got
        RES["docs"][step] = shows()
        if step == "examples":
            RES["no_name"] = {"cmd": NO_NAME, "out": ask(NO_NAME)}
    print(step, "same answers,", {k: (v["summary"], [r["code"] for r in v["responses"]]) for k, v in RES["docs"][step].items()})

# the 404 stays in the docs when the code no longer sends it: a documented answer is not a checked one
save({"products.py": swap(products2, ('    product = conn.execute(sql, (product_id,)).fetchone()\n    if product is None:\n        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")\n',
                                "    product = conn.execute(sql, (product_id,)).fetchone()\n"))})
with Server() as srv:
    RES["no_raise"] = {"cmd": "curl -i localhost:8000/products/9", "out": ask("curl -i localhost:8000/products/9"), "codes": [r["code"] for r in shows()["read_product"]["responses"]],
                       "error": [l for l in srv.text().split("\n") if "ResponseValidationError" in l][-1].strip()}
# ErrorBody used in products.py but not imported
save({"products.py": products2.replace("import ErrorBody, Product", "import Product")})
r = subprocess.run([UV, "run", "python", "-c", "import main"], cwd=P, env=ENV, capture_output=True, text=True)
RES["no_import"] = r.stderr.strip().split("\n")[-1]
RES["versions"] = {"python": subprocess.run([UV, "run", "python", "--version"], cwd=P, env=ENV, capture_output=True, text=True).stdout.strip(),
                   "fastapi": subprocess.run([UV, "run", "python", "-c", "import fastapi; print(fastapi.__version__)"], cwd=P, env=ENV, capture_output=True, text=True).stdout.strip(),
                   "uv": subprocess.run([UV, "--version"], capture_output=True, text=True).stdout.split(" (")[0].strip(),
                   "server": subprocess.run(["docker", "exec", PG, "psql", "-U", "postgres", "-tAc", "SHOW server_version"], capture_output=True, text=True).stdout.split(" ")[0],
                   "swagger_ui": RES["docs"]["errors"]["read_product"]["swagger_ui"]}
text = json.dumps(RES, ensure_ascii=False, indent=1).replace("localhost:" + API, "localhost:8000")
assert W not in text
open(os.path.join(HERE, "out", "polish.json"), "w").write(text + "\n")
shutil.rmtree(W, ignore_errors=True)
print("no raise:", RES["no_raise"]["out"].split("\n")[0], RES["no_raise"]["error"], "| no import:", RES["no_import"])
print("saved", RES["versions"])
