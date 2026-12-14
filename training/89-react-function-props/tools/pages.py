"""Writes every my-cafe state the deck (89) shows into tools/pages/NAME/ (only the files under src/ the student types;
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
S["base88"] = dict(COMMON, **{"App.tsx": app("      <Header />\n      <MenuList />\n"), "components/Header.tsx": HEADER88,
                              "components/MenuList.tsx": MENULIST88, "components/MenuCard.tsx": CARD88})
# Header wants the total, but qty lives inside each card
S["why"] = dict(S["base88"], **{"components/Header.tsx": header(extra=f'      <p className="{BAR}">장바구니 {{qty}}잔</p>\n')})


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
STATE_LOG = '  const [count, setCount] = useState(0);\n\n  function handleAdd() {\n    console.log("담기를 눌렀어요");\n    setCount(count + 1);\n  }\n\n'
S["min_log"] = dict(MIN_FILES, **{"App.tsx": app(BODY_MIN, IMP_STATE, STATE_LOG)})
S["call_parent"] = dict(MIN_FILES, **{"App.tsx": app(BODY_MIN.replace("onAdd={handleAdd}", "onAdd={handleAdd()}"), IMP_STATE, STATE_MIN)})

# ---------- with the id ----------
STATE_ID = '  const [count, setCount] = useState(0);\n\n  function handleAdd(id: number) {\n    console.log("담은 메뉴 번호:", id);\n    setCount(count + 1);\n  }\n\n'
ID_FILES = dict(COMMON, **{"components/Header.tsx": HEADER_C, "components/MenuList.tsx": LIST_ID, "components/MenuCard.tsx": CARD_ID})
S["id"] = dict(ID_FILES, **{"App.tsx": app(BODY_MIN, IMP_STATE, STATE_ID)})

# ---------- a cart of menus and its total ----------
STATE_CART = """  const [cart, setCart] = useState<Menu[]>([]);

  function handleAdd(id: number) {
    const menu = menus.find((m) => m.id === id);
    if (menu) {
      setCart([...cart, menu]);
    }
  }

  const total = cart.reduce((sum, m) => sum + m.price, 0);

"""
BODY_CART = f"      <Header count={{cart.length}} />\n      <p className=\"{TOTAL}\">합계 {{total}}원</p>\n      <MenuList onAdd={{handleAdd}} />\n"
S["cart"] = dict(ID_FILES, **{"App.tsx": app(BODY_CART, IMP_STATE, STATE_CART)})

# ---------- errors ----------
S["e_call_child"] = dict(S["id"], **{"components/MenuCard.tsx": CARD_ID.replace("onClick={() => onAdd(id)}", "onClick={onAdd(id)}")})
S["e_missing"] = dict(S["min"], **{"components/MenuList.tsx": LIST_MIN.replace(" onAdd={onAdd}", "")})
S["e_name"] = dict(S["min"], **{"components/MenuList.tsx": LIST_MIN.replace(" onAdd={onAdd}", " onClick={onAdd}")})
S["e_args"] = dict(S["id"], **{"components/MenuCard.tsx": CARD_ID.replace("onAdd: (id: number) => void;", "onAdd: () => void;")})

# ---------- real situations ----------
CART_TS = f"""export type CartItem = {{
  id: number;
  name: string;
  price: number;
  qty: number;
}};

type CartProps = {{
  items: CartItem[];
  onRemove: (id: number) => void;
  onClear: () => void;
}};

function Cart({{ items, onRemove, onClear }}: CartProps) {{
  const total = items.reduce((sum, c) => sum + c.price * c.qty, 0);

  return (
    <section className="mx-auto mt-6 max-w-sm rounded-2xl bg-white p-6 shadow-md">
      <h2 className="{H2}">장바구니</h2>
      {{items.length === 0 && <p className="mt-2 text-amber-700">아직 담은 메뉴가 없어요</p>}}
      <ul>
        {{items.map((c) => (
          <li key={{c.id}} className="mt-3 text-lg">
            {{c.name}} × {{c.qty}} · {{c.price * c.qty}}원
            <button className="ml-3 rounded-full bg-amber-200 px-3 py-1 text-sm font-bold text-amber-900" onClick={{() => onRemove(c.id)}}>빼기</button>
          </li>
        ))}}
      </ul>
      <p className="mt-4 text-xl font-bold text-amber-900">합계 {{total}}원</p>
      <button className="mt-4 rounded-full bg-amber-900 px-5 py-2 font-bold text-white" onClick={{onClear}}>비우기</button>
    </section>
  );
}}

