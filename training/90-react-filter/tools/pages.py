"""Writes every my-cafe state the deck (90) shows into tools/pages/NAME/ (only the files under src/ the student types;
main.tsx and index.css stay as 81 and 84 left them) and tools/pages/scenarios.json. tools/demo.js copies each state into
a real Vite project, saves the files through Prettier, runs tsc, opens the page in Chromium and does what each shot lists.
88/89 end with App = Header, MenuList, Footer; MenuList keeps the search keyword and maps the menus. 90 starts there
(the card shows only name, price and the 품절 badge; the menu data gets a category and grows to eight)."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

MAIN = "min-h-screen bg-amber-50 p-10"
H1 = "text-center text-4xl font-bold text-amber-900"
CARD = "mx-auto mt-3 max-w-sm rounded-2xl border border-amber-200 bg-white px-5 py-3 shadow-md"
H2 = "text-xl font-bold text-amber-900"
PRICE = "mt-1 text-amber-700"
BADGE = "ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700"
INPUT = "mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
NOTE = "mt-4 text-center text-amber-700"
ON = "rounded-full bg-amber-700 px-4 py-1 font-bold text-white"
OFF = "rounded-full bg-amber-200 px-4 py-1 font-bold text-amber-900"

MENU_TS = """export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  category: string;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false, category: "커피" },
  { id: 2, name: "라떼", price: 5000, soldOut: true, category: "커피" },
  { id: 3, name: "모카", price: 5500, soldOut: false, category: "커피" },
  { id: 4, name: "녹차", price: 4800, soldOut: false, category: "차" },
  { id: 5, name: "유자차", price: 5200, soldOut: false, category: "차" },
  { id: 6, name: "치즈케이크", price: 6500, soldOut: false, category: "디저트" },
  { id: 7, name: "마들렌", price: 3500, soldOut: true, category: "디저트" },
  { id: 8, name: "쿠키", price: 2800, soldOut: false, category: "디저트" },
];
"""

APP = f"""import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";

function App() {{
  return (
    <main className="{MAIN}">
      <Header />
      <MenuList />
      <Footer />
    </main>
  );
}}

export default App;
"""
HEADER = f"""export default function Header() {{
  return (
    <header>
      <h1 className="{H1}">우리 카페 메뉴</h1>
      <p className="mt-2 text-center text-amber-700">매일 9시부터 21시까지 열어요</p>
    </header>
  );
}}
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
CARDTSX = f"""type MenuCardProps = {{
  name: string;
  price: number;
  soldOut: boolean;
}};

function MenuCard({{ name, price, soldOut }}: MenuCardProps) {{
  return (
    <div className="{CARD}">
      <h2 className="{H2}">
        {{name}}
        {{soldOut && <span className="{BADGE}">품절</span>}}
      </h2>
      <p className="{PRICE}">{{price}}원</p>
    </div>
  );
}}

export default MenuCard;
"""
SEARCH_INPUT = f"""      <input
        className="{INPUT}"
        placeholder="메뉴 찾기"
        value={{keyword}}
        onChange={{(e) => setKeyword(e.target.value)}}
      />
"""
EMPTY = f'      {{shown.length === 0 && <p className="{NOTE}">찾는 메뉴가 없어요</p>}}\n'
CARDS = "      {shown.map((m) => (\n        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />\n      ))}\n"
BTNS = f"""      <div className="mt-4 flex justify-center gap-2">
        {{categories.map((c) => (
          <button key={{c}} className={{category === c ? activeBtn : idleBtn}} onClick={{() => setCategory(c)}}>
            {{c}}
          </button>
        ))}}
      </div>
"""
BTN_CONST = f'const categories = ["전체", "커피", "차", "디저트"];\nconst activeBtn = "{ON}";\nconst idleBtn = "{OFF}";\n\n'
CHECK = f"""      <label className="mt-4 flex items-center justify-center gap-2 text-amber-900">
        <input type="checkbox" checked={{hideSold}} onChange={{(e) => setHideSold(e.target.checked)}} />
        품절 빼기
      </label>
"""
COUNT = f'      <p className="{NOTE}">{{shown.length}}개</p>\n'
IMPORT = 'import { useState } from "react";\nimport { menus } from "../data/menu";\nimport MenuCard from "./MenuCard";\n\n'


def ml(head, body_state, shown_code, ui):
    return IMPORT + head + "export default function MenuList() {\n" + body_state + "\n" + shown_code + "\n  return (\n    <section>\n" + ui + "    </section>\n  );\n}\n"


