"""Writes every my-cafe state the deck (88) shows into tools/pages/NAME/ and tools/pages/scenarios.json.
Only the files under src/ that the student types; main.tsx (with StrictMode) and index.css stay as 81 and 84 left them.
Each scenario has steps: what the student does in the browser (click a button on card k, type in the input, wait),
then a screenshot. tools/demo.js runs them in a real Vite project with Chromium.

86 made MenuCard (props name, price), 87 moved the menu to src/data/menu.ts and drew the cards with menus.map,
with a 품절 badge for soldOut. 88 starts there."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

MAIN = "min-h-screen bg-amber-50 p-10"
H1 = "text-center text-4xl font-bold text-amber-900"
CARD = "mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100"
H2 = "text-2xl font-bold text-amber-900"
PRICE = "mt-2 text-lg text-amber-700"
BADGE = "ml-2 rounded-full bg-red-100 px-3 py-1 text-sm font-bold text-red-700"
BTN = "rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
QTY = "mx-4 text-xl font-bold text-amber-900"
INPUT = "mx-auto mt-6 block w-full max-w-sm rounded-lg border border-amber-300 bg-white px-4 py-2"
NOTE = "mt-4 text-center text-amber-700"

MENU_TS = '''export type Menu = {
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
'''

PROPS = "type MenuCardProps = {\n  name: string;\n  price: number;\n  soldOut: boolean;\n};\n\n"
HEAD_LINES = (f'      <h2 className="{H2}">\n        {{name}}\n        {{soldOut && <span className="{BADGE}">품절</span>}}\n      </h2>\n'
              f'      <p className="{PRICE}">{{price}}원</p>\n')


def card(body_before="", qty_row=None, imports='import { useState } from "react";\n\n', extra_after=""):
    """MenuCard.tsx. body_before: lines inside the function before return. qty_row: the JSX under the price."""
    row = qty_row if qty_row is not None else (
        f'      <div className="mt-4">\n'
        f'        <button className="{BTN}" onClick={{() => setQty(qty + 1)}}>\n          +\n        </button>\n'
        f'        <span className="{QTY}">{{qty}}잔</span>\n      </div>\n')
    return (f"{imports}{PROPS}function MenuCard({{ name, price, soldOut }}: MenuCardProps) {{\n{body_before}"
            f'  return (\n    <div className="{CARD}">\n{HEAD_LINES}{row}{extra_after}    </div>\n  );\n}}\n\nexport default MenuCard;\n')


def plus_minus(minus="setQty(qty - 1)", plus="setQty(qty + 1)"):
    return (f'      <div className="mt-4">\n'
            f'        <button className="{BTN}" onClick={{() => {minus}}}>\n          −\n        </button>\n'
            f'        <span className="{QTY}">{{qty}}잔</span>\n'
            f'        <button className="{BTN}" onClick={{() => {plus}}}>\n          +\n        </button>\n      </div>\n')


HEADER = (f'export default function Header() {{\n  return (\n    <header>\n      <h1 className="{H1}">우리 카페 메뉴</h1>\n'
          '      <p className="mt-2 text-center text-amber-700">매일 9시부터 21시까지 열어요</p>\n    </header>\n  );\n}\n')
FOOTER = ('function Footer() {\n  return (\n    <footer className="mt-10 text-center text-sm text-amber-700">\n'
          '      우리구 커피로 1 · 전화 02-123-4567\n    </footer>\n  );\n}\n\nexport default Footer;\n')
ORDER_BUTTON = ('function OrderButton() {\n  return <button className="mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white">담기</button>;\n}\n\n'
                'export default OrderButton;\n')


def app(extra_import="", extra_jsx=""):
    """87's App.tsx: Header, MenuList, Footer. 88 keeps it and only adds TodayPick in part 6."""
    return (f'import Header from "./components/Header";\nimport MenuList from "./components/MenuList";\nimport Footer from "./components/Footer";\n{extra_import}\n'
            f'function App() {{\n  return (\n    <main className="{MAIN}">\n      <Header />\n{extra_jsx}      <MenuList />\n      <Footer />\n    </main>\n  );\n}}\n\nexport default App;\n')


