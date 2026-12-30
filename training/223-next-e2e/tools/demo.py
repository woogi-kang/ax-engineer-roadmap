"""Runs the scenes of the deck in copies of next-cafe and saves the real output to tools/out/<name>.txt.

Usage: APP=~/next-cafe CAFE=~/cafe-server python3 tools/demo.py [scene ...]
APP has node_modules with @playwright/test. Each scene copies start/ + project/ into its own folder, changes one thing, builds when the
app changed, and runs Playwright on its own port, so scenes run side by side. The python notice server is started once on 8000.
CHROMIUM=/path uses another Chromium than the one `npx playwright install chromium` downloads.
"""
import concurrent.futures as cf, itertools, os, re, shutil, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LESSON = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
APP = os.path.realpath(os.path.expanduser(os.environ.get("APP", "~/next-cafe")))
CAFE = os.path.realpath(os.path.expanduser(os.environ.get("CAFE", "~/cafe-server")))
WORK = os.environ.get("WORK", "/tmp/e2e-scenes")
SPEC, FORM, QTY, API = "e2e/order.spec.ts", "components/OrderForm.tsx", "components/QtyButton.tsx", "lib/order-api.ts"
ENV = {k: v for k, v in os.environ.items() if not re.search("CLAUDE|AGENT|^CI$|FORCE_COLOR", k)} | {"NO_COLOR": "1", "NEXT_TELEMETRY_DISABLED": "1"}
LOCAL = '''import config from "./playwright.config";
const [notice, next] = config.webServer as { command: string; url: string }[];
const port = process.env.E2E_PORT;
export default {
  ...config,
  reporter: [["list"], ["html", { open: "never" }]],
  use: { ...config.use, baseURL: `http://localhost:${port}`, launchOptions: process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM, args: ["--no-sandbox"] } : {} },
  webServer: [...(process.env.NO_NOTICE ? [] : [notice]), { ...next, command: `npm run start -- -p ${port}`, url: `http://localhost:${port}` }],
};
'''
HEAD = 'import { writeFile } from "node:fs/promises";\nimport { expect, test } from "@playwright/test";\n\ntest.beforeEach(async () => {\n  await writeFile("data/orders.e2e.json", "[]");\n});\n\n'
RESET = 'test.beforeEach(async () => {\n  await writeFile("data/orders.e2e.json", "[]");\n});\n\n'
ONE = {
    "strict": '''test("아메리카노 담기", async ({ page }) => {
  await page.goto("/menu");
  await page.getByRole("button", { name: "+" }).click();
});
''',
    "twice": '''test("장바구니의 값", async ({ page }) => {
  await page.goto("/menu?q=아메리카노");
  await page.getByRole("button", { name: "+" }).dblclick();
  await page.getByRole("link", { name: "장바구니 2잔" }).click();
  await expect(page.getByText("9000원", { exact: true })).toBeVisible();
});
''',
    "visible": '''async function order(page: Page) {
  await page.goto("/menu?q=모카");
  await page.getByRole("button", { name: "+" }).click();
  await page.getByRole("link", { name: "장바구니 1잔" }).click();
  await page.getByPlaceholder("주문하는 분 이름").fill("하늘");
  await page.getByRole("button", { name: "주문하기" }).click();
}

test("바로 묻기", async ({ page }) => {
  await order(page);
  expect(await page.getByText("1번 주문을 받았어요").isVisible()).toBe(true);
});

test("기다리며 묻기", async ({ page }) => {
  await order(page);
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();
});
''',
}
# name: (edits [(file, old, new)], whole spec or None, playwright arguments, runs, extra environment)
S = {
    "all": ([], None, [], 1, {}),
    "bug_items": ([(FORM, 'name="items"', 'name="cart"')], None, [], 1, {}),
    "bug_hidden": ([(QTY, 'className="mt-4 flex items-center"', 'className="hidden mt-4 flex items-center"')], None, [], 1, {}),
    "bug_url": ([(API, 'fetch("/api/orders")', 'fetch("/api/order")')], None, [], 1, {}),
    # before part 4: no beforeEach and no ORDERS_FILE, so the test writes into data/orders.json. Run it alone: python3 tools/demo.py no_reset
    "no_reset": ([(SPEC, 'import { writeFile } from "node:fs/promises";\n', ""), (SPEC, RESET, ""), ("playwright.config.ts", '      env: { ORDERS_FILE: "orders.e2e.json" },\n', "")], None, ["-g", "두 잔을"], 2, {}),
    "parallel": ([], None, ["--fully-parallel", "--workers=4"], 1, {}),
    # the student's own command: build, both servers, the tests (port 3002). Run each alone: python3 tools/demo.py full
    "first": ([("playwright.config.ts", '      env: { ORDERS_FILE: "orders.e2e.json" },\n', "")], "FIRST", [], 1, {}),
    "full": ([], None, [], 1, {}),
    # the notice server is off. Run it alone too: python3 tools/demo.py no_notice
    "no_notice": ([], None, [], 1, {"NO_NOTICE": "1"}),
    "strict": ([], HEAD + ONE["strict"], [], 1, {}),
    "twice": ([], HEAD + ONE["twice"], [], 1, {}),
    "visible": ([], HEAD.replace("expect, test }", "expect, test, type Page }") + ONE["visible"], [], 1, {}),
}
ALONE = ("full", "first", "no_reset", "no_notice")   # these start (or miss) the notice server themselves
ports = itertools.count(3101)