KW = '  const [keyword, setKeyword] = useState("");\n'
CAT = '  const [category, setCategory] = useState("전체");\n'
SOLD = "  const [hideSold, setHideSold] = useState(false);\n"
PRC = "  const [maxPrice, setMaxPrice] = useState(10000);\n"
SHOWN_KW = "  const shown = menus.filter((m) => m.name.includes(keyword));\n"
SHOWN_KW_T = "  const shown = menus.filter((m) => m.name.includes(keyword.trim()));\n"
SHOWN_CAT = '  const shown = menus.filter((m) => category === "전체" || m.category === category);\n'
SHOWN_ALL = """  const shown = menus.filter((m) => {
    const matchName = m.name.includes(keyword.trim());
    const matchCategory = category === "전체" || m.category === category;
    const matchSold = !hideSold || !m.soldOut;
    return matchName && matchCategory && matchSold;
  });
"""
SHOWN_CHAIN = """  const shown = menus
    .filter((m) => m.name.includes(keyword.trim()))
    .filter((m) => category === "전체" || m.category === category)
    .filter((m) => !hideSold || !m.soldOut);
"""

# ---- 88's last list: search only ----
ML_SEARCH = ml("", KW, SHOWN_KW, SEARCH_INPUT + EMPTY + CARDS)
# ---- 1 part ----
ML_MIN = ml(BTN_CONST, CAT, SHOWN_CAT, BTNS + CARDS)
ML_FULL = ml(BTN_CONST, KW + CAT + SOLD, SHOWN_ALL, SEARCH_INPUT + BTNS + CHECK + COUNT + EMPTY + CARDS)
ML_CHAIN = ml(BTN_CONST, KW + CAT + SOLD, SHOWN_CHAIN, SEARCH_INPUT + BTNS + CHECK + COUNT + EMPTY + CARDS)
ML_FULL_NOTRIM = ML_FULL.replace("keyword.trim()", "keyword")
# ---- derived: shown in its own state (wrong) ----
ML_SHOWNSTATE = ml("", KW + "  const [shown, setShown] = useState(menus);\n\n  function handleSearch(text: string) {\n    setKeyword(text);\n    setShown(menus.filter((m) => m.name.includes(keyword)));\n  }\n", "",
                   SEARCH_INPUT.replace("setKeyword(e.target.value)", "handleSearch(e.target.value)") + EMPTY + CARDS)
# ---- errors ----
ML_E_RETURN = ml("", KW, "  const shown = menus.filter((m) => {\n    m.name.includes(keyword);\n  });\n", SEARCH_INPUT + EMPTY + CARDS)
ML_E_MAPMENUS = ml("", KW, SHOWN_KW, SEARCH_INPUT + COUNT + EMPTY + CARDS.replace("shown.map", "menus.map"))
ML_E_OVERWRITE = IMPORT + """export default function MenuList() {
  const [list, setList] = useState(menus);

  return (
    <section>
""" + SEARCH_INPUT.replace("value={keyword}\n        ", "").replace("setKeyword(e.target.value)", "setList(list.filter((m) => m.name.includes(e.target.value)))") + """      {list.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
"""
# ---- real situation: whole menu board ----
RESET = f"""  function reset() {{
    setKeyword("");
    setCategory("전체");
    setHideSold(false);
    setMaxPrice(10000);
  }}
"""
PRICE_BTNS = f"""      <div className="mt-3 flex justify-center gap-2">
        <button className={{maxPrice === 10000 ? activeBtn : idleBtn}} onClick={{() => setMaxPrice(10000)}}>
          전체 가격
        </button>
        <button className={{maxPrice === 5000 ? activeBtn : idleBtn}} onClick={{() => setMaxPrice(5000)}}>
          5000원 이하
        </button>
      </div>
"""
SHOWN_BOARD = SHOWN_ALL.replace("    return matchName", "    const matchPrice = m.price <= maxPrice;\n    return matchName").replace("matchSold;", "matchSold && matchPrice;")
RESET_BTN = f'      <button className="mx-auto mt-4 block rounded-lg border border-amber-300 px-4 py-1 text-amber-900" onClick={{reset}}>\n        조건 지우기\n      </button>\n'
ML_BOARD = ml(BTN_CONST, KW + CAT + SOLD + PRC, SHOWN_BOARD + "\n" + RESET, SEARCH_INPUT + BTNS + PRICE_BTNS + CHECK + COUNT + RESET_BTN + EMPTY + CARDS)

