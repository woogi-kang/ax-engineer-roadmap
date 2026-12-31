"""README의 실습을 적힌 순서대로 start에 적용해 봐요. python3 follow.py 228 (training 폴더에서, 환경 변수는 api-run.sh와 같음)"""
import glob, os, re, shutil, sys
sys.path.insert(0, "tools")
from formatlab import Lab
n = sys.argv[1]; ch = glob.glob(f"{n}-*")[0]
os.makedirs("/tmp/fo/tools", exist_ok=True)
lab = Lab(os.path.abspath(ch) + "/tools/x.py"); lab.out = "/tmp/fo"; NUM = [0]
MD = open(ch + "/README.md", encoding="utf-8").read(); B = re.findall(r"```(?:\w+)?\n(.*?)```", MD, re.S)
def blk(start): 
    h = [b.rstrip("\n") for b in B if b.startswith(start)]; assert h, start; return h[0]
d = lab.make("start")
rd = lambda f: open(f"{d}/{f}", encoding="utf-8").read()
def wr(f, s): open(f"{d}/{f}", "w", encoding="utf-8").write(s)
def ed(f, *ps):
    s = rd(f)
    for a, b in ps: assert a in s, (f, a); s = s.replace(a, b)
    wr(f, s)
def cp(*fs): [shutil.copy(f"{ch}/project/{f}", d) for f in fs]
def test(tag):
    lab.seed(d); r = lab.sh(d, "uv run pytest"); print(f"[{tag}]", [l for l in r.split("\n") if " passed" in l or " failed" in l or l.startswith(("FAILED", "ERROR"))][-14:], flush=True)
def curls(tag, *cs, log=None):
    with lab.server(d) as s:
        t = s.tokens()
        for c in cs: print(f"[{tag}]", c[:110], "\n   =>", lab.sh(d, c, **t).strip().split("\n")[0 if "-i " in c and False else -1][:300], (re.findall(r"HTTP/1.1 (\d+)", lab.sh(d, c, **t)) if "-i " in c else ""), flush=True)
        if log: print("   log:", [l for l in s.lines(log)][:2])
def bash(start): return [l for l in blk(start).split("\n") if l.startswith("curl")]
def fn(f, name, new):
    """함수 하나를 데코레이터부터 통째로 바꿔요"""
    s = rd(f); i = s.index(f"def {name}("); i = s.rindex("\n\n\n", 0, i) + 3; j = s.find("\n\n\n", i); wr(f, s[:i] + new + (s[j:] if j > 0 else "\n"))
test("start")
if n == "228":
    curls("2", *bash("curl localhost:8000/products/2"))
    ed("models.py", ("class Product(BaseModel):", blk("class ProductPatch(BaseModel):\n    name: str | None = None") + "\n\n\nclass Product(BaseModel):"))
    ed("products.py", ("from models import Product, ProductIn\n", "from models import Product, ProductIn, ProductPatch\n"), ("change = [", blk("SET = {") + "\nchange = ["), ('@router.delete("/{product_id}"', blk('@router.patch("/{product_id}"') + '\n\n\n@router.delete("/{product_id}"'))
    curls("3", *bash("curl -i -X PATCH localhost:8000/products/2"), log="NotNullViolation")
    ed("products.py", ("changes = body.model_dump()", "changes = body.model_dump(exclude_unset=True)")); curls("3b", *bash("curl -i -X PATCH localhost:8000/products/2"))
    s = rd("models.py"); s = s.replace(blk("class ProductPatch(BaseModel):\n    name: str | None = None"), blk("class ProductPatch(BaseModel):\n    name: str | MISSING")); s = re.sub(r"from pydantic import .*", blk("from pydantic import MISSING"), s, count=1); wr("models.py", s)
    curls("4", *[l for l in B if '{"price": null}' in l][0].strip().split("\n"))
    ed("products.py", ('@router.delete("/{product_id}"', blk('@router.get("/{product_id}/sale"') + '\n\n\n@router.delete("/{product_id}"')); curls("5", *bash('curl "localhost:8000/products/1/sale'))
    ed("products.py", ("    return sale", blk("    try:\n        ProductIn") + "\n    return sale")); wr("products.py", "from pydantic import ValidationError\n" + rd("products.py")); curls("5b", *bash('curl "localhost:8000/products/1/sale'))
    ed("models.py", ("class Token(BaseModel):", blk("class Night") + "\n\n\nclass Token(BaseModel):")); wr("alerts.py", blk("from fastapi import APIRouter\n\nfrom models import Alerts") + "\n"); ed("main.py", ("import auth\n", "import alerts\nimport auth\n"), ("app.include_router(shop.router)\n", "app.include_router(shop.router)\napp.include_router(alerts.router)\n"))
    curls("6", *bash("curl localhost:8000/alerts")); ed("alerts.py", ("model_copy()", "model_copy(deep=True)")); curls("6b", *bash("curl localhost:8000/alerts"))
    cp("test_patch.py", "try_copy.py", "try_nested.py", "try_dump.py"); test("7"); print(lab.sh(d, "uv run try_dump.py")[-300:])
    ed("products.py", ("exclude_unset=True", "exclude_none=True")); test("7 exclude_none")
