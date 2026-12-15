"""Writes every next-cafe state the deck (100) shows into tools/pages/NAME/ as the files the student types, with their
paths inside the project (app/..., components/..., data/...). tools/demo.js copies each state over a fresh copy of the
project 95 made (`npx create-next-app@latest next-cafe`, recommended defaults: TypeScript, ESLint, Tailwind CSS, App
Router, Cache Components), saves the files through Prettier, runs tsc, serves ~/cafe-server (92) on port 8000, walks
through the steps of tools/pages/scenarios.json in Chromium and keeps what the student sees.

Start (tools/start/ = the end of 99): getMenus() in data/menus.ts fetches http://localhost:8000/api/menus.json on every
call; /menu, /menu/[id] and the Route Handler /api/menus (with the kiosk page) all use it; Notice reads data/notice.txt.
100 caches getMenus with "use cache", gives it a lifetime (cacheLife) and a tag (cacheTag), moves the notice to the
Python server (api/notice.json) with a cached Notice component, and adds Route Handlers that call revalidateTag or
revalidatePath."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
S = {}
SC = {}

BASE = {}
for root, _, fs_ in os.walk(START):
    for f in fs_:
        full = os.path.join(root, f)
        BASE[os.path.relpath(full, START)] = open(full).read()

URL = "http://localhost:8000/api/menus.json"
TYPE = """export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};
"""
LOG = '  console.log("파이썬 서버에 메뉴를 물어요");\n'


def menus_ts(directives="", imports=""):
    imp = f'import {{ {imports} }} from "next/cache";\n\n' if imports else ""
    return f"""{imp}{TYPE}
export async function getMenus(): Promise<Menu[]> {{
{directives}{LOG}  const res = await fetch("{URL}");
  if (!res.ok) {{
    throw new Error(`메뉴 서버 응답 오류: ${{res.status}}`);
  }}
  return res.json();
}}
"""


M_PLAIN = menus_ts()
M_CACHE = menus_ts('  "use cache";\n')
M_MIN = menus_ts('  "use cache";\n  cacheLife("minutes");\n', "cacheLife")
M_HOURS = menus_ts('  "use cache";\n  cacheLife("hours");\n', "cacheLife")
M_TAG = menus_ts('  "use cache";\n  cacheLife("hours");\n  cacheTag("menus");\n', "cacheLife, cacheTag")

NOTICE_SERVER = """import { cacheLife, cacheTag } from "next/cache";

export default async function Notice() {
  "use cache";
  cacheLife("days");
  cacheTag("notice");
  console.log("파이썬 서버에 공지를 물어요");
  const res = await fetch("http://localhost:8000/api/notice.json");
  const notice: { text: string } = await res.json();

  return (
    <p className="mt-4 rounded-xl bg-amber-100 p-4 text-amber-900">
      {notice.text}
    </p>
  );
}
"""


def route(call, imp="revalidateTag"):
    return f"""import {{ {imp} }} from "next/cache";

