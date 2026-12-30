"""Runs FastAPI 25강 (화면과 API를 함께 보기) for real and saves the outputs to tools/out/res.json.

~/shop-api starts as 23강 left it (s217) and gets e2e_reset.py (s224). ~/my-shop is a Vite app with start/my-shop laid over it. Playwright starts both
servers itself, on the ports of the lesson (8000, 5173), so nothing else may use them. The failed run's trace stays in WORK for tools/shots.js.
APP is a my-shop folder with node_modules (vitest, testing library, @playwright/test), CHROMIUM a browser when `npx playwright install` was not run.
Usage: APP=~/my-shop PG_CONTAINER=my-pg REDIS_CONTAINER=my-redis [CHROMIUM=…] python3 tools/demo.py [scene group ...]
"""
import json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from shoplab import ANSI, Lab, edit, step_file

HERE = os.path.dirname(os.path.abspath(__file__))
LESSON = os.path.dirname(HERE)
APP = os.path.realpath(os.path.expanduser(os.environ.get("APP", "~/my-shop")))
lab = Lab(__file__, start="s217", end="s224", api=8000)
lab.env = {k: v for k, v in lab.env.items() if not re.search("CLAUDE|AGENT|^CI$|FORCE_COLOR|UV_NATIVE|NODE_PATH", k)}
lab.env["PATH"] = os.path.dirname(lab.uv) + ":" + lab.env["PATH"]
shop = os.path.join(lab.home, "my-shop")
WORK = os.environ.get("WORK", "/tmp/fullstack")
START, END = os.path.join(LESSON, "start", "my-shop"), os.path.join(LESSON, "project", "my-shop")
LOCAL = '''import config from "./playwright.config";
const browser = process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM, args: ["--no-sandbox"] } : {};
export default { ...config, reporter: [["list"], ["html", { open: "never" }]], use: { ...config.use, launchOptions: browser } };
'''


def read(root, name):
    with open(os.path.join(root, name), encoding="utf-8") as f:
        return f.read()


