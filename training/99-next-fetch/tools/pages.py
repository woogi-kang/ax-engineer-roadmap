"""Writes every next-cafe state the deck (99) shows into tools/pages/NAME/ as the files the student types, with their
paths inside the project (app/..., components/..., data/...). tools/demo.js copies each state over a fresh copy of the
project 95 made (`npx create-next-app@latest next-cafe`, recommended defaults: TypeScript, ESLint, Tailwind CSS, App
Router, Cache Components), saves the files through Prettier, runs tsc, serves ~/cafe-server/api/menus.json (92) on port
8000, opens the pages in Chromium and keeps what the student sees.

Start (tools/start/ = end of 97 and 98, copied from those chapters): app/layout.tsx with 96's nav bar,
app/menu/page.tsx an async Server Component that gets the menus from 97's getMenus() (data/menus.ts, a two-second
stand-in for a server) and draws 98's MenuCard (Server Component, Link to /menu/id, 품절 badge) with its QtyButton
(Client Component). 97's app/menu/loading.tsx, error.tsx, app/menu/[id]/page.tsx, loading.tsx, not-found.tsx and 98's
MenuSearch are there. 99 replaces the stand-in with a real fetch from the Python server 92 made."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
S = {}

BASE = {}
for root, _, fs_ in os.walk(START):
    for f in fs_:
        full = os.path.join(root, f)
        BASE[os.path.relpath(full, START)] = open(full).read()

LIST = "mt-6 space-y-3"
LOAD = "text-xl text-amber-700"
H1 = "text-4xl font-bold text-amber-900"
URL = "http://localhost:8000/api/menus.json"
MENUS_97 = BASE["data/menus.ts"]
TYPE = MENUS_97.split("\nexport const menus")[0]
LOADING = BASE["app/menu/loading.tsx"]
CARD_LINE = "<MenuCard key={m.id} id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />"


def page(body_top, fname="MenuPage", imports='import MenuCard from "@/components/MenuCard";\nimport Notice from "@/components/Notice";\nimport type { Menu } from "@/data/menus";\n', is_async=True, var="menus", notice=True):
    a = "async " if is_async else ""
    if not notice:   # Notice reads a file with fs, which a 'use client' page cannot import
        imports = imports.replace('import Notice from "@/components/Notice";\n', "")
    return f"""{imports}
export default {a}function {fname}() {{
{body_top}  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
      <div className="{LIST}">
{"        <Notice />" + chr(10) if notice else ""}        {{{var}.map((m) => (
          {CARD_LINE}
        ))}}
      </div>
    </main>
  );
}}
"""


FETCH = f"""  const res = await fetch("{URL}");
  const menus: Menu[] = await res.json();
"""
FETCH_OK = f"""  const res = await fetch("{URL}");
  if (!res.ok) {{
    throw new Error(`메뉴 서버 응답 오류: ${{res.status}}`);
  }}
  const menus: Menu[] = await res.json();
"""


def st(name, files, drop=()):
    f = dict(BASE)
    f.update(files)
    for d in drop:
        f.pop(d, None)
    S[name] = f


# 97 + 98 end: the stand-in getMenus (tools/start as it is)
st("s97", {})

# Part 1: the 93 way copied into Next (a Client Component, useEffect, three states, try/catch/finally)
OLD_LIST = f""""use client";

import {{ useEffect, useState }} from "react";
import MenuCard from "./MenuCard";
import type {{ Menu }} from "@/data/menus";

export default function MenuList() {{
  const [menus, setMenus] = useState<Menu[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {{
    async function loadMenus() {{
      try {{
        const res = await fetch("{URL}");
        if (!res.ok) {{
          throw new Error(`서버 응답 오류: ${{res.status}}`);
        }}
        const data = await res.json();
        setMenus(data);
      }} catch (err) {{
        console.error(err);
        setError("메뉴를 불러오지 못했어요");
      }} finally {{
        setLoading(false);
      }}
    }}

    loadMenus();
  }}, []);

  return (
    <div className="{LIST}">
      {{loading && <p className="{LOAD}">메뉴를 불러오는 중이에요…</p>}}
      {{error && <p className="text-xl font-bold text-red-700">{{error}}</p>}}
      {{menus.map((m) => (
        {CARD_LINE}
      ))}}
    </div>
  );
}}
"""
OLD_PAGE = f"""import MenuList from "@/components/MenuList";