export async function GET() {{
  {call};
  return Response.json({{ revalidated: true }});
}}
"""


R_MAX = route('revalidateTag("menus", "max")')
R_NOW = route('revalidateTag("menus", { expire: 0 })')
R_NOTICE = route('revalidateTag("notice", "max")')
R_PATH = route('revalidatePath("/menu")', "revalidatePath")


def st(name, files, drop=(), scen=None):
    f = dict(BASE)
    f.update(files)
    for d in drop:
        f.pop(d, None)
    S[name] = f
    SC[name] = scen or []


def go(shot, url="/menu", **kw):
    return dict(kw, go=url, shot=shot)


def edit(what, a, b):
    return {"edit": what, "from": a, "to": b}


def sleep(ms):
    return {"sleep": ms}


def hit(shot, url):
    """the owner opens a Route Handler address in the browser"""
    return {"go": url, "shot": shot, "json": True}


P = '"price": 4500'
# ---------------------------------------------------------------------------------------------- part 1: no cache (99)
st("s99", {"data/menus.ts": M_PLAIN}, scen=[
    {"server": "slow"},
    go("s99_v1", at=[600]), go("s99_v2", at=[600]), go("s99_v3", at=[600]),
])

# ------------------------------------------------------------------------------- part 2: "use cache" on getMenus
st("min", {"data/menus.ts": M_CACHE}, scen=[
    {"server": "slow"},
    go("min_v1", at=[600]), go("min_v2", at=[600]), go("min_v3", at=[600]),
    edit("menus", P, '"price": 4300'),
    go("min_old", wait=2500),
])

# ------------------------------------------------------------------------------ part 3: cacheLife("minutes") timeline
st("life", {"data/menus.ts": M_MIN}, scen=[
    go("life_v0", wait=2500),
    edit("menus", P, '"price": 4300'),
    sleep(8000), go("life_v1", wait=2000),
    sleep(52000), go("life_v2", wait=2000), sleep(1500), go("life_v3", wait=2000),
])

# -------------------------------------------------------------------- part 3: cacheTag + Route Handler, "max" vs expire 0
st("tagmax", {"data/menus.ts": M_TAG, "app/api/revalidate/menus/route.ts": R_MAX}, scen=[
    go("tagmax_v0", wait=2500),
    edit("menus", P, '"price": 4300'),
    go("tagmax_v1", wait=2000),
    hit("tagmax_hit", "/api/revalidate/menus"),
    go("tagmax_v2", wait=2000), go("tagmax_v3", wait=2000),
])
st("tagnow", {"data/menus.ts": M_TAG, "app/api/revalidate/menus/route.ts": R_NOW}, scen=[
    go("tagnow_v0", wait=2500),
    edit("menus", P, '"price": 4300'),
    hit("tagnow_hit", "/api/revalidate/menus"),
    go("tagnow_v1", wait=2000), go("tagnow_d1", "/menu/1", wait=2000),
])

# ----------------------------------------------------- part 3: the notice on the server, a cached component; path vs tag
NOTICE_FILES = {"components/Notice.tsx": NOTICE_SERVER}
st("notice", {"data/menus.ts": M_TAG, **NOTICE_FILES, "app/api/revalidate/menus/route.ts": R_NOW,
              "app/api/revalidate/path/route.ts": R_PATH}, drop=["data/notice.txt"], scen=[
    go("notice_v0", wait=2500), go("notice_v1", wait=2000),
    hit("path_hit", "/api/revalidate/path"), go("path_v", wait=2500),
    hit("tag_hit", "/api/revalidate/menus"), go("tag_v", wait=2500),
])

# -------------------------------------------------------------------------------------------- part 5: errors and traps
st("e_life", {"data/menus.ts": M_TAG.replace('  "use cache";\n', "")}, scen=[go("e_life", wait=3000, issue=True)])
E_FIRST = M_TAG.replace('  "use cache";\n', "").replace(LOG, "").replace('  cacheLife("hours");\n', LOG + '  "use cache";\n  cacheLife("hours");\n')
st("e_first", {"data/menus.ts": E_FIRST}, scen=[go("e_first", wait=3000, issue=True)])
st("e_typo", {"data/menus.ts": M_TAG, "app/api/revalidate/menus/route.ts": route('revalidateTag("menu", { expire: 0 })')}, scen=[
    go("e_typo_v0", wait=2500), edit("menus", P, '"price": 4300'),
    hit("e_typo_hit", "/api/revalidate/menus"), go("e_typo_v1", wait=2000),
])
st("e_render", {"data/menus.ts": M_TAG, "app/menu/page.tsx": BASE["app/menu/page.tsx"].replace(
    'import { getMenus } from "@/data/menus";\n', 'import { getMenus } from "@/data/menus";\nimport { revalidateTag } from "next/cache";\n').replace(
    "  const list = await getMenus();\n", '  revalidateTag("menus", { expire: 0 });\n  const list = await getMenus();\n')},
   scen=[go("e_render", wait=3000, issue=True)])
st("e_onearg", {"data/menus.ts": M_TAG, "app/api/revalidate/menus/route.ts": route('revalidateTag("menus")')}, scen=[])
st("e_bypass", {"data/menus.ts": M_TAG}, scen=[
    go("e_bypass_v0", wait=2500), go("e_bypass_v1", wait=2000, headers={"cache-control": "no-cache"}),
])

# ----------------------------------------------------------------------------------------------- part 6: real cases
FINAL = {"data/menus.ts": M_TAG, **NOTICE_FILES, "app/api/revalidate/menus/route.ts": R_NOW,
         "app/api/revalidate/notice/route.ts": R_NOTICE}
st("final", FINAL, drop=["data/notice.txt"], scen=[
    go("final_v0", wait=2500), go("final_d0", "/menu/3", wait=2500), go("final_k0", "/kiosk", wait=2500),
    edit("menus", '"name": "모카", "price": 5500, "soldOut": false', '"name": "모카", "price": 5500, "soldOut": true'),
    go("final_v1", wait=2000),
    hit("final_hit", "/api/revalidate/menus"),
    go("final_v2", wait=2500), go("final_d2", "/menu/3", wait=2500), go("final_k2", "/kiosk", wait=2500),
    edit("notice", "이번 주는 모카 원두를 바꿨어요.", "오늘은 오후 3시에 문을 닫아요."),
    go("final_n1", wait=2000), go("final_n2", wait=2000),
    hit("final_nhit", "/api/revalidate/notice"),
    go("final_n3", wait=2500), go("final_n4", wait=2500),
])

for name, files in S.items():
    for rel, text in files.items():
        to = os.path.join(OUT, name, rel)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        open(to, "w").write(text)
json.dump(SC, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
