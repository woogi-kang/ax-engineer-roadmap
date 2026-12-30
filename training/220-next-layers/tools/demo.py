"""Runs everything deck 220 (풀스택 코드 구조 2강) shows on a real next-layers and saves it to tools/out/res.json.

- PROJ is a fresh copy of ../start with `npm install` done (this script makes it when it is missing). Next.js 16.5.1 runs under
  `npm run dev` on port 3000; the script starts and stops it.
- API is lesson 1's end code already answering GET /menus (default http://127.0.0.1:8020, printed as port 8000), its PostgreSQL
  database in the container my-pg (API_DB) and its Redis database number (API_REDIS).
- There is no browser: the cart's Server Action is called with tools/action.sh, the request the page itself sends.
- Files come from tools/end; the half-done versions in between are made here with small replacements. Paths become /Users/haneul.
Usage (lesson folder, Node.js 26 on PATH): python3 tools/demo.py
"""
import json, os, re, shutil, signal, subprocess, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
START, END = HERE.parent / "start", HERE / "end"
PROJ = Path(os.environ.get("PROJ", "/tmp/next-layers-demo/next-layers"))
API = os.environ.get("API", "http://127.0.0.1:8020")
API_DB, API_REDIS = os.environ.get("API_DB", "layers2_demo"), os.environ.get("API_REDIS", "4")
ENV = {**os.environ, "NEXT_TELEMETRY_DISABLED": "1", "FORCE_COLOR": "0", "NO_COLOR": "1", "COLUMNS": "160"}
RES = {"scenes": {}, "code": {}, "facts": {}}
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def show(t):
    t = ANSI.sub("", t).replace(str(PROJ), "/Users/haneul/practice/next-layers").replace(API, "http://127.0.0.1:8000")
    return re.sub(r"\(node:\d+\)", "(node:4242)", t).rstrip("\n")


def sh(cmd, env=None):
    r = subprocess.run(["bash", "-c", cmd], cwd=PROJ, env={**ENV, **(env or {})}, capture_output=True, text=True)
    return show(r.stdout + r.stderr), r.returncode


def scene(name, *cmds, shown=None):
    """Runs commands and keeps (what the student types, output, exit code)."""
    rows = []
    for k, c in enumerate(cmds):
        out, code = sh(c)
        rows.append({"cmd": (shown[k] if shown else c), "out": out, "code": code})
        print(f"[{name}] $ {rows[-1]['cmd'][:110]}\n{out[:700]}\n")
    RES["scenes"][name] = rows


def put(*files, src=END):
    for f in files:
        (PROJ / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src / f, PROJ / f)


def edit(f, a, b):
    s = (PROJ / f).read_text()
    assert a in s, (f, a)
    (PROJ / f).write_text(s.replace(a, b, 1))