def menulist(body="", imports="", before_return="", menus_expr="menus"):
    """87's MenuList.tsx (menus.map inside a section). 88 puts the search box and its state here."""
    return (f'{imports}import MenuCard from "./MenuCard";\nimport {{ menus }} from "../data/menu";\n\n'
            f"function MenuList() {{\n{before_return}  return (\n    <section>\n{body}"
            f"      {{{menus_expr}.map((m) => (\n        <MenuCard key={{m.id}} name={{m.name}} price={{m.price}} soldOut={{m.soldOut}} />\n      ))}}\n"
            f"    </section>\n  );\n}}\n\nexport default MenuList;\n")


APP = app()
LIST = menulist()
S = {}


def add(name, files, steps):
    S[name] = {"files": files, "steps": steps}


def std(card_src, list_src=LIST, app_src=APP, **more):
    d = {"App.tsx": app_src, "components/Header.tsx": HEADER, "components/MenuList.tsx": list_src, "components/MenuCard.tsx": card_src,
         "components/OrderButton.tsx": ORDER_BUTTON, "components/Footer.tsx": FOOTER, "data/menu.ts": MENU_TS}
    d.update(more)
    return d


# ---------- part 1 ----------
# 87's end: no qty yet
add("base87", std(card(imports='import OrderButton from "./OrderButton";\n\n',
                       qty_row='      {soldOut ? <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p> : <OrderButton />}\n')), [{"shot": "base87"}])
# a plain variable: console counts, the screen stays at 0
VAR_ROW = (f'      <div className="mt-4">\n'
           f'        <button\n          className="{BTN}"\n          onClick={{() => {{\n            qty = qty + 1;\n            console.log("qty:", qty);\n          }}}}\n        >\n          +\n        </button>\n'
           f'        <span className="{QTY}">{{qty}}잔</span>\n      </div>\n')
add("var", std(card(body_before="  let qty = 0;\n\n", qty_row=VAR_ROW, imports="")),
    [{"shot": "var0"}, {"act": [["click", 0, "+", 3]], "shot": "var3"}])
# useState: the smallest
add("state", std(card(body_before="  const [qty, setQty] = useState(0);\n\n")),
    [{"shot": "state0"}, {"act": [["click", 0, "+", 3]], "shot": "state3"},
     {"act": [["click", 2, "+", 1]], "shot": "state-each"}])
# re-render log: which card runs again
add("render", std(card(body_before='  const [qty, setQty] = useState(0);\n  console.log("그려요:", name, qty);\n\n')),
    [{"shot": "render0"}, {"act": [["click", 0, "+", 1]], "shot": "render1"}])

# ---------- part 2 ----------
add("minus", std(card(body_before="  const [qty, setQty] = useState(0);\n\n", qty_row=plus_minus())),
    [{"act": [["click", 0, "−", 2]], "shot": "minus"}])
GUARD = "  const [qty, setQty] = useState(0);\n\n  function minus() {\n    if (qty > 0) {\n      setQty(qty - 1);\n    }\n  }\n\n"
add("guard", std(card(body_before=GUARD, qty_row=plus_minus(minus="minus()"))),
    [{"act": [["click", 0, "+", 1], ["click", 0, "−", 3]], "shot": "guard"}])
# setQty twice: 1, then prev => prev + 1: 2
TWICE_ROW = lambda f: (f'      <div className="mt-4">\n'
                       f'        <button\n          className="{BTN}"\n          onClick={{() => {{\n            {f};\n            {f};\n          }}}}\n        >\n          +2\n        </button>\n'
                       f'        <span className="{QTY}">{{qty}}잔</span>\n      </div>\n')
add("twice", std(card(body_before="  const [qty, setQty] = useState(0);\n\n", qty_row=TWICE_ROW("setQty(qty + 1)"))),
    [{"act": [["click", 0, "+2", 1]], "shot": "twice1"}, {"act": [["click", 0, "+2", 1]], "shot": "twice2"}])
add("prev", std(card(body_before="  const [qty, setQty] = useState(0);\n\n", qty_row=TWICE_ROW("setQty((prev) => prev + 1)"))),
    [{"act": [["click", 0, "+2", 1]], "shot": "prev1"}, {"act": [["click", 0, "+2", 1]], "shot": "prev2"}])
# reading qty right after setQty: still the old value
STALE_ROW = (f'      <div className="mt-4">\n'
             f'        <button\n          className="{BTN}"\n          onClick={{() => {{\n            setQty(qty + 1);\n            console.log("qty:", qty);\n          }}}}\n        >\n          +\n        </button>\n'
             f'        <span className="{QTY}">{{qty}}잔</span>\n      </div>\n')
