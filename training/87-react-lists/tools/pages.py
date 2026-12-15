"""Writes every my-cafe state the deck (87) shows into tools/pages/NAME/ (only the files under src/ that the student
types; main.tsx and index.css stay as 81 and 84 left them). tools/demo.js copies each state into a real Vite project,
saves the files through Prettier, runs tsc and opens the page in Chromium.
86 ends with MenuList.tsx holding three <MenuCard name=... price=... /> lines (85's Header, Footer and OrderButton
around them); 87 starts there. Usage (chapter folder): python3 tools/pages.py && node tools/demo.js"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

MAIN = "min-h-screen bg-amber-50 p-10"
CARD = "mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100"
H2 = "text-2xl font-bold text-amber-900"
PRICE = "mt-2 text-lg text-amber-700"
BTN = "mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white"
BADGE = "ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700"
SOLD = "mt-4 font-bold text-gray-400"
INPUT = "mt-4 w-full rounded-lg border border-amber-300 px-3 py-2"
COUNT = "mt-6 text-center text-lg font-bold text-amber-900"

# ---------------------------------------------------------------- 85 and 86, unchanged here
APP = """import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";

function App() {
  return (
    <main className="%s">
      <Header />
      <MenuList />
      <Footer />
    </main>
  );
}

export default App;
""" % MAIN
HEADER = """export default function Header() {
  return (
    <header>
      <h1 className="text-center text-4xl font-bold text-amber-900">우리 카페 메뉴</h1>
      <p className="mt-2 text-center text-amber-700">매일 9시부터 21시까지 열어요</p>
    </header>
  );
}
"""
FOOTER = """function Footer() {
  return (
    <footer className="mt-10 text-center text-sm text-amber-700">
      우리구 커피로 1 · 전화 02-123-4567
    </footer>
  );
}

export default Footer;
"""
ORDERBTN = f"""function OrderButton() {{
  return <button className="{BTN}">담기</button>;
}}

export default OrderButton;
"""


def menucard(sold=None, extra=""):
    """86's MenuCard. sold: None (no soldOut prop), 'badge' (&& badge), 'both' (badge and ternary button), 'tern' (ternary only)."""
    props = "  name: string;\n  price: number;\n" + ("  soldOut: boolean;\n" if sold else "")
    args = "{ name, price, soldOut }" if sold else "{ name, price }"
    title = f"{{name}}" if not sold or sold == "tern" else f'{{name}}\n        {{soldOut && <span className="{BADGE}">품절</span>}}'
    h2 = f'      <h2 className="{H2}">{title}</h2>\n' if "\n" not in title else f'      <h2 className="{H2}">\n        {title}\n      </h2>\n'
    btn = "      <OrderButton />\n" if sold in (None, "badge") else f'      {{soldOut ? <p className="{SOLD}">오늘은 품절이에요</p> : <OrderButton />}}\n'
    return (f'import OrderButton from "./OrderButton";\n\ntype MenuCardProps = {{\n{props}}};\n\n'
            f'function MenuCard({args}: MenuCardProps) {{\n  return (\n    <div className="{CARD}">\n'
            f'{h2}      <p className="{PRICE}">{{price}}원</p>\n{btn}{extra}    </div>\n  );\n}}\n\nexport default MenuCard;\n')


def menulist(body, imports='import MenuCard from "./MenuCard";\n', before=""):
    return f"{imports}\nfunction MenuList() {{\n{before}  return (\n    <section>\n{body}    </section>\n  );\n}}\n\nexport default MenuList;\n"


def base(**over):
    d = {"App.tsx": APP, "components/Header.tsx": HEADER, "components/Footer.tsx": FOOTER, "components/OrderButton.tsx": ORDERBTN,
         "components/MenuCard.tsx": menucard()}
    d.update(over)
    return d


THREE = [(1, "아메리카노", 4500), (2, "라떼", 5000), (3, "모카", 5500)]
FOUR = THREE + [(4, "녹차", 4800)]
TWENTY = ["아메리카노", "라떼", "모카", "녹차", "카푸치노", "바닐라라떼", "카라멜마키아토", "콜드브루", "에스프레소", "플랫화이트",
          "아인슈페너", "흑당라떼", "말차라떼", "고구마라떼", "딸기라떼", "레몬에이드", "자몽에이드", "유자차", "캐모마일", "핫초코"]
TWENTY_P = [4500, 5000, 5500, 4800, 5000, 5500, 5800, 5000, 4000, 5500, 6000, 5800, 5500, 5500, 6000, 5500, 5500, 5000, 4500, 5000]

S = {}
# 86's end: three cards written by hand
S["base86"] = base(**{"components/MenuList.tsx": menulist("".join(f'      <MenuCard name="{n}" price={{{p}}} />\n' for _, n, p in THREE))})
# twenty menus written by hand
S["why20"] = base(**{"components/MenuList.tsx": menulist("".join(f'      <MenuCard name="{n}" price={{{p}}} />\n' for n, p in zip(TWENTY, TWENTY_P)))})