class Dev:
    def __init__(self, env=None, clean=True):
        if clean:
            shutil.rmtree(PROJ / ".next", ignore_errors=True)
        self.log = open("/tmp/next-layers-dev.log", "w+")
        self.p = subprocess.Popen(["npx", "next", "dev"], cwd=PROJ, env={**ENV, **(env or {})}, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(200):
            if "Ready" in self.text():
                break
            time.sleep(0.2)
        time.sleep(0.5)

    def text(self):
        return show(Path("/tmp/next-layers-dev.log").read_text())

    def stop(self):
        os.killpg(self.p.pid, signal.SIGTERM); self.p.wait(); time.sleep(0.5)


def post(body):
    return f"curl -s -w '\\nHTTP %{{http_code}}\\n' localhost:3000/api/orders -H 'Content-Type: application/json' -d '{body}'"


def order(menu, qty):
    return post('{"customer":"하늘","items":[{"menuId":%d,"qty":%d}]}' % (menu, qty))


MIX = '[{"menuId":3,"qty":10},{"menuId":1,"qty":10}]'


def both_mix(name):
    """Mocha 10 and americano 10: 20 cups in one order, 10 on each line."""
    body = post('{"customer":"하늘","items":%s}' % MIX)
    sh("curl -s -o /dev/null localhost:3000/cart")
    scene(name, f"PROJ=$PWD bash {HERE}/action.sh place '{MIX}' 하늘", body, shown=["장바구니에서 모카 10잔과 아메리카노 10잔 주문", body])


def place(menu, qty):
    return f"PROJ=$PWD bash {HERE}/action.sh place '[{{\"menuId\":{menu},\"qty\":{qty}}}]' 하늘"


def place_label(menu, qty):
    return f"장바구니에서 {menu}번 메뉴 {qty}잔 주문"


def both(name, menu, qty):
    sh("curl -s -o /dev/null localhost:3000/cart")
    scene(name, place(menu, qty), order(menu, qty), shown=[place_label(menu, qty), order(menu, qty)])


def files(d, names):
    for f in names:
        RES["code"][f"{d}/{f}"] = ((START if d == "start" else END) / f).read_text()


def setup():
    if not (PROJ / "node_modules").exists():
        PROJ.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(START, PROJ, dirs_exist_ok=True)
        sh("cp .env.example .env.local && npm install --no-audit --no-fund")
    for d in ("app", "components", "data", "lib", "rules"):
        shutil.rmtree(PROJ / d, ignore_errors=True)
        if (START / d).exists():
            shutil.copytree(START / d, PROJ / d)
    put("package.json", "tsconfig.json", "eslint.config.mjs", src=START)
    (PROJ / ".env.local").write_text(f"NEXT_PUBLIC_SHOP_PHONE=02-123-4567\nCAFE_API_URL={API}\n")


def main():
    setup()
    files("start", ["app/cart/actions.ts", "app/api/orders/route.ts", "data/orders.ts", "data/menus.ts", "components/CartList.tsx", "eslint.config.mjs", "package.json", "tsconfig.json"])
    files("end", ["app/cart/actions.ts", "app/api/orders/route.ts", "data/orders.ts", "data/menus.ts", "components/CartList.tsx", "eslint.config.mjs", "package.json", "tsconfig.json", "rules/order.ts", "rules/order.test.ts", "lib/order-api.ts"])
    dev = Dev()

    # part 1: the limit goes into one door only
    scene("schemas", "grep -rn 'const OrderSchema' app")
    scene("first", order(3, 2))
    edit("app/cart/actions.ts", "qty: z.number().int().positive(),", 'qty: z.number().int().positive().max(10, "한 번에 1잔부터 10잔까지예요"),')
    time.sleep(1)
    both("one_door_11", 3, 11)
    both("one_door_99", 3, 99)
    both_mix("one_door_mix")
    both("soldout_before", 2, 1)

    # part 2: rules/order.ts, both doors
    put("rules/order.ts", "app/cart/actions.ts", "app/api/orders/route.ts", "data/orders.ts", "components/CartList.tsx", "lib/order-api.ts")
    time.sleep(1)
    both("two_doors_99", 3, 99)
    both("two_doors_11", 3, 11)
    both_mix("two_doors_mix")
    both("two_doors_soldout", 2, 1)
    scene("two_doors_ok", order(3, 2))
    scene("schemas_after", "grep -rn 'const OrderSchema' app rules", "grep -rn 'rules/order' app components data lib")
    scene("tsc_ok", "npx tsc --noEmit")
    r = subprocess.run(["bash", "-c", f"diff -r {START}/app {PROJ}/app; diff -r {START}/components {PROJ}/components; diff -r {START}/data/orders.ts {PROJ}/data/orders.ts; diff {START}/lib/order-api.ts {PROJ}/lib/order-api.ts"], capture_output=True, text=True).stdout
    RES["facts"]["diff"] = {"add": len(re.findall(r"^> ", r, re.M)), "del": len(re.findall(r"^< ", r, re.M))}
    for f in ("app/cart/actions.ts", "app/api/orders/route.ts", "data/orders.ts", "rules/order.ts"):
        a = START / f
        RES["facts"].setdefault("lines", {})[f] = [len(a.read_text().splitlines()) if a.exists() else 0, len((PROJ / f).read_text().splitlines())]

    # part 3: tests outside Next.js
    scene("load_data", "node -e 'import(\"./data/orders.ts\")'")
    for k, (a, b) in enumerate((("\"@/rules/order\"", "\"../rules/order.ts\""), ("\"./menus\"", "\"./menus.ts\""))):
        edit("data/orders.ts", a, b)   # what stops it next, once the line before is mended
        scene(f"load_data{k + 2}", "node -e 'import(\"./data/orders.ts\")'")
    put("data/orders.ts")
    put("rules/order.test.ts")
    scene("test_plain", "node --test rules/")
    scene("tsc_ext", "npx tsc --noEmit")
    put("package.json", "tsconfig.json")
    scene("test_ok", "npm test")
    scene("tsc_ext_ok", "npx tsc --noEmit")
    edit("rules/order.ts", "if (menu.soldOut) {", "if (false) {")
    scene("test_break", "npm test")
    put("rules/order.ts")
    put("eslint.config.mjs")
    scene("lint_ok", "npx eslint .")
    s = (PROJ / "rules/order.ts").read_text()
    (PROJ / "rules/order.ts").write_text('import { getMenus } from "../data/menus";\n' + s)
    scene("lint_rel", "npx eslint rules")
    (PROJ / "rules/order.ts").write_text('import { updateTag } from "next/cache";\n' + s)
    scene("lint_bad", "npx eslint rules")
    scene("test_next", "npm test")
    (PROJ / "rules/order.ts").write_text('import { readFile } from "node:fs/promises";\n' + s)
    scene("lint_fs", "npx eslint rules")
    (PROJ / "rules/order.ts").write_text(s)

    # part 4: the storage moves to the cafe API
    scene("api_menus", f"curl -s {API}/menus")
    RES["scenes"]["api_menus"][0]["cmd"] = "curl -s localhost:8000/menus"
    scene("openapi", "npm install -D openapi-typescript --no-audit --no-fund", f"npx openapi-typescript {API}/openapi.json -o lib/cafe-api.d.ts", shown=["npm install -D openapi-typescript", "npx openapi-typescript http://127.0.0.1:8000/openapi.json -o lib/cafe-api.d.ts"])
    d = (PROJ / "lib/cafe-api.d.ts").read_text()
    RES["code"]["cafe-api"] = d
    old, new = (START / "data/menus.ts").read_text(), (END / "data/menus.ts").read_text()
    # in the README's order: the type and toMenu go under Menu, getMenus changes, the rest of the old file is still there
    G, A, M = "export async function getMenus", "export async function addMenu", "type ApiMenu"
    half = old.replace('from "next/cache";\n', 'from "next/cache";\nimport type { components } from "@/lib/cafe-api";\n', 1)
    half = half.replace("const FILE", new[new.index(M):new.index(G)] + "const FILE", 1)
    half = half[:half.index(G)] + new[new.index(G):new.index(A)] + half[half.index(A):]
    (PROJ / "data/menus.ts").write_text(half.replace("  return menus.map(toMenu);", "  return menus;"))
    scene("tsc_image", "npx tsc --noEmit")
    (PROJ / "data/menus.ts").write_text(half)
    scene("tsc_image_ok", "npx tsc --noEmit")
    time.sleep(1)
    mark = len(dev.text())
    scene("menu_page", "curl -s -o /dev/null -w 'HTTP %{http_code}\\n' localhost:3000/menu", order(3, 2))
    RES["facts"]["dev_menu"] = [l for l in dev.text()[mark:].split("\n") if l.strip()]
    r = subprocess.run(["bash", "-c", f"diff -rq {START}/app {PROJ}/app; diff -rq {START}/components {PROJ}/components"], capture_output=True, text=True).stdout
    RES["facts"]["screens_changed"] = show(r).split("\n")
    # half swapped: the toggle still writes the old JSON file
    sh("curl -s -o /dev/null localhost:3000/admin")
    tog = f"PROJ=$PWD bash {HERE}/action.sh toggle 3"
    scene("half", tog, "grep '모카' data/menus.json; grep -A1 '모카' data/menus.json | grep soldOut", order(3, 1), shown=["관리 화면에서 모카를 품절로", "grep -A2 '모카' data/menus.json", order(3, 1)])
    out, _ = sh("grep -A2 '모카' data/menus.json")
    RES["scenes"]["half"][1]["out"] = out
    put("data/menus.json", src=START)
    put("data/menus.ts")
    time.sleep(1)
    sh("curl -s -o /dev/null localhost:3000/admin")
    mark = len(dev.text())
    scene("closed", tog, shown=["관리 화면에서 모카를 품절로"])
    RES["facts"]["closed_log"] = [l for l in dev.text()[mark:].split("\n") if l.strip()]
    psql = "docker exec my-pg psql -U postgres -d {db} -c \"UPDATE menus SET price = {n} WHERE name = '모카'\""
    price = [psql.format(db=API_DB, n=6000), f"docker exec my-redis redis-cli -n {API_REDIS} del menus", "curl -s localhost:3000/api/revalidate/menus", order(3, 2)]
    scene("price", *price, shown=[psql.format(db="layers_demo", n=6000), "docker exec my-redis redis-cli -n 2 del menus", price[2], price[3]])
    sh(psql.format(db=API_DB, n=5500)); sh(f"docker exec my-redis redis-cli -n {API_REDIS} del menus")
    # words that differ
    (PROJ / "data/order-status.ts").write_text(STATUS)
    RES["code"]["status"] = STATUS
    scene("tsc_status", "npx tsc --noEmit")
    (PROJ / "data/order-status.ts").write_text(STATUS2)
    RES["code"]["status2"] = STATUS2
    scene("tsc_status_ok", "npx tsc --noEmit")
    (PROJ / "data/order-status.ts").unlink()
    dev.stop()

    # traps: the cafe API is off, no address
    dev = Dev({"CAFE_API_URL": "http://127.0.0.1:8999"})
    scene("api_off", "curl -s -o /dev/null -w 'HTTP %{http_code}\\n' localhost:3000/menu")
    RES["facts"]["api_off_log"] = [l.replace("8999", "8000") for l in dev.text().split("\n") if l.strip()]
    dev.stop()
    env = (PROJ / ".env.local").read_text(); (PROJ / ".env.local").unlink()
    dev = Dev()
    scene("no_env", "curl -s -o /dev/null -w 'HTTP %{http_code}\\n' localhost:3000/menu")
    RES["facts"]["no_env_log"] = [l for l in dev.text().split("\n") if l.strip()]
    dev.stop()
    (PROJ / ".env.local").write_text(env)

    # the end
    (PROJ / "data/orders.json").write_text("[]\n")
    scene("final", "npx tsc --noEmit", "npx eslint .", "npm test", "npm run build")
    v = lambda n: json.loads((PROJ / "node_modules" / n / "package.json").read_text())["version"]
    RES["versions"] = {"node": sh("node -v")[0], **{n: v(n) for n in ("next", "react", "zod", "zustand", "typescript", "eslint", "openapi-typescript")}}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "res.json").write_text(json.dumps(RES, ensure_ascii=False, indent=1))
    print("saved", RES["versions"], RES["facts"]["diff"], RES["facts"]["lines"])


STATUS = '''import type { components } from "@/lib/cafe-api";
import type { OrderStatus } from "@/rules/order";

type ApiStatus = components["schemas"]["OrderPatch"]["status"];

export function toApiStatus(status: OrderStatus): ApiStatus {
  return status;
}
'''
STATUS2 = STATUS.replace("  return status;", '  return status === "준비 중" ? "접수" : status;')

if __name__ == "__main__":
    main()