export default Cart;
"""
STATE_X = """  const [cart, setCart] = useState<CartItem[]>([]);

  function handleAdd(id: number) {
    const inCart = cart.find((c) => c.id === id);
    if (inCart) {
      setCart(cart.map((c) => (c.id === id ? { ...c, qty: c.qty + 1 } : c)));
      return;
    }
    const menu = menus.find((m) => m.id === id);
    if (menu) {
      setCart([...cart, { id: menu.id, name: menu.name, price: menu.price, qty: 1 }]);
    }
  }

  function handleRemove(id: number) {
    setCart(cart.filter((c) => c.id !== id));
  }

  function handleClear() {
    setCart([]);
  }

"""

BODY_X = "      <Header count={count} />\n      <MenuList onAdd={handleAdd} />\n      <Cart items={cart} onRemove={handleRemove} onClear={handleClear} />\n"
COUNT_LINE = "  const count = cart.reduce((sum, c) => sum + c.qty, 0);\n\n"
S["x_cart"] = dict(ID_FILES, **{"App.tsx": app(BODY_X, IMP_STATE, STATE_X + COUNT_LINE), "components/Cart.tsx": CART_TS})

# the whole mini cafe: the search box becomes its own component inside MenuList (keyword stays in MenuList)
SEARCH_TS = """type SearchBoxProps = {
  keyword: string;
  onSearch: (text: string) => void;
};

function SearchBox({ keyword, onSearch }: SearchBoxProps) {
  return (
    <input
      className="mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
      placeholder="메뉴 찾기"
      value={keyword}
      onChange={(e) => onSearch(e.target.value)}
    />
  );
}

export default SearchBox;
"""
LIST_APP = menulist2("(id: number) => void", before="id={m.id} ", after=" onAdd={onAdd}").replace(
    'import MenuCard from "./MenuCard";\n', 'import MenuCard from "./MenuCard";\nimport SearchBox from "./SearchBox";\n').replace(
    SEARCH_BLOCK, "      <SearchBox keyword={keyword} onSearch={setKeyword} />\n")
S["x_app"] = dict(S["x_cart"], **{"components/MenuList.tsx": LIST_APP, "components/SearchBox.tsx": SEARCH_TS})

# what demo.js presses: shot name -> list of steps; a step is [css selector, index among matches] or ["type", selector, text]
ADD = "button:text-is('담기')"
PLUS = "button:text-is('+')"
STEPS = {
    "base88": {"base88": [], "base88_c": [[PLUS, 0], [PLUS, 0], [PLUS, 1]]},
    "why": {"why": []},
    "min": {"min0": [], "min": [[ADD, 0], [ADD, 0], [ADD, 1]]},
    "min_log": {"min_log": [[ADD, 0], [ADD, 1], [ADD, 2]]},
    "call_parent": {"call_parent": []},
    "id": {"id": [[ADD, 0], [ADD, 1], [ADD, 2]]},
    "cart": {"cart0": [], "cart": [[ADD, 0], [ADD, 1], [ADD, 2]]},
    "e_call_child": {"e_call_child": []},
    "e_missing": {"e_missing": [[ADD, 0]]},
    "e_name": {"e_name": [[ADD, 0]]},
    "e_args": {"e_args": [[ADD, 1]]},
    "x_cart": {"x_cart0": [], "x_cart": [[ADD, 0], [ADD, 0], [ADD, 1], [ADD, 2]], "x_cart_rm": [[ADD, 0], [ADD, 0], [ADD, 1], [ADD, 2], ["button:text-is('빼기')", 1]],
               "x_cart_clear": [[ADD, 0], [ADD, 1], ["button:text-is('비우기')", 0]]},
    "x_app": {"x_app": [[ADD, 0], [ADD, 0], [ADD, 1], ["type", "input", "라"]], "x_app_full": [[ADD, 0], [ADD, 0], [ADD, 1]]},
}

SCN = {}
for name, files in S.items():
    d = os.path.join(OUT, name)
    for f, txt in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
        open(os.path.join(d, f), "w").write(txt)
    SCN[name] = {"files": sorted(files), "shots": STEPS.get(name, {name: []})}
json.dump(SCN, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
