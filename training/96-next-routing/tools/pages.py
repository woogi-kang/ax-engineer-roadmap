"""Writes every project state the deck (96) shows into tools/pages/NAME/ plus tools/pages/scenarios.json.
tools/demo.js copies each state into a real project, saves the files through Prettier the way VS Code does,
runs tsc (after `next typegen`), serves the project (next dev on 3000, or Vite on 5173 for part 1), opens the shots in
Chromium and keeps the screenshots, Console, network requests and the dev server's terminal lines.
Next.js project: ~/next-cafe made in 95 with create-next-app 16.5.1 and the recommended defaults (the template's
app/layout.tsx, globals.css and favicon stay; 96 empties app/page.tsx). Vite project: ~/my-cafe of 81-93 (Tailwind 84)."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

H1 = "text-4xl font-bold text-amber-900"
SUBP = "mt-4 text-lg text-amber-700"
NAV = "flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white"

MENUS = """export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
  { id: 4, name: "녹차", price: 4800, soldOut: false },
];
"""

TPL_LAYOUT = open("/tmp/work/tpl/app/layout.tsx").read()


def layout(nav_lines, extra_import=True):
    s = TPL_LAYOUT
    if extra_import:
        s = s.replace('import "./globals.css";', 'import Link from "next/link";\nimport "./globals.css";')
    s = s.replace('title: "Create Next App"', 'title: "우리 카페"')
    s = s.replace('lang="en"', 'lang="ko"')
    body = ('      <body className="min-h-full flex flex-col">\n'
            f'        <nav className="{NAV}">\n' + "".join("          " + l + "\n" for l in nav_lines) +
            '        </nav>\n        {children}\n      </body>')
    return s.replace('      <body className="min-h-full flex flex-col">{children}</body>', body)


NAV_FINAL = ['<Link href="/">홈</Link>', '<Link href="/menu">메뉴</Link>', '<Link href="/about">소개</Link>']
LAYOUT_FINAL = layout(NAV_FINAL)
LAYOUT_TEST = layout(['<Link href="/">홈</Link>', '<Link href="/menu">메뉴</Link>', '<a href="/about">소개</a>',
                      '<input placeholder="메모" className="rounded px-3 text-base font-normal text-black" />'])
LAYOUT_PLAIN = TPL_LAYOUT.replace('title: "Create Next App"', 'title: "우리 카페"').replace('lang="en"', 'lang="ko"')


def page(fn, title, sub=None):
    s = f'export default function {fn}() {{\n  return (\n    <main className="p-10">\n      <h1 className="{H1}">{title}</h1>\n'
    if sub:
        s += f'      <p className="{SUBP}">{sub}</p>\n'
    return s + "    </main>\n  );\n}\n"


HOME = page("Home", "우리 카페", "매일 9시부터 21시까지 열어요")
ABOUT = page("About", "가게 소개", "작은 동네 카페예요. 원두는 매일 아침 볶아요")
MAP = page("Map", "오시는 길", "역 3번 출구에서 걸어서 5분이에요")
NOTICE_BAD = page("Notice", "공지")
EVENT_NOEXPORT = page("Event", "이벤트").replace("export default function", "function")

MENULIST_PART = """export default function MenuList() {
  return <p>메뉴 목록이 들어갈 자리</p>;
}
"""

MENU_PAGE = f"""import Link from "next/link";
import {{ menus }} from "@/data/menus";

export default function MenuPage() {{
  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
      <ul className="mt-6 space-y-3">
        {{menus.map((m) => (
          <li key={{m.id}}>
            <Link href={{`/menu/${{m.id}}`}} className="text-xl text-amber-800 underline">
              {{m.name}} {{m.price}}원
            </Link>
          </li>
        ))}}
      </ul>
    </main>
  );
}}
"""
MENU_PAGE_STATIC = f"""import {{ menus }} from "@/data/menus";

