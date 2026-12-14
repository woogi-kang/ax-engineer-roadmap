"""Writes every my-cafe state the deck (92) shows into tools/pages/NAME/ (only the files under src/ the student types;
main.tsx and index.css stay as 81 and 84 left them). tools/demo.js copies each state into a real Vite project, saves
the files through Prettier, runs tsc, opens the page in Chromium and presses the buttons each scenario lists.
88 ends with App = Header, MenuList, Footer; MenuList keeps the search keyword and maps the menus; every MenuCard
counts its own cups (useState inside the card). 89 starts there."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

MAIN = "min-h-screen bg-amber-50 p-10"
H1 = "text-center text-4xl font-bold text-amber-900"
CARD = "mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100"
H2 = "text-2xl font-bold text-amber-900"
PRICE = "mt-2 text-lg text-amber-700"
BTN = "mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white"
SOLD = "mt-4 font-bold text-gray-400"
BADGE = "ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700"
INPUT = "mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
TOTAL = "mt-6 text-center text-xl font-bold text-amber-900"
BAR = "mx-auto mt-6 max-w-sm rounded-xl bg-amber-900 p-4 text-center text-lg font-bold text-white"
QBTN = "rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"

MENU_TS = """export type Menu = {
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


# ---------- 88's last code ----------
CARD88 = f"""import {{ useState }} from "react";

type MenuCardProps = {{
  name: string;
  price: number;
  soldOut: boolean;
}};

function MenuCard({{ name, price, soldOut }}: MenuCardProps) {{
  const [qty, setQty] = useState(0);

  function minus() {{
    if (qty > 0) {{
      setQty(qty - 1);
    }}
  }}

  return (
    <div className="{CARD}">
      <h2 className="{H2}">
        {{name}}
        {{soldOut && <span className="{BADGE}">품절</span>}}
      </h2>
      <p className="{PRICE}">{{price}}원</p>
      {{soldOut ? (
        <p className="{SOLD}">오늘은 품절이에요</p>
      ) : (
        <div className="mt-4">
          <button className="{QBTN}" onClick={{() => minus()}}>
            −
          </button>
          <span className="mx-4 text-xl font-bold text-amber-900">{{qty}}잔</span>
          <button className="{QBTN}" onClick={{() => setQty(qty + 1)}}>
            +
          </button>
        </div>
      )}}
    </div>
  );
}}

export default MenuCard;
"""

FOOTER_TS = """function Footer() {
  return (
    <footer className="mt-10 text-center text-sm text-amber-700">
      우리구 커피로 1 · 전화 02-123-4567
    </footer>
  );
}

export default Footer;
"""
ORDER_TS = f"""function OrderButton() {{
  return <button className="{BTN}">담기</button>;
}}

export default OrderButton;
"""
HOURS = '      <p className="mt-2 text-center text-amber-700">매일 9시부터 21시까지 열어요</p>\n'


def header(props=False, extra=""):
    if not props:
        return ("export default function Header() {\n  return (\n    <header>\n"
                f'      <h1 className="{H1}">우리 카페 메뉴</h1>\n' + HOURS + extra + "    </header>\n  );\n}\n")
    return ("type HeaderProps = {\n  count: number;\n};\n\nexport default function Header({ count }: HeaderProps) {\n  return (\n    <header>\n"
            f'      <h1 className="{H1}">우리 카페 메뉴</h1>\n' + HOURS + f'      <p className="{BAR}">장바구니 {{count}}잔</p>\n' + "    </header>\n  );\n}\n")


HEADER88 = header()
SEARCH_BLOCK = (f'      <input\n        className="{INPUT}"\n        placeholder="메뉴 찾기"\n        value={{keyword}}\n'
                '        onChange={(e) => setKeyword(e.target.value)}\n      />\n')
EMPTY = '      {shown.length === 0 && <p className="mt-4 text-center text-amber-700">찾는 메뉴가 없어요</p>}\n'
EFFECT = ('  useEffect(() => {\n    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";\n  }, [keyword]);\n\n')
CARD_PROPS0 = "name={m.name} price={m.price} soldOut={m.soldOut}"


def menulist2(props_type, before="", after=""):
    """MenuList that passes onAdd on: <MenuCard key {before}name price soldOut{after} />"""
    imp = 'import { useEffect, useState } from "react";\nimport MenuCard from "./MenuCard";\nimport { menus } from "../data/menu";\n\n'
    sig = f"type MenuListProps = {{\n  onAdd: {props_type};\n}};\n\nfunction MenuList({{ onAdd }}: MenuListProps) {{\n"
    st = '  const [keyword, setKeyword] = useState("");\n  const shown = menus.filter((m) => m.name.includes(keyword));\n\n' + EFFECT
    return (imp + sig + st + "  return (\n    <section>\n" + SEARCH_BLOCK + EMPTY + "      {shown.map((m) => (\n"
            + f"        <MenuCard key={{m.id}} {before}{CARD_PROPS0}{after} />\n" + "      ))}\n    </section>\n  );\n}\n\nexport default MenuList;\n")


MENULIST88 = ('import { useEffect, useState } from "react";\nimport MenuCard from "./MenuCard";\nimport { menus } from "../data/menu";\n\n'
              "function MenuList() {\n" + '  const [keyword, setKeyword] = useState("");\n  const shown = menus.filter((m) => m.name.includes(keyword));\n\n' + EFFECT
              + "  return (\n    <section>\n" + SEARCH_BLOCK + EMPTY + "      {shown.map((m) => (\n"
              + f"        <MenuCard key={{m.id}} {CARD_PROPS0} />\n" + "      ))}\n    </section>\n  );\n}\n\nexport default MenuList;\n")


def app(body, imports="", state=""):
    imp = imports + 'import Header from "./components/Header";\nimport MenuList from "./components/MenuList";\n'
    if "<Cart" in body:
        imp += 'import Cart, { type CartItem } from "./components/Cart";\n'
    imp += 'import Footer from "./components/Footer";\n'
    if "menus." in state:
        imp += 'import { menus' + (", type Menu" if "Menu[]" in state else "") + ' } from "./data/menu";\n'
    return (imp + "\nfunction App() {\n" + state + "  return (\n" + f'    <main className="{MAIN}">\n' + body
            + "      <Footer />\n    </main>\n  );\n}\n\nexport default App;\n")


COMMON = {"components/Footer.tsx": FOOTER_TS, "components/OrderButton.tsx": ORDER_TS, "data/menu.ts": MENU_TS}
S = {}


# ---------- MenuCard that only tells (onAdd) ----------
def card(props_type, args, button, extra_types=""):
    return f"""type MenuCardProps = {{
{extra_types}  name: string;
  price: number;
  soldOut: boolean;
  onAdd: {props_type};
}};

function MenuCard({{ {args} }}: MenuCardProps) {{
  return (
    <div className="{CARD}">
      <h2 className="{H2}">
        {{name}}
        {{soldOut && <span className="{BADGE}">품절</span>}}
      </h2>
      <p className="{PRICE}">{{price}}원</p>
      {{soldOut ? (
        <p className="{SOLD}">오늘은 품절이에요</p>
      ) : (
        {button}
      )}}
    </div>
  );
}}

export default MenuCard;
"""


CARD_MIN = card("() => void", "name, price, soldOut, onAdd", f'<button className="{BTN}" onClick={{onAdd}}>담기</button>')
CARD_ID = card("(id: number) => void", "id, name, price, soldOut, onAdd", f'<button className="{BTN}" onClick={{() => onAdd(id)}}>담기</button>', "  id: number;\n")
LIST_MIN = menulist2("() => void", after=" onAdd={onAdd}")
LIST_ID = menulist2("(id: number) => void", before="id={m.id} ", after=" onAdd={onAdd}")

IMP_STATE = 'import { useState } from "react";\n'
STATE_MIN = "  const [count, setCount] = useState(0);\n\n  function handleAdd() {\n    setCount(count + 1);\n  }\n\n"
BODY_MIN = "      <Header count={count} />\n      <MenuList onAdd={handleAdd} />\n"
HEADER_C = header(props=True)
MIN_FILES = dict(COMMON, **{"components/Header.tsx": HEADER_C, "components/MenuList.tsx": LIST_MIN, "components/MenuCard.tsx": CARD_MIN})
S["min"] = dict(MIN_FILES, **{"App.tsx": app(BODY_MIN, IMP_STATE, STATE_MIN)})

# =====================================================================================================================
# 92: the menus move out of menu.ts into api/menus.json, served by a Python server, and MenuList fetches them
# =====================================================================================================================
S["base"] = S["min"]
S["base_price"] = dict(S["min"], **{"data/menu.ts": MENU_TS.replace("price: 4500", "price: 4300")})

MENU_TYPE_TS = """export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};
"""
CFG_PLAIN = """import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
});
"""
CFG_PROXY = """import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
"""
ROOT_CFG = "@vite.config.ts"

FX_OK = """  useEffect(() => {
    async function loadMenus() {
      const res = await fetch("/api/menus.json");
      const data = await res.json();
      setMenus(data);
    }

    loadMenus();
  }, []);

"""


def menulist_fetch(effect):
    imp = 'import { useEffect, useState } from "react";\nimport MenuCard from "./MenuCard";\nimport type { Menu } from "../data/menu";\n\n'
    sig = "type MenuListProps = {\n  onAdd: () => void;\n};\n\nfunction MenuList({ onAdd }: MenuListProps) {\n"
    st = ('  const [menus, setMenus] = useState<Menu[]>([]);\n  const [keyword, setKeyword] = useState("");\n'
          "  const shown = menus.filter((m) => m.name.includes(keyword));\n\n")
    return (imp + sig + st + effect + EFFECT + "  return (\n    <section>\n" + SEARCH_BLOCK + EMPTY + "      {shown.map((m) => (\n"
            + f"        <MenuCard key={{m.id}} {CARD_PROPS0} onAdd={{onAdd}} />\n" + "      ))}\n    </section>\n  );\n}\n\nexport default MenuList;\n")


def fetch_state(effect, cfg=CFG_PROXY):
    return dict(MIN_FILES, **{"App.tsx": S["min"]["App.tsx"], "data/menu.ts": MENU_TYPE_TS, "components/MenuList.tsx": menulist_fetch(effect), ROOT_CFG: cfg})


S["ok"] = fetch_state(FX_OK)
S["e_loop"] = fetch_state('  fetch("/api/menus.json")\n    .then((res) => res.json())\n    .then((data) => setMenus(data));\n\n')
S["e_asyncfx"] = fetch_state("""  useEffect(async () => {
    const res = await fetch("/api/menus.json");
    const data = await res.json();
    setMenus(data);
  }, []);

""")
S["e_cors"] = fetch_state(FX_OK.replace('"/api/menus.json"', '"http://localhost:8000/api/menus.json"'))
S["e_noproxy"] = fetch_state(FX_OK, CFG_PLAIN)
S["e_404"] = fetch_state(FX_OK.replace("menus.json", "menu.json"))
S["e_noawait"] = fetch_state(FX_OK.replace("await res.json()", "res.json()"))
S["e_off"] = fetch_state(FX_OK)

ADD = "button:text-is('담기')"
STEPS = {
    "base": {"base": [], "base_add": [[ADD, 0], [ADD, 1]]},
    "base_price": {"base_price": []},
    "ok": {"ok": [], "ok_add": [[ADD, 0], [ADD, 1]], "py_json": [["@url", "http://localhost:8000/api/menus.json"]],
           "py_dir": [["@url", "http://localhost:8000/"]], "ok_price": [["@json", "price"]], "ok_new": [["@json", "new"]],
           "ok_search": [["@json", "new"], ["type", "input", "라"]]},
    "e_loop": {"e_loop": []}, "e_asyncfx": {"e_asyncfx": []}, "e_cors": {"e_cors": []}, "e_noproxy": {"e_noproxy": []},
    "e_404": {"e_404": []}, "e_noawait": {"e_noawait": []}, "e_off": {"e_off": [["@server", "off"]]},
}

NODE = {
    "n1": """async function main() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  console.log(res.status, res.ok);
}

main();
""",
    "n2": """async function main() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  console.log(res.json());
}

main();
""",
    "n3": """async function main() {
  const res = await fetch("http://localhost:8000/api/menus.json");
  const data = await res.json();
  console.log(data.length);
  console.log(data[0]);
}

main();
""",
}

S.pop("min")
SCN = {}
for name, files in S.items():
    d = os.path.join(OUT, name)
    for f, txt in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
        open(os.path.join(d, f), "w").write(txt)
    SCN[name] = {"files": sorted(files), "shots": STEPS.get(name, {name: []})}
json.dump({"states": SCN, "node": NODE}, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