export default function MenuPage() {{
  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
      <MenuList />
    </main>
  );
}}
"""
st("old", {"components/MenuList.tsx": OLD_LIST, "app/menu/page.tsx": OLD_PAGE})
st("old_rel", {"components/MenuList.tsx": OLD_LIST.replace(URL, "/api/menus.json"), "app/menu/page.tsx": OLD_PAGE})

# Part 2: the smallest server fetch, first without 97's loading.tsx and error.tsx, then with them
st("min", {"app/menu/page.tsx": page(FETCH)}, drop=("app/menu/loading.tsx", "app/menu/error.tsx"))
st("min_load", {"app/menu/page.tsx": page(FETCH)})
st("log", {"app/menu/page.tsx": page(FETCH + '  console.log("메뉴", menus.length, "개를 받았어요");\n')})

# Part 3: Suspense around one part (compared with loading.tsx, which hides the page's h1 too); res.ok; the final page
LIST_SRV = f"""import MenuCard from "./MenuCard";
import type {{ Menu }} from "@/data/menus";

export default async function MenuList() {{
{FETCH}  return (
    <div className="space-y-3">
      {{menus.map((m) => (
        {CARD_LINE}
      ))}}
    </div>
  );
}}
"""
SUSP_PAGE = f"""import {{ Suspense }} from "react";
import MenuList from "@/components/MenuList";
import Notice from "@/components/Notice";

export default function MenuPage() {{
  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
      <div className="{LIST}">
        <Notice />
        <Suspense fallback={{<p className="{LOAD}">메뉴를 불러오는 중이에요…</p>}}>
          <MenuList />
        </Suspense>
      </div>
    </main>
  );
}}
"""
st("susp", {"components/MenuList.tsx": LIST_SRV, "app/menu/page.tsx": SUSP_PAGE}, drop=("app/menu/loading.tsx",))
st("final", {"app/menu/page.tsx": page(FETCH_OK)})
st("final404", {"app/menu/page.tsx": page(FETCH_OK.replace("menus.json", "menu.json"))})
st("noerr404", {"app/menu/page.tsx": page(FETCH.replace("menus.json", "menu.json"))})

# Part 5: traps
st("e_rel", {"app/menu/page.tsx": page(FETCH.replace(URL, "/api/menus.json"))}, drop=("app/menu/error.tsx",))
st("e_noawait", {"app/menu/page.tsx": page(FETCH.replace("= await res.json()", "= res.json()"))}, drop=("app/menu/error.tsx",))
st("e_async_client", {"app/menu/page.tsx": '"use client";\n\n' + page(FETCH, notice=False)}, drop=("app/menu/error.tsx",))

# Part 6: 97's getMenus made real (list page and 98's search untouched), 97's detail page switched to it, a Route Handler
MENUS_REAL = TYPE + f"""
export async function getMenus(): Promise<Menu[]> {{
  const res = await fetch("{URL}");
  if (!res.ok) {{
    throw new Error(`메뉴 서버 응답 오류: ${{res.status}}`);
  }}
  return res.json();
}}
"""
DETAIL = BASE["app/menu/[id]/page.tsx"].replace('import { menus } from "@/data/menus";', 'import { getMenus } from "@/data/menus";').replace(
    "  const { id } = await params;\n", "  const { id } = await params;\n  const menus = await getMenus();\n")
assert "getMenus()" in DETAIL
DETAIL_FILES = {"app/menu/[id]/page.tsx": DETAIL}
st("real", {"data/menus.ts": MENUS_REAL, **DETAIL_FILES})

SEARCH_PAGE = f"""import MenuSearch from "@/components/MenuSearch";
import {{ getMenus }} from "@/data/menus";