add("stale", std(card(body_before="  const [qty, setQty] = useState(0);\n\n", qty_row=STALE_ROW)),
    [{"act": [["click", 0, "+", 3]], "shot": "stale"}])

# array state: push does nothing on screen, a new array with ... does
LOG = lambda add_line: ('import { useState } from "react";\n\nfunction OrderLog() {\n  const [orders, setOrders] = useState<string[]>([]);\n\n'
                        f'  function addLatte() {{\n{add_line}  }}\n\n'
                        f'  return (\n    <div className="{CARD}">\n      <button className="{BTN}" onClick={{addLatte}}>\n        라떼 담기\n      </button>\n'
                        f'      <p className="mt-4 text-lg text-amber-900">주문: {{orders.join(", ")}}</p>\n'
                        f'      <p className="mt-2 text-amber-700">모두 {{orders.length}}잔</p>\n    </div>\n  );\n}}\n\nexport default OrderLog;\n')
LOG_APP = (f'import OrderLog from "./components/OrderLog";\n\nfunction App() {{\n  return (\n    <main className="{MAIN}">\n'
           f'      <h1 className="{H1}">우리 카페 주문</h1>\n      <OrderLog />\n    </main>\n  );\n}}\n\nexport default App;\n')
add("push", {"App.tsx": LOG_APP, "components/OrderLog.tsx": LOG('    orders.push("라떼");\n    setOrders(orders);\n    console.log("orders:", orders);\n')},
    [{"act": [["clickText", "라떼 담기", 2]], "shot": "push"}])
add("spread", {"App.tsx": LOG_APP, "components/OrderLog.tsx": LOG('    setOrders([...orders, "라떼"]);\n')},
    [{"act": [["clickText", "라떼 담기", 2]], "shot": "spread"}])
add("noangle", {"App.tsx": LOG_APP, "components/OrderLog.tsx": LOG('    setOrders([...orders, "라떼"]);\n').replace("useState<string[]>([])", "useState([])")},
    [{"shot": "noangle"}])

# object state
OPT = lambda body: ('import { useState } from "react";\n\nfunction SizePicker() {\n  const [option, setOption] = useState({ size: "M", shot: 1 });\n\n'
                    f'  function toLarge() {{\n{body}  }}\n\n'
                    f'  return (\n    <div className="{CARD}">\n      <p className="text-2xl font-bold text-amber-900">\n        라떼 {{option.size}} · 샷 {{option.shot}}\n      </p>\n'
                    f'      <button className="mt-4 {BTN}" onClick={{toLarge}}>\n        L로 바꾸기\n      </button>\n    </div>\n  );\n}}\n\nexport default SizePicker;\n')
OPT_APP = LOG_APP.replace("OrderLog", "SizePicker")
add("objbad", {"App.tsx": OPT_APP, "components/SizePicker.tsx": OPT('    option.size = "L";\n    setOption(option);\n    console.log("option:", option);\n')},
    [{"shot": "obj0"}, {"act": [["clickText", "L로 바꾸기", 1]], "shot": "objbad"}])
add("objgood", {"App.tsx": OPT_APP, "components/SizePicker.tsx": OPT('    setOption({ ...option, size: "L" });\n')},
    [{"act": [["clickText", "L로 바꾸기", 1]], "shot": "objgood"}])

# ---------- part 3: input ----------
SEARCH_STATE = '  const [keyword, setKeyword] = useState("");\n  const shown = menus.filter((m) => m.name.includes(keyword));\n\n'
INPUT_JSX = (f'      <input\n        className="{INPUT}"\n        placeholder="메뉴 찾기"\n        value={{keyword}}\n'
             f'        onChange={{(e) => setKeyword(e.target.value)}}\n      />\n')
CARD_Q = card(body_before="  const [qty, setQty] = useState(0);\n\n")
add("input", std(CARD_Q, menulist(body=INPUT_JSX + f'      <p className="{NOTE}">찾는 말: {{keyword}}</p>\n', imports='import { useState } from "react";\n',
                             before_return='  const [keyword, setKeyword] = useState("");\n\n')),
    [{"shot": "input0"}, {"act": [["type", "라떼"]], "shot": "input1"}])