# smallest: an array of names, map to <p>, no key yet
NAMES = '  const names = ["아메리카노", "라떼", "모카"];\n\n'
S["names"] = base(**{"components/MenuList.tsx": menulist('      {names.map((name) => (\n        <p className="mt-4 text-center text-2xl">{name}</p>\n      ))}\n', imports="", before=NAMES)})
S["names_key"] = base(**{"components/MenuList.tsx": menulist('      {names.map((name) => (\n        <p key={name} className="mt-4 text-center text-2xl">\n          {name}\n        </p>\n      ))}\n', imports="", before=NAMES)})


def arr(items, name="menus", typed=False, sold=None, indent="  "):
    rows = []
    for i, n, p in items:
        so = f", soldOut: {'true' if (sold and n in sold) else 'false'}" if sold is not None else ""
        rows.append(f'{indent}  {{ id: {i}, name: "{n}", price: {p}{so} }},\n')
    t = ": Menu[]" if typed else ""
    return f"{indent}const {name}{t} = [\n" + "".join(rows) + f"{indent}];\n"


MAP_CARD = "      {menus.map((m) => (\n        <MenuCard key={m.id} name={m.name} price={m.price} />\n      ))}\n"
# objects inside MenuList
S["objects"] = base(**{"components/MenuList.tsx": menulist(MAP_CARD, before=arr(THREE) + "\n")})


def menu_ts(items, sold=None, extra=""):
    t = "export type Menu = {\n  id: number;\n  name: string;\n  price: number;\n" + ("  soldOut: boolean;\n" if sold is not None else "") + "};\n\n"
    return t + "export " + arr(items, typed=True, sold=sold, indent="") + extra


IMP = 'import MenuCard from "./MenuCard";\nimport { menus } from "../data/menu";\n'
# data in its own file
S["datafile"] = base(**{"data/menu.ts": menu_ts(THREE), "components/MenuList.tsx": menulist(MAP_CARD, imports=IMP)})
# one more menu: one line in the data
S["addone"] = base(**{"data/menu.ts": menu_ts(FOUR), "components/MenuList.tsx": menulist(MAP_CARD, imports=IMP)})

# index as key: a request box in every card, then a new menu at the front while the page is open (HMR)
FRONT = [(5, "콜드브루", 5000)] + THREE
INP = f'      <input className="{INPUT}" placeholder="요청 사항" />\n'
for kname, kexpr in (("idx", "index"), ("id", "m.id")):
    head = "      {menus.map((m, index) => (\n" if kname == "idx" else "      {menus.map((m) => (\n"
    body = head + f"        <MenuCard key={{{kexpr}}} name={{m.name}} price={{m.price}} />\n      ))}}\n"
    common = {"components/MenuCard.tsx": menucard(extra=INP), "components/MenuList.tsx": menulist(body, imports=IMP)}
    S[f"{kname}_a"] = base(**common, **{"data/menu.ts": menu_ts(THREE)})
    S[f"{kname}_b"] = base(**common, **{"data/menu.ts": menu_ts(FRONT)})

SOLDOUT = {"라떼"}
MAP_SOLD = "      {menus.map((m) => (\n        <MenuCard\n          key={m.id}\n          name={m.name}\n          price={m.price}\n          soldOut={m.soldOut}\n        />\n      ))}\n"
# a soldOut field in the type, one item missing it (tsc)
S["field_miss"] = base(**{"data/menu.ts": menu_ts(FOUR, sold=SOLDOUT).replace(', soldOut: false }', ' }', 1).replace('{ id: 4, name: "녹차", price: 4800, soldOut: false }', '{ id: 4, name: "녹차", price: 4800 }'),
                          "components/MenuList.tsx": menulist(MAP_CARD, imports=IMP)})
# fix: rebuild with the 1st item intact; only 녹차 lacks it in field_miss
S["field_miss"]["data/menu.ts"] = menu_ts(FOUR, sold=SOLDOUT).replace('{ id: 4, name: "녹차", price: 4800, soldOut: false }', '{ id: 4, name: "녹차", price: 4800 }')
# filter out the sold-out menus
MAP_FILTER = "      {menus\n        .filter((m) => !m.soldOut)\n        .map((m) => (\n          <MenuCard key={m.id} name={m.name} price={m.price} />\n        ))}\n"
S["filter"] = base(**{"data/menu.ts": menu_ts(FOUR, sold=SOLDOUT), "components/MenuList.tsx": menulist(MAP_FILTER, imports=IMP)})
# && badge
S["badge"] = base(**{"data/menu.ts": menu_ts(FOUR, sold=SOLDOUT), "components/MenuList.tsx": menulist(MAP_SOLD, imports=IMP),
                     "components/MenuCard.tsx": menucard("badge")})
# ternary: the button or a sold-out line (87's last state)
S["tern"] = base(**{"data/menu.ts": menu_ts(FOUR, sold=SOLDOUT), "components/MenuList.tsx": menulist(MAP_SOLD, imports=IMP),
                    "components/MenuCard.tsx": menucard("both")})
FINAL = dict(S["tern"])