# ---- re-render proof: MenuList logs every time React calls it ----
ML_MIN_LOG = ML_MIN.replace("\n  return (", '  console.log("MenuList를 그려요:", category, shown.length);\n\n  return (', 1)
# ---- lag: shown kept in state ----
# ---- picks: a second filter on the same menus ----
PICKS = "  const picks = menus.filter((m) => !m.soldOut && m.price <= 4500);\n"
PICKS_UI = '      <p className="mx-auto mt-4 max-w-sm rounded-xl bg-amber-100 px-4 py-2 text-center font-bold text-amber-900">\n        오늘의 추천: {picks.map((m) => m.name).join(", ")}\n      </p>\n'
ML_PICKS = ml(BTN_CONST, KW + CAT + SOLD, SHOWN_ALL + PICKS, PICKS_UI + SEARCH_INPUT + BTNS + CHECK + COUNT + EMPTY + CARDS)

WHY_MENU = MENU_TS.replace("  category: string;\n", "").replace(', category: "커피"', "").replace(', category: "차"', "").replace(', category: "디저트"', "")
WHY_MENU = WHY_MENU[:WHY_MENU.index("  { id: 5")] + "];\n\n" + """// 커피만 모아 둔 목록을 복사해서 따로 만들었어요
export const coffeeMenus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: false },
  { id: 3, name: "모카", price: 5500, soldOut: false },
];
"""
WHY_MENU = WHY_MENU.replace('  { id: 4, name: "녹차", price: 4800, soldOut: false },\n];', '  { id: 4, name: "녹차", price: 4800, soldOut: false },\n];')
ML_WHY = """import { menus, coffeeMenus } from "../data/menu";
import MenuCard from "./MenuCard";

export default function MenuList() {
  return (
    <section>
      <h2 className="mt-6 text-center text-xl font-bold text-amber-900">전체</h2>
      {menus.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
      <h2 className="mt-6 text-center text-xl font-bold text-amber-900">커피만</h2>
      {coffeeMenus.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} soldOut={m.soldOut} />
      ))}
    </section>
  );
}
"""

def files(menu, mlist):
    return {"App.tsx": APP, "components/Header.tsx": HEADER, "components/Footer.tsx": FOOTER, "components/MenuCard.tsx": CARDTSX,
            "components/MenuList.tsx": mlist, "data/menu.ts": menu}

TXT = "input:not([type=checkbox])"
CHK = "input[type=checkbox]"
STATES = {
    "why": (files(WHY_MENU, ML_WHY), {"why": []}),
    "search": (files(MENU_TS, ML_SEARCH), {"search0": [], "search_ra": [["type", TXT, "라"]], "search_none": [["type", TXT, "쿠키쿠키"]]}),
    "min": (files(MENU_TS, ML_MIN), {"min0": [], "min_tea": [["button", 2]]}),
    "full": (files(MENU_TS, ML_FULL), {"full0": [], "full_tea": [["button", 2]], "full_hide": [[CHK, 0]], "full_ra": [["type", TXT, "라"]],
             "full_none": [["type", TXT, "쿠키쿠키"]], "full_combo": [["button", 1], [CHK, 0]], "full_space": [["type", TXT, "라떼 "]]}),
    "chain": (files(MENU_TS, ML_CHAIN), {"chain_combo": [["button", 1], [CHK, 0]]}),
    "e_shownstate": (files(MENU_TS, ML_SHOWNSTATE), {"e_shownstate": [["type", TXT, "라"]]}),
    "e_return": (files(MENU_TS, ML_E_RETURN), {"e_return": []}),
    "e_mapmenus": (files(MENU_TS, ML_E_MAPMENUS), {"e_mapmenus": [["type", TXT, "라"]]}),
    "e_overwrite": (files(MENU_TS, ML_E_OVERWRITE), {"e_overwrite0": [["type", TXT, "라떼"]], "e_overwrite": [["type", TXT, "라떼"], ["press", TXT, "Backspace"], ["press", TXT, "Backspace"]]}),
    "e_trim": (files(MENU_TS, ML_FULL_NOTRIM), {"e_trim": [["type", TXT, "라떼 "]]}),
    "min_log": (files(MENU_TS, ML_MIN_LOG), {"minlog0": [], "minlog_tea": [["button", 2]]}),
    "lag": (files(MENU_TS, ML_SHOWNSTATE), {"lag_mo": [["type", TXT, "모"]], "lag_back": [["type", TXT, "모"], ["press", TXT, "Backspace"]]}),
    "picks": (files(MENU_TS, ML_PICKS), {"picks0": [], "picks_tea": [["button", 2]]}),
    "board": (files(MENU_TS, ML_BOARD), {"board0": [], "board_set": [["button", 3], ["button", 5]], "board_reset": [["button", 3], ["button", 5], ["button", 6]]}),
}
sc = {}
for name, (fl, shots) in STATES.items():
    for f, body in fl.items():
        path = os.path.join(OUT, name, f)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(body)
    sc[name] = {"files": list(fl.keys()), "shots": shots}
json.dump(sc, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(STATES), "states")