if n == "229":
    ed("models.py", ("class ProductIn(BaseModel):", blk("class Page[T]") + "\n\n\nclass ProductIn(BaseModel):"))
    s = rd("orders.py"); s = re.sub(r"(from models import .*)", r"\1, Page", s, count=1).replace("-> list[OrderLine]", "-> Page[OrderLine]"); i = s.index('    if user["isAdmin"]:'); j = s.index("\n\n\n", i); wr("orders.py", s[:i] + blk('    if user["isAdmin"]') + s[j:])
    test("3, 6 failed여야 함"); curls("3", 'curl "localhost:8000/orders?limit=2&before=3" -H "Authorization: Bearer $TOKEN"')
    s = rd("orders.html"); assert "let lastId = null;" in s; s = s.replace("let lastId = null;", "let nextBefore = null;"); i = s.index("  async function loadOrders()"); j = s.index("\n  }\n", i) + 4; s = s[:i] + blk("  async function loadOrders") + s[j:]; wr("orders.html", s); print("orders.html 완성 파일과 같음:", s == open(ch + "/project/orders.html", encoding="utf-8").read())
    cp("test_auth.py", "test_codes.py", "test_orders.py", "test_order_pages.py"); test("4")
    ed("models.py", ("class ProductIn(BaseModel):", blk("class NumberedPage") + "\n\n\nclass ProductIn(BaseModel):"))
    s = rd("products.py"); s = re.sub(r"(from fastapi import .*)", r"\1, Query", s, count=1); s = re.sub(r"(from models import .*)", r"\1, NumberedPage", s, count=1); s = re.sub(r"(router = APIRouter\(.*\)\n)", r"\1" + blk("router_v2 =") + "\n", s, count=1); s = s.replace('@router.get("/{product_id}")', blk('@router_v2.get("")') + '\n\n\n@router.get("/{product_id}")', 1); assert '@router.get("", ' in s; s = s.replace('@router.get("", ', '@router.get("", deprecated=True, ', 1); wr("products.py", s)
    ed("main.py", ("app.include_router(products.router)\n", "app.include_router(products.router)\napp.include_router(products.router_v2)\n")); curls("5", *bash('curl "localhost:8000/v2/products'))
    cp("wrapped.py"); keep = rd("main.py"); ed("main.py", ("import shop\n", "import shop\nimport wrapped\n"), ("app.include_router(shop.router)\n", "app.include_router(shop.router)\napp.include_router(wrapped.router)\n")); W = blk("curl localhost:8000/wrapped/products/1").split("\n"); curls("6", *W); ed("wrapped.py", ("        response.status_code = error.status_code\n", "")); curls("6b", *W)
    k = rd("products.py"); i = k.index("def read_product("); p = k[i:].replace("{PRODUCT_COLS}", "{PRODUCT_COLS}, cost", 1); wr("products.py", k[:i] + p); curls("7", "curl localhost:8000/products/1"); wr("products.py", "from fastapi.responses import JSONResponse\n" + k[:i] + p.replace("return product\n", "return JSONResponse(product)\n", 1)); curls("7b", "curl localhost:8000/products/1"); wr("products.py", k); cp("test_format.py"); test("8")