# ---------------------------------------------------------------- mistakes
S["e_noreturn"] = dict(FINAL, **{"components/MenuList.tsx": menulist(MAP_SOLD.replace("(m) => (", "(m) => {").replace("      ))}\n", "      })}\n"), imports=IMP)})
S["e_nobraces"] = dict(FINAL, **{"components/MenuList.tsx": menulist("      menus.map((m) => (\n        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />\n      ))\n", imports=IMP)})
S["e_dupkey"] = dict(FINAL, **{"data/menu.ts": menu_ts(FOUR, sold=SOLDOUT).replace("id: 3,", "id: 2,")})
# key on the div inside MenuCard instead of on the element map returns
S["e_keyplace"] = dict(FINAL, **{"components/MenuList.tsx": menulist(MAP_SOLD.replace("          key={m.id}\n", "").replace("<MenuCard\n          name", "<MenuCard\n          id={m.id}\n          name"), imports=IMP),
                                 "components/MenuCard.tsx": menucard("both").replace("  name: string;", "  id: number;\n  name: string;").replace("{ name, price, soldOut }", "{ id, name, price, soldOut }").replace('    <div className=', '    <div key={id} className=')})
# 0 && ...: a count that is 0 is drawn as 0
ALL_OK = menu_ts(FOUR, sold=set())
ZERO = "  const soldOutCount = menus.filter((m) => m.soldOut).length;\n\n"
ZBODY = f'      {{soldOutCount && (\n        <p className="{COUNT}">품절 메뉴 {{soldOutCount}}개</p>\n      )}}\n' + MAP_SOLD
S["e_zero1"] = dict(FINAL, **{"components/MenuList.tsx": menulist(ZBODY, imports=IMP, before=ZERO)})
S["e_zero0"] = dict(FINAL, **{"data/menu.ts": ALL_OK, "components/MenuList.tsx": menulist(ZBODY, imports=IMP, before=ZERO)})
S["e_zero_fix"] = dict(FINAL, **{"data/menu.ts": ALL_OK, "components/MenuList.tsx": menulist(ZBODY.replace("{soldOutCount && (", "{soldOutCount > 0 && ("), imports=IMP, before=ZERO)})

# ---------------------------------------------------------------- real situations
DESS = [(101, "치즈케이크", 6000), (102, "쿠키", 3000)]
DLIST = ('import MenuCard from "./MenuCard";\nimport { desserts } from "../data/menu";\n\nfunction DessertList() {\n  return (\n    <section>\n'
         '      <h2 className="mt-10 text-center text-3xl font-bold text-amber-900">디저트</h2>\n'
         + MAP_SOLD.replace("menus.map", "desserts.map") + "    </section>\n  );\n}\n\nexport default DessertList;\n")
APP_D = APP.replace('import Footer from "./components/Footer";', 'import DessertList from "./components/DessertList";\nimport Footer from "./components/Footer";').replace("      <MenuList />\n", "      <MenuList />\n      <DessertList />\n")
S["x_dessert"] = dict(FINAL, **{"data/menu.ts": menu_ts(FOUR, sold=SOLDOUT, extra="\n" + "export " + arr(DESS, name="desserts", typed=True, sold=set(), indent="")),
                                "components/DessertList.tsx": DLIST, "App.tsx": APP_D})
NOTICE = ('const notices = [\n  "12월 25일은 쉬어요",\n  "텀블러를 가져오면 300원 빼 드려요",\n  "디카페인으로 바꿀 수 있어요",\n];\n\n'
          'function Notice() {\n  return (\n    <ul className="mx-auto mt-6 max-w-sm rounded-2xl bg-amber-100 p-6 text-amber-900">\n'
          '      {notices.map((text) => (\n        <li key={text}>· {text}</li>\n      ))}\n    </ul>\n  );\n}\n\nexport default Notice;\n')
APP_N = APP.replace('import MenuList from "./components/MenuList";', 'import Notice from "./components/Notice";\nimport MenuList from "./components/MenuList";').replace("      <Header />\n", "      <Header />\n      <Notice />\n")
S["x_notice"] = dict(FINAL, **{"components/Notice.tsx": NOTICE, "App.tsx": APP_N})
AV = "  const available = menus.filter((m) => !m.soldOut);\n\n"
CBODY = (f'      <p className="{COUNT}">\n        {{available.length === 0\n          ? "오늘은 모두 품절이에요"\n          : `지금 주문할 수 있는 메뉴 ${{available.length}}개`}}\n      </p>\n' + MAP_SOLD)
S["x_count"] = dict(FINAL, **{"components/MenuList.tsx": menulist(CBODY, imports=IMP, before=AV)})
S["x_count0"] = dict(S["x_count"], **{"data/menu.ts": menu_ts(FOUR, sold={n for _, n, _ in FOUR})})

for name, files in S.items():
    for f, body in files.items():
        to = os.path.join(OUT, name, f)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        open(to, "w").write(body)
SC = {k: sorted(v) for k, v in S.items()}
# the HMR scenes: open *_a, type into the second card's box, then save *_b's files without reloading
HMR = {"idx_b": {"from": "idx_a", "type": [1, "얼음 적게"]}, "id_b": {"from": "id_a", "type": [1, "얼음 적게"]}}
json.dump({"states": SC, "hmr": HMR}, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