add("search", std(CARD_Q, menulist(body=INPUT_JSX, imports='import { useState } from "react";\n', before_return=SEARCH_STATE, menus_expr="shown")),
    [{"act": [["type", "라"]], "shot": "search1"}, {"act": [["fill", ""], ["type", "카"]], "shot": "search2"}])
NOVAL = INPUT_JSX.replace("        onChange={(e) => setKeyword(e.target.value)}\n", "")
add("novalue", std(CARD_Q, menulist(body=NOVAL, imports='import { useState } from "react";\n', before_return=SEARCH_STATE, menus_expr="shown")),
    [{"act": [["type", "라"]], "shot": "novalue"}])
EMPTY = (f'      {{shown.length === 0 && <p className="{NOTE}">찾는 메뉴가 없어요</p>}}\n')
add("empty", std(CARD_Q, menulist(body=INPUT_JSX + EMPTY, imports='import { useState } from "react";\n', before_return=SEARCH_STATE, menus_expr="shown")),
    [{"act": [["type", "딸기"]], "shot": "empty"}])

# ---------- part 4: useEffect ----------
FX = ('import { useEffect, useState } from "react";\n\nfunction Effects() {\n  const [qty, setQty] = useState(0);\n  const [ice, setIce] = useState(false);\n\n'
      '  useEffect(() => {\n    console.log("A: 그릴 때마다");\n  });\n\n'
      '  useEffect(() => {\n    console.log("B: 처음 한 번");\n  }, []);\n\n'
      '  useEffect(() => {\n    console.log("C: qty가 바뀔 때", qty);\n  }, [qty]);\n\n'
      f'  return (\n    <div className="{CARD}">\n      <p className="text-2xl font-bold text-amber-900">\n        라떼 {{qty}}잔 · 얼음 {{ice ? "많이" : "보통"}}\n      </p>\n'
      f'      <div className="mt-4">\n        <button className="{BTN}" onClick={{() => setQty(qty + 1)}}>\n          +\n        </button>\n'
      f'        <button className="ml-4 {BTN}" onClick={{() => setIce(!ice)}}>\n          얼음\n        </button>\n      </div>\n    </div>\n  );\n}}\n\nexport default Effects;\n')
add("effects", {"App.tsx": LOG_APP.replace("OrderLog", "Effects"), "components/Effects.tsx": FX},
    [{"shot": "fx0"}, {"act": [["clickText", "+", 1]], "shot": "fx1"}, {"act": [["clickText", "얼음", 1]], "shot": "fx2"}])
# document.title follows the keyword
TITLE_FX = ('  useEffect(() => {\n    document.title = keyword ? `${keyword} 찾는 중 - 우리 카페` : "우리 카페";\n  }, [keyword]);\n\n')
add("title", std(CARD_Q, menulist(body=INPUT_JSX, imports='import { useEffect, useState } from "react";\n', before_return=SEARCH_STATE + TITLE_FX, menus_expr="shown")),
    [{"shot": "title0"}, {"act": [["type", "모카"]], "shot": "title1"}])
# a timer without and with cleanup
TIMER = lambda body: ('import { useEffect, useState } from "react";\n\nfunction WaitTimer() {\n  const [sec, setSec] = useState(0);\n\n'
                      f'  useEffect(() => {{\n{body}  }}, []);\n\n'
                      f'  return (\n    <div className="{CARD}">\n      <p className="text-lg text-amber-700">주문한 지</p>\n'
                      f'      <p className="mt-2 text-4xl font-bold text-amber-900">{{sec}}초</p>\n    </div>\n  );\n}}\n\nexport default WaitTimer;\n')
T_APP = LOG_APP.replace("OrderLog", "WaitTimer")
add("timerbad", {"App.tsx": T_APP, "components/WaitTimer.tsx": TIMER('    setInterval(() => {\n      setSec((prev) => prev + 1);\n    }, 1000);\n')},
    [{"act": [["wait", 3300]], "shot": "timerbad"}])
add("timergood", {"App.tsx": T_APP, "components/WaitTimer.tsx": TIMER(
    '    const id = setInterval(() => {\n      setSec((prev) => prev + 1);\n    }, 1000);\n\n    return () => {\n      clearInterval(id);\n    };\n')},
    [{"act": [["wait", 3300]], "shot": "timergood"}])