def sh(cmd, cwd, env, t=110):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=t)
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", r.stdout + r.stderr).replace(cwd, "/home/me/next-cafe"), r.returncode


def save(name, text):
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(l.rstrip() for l in text.strip("\n").split("\n") if not re.match(r"\[WebServer\]|\(node:|\(Use `node", l)) + "\n")


def prepare(name, edits=(), spec=None):
    """Copies the app (node_modules as hard links) and builds it when it is not there yet."""
    app = os.path.join(WORK, name, "next-cafe")
    shutil.rmtree(os.path.join(WORK, name), ignore_errors=True)
    os.makedirs(app)
    for f in ("package.json", "package-lock.json", "tsconfig.json", "eslint.config.mjs", "public", "node_modules"):
        subprocess.run(["cp", "-al", os.path.join(APP, f), app], check=True)
    for part in ("start", "project"):
        shutil.copytree(os.path.join(LESSON, part), app, dirs_exist_ok=True)
    shutil.copy(os.path.join(app, ".env.example"), os.path.join(app, ".env.local"))
    for f, old, new in edits:
        p = os.path.join(app, f)
        s = open(p, encoding="utf-8").read()
        assert s.count(old) == 1, (name, f, s.count(old))
        open(p, "w", encoding="utf-8").write(s.replace(old, new))
    if spec == "FIRST":   # the first test alone, as part 2 has it
        s = open(os.path.join(app, SPEC), encoding="utf-8").read()
        i = s.index('test("품절인')
        spec = 'import { expect, test } from "@playwright/test";\n\n' + s[i:s.index("});\n", i) + 4]
    if spec:
        open(os.path.join(app, SPEC), "w", encoding="utf-8").write(spec)
    open(os.path.join(app, "pw.local.config.ts"), "w").write(LOCAL)
    return app


def run(name, port):
    edits, spec, args, runs, extra = S[name]
    app = prepare(name, edits, spec)
    env = ENV | extra | {"E2E_PORT": str(port)}
    if name in ("full", "first", "no_reset"):
        os.symlink(CAFE, os.path.join(WORK, name, "cafe-server"))
        open(os.path.join(app, "pw.local.config.ts"), "w").write(LOCAL.split("const [notice")[0] + "export default { ...config, use: { ...config.use, launchOptions: process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM, args: ['--no-sandbox'] } : {} } };")
        codes = []
        for i in range(runs):
            text, code = sh(["npx", "playwright", "test", "-c", "pw.local.config.ts", *args], app, env)
            save(name + (str(i + 1) if runs > 1 else ""), text + f"\n[exit {code}]")
            codes.append(code)
        if name == "no_reset":
            shutil.copy(os.path.join(app, "data/orders.json"), os.path.join(OUT, "my_orders.json"))
        return name, codes, re.findall(r"\d+ (?:passed|failed)", text)
    text, code = sh(["npm", "run", "build"], app, env)
    assert code == 0, text
    if name == "bug_items":
        save("build", text)
        t, c = sh(["npx", "tsc", "--noEmit"], app, env)
        save("tsc", t + f"[exit {c}]")
        t, c = sh(["npx", "eslint", "components", "app"], app, env)
        save("eslint", t + f"[exit {c}]")
    codes = []
    for i in range(runs):
        text, code = sh(["npx", "playwright", "test", "-c", "pw.local.config.ts", *args], app, env)
        save(name + (str(i + 1) if runs > 1 else ""), text + f"\n[exit {code}]")
        codes.append(code)
    return name, codes, re.findall(r"\d+ (?:passed|failed)", text)


if __name__ == "__main__":
    names = sys.argv[1:] or [n for n in S if n not in ALONE]
    server = None
    try:
        if len(names) == 1 and names[0] in ALONE:
            print(*run(names[0], 3100))
            sys.exit()
        urllib.request.urlopen("http://localhost:8000/api/notice.json", timeout=2)
    except OSError:
        server = subprocess.Popen(["python3", "-m", "http.server", "8000"], cwd=CAFE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
    try:
        with cf.ThreadPoolExecutor(3) as ex:
            for r in ex.map(run, names, (3002 if n == "bug_items" else next(ports) for n in names)):
                print(*r, flush=True)
    finally:
        if server:
            server.kill()