export default function MenuPage() {{
  return (
    <main className="p-10">
      <h1 className="{H1}">메뉴</h1>
      <ul className="mt-6 space-y-3">
        {{menus.map((m) => (
          <li key={{m.id}} className="text-xl text-amber-800">
            {{m.name}} {{m.price}}원
          </li>
        ))}}
      </ul>
    </main>
  );
}}
"""

DYN_MIN = f"""export default async function MenuDetail({{
  params,
}}: {{
  params: Promise<{{ id: string }}>;
}}) {{
  const {{ id }} = await params;
  return (
    <main className="p-10">
      <h1 className="{H1}">{{id}}번 메뉴</h1>
    </main>
  );
}}
"""

DETAIL = f"""import Link from "next/link";
import {{ menus }} from "@/data/menus";

export default async function MenuDetail({{
  params,
}}: {{
  params: Promise<{{ id: string }}>;
}}) {{
  const {{ id }} = await params;
  const menu = menus.find((m) => m.id === Number(id));

  if (!menu) {{
    return <p className="p-10 text-xl">없는 메뉴예요</p>;
  }}

  return (
    <main className="p-10">
      <h1 className="{H1}">{{menu.name}}</h1>
      <p className="mt-2 text-2xl text-amber-700">{{menu.price}}원</p>
      {{menu.soldOut && <p className="mt-2 font-bold text-red-700">오늘은 품절이에요</p>}}
      <Link href="/menu" className="mt-6 inline-block text-amber-800 underline">
        ← 메뉴 목록
      </Link>
    </main>
  );
}}
"""
DETAIL_NOAWAIT = DETAIL.replace("  const { id } = await params;\n", "").replace("Number(id)", "Number(params.id)")
DETAIL_STRCMP = DETAIL.replace("m.id === Number(id)", "m.id === id")
DETAIL_NEXT = DETAIL.replace("""      <Link href="/menu" className="mt-6 inline-block text-amber-800 underline">
        ← 메뉴 목록
      </Link>""", """      <div className="mt-6 flex gap-6 text-amber-800 underline">
        <Link href="/menu">← 메뉴 목록</Link>
        {next && <Link href={`/menu/${next.id}`}>다음: {next.name} →</Link>}
      </div>""").replace("""  return (
    <main""", """  const next = menus.find((m) => m.id === menu.id + 1);

  return (
    <main""")

VITE_APP = f"""import {{ useState }} from "react";

function App() {{
  const [page, setPage] = useState("home");

  return (
    <div className="min-h-screen">
      <nav className="{NAV}">
        <button onClick={{() => setPage("home")}}>홈</button>
        <button onClick={{() => setPage("menu")}}>메뉴</button>
        <button onClick={{() => setPage("about")}}>소개</button>
      </nav>
      <main className="p-10">
        {{page === "home" && <h1 className="{H1}">우리 카페</h1>}}
        {{page === "menu" && <h1 className="{H1}">메뉴</h1>}}
        {{page === "about" && <h1 className="{H1}">가게 소개</h1>}}
      </main>
    </div>
  );
}}

export default App;
"""

BASE = {"app/layout.tsx": LAYOUT_PLAIN, "app/page.tsx": HOME}
NAVD = {"app/layout.tsx": LAYOUT_FINAL, "app/page.tsx": HOME, "app/about/page.tsx": ABOUT, "data/menus.ts": MENUS}

S = {}  # name: (proj, files, shots)
S["v_switch"] = ("vite", {"src/App.tsx": VITE_APP}, {
    "v_home": {"url": "/", "steps": []},
    "v_menu": {"url": "/", "steps": [["click", "button:text-is('메뉴')"]]},
    "v_about": {"url": "/", "steps": [["click", "button:text-is('소개')"]]},
    "v_reload": {"url": "/", "steps": [["click", "button:text-is('소개')"], ["reload"]]},
})
S["n_tpl"] = ("next", {"app/page.tsx": open("/tmp/work/tpl/app/page.tsx").read(), "app/layout.tsx": TPL_LAYOUT}, {"n_tpl": {"url": "/"}})
S["n_home"] = ("next", dict(BASE), {"n_home": {"url": "/"}, "n_home_about404": {"url": "/about"}})
S["n_about"] = ("next", {**BASE, "app/about/page.tsx": ABOUT}, {"n_about": {"url": "/about"}})
S["n_menu_nopage"] = ("next", {**BASE, "app/about/page.tsx": ABOUT, "app/menu/MenuList.tsx": MENULIST_PART, "data/menus.ts": MENUS},
                      {"n_menu404": {"url": "/menu"}, "n_menulist404": {"url": "/menu/MenuList"}})
S["n_menu_page"] = ("next", {**BASE, "app/about/page.tsx": ABOUT, "app/menu/page.tsx": MENU_PAGE_STATIC, "data/menus.ts": MENUS},
                    {"n_menu_static": {"url": "/menu"}})
S["n_err_files"] = ("next", {**BASE, "app/notice/Page.tsx": NOTICE_BAD, "app/event/page.tsx": EVENT_NOEXPORT},
                    {"n_notice404": {"url": "/notice"}, "n_event500": {"url": "/event", "overlay": True}})
S["n_nested"] = ("next", {**BASE, "app/about/page.tsx": ABOUT, "app/about/map/page.tsx": MAP}, {"n_map": {"url": "/about/map"}})
S["n_link_test"] = ("next", {"app/layout.tsx": LAYOUT_TEST, "app/page.tsx": HOME, "app/about/page.tsx": ABOUT, "app/menu/page.tsx": MENU_PAGE_STATIC, "data/menus.ts": MENUS}, {
    "lt_typed": {"url": "/", "steps": [["fill", "input", "라떼 두 잔"]]},
    "lt_link": {"url": "/", "steps": [["fill", "input", "라떼 두 잔"], ["net"], ["click", "nav >> text=메뉴"]]},
    "lt_a": {"url": "/", "steps": [["fill", "input", "라떼 두 잔"], ["net"], ["click", "nav >> text=소개"]]},
})
S["n_nav"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE_STATIC}, {
    "nav_home": {"url": "/"}, "nav_menu": {"url": "/", "steps": [["click", "nav >> text=메뉴"]]},
    "nav_about": {"url": "/", "steps": [["click", "nav >> text=소개"]]}, "nav_back": {"url": "/", "steps": [["click", "nav >> text=메뉴"], ["click", "nav >> text=소개"], ["back"]]}})
S["n_dyn_min"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE_STATIC, "app/menu/[id]/page.tsx": DYN_MIN},
                  {"dm_2": {"url": "/menu/2"}, "dm_7": {"url": "/menu/7"}, "dm_abc": {"url": "/menu/abc"}})
S["n_dyn"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE, "app/menu/[id]/page.tsx": DETAIL}, {
    "d_list": {"url": "/menu"}, "d_click": {"url": "/menu", "steps": [["net"], ["click", "main >> text=라떼"]]},
    "d_1": {"url": "/menu/1"}, "d_99": {"url": "/menu/99"},
    "d_badge": {"url": "/menu/2", "vh": 700, "overlay": True, "steps": [["badge"]]},
    "d_share": {"url": "/menu/3", "steps": [["reload"]]},
})
S["n_err_await"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE, "app/menu/[id]/page.tsx": DETAIL_NOAWAIT}, {"ea_2": {"url": "/menu/2"}})
S["n_err_cmp"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE, "app/menu/[id]/page.tsx": DETAIL_STRCMP}, {"ec_2": {"url": "/menu/2"}})
S["n_err_href"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE.replace("`/menu/${m.id}`", "`/menus/${m.id}`"), "app/menu/[id]/page.tsx": DETAIL},
                   {"eh_click": {"url": "/menu", "steps": [["click", "main >> text=라떼"]]}})
S["n_real"] = ("next", {**NAVD, "app/menu/page.tsx": MENU_PAGE, "app/menu/[id]/page.tsx": DETAIL_NEXT, "app/about/map/page.tsx": MAP}, {
    "r_1": {"url": "/menu/1"}, "r_next": {"url": "/menu/1", "steps": [["click", "text=다음:"]]}, "r_4": {"url": "/menu/4"},
    "r_map": {"url": "/about/map"}, "r_home": {"url": "/"},
})

sc = {}
for name, (proj, files, shots) in S.items():
    d = os.path.join(OUT, name)
    for f, body in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
        open(os.path.join(d, f), "w").write(body)
    sc[name] = {"proj": proj, "files": list(files), "shots": shots}
json.dump(sc, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