if n == "230":
    E1 = blk("from fastapi import HTTPException\nfrom fastapi.responses"); wr("errors.py", E1 + "\n"); cp("orders.py", "products.py", "auth.py", "report.py", "health.py"); test("3")
    head, cls = E1.split("\n\n\n"); wr("errors.py", head + "\n\n" + blk("OURS = {") + "\n\n\n" + cls + "\n\n\n" + blk("def answer") + "\n")
    s = rd("logs.py"); s = s.replace("from fastapi.responses import JSONResponse", "from errors import answer"); s = re.sub(r"(    number = .*\n)", r"\1    request.state.number = number\n", s, count=1); i = s.index("        log.exception("); j = s.index("    ms = "); wr("logs.py", s[:i] + blk("        log.exception") + "\n" + s[j:])
    s = rd("main.py"); i = s.index("@app.exception_handler(PoolTimeout)"); j = s.index("\n\n\n", i); im, _, imp2, _, h1 = blk("from starlette.exceptions").partition("\n\n")[0], 0, "from errors import on_database_down, on_http_error", 0, blk("from starlette.exceptions").split("\n\n")[2]; s = s[:i] + h1 + s[j:]; s = s.replace("import JSONResponse, RedirectResponse", "import RedirectResponse"); wr("main.py", im + "\n" + imp2 + "\n" + s)
    C2 = bash('curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json \'{"productId": 2}\''); curls("4", *C2); k = rd("main.py"); ed("main.py", ("from starlette.exceptions import", "from fastapi import")); curls("4b", "curl localhost:8000/product"); wr("main.py", k)
    ed("errors.py", ("class ShopError", blk("MESSAGES = {") + "\n\n\nclass ShopError"), ("def on_database_down", blk("def on_wrong_input") + "\n\n\ndef on_database_down")); ed("main.py", ("from errors import on_database_down, on_http_error", "from errors import on_database_down, on_http_error, on_wrong_input\nfrom fastapi.exceptions import RequestValidationError"), ("app.add_exception_handler(PoolTimeout", blk("app.add_exception_handler(RequestValidationError") + "\napp.add_exception_handler(PoolTimeout")); curls("5", *bash('curl localhost:8000/products -H'))
    s = rd("shop.html"); i = s.index("  async function failed(res) {\n") + len("  async function failed(res) {\n"); s = s[:i] + blk("    const problem =") + "\n" + s[i:]; i = s.index("    if (res.status >= 500)"); j = s.index("\n  }\n", i) + 1; s = s[:i] + blk("    if (problem.code") + "\n" + s[j:]; wr("shop.html", s); print("shop.html 완성 파일과 같음:", s == open(ch + "/project/shop.html", encoding="utf-8").read())
    ed("errors.py", ("class ShopError", blk("class Field(BaseModel)") + "\n\n\nclass ShopError")); s = rd("main.py").replace("import on_database_down,", "import ErrorBody, on_database_down,"); s = re.sub(r"app = FastAPI\(.*\)\n", blk("app = FastAPI(") + "\n", s, count=1); wr("main.py", s)
    k = rd("products.py"); s = k; i = s.index("def read_product("); i = s.index("\n", i) + 1; wr("products.py", s[:i] + "    stock = 10 / (product_id - 4)\n" + s[i:]); curls("8", *bash("curl localhost:8000/products/4"), log="ZeroDivisionError"); wr("products.py", k)
    cp("test_errors.py"); test("9")