def put(name, text):
    path = os.path.join(shop, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.remove(path)   # node_modules and the like are hard links to APP
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def app(end=False):
    """my-shop as the start files leave it, or as it stands at the end of the lesson."""
    for root in (START, END) if end else (START,):
        for d, _, fs in os.walk(root):
            for f in fs:
                n = os.path.relpath(os.path.join(d, f), root)
                put(n, read(root, n))
    if not end:
        shutil.rmtree(os.path.join(shop, "e2e"), ignore_errors=True)


def run(name, cmd, cwd=None, keep=True):
    """Runs cmd as a student sees it. The local config only adds the browser's path."""
    real = cmd.replace("npx playwright test", "npx playwright test -c pw.local.ts")
    env = lab.env | {"CHROMIUM": os.environ.get("CHROMIUM", "")}
    env.pop("SECRET_KEY")   # the key is in .env, as on a student's computer
    t = time.time()
    p = subprocess.run(real, shell=True, cwd=cwd or shop, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    text = lab.show(ANSI.sub("", p.stdout)).replace(" -c pw.local.ts", "")
    text = "\n".join(l.rstrip() for l in text.split("\n") if not re.match(r"(\[WebServer\] )?(\(node:|\(Use `node)", l)).strip("\n")
    lab.facts.setdefault("exit", {})[name] = p.returncode
    lab.facts.setdefault("sec", {})[name] = round(time.time() - t, 1)
    if keep:
        lab.keep(name, cmd, text)
    return text, p.returncode


def leave(name):
    """A copy of my-shop as it stands now, for tools/shots.js."""
    to = os.path.join(WORK, name)
    shutil.rmtree(to, ignore_errors=True)
    os.makedirs(WORK, exist_ok=True)
    subprocess.run(["cp", "-al", shop, to], check=True)


def api_file(name, text):
    lab.write(name, text)


# ---------- the two folders ----------
lab.project()
lab.write(".env", read(lab.proj, ".env") + "SECRET_KEY=" + os.urandom(32).hex() + "\n")
lab.sql_file("DROP TABLE IF EXISTS photos;")
lab.sql_file("".join(step_file("s217", f) for f in ("shop.sql", "indexes.sql", "photos.sql", "photos_status.sql")))
subprocess.run(["docker", "exec", lab.pg, "dropdb", "-U", "postgres", "--if-exists", "shop_e2e"], check=True)
os.makedirs(shop)
for f in ("package.json", "package-lock.json", "tsconfig.json", "tsconfig.app.json", "tsconfig.node.json", "index.html", "public", "node_modules"):
    subprocess.run(["cp", "-al", os.path.join(APP, f), shop], check=True)
put("src/main.tsx", read(APP, "src/main.tsx"))
put("pw.local.ts", LOCAL)
app()
for root, tag in ((START, "start"), (END, "end")):
    for d, _, fs in os.walk(root):
        for f in fs:
            n = os.path.relpath(os.path.join(d, f), root)
            lab.code[f"{tag}/{n}"] = read(root, n)
lab.versions()
lab.res["versions"]["node"] = subprocess.run(["node", "-v"], env=lab.env, capture_output=True, text=True).stdout.strip()
for pk in ("vite", "vitest", "@playwright/test", "react"):
    lab.res["versions"]["packages"][pk] = json.loads(read(shop, f"node_modules/{pk}/package.json"))["version"]
SPEC, CONF = lab.code["end/e2e/order.spec.ts"], lab.code["end/playwright.config.ts"]
PRODUCT = "src/components/ProductCard.tsx"


def test_of(title):
    i = SPEC.index(f'test("{title}')
    return SPEC[i:SPEC.index("\n});\n", i) + 5]


HEAD = SPEC[:SPEC.index('test("데이터베이스')]

leave("start")

# ---------- part 1: both green, and together 401 ----------
run("unit", "npx vitest run")
lab.steps("api", ["uv run pytest -q"])
srv = lab.server()
vite = subprocess.Popen("npm run dev", shell=True, cwd=shop, env=lab.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
time.sleep(3)
srv.new_lines(0)
lab.steps("together", ["curl -i localhost:5173/api/orders -H 'Content-Type: application/json' -d '{\"productId\": 1, \"qty\": 1}'"], srv)
lab.steps("products", ["curl localhost:8000/products"], srv)
# ---------- part 2 ----------
put("playwright.config.ts", CONF)
FIRST = 'import { expect, test } from "@playwright/test";\n\n' + test_of("데이터베이스").replace('  await expect(page.getByRole("button", { name: "문구" })).toHaveCount(0);\n', "")
lab.code["v/first.spec.ts"] = FIRST
put("e2e/order.spec.ts", FIRST)
lab.put("e2e_reset.py")
run("busy", "npx playwright test")       # our own server is still on 8000
os.killpg(vite.pid, 15)
srv.stop()
lab.steps("createdb", ["docker exec my-pg createdb -U postgres shop_e2e"])
key = lab.env.pop("SECRET_KEY")
lab.steps("guard", ["uv run e2e_reset.py"])
lab.env["SECRET_KEY"] = key
run("first", "npx playwright test")
run("vitest_e2e", "npx vitest run")
put("vite.config.ts", lab.code["end/vite.config.ts"])
run("vitest_only", "npx vitest run")

# ---------- part 3: the test first, then the login ----------
ORDER = '''test("로그인한 고객은 주문할 수 있어요", async ({ page }) => {
  await page.goto("/");
  await login(page, "haneul");
  await productCard(page, "필통").getByRole("button").click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();
});
'''
lab.code["v/order"] = ORDER
put("e2e/order.spec.ts", HEAD + ORDER)
run("no_login", "npx playwright test")
APPT = lab.code["end/src/App.tsx"]
put("src/App.tsx", APPT)
run("no_header", "npx playwright test")
put(PRODUCT, lab.code["end/" + PRODUCT])
run("order_ok", "npx playwright test")
RELOAD = ORDER.replace("로그인한 고객은 주문할 수 있어요", "새로고침해도 로그인이 남아요").replace('  await productCard(page, "필통").getByRole("button").click();\n  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();\n', '  await page.reload();\n  await expect(page.getByText("haneul 님, 어서 오세요")).toBeVisible();\n')
put("e2e/order.spec.ts", HEAD + RELOAD)
run("reload", "npx playwright test")

# ---------- part 4: the customer and the packing ----------
put("e2e/order.spec.ts", HEAD + test_of("고객의 주문이"))
run("packing", "npx playwright test")

# ---------- part 5: what the made-up answer hid ----------
NOTE = '''test("문구를 누르면 문구만 남아요", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "문구" }).click();
  await expect(page.getByRole("heading", { name: "필통" })).toBeVisible();
});
'''
lab.code["v/note"] = NOTE
put("e2e/order.spec.ts", HEAD + NOTE)
run("note", "npx playwright test")
SAME = re.sub(r', category: "[^"]+"', "", lab.code["start/src/App.test.tsx"])
lab.code["v/App.test.tsx"] = SAME
put("src/App.test.tsx", SAME)
run("unit_real", "npx vitest run")
app(end=True)
run("unit_end", "npx vitest run")
run("tsc", "npx tsc -b")
leave("end")
run("all", "npx playwright test")

# ---------- part 6: six faults, three kinds of tests ----------
ORD, DB = step_file("s217", "orders.py"), step_file("s217", "db.py")
FAULT = {
    "header": (PRODUCT, [(", ...authHeader() }", " }")]),
    "url": (PRODUCT, [('fetch("/api/orders"', 'fetch("/api/order"')]),
    "commit": ("db.py", [("    with connect() as conn:\n        yield conn\n", "    conn = pool.getconn()\n    try:\n        yield conn\n    finally:\n        pool.putconn(conn)\n")]),
    "where": ("orders.py", [("WHERE orders.user_id = %s AND orders.id < %s", "WHERE orders.id < %s"), ('(user["id"], before, limit)', "(before, limit)")]),
    "total": ("src/components/Cart.tsx", [("sum + c.price * c.qty", "sum + c.price")]),
}
grid = lab.facts["grid"] = {}
put("playwright.config.ts", CONF)
for f, (name, edits) in FAULT.items():
    py = name.endswith(".py")
    good = step_file("s217", name) if py else lab.code.get("end/" + name) or lab.code["start/" + name]
    bad = edit(good, *edits)
    lab.code["fault/" + f] = bad
    api_file(name, bad) if py else put(name, bad)
    row = grid[f] = {}
    if py:
        o = lab.sh("uv run pytest -q")
        lab.keep("api_" + f, "uv run pytest -q", o)
        row["api"] = [int((re.search(r"(\d+) " + w, o) or [0, 0])[1]) for w in ("passed", "failed")]
    else:
        o, _ = run("unit_" + f, "npx vitest run")
        row["unit"] = [int((re.search(r"Tests .*?(\d+) " + w, o) or [0, 0])[1]) for w in ("passed", "failed")]
    o, _ = run("e2e_" + f, "npx playwright test")
    row["e2e"] = [int((re.search(r"^\s+(\d+) " + w, o, re.M) or [0, 0])[1]) for w in ("passed", "failed")]
    if f in ("header", "commit"):   # for shots.js: the report that holds the trace
        keep = os.path.join(WORK, "report-" + f)
        shutil.rmtree(keep, ignore_errors=True)
        shutil.copytree(os.path.join(shop, "playwright-report"), keep)
    api_file(name, good) if py else put(name, good)
    print(f, row, flush=True)
lab.facts["orders_left"] = lab.psql("", ["SELECT count(*) FROM orders"], db="shop_demo", keep=False)[0]
lab.save()