export default async function MenuPage() {{
  const list = await getMenus();
  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
      <MenuSearch menus={{list}} />
    </main>
  );
}}
"""
st("search", {"data/menus.ts": MENUS_REAL, "app/menu/page.tsx": SEARCH_PAGE, **DETAIL_FILES})

ROUTE = """import { getMenus } from "@/data/menus";

export async function GET() {
  const menus = await getMenus();
  return Response.json(menus.filter((m) => !m.soldOut));
}
"""
KIOSK = """"use client";

import { useEffect, useState } from "react";
import type { Menu } from "@/data/menus";

export default function KioskBoard() {
  const [menus, setMenus] = useState<Menu[]>([]);

  useEffect(() => {
    async function load() {
      const res = await fetch("/api/menus");
      setMenus(await res.json());
    }

    load();
  }, []);

  return (
    <ul className="mt-6 space-y-2 text-xl text-amber-900">
      {menus.map((m) => (
        <li key={m.id}>
          {m.name} {m.price}원
        </li>
      ))}
    </ul>
  );
}
"""
KIOSK_PAGE = f"""import KioskBoard from "@/components/KioskBoard";

export default function KioskPage() {{
  return (
    <main className="p-10">
      <h1 className="{H1}">지금 주문할 수 있어요</h1>
      <KioskBoard />
    </main>
  );
}}
"""
st("route", {"data/menus.ts": MENUS_REAL, **DETAIL_FILES, "app/api/menus/route.ts": ROUTE,
             "components/KioskBoard.tsx": KIOSK, "app/kiosk/page.tsx": KIOSK_PAGE})

# what each shot does: state, url, server mode (on, off, slow, slow-then-on), extra steps
SC = {
    "s97":      {"s97": {"url": "/menu", "wait": 3500}},
    "old":      {"old": {"url": "/menu", "wait": 3000, "source": True}},
    "old_rel":  {"old_rel": {"url": "/menu", "wait": 3000}},
    "min":      {"min": {"url": "/menu", "wait": 3000, "source": True, "py": True}, "min_issue": {"url": "/menu", "wait": 3000, "issue": True}},
    "min_load": {"min_load": {"url": "/menu", "wait": 3000, "py": True}, "min_load_slow": {"url": "/menu", "server": "slow", "times": [1000, 4200]}},
    "log":      {"log": {"url": "/menu", "wait": 3000, "py": True}},
    "susp":     {"susp_slow": {"url": "/menu", "server": "slow", "times": [1000, 4200]}},
    "final":    {"final": {"url": "/menu", "wait": 3000}, "final_off": {"url": "/menu", "server": "off", "wait": 3000, "retry": True},
                 "final_price": {"url": "/menu", "wait": 3000, "price": 4300}},
    "final404": {"final404": {"url": "/menu", "wait": 3000, "py": True}},
    "noerr404": {"noerr404": {"url": "/menu", "wait": 3000, "issue": True}},
    "e_rel":    {"e_rel": {"url": "/menu", "wait": 3000, "issue": True}},
    "e_noawait": {"e_noawait": {"url": "/menu", "wait": 3000, "issue": True}},
    "e_async_client": {"e_async_client": {"url": "/menu", "wait": 4000, "issue": True}},
    "real":     {"real_3": {"url": "/menu/3", "wait": 3000}, "real_9": {"url": "/menu/9", "wait": 3000}},
    "search":   {"search": {"url": "/menu", "wait": 3000, "type": "라"}},
    "route":    {"route_api": {"url": "/api/menus", "wait": 1500}, "route_kiosk": {"url": "/kiosk", "wait": 3000, "net": True}},
}
for name, files in S.items():
    for path, body in files.items():
        full = os.path.join(OUT, name, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w").write(body)
json.dump(SC, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