if n == "231":
    curls("2", *bash('curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json \'{"productId": 1, "Qty"'))
    s = rd("models.py"); i = s.index("class "); s = s[:i] + blk('class InModel(BaseModel)') + "\n\n\n" + s[i:]
    for m in ("ProductIn", "ProductPatch", "OrderIn", "OrderPatch", "UserIn"): assert f"class {m}(BaseModel)" in s; s = s.replace(f"class {m}(BaseModel)", f"class {m}(InModel)")
    s = re.sub(r"from pydantic import (.*)", r"from pydantic import \1, ConfigDict", s, count=1); wr("models.py", s); ed("errors.py", ('    "string_too_short"', blk('    "extra_forbidden"') + '\n    "string_too_short"')); curls("3", *bash('curl localhost:8000/orders -H "Authorization: Bearer $TOKEN" --json \'{"productId": 1, "Qty"')[:1]); test("3")
    s = rd("models.py"); s = "from typing import Annotated\n" + re.sub(r"from pydantic import (.*)", r"from pydantic import \1, StringConstraints", s, count=1); i = s.index("class InModel"); s = s[:i] + blk("Name = Annotated") + "\n\n\n" + s[i:]
    print("name 줄:", re.findall(r"    name: .*", s)); a, b, c = s.partition("class ProductIn("); c = c.replace("    name: str\n", "    name: Name\n", 1) if "    name: str\n" in c.split("class ")[0] else re.sub(r"    name: str.*", "    name: Name", c, count=1); s = a + b + c; s = s.replace("    name: str | MISSING = MISSING", "    name: Name | MISSING = MISSING"); a, b, c = s.partition("class UserIn("); s = a + b + re.sub(r"    name: str.*", "    name: Name", c, count=1); s = s.replace("class UserIn(", blk("class OrderFilter") + "\n\n\nclass UserIn("); wr("models.py", s)
    wr("db.py", "from typing import Annotated\nfrom psycopg import Connection\n" + rd("db.py").rstrip("\n") + "\n\n\n" + blk("Conn = Annotated") + "\n"); s = rd("auth.py"); wr("auth.py", "from typing import Annotated\n" + s.replace("def get_admin(", blk("CurrentUser = Annotated") + "\n\n\ndef get_admin("))
    s = rd("orders.py"); s = re.sub(r"LAST_ID = .*\n", "", s); wr("orders.py", s); fn("orders.py", "read_orders", blk('@router.get("")\ndef read_orders')); s = rd("orders.py"); wr("orders.py", "from typing import Annotated\nfrom auth import CurrentUser\nfrom db import Conn\nfrom models import OrderFilter\n" + s)
    for f in ("orders.py", "products.py", "auth.py"):
        s = rd(f); s = s.replace('conn=Depends(get_conn, scope="function")', "conn: Conn").replace("user=Depends(get_user)", "user: CurrentUser")
        if f != "orders.py": s = "from db import Conn\n" + s
        s = s.replace("form: OAuth2PasswordRequestForm = Depends()", "form: Annotated[OAuth2PasswordRequestForm, Depends()]").replace("token=Depends(get_token)", "token: Annotated[str, Depends(get_token)]")
        s = s.replace("    page: int = Query(default=1, ge=1),\n    size: int = Query(default=20, ge=1, le=100),\n    conn: Conn,\n", "    conn: Conn,\n    page: int = Query(default=1, ge=1),\n    size: int = Query(default=20, ge=1, le=100),\n"); wr(f, s)
    curls("4", *bash("curl -X PATCH localhost:8000/orders/3")); test("4")
    cp("coupons.py"); ed("main.py", ("import chat\n", "import chat\nimport coupons\n"), ("app.include_router(shop.router)\n", "app.include_router(shop.router)\napp.include_router(coupons.router)\n")); s = rd("models.py"); s = re.sub(r"from pydantic import (.*)", r"from pydantic import \1, AwareDatetime, field_validator, model_validator", s, count=1); s = "from pydantic.alias_generators import to_camel\n" + s; s = s.replace("class UserIn(", blk("class CouponFields") + "\n\n\nclass UserIn("); wr("models.py", s); s = rd("errors.py"); s = re.sub(r"(        name = .*)", r'\1 or "body"', s, count=1); wr("errors.py", s)
    q = bash('curl localhost:8000/coupons'); curls("5", q[0].replace("curl ", "curl -i ").replace("new2027", "a1"), q[0].replace("2027-01-08", "2026-01-08"), q[0].replace('"startsAt": "2027-01-01T00:00:00+09:00"', '"startsAt": "2027-01-01T00:00:00"'), q[0].replace(" new2027 ", "새해!")); k = rd("models.py"); ed("models.py", ("        return value\n", "")); curls("return 없음", q[0], log="NotNullViolation"); wr("models.py", k); test("5")
    P = open(ch + "/project/packing.py", encoding="utf-8").read(); s = rd("packing.py"); cp("models.py", "db.py", "orders.py", "products.py", "auth.py", "chat.py", "errors.py", "main.py"); test("6, 완성 파일로 이름을 바꾸고 packing.py만 그대로"); curls("6", *bash("curl -N -m 2 localhost:8000/packing"))
    i = s.index("            yield ServerSentEvent("); j = s.index("\n", i); wr("packing.py", "from models import Order\n" + s[:i] + blk("            body = Order") + s[j:]); curls("6b", *bash("curl -N -m 2 localhost:8000/packing")); cp("test_rules.py"); test("8")
lab.close()