# cleanup log: when does it run
add("cleanlog", {"App.tsx": T_APP, "components/WaitTimer.tsx": TIMER(
    '    console.log("타이머 시작");\n    const id = setInterval(() => {\n      setSec((prev) => prev + 1);\n    }, 1000);\n\n'
    '    return () => {\n      console.log("타이머 정리");\n      clearInterval(id);\n    };\n')},
    [{"act": [["wait", 1300]], "shot": "cleanlog"}])

# ---------- part 5: errors ----------
add("loopbody", std(card(body_before="  const [qty, setQty] = useState(0);\n  setQty(qty + 1);\n\n")), [{"shot": "loopbody"}])
add("loopfx", std(card(body_before="  const [qty, setQty] = useState(0);\n\n  useEffect(() => {\n    setQty(qty + 1);\n  });\n\n",
                       imports='import { useEffect, useState } from "react";\n\n')), [{"act": [["wait", 1500]], "shot": "loopfx"}])
add("loopfixed", std(card(body_before="  const [qty, setQty] = useState(0);\n\n  useEffect(() => {\n    console.log(name, \"수량:\", qty);\n  }, [qty]);\n\n",
                          imports='import { useEffect, useState } from "react";\n\n')), [{"act": [["click", 0, "+", 1]], "shot": "loopfixed"}])
add("noimport", std(card(body_before="  const [qty, setQty] = useState(0);\n\n", imports="")), [{"shot": "noimport"}])
add("callclick", std(card(body_before="  const [qty, setQty] = useState(0);\n\n", qty_row=(
    f'      <div className="mt-4">\n        <button className="{BTN}" onClick={{setQty(qty + 1)}}>\n          +\n        </button>\n'
    f'        <span className="{QTY}">{{qty}}잔</span>\n      </div>\n'))), [{"shot": "callclick"}])

# ---------- part 6: real situations ----------
FINAL_ROW = ('      {soldOut ? (\n        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>\n      ) : (\n'
             + "\n".join("  " + l if l else l for l in plus_minus(minus="minus()").rstrip("\n").split("\n")) + "\n      )}\n")
FINAL_CARD = card(body_before=GUARD, qty_row=FINAL_ROW)
FINAL_LIST = menulist(body=INPUT_JSX + EMPTY, imports='import { useEffect, useState } from "react";\n', before_return=SEARCH_STATE + TITLE_FX, menus_expr="shown")
add("final", std(FINAL_CARD, FINAL_LIST),
    [{"shot": "final0"}, {"act": [["click", 0, "+", 2], ["click", 2, "+", 1]], "shot": "final1"},
     {"act": [["type", "모"]], "shot": "final2"}, {"act": [["fill", ""]], "shot": "final3"}])
# a banner that changes every 3 seconds
PICKS = '["아메리카노", "모카", "녹차"]'
BANNER = ('import { useEffect, useState } from "react";\n\n'
          f'const picks = {PICKS};\n\nfunction TodayPick() {{\n  const [index, setIndex] = useState(0);\n\n'
          '  useEffect(() => {\n    const id = setInterval(() => {\n      setIndex((prev) => (prev + 1) % picks.length);\n    }, 3000);\n\n    return () => {\n      clearInterval(id);\n    };\n  }, []);\n\n'
          f'  return (\n    <p className="mx-auto mt-6 max-w-sm rounded-2xl bg-amber-900 p-4 text-center text-lg font-bold text-white">\n'
          '      오늘의 추천: {picks[index]}\n    </p>\n  );\n}\n\nexport default TodayPick;\n')
B_APP = app(extra_import='import TodayPick from "./components/TodayPick";\n', extra_jsx="      <TodayPick />\n")
add("banner", std(FINAL_CARD, FINAL_LIST, B_APP, **{"components/TodayPick.tsx": BANNER}),
    [{"act": [["wait", 300]], "shot": "banner0"}, {"act": [["wait", 3000]], "shot": "banner1"}, {"act": [["wait", 3000]], "shot": "banner2"}])

os.makedirs(OUT, exist_ok=True)
for name, sc in S.items():
    for f, src in sc["files"].items():
        to = os.path.join(OUT, name, f)
        os.makedirs(os.path.dirname(to), exist_ok=True)
        open(to, "w").write(src)
json.dump({k: {"files": list(v["files"]), "steps": v["steps"]} for k, v in S.items()}, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
