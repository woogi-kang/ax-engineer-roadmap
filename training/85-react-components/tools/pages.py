"""Writes every my-cafe state the deck (85) shows into tools/pages/NAME/ (only the files under src/ that the student
types; main.tsx and index.css stay as 81 and 84 left them). tools/demo.js copies each state into a real Vite project,
saves the files through Prettier, runs tsc and opens the page in Chromium.
84 ends with App.tsx holding three copies of the same card; 85 starts there."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

MAIN = "min-h-screen bg-amber-50 p-10"
H1 = "text-center text-4xl font-bold text-amber-900"
CARD = "mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100"
H2 = "text-2xl font-bold text-amber-900"
PRICE = "mt-2 text-lg text-amber-700"
OLD_BTN = "mt-4 rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
BTN = "mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white"
HOURS = "mt-2 text-center text-amber-700"
FOOT = "mt-10 text-center text-sm text-amber-700"
MENU = [("아메리카노", "4500원"), ("라떼", "5000원"), ("모카", "5500원")]
DESSERT = [("치즈케이크", "6000원"), ("쿠키", "3000원")]


def card(name, price, button=None, ind="      "):
    s = f'{ind}<div className="{CARD}">\n{ind}  <h2 className="{H2}">{name}</h2>\n{ind}  <p className="{PRICE}">{price}</p>\n'
    if button:
        s += f"{ind}  {button}\n"
    return s + f"{ind}</div>\n"


def raw_btn(cls):
    return f'<button className="{cls}">담기</button>'


def app(body, imports="", before=""):
    return f'{imports}{before}function App() {{\n  return (\n    <main className="{MAIN}">\n{body}    </main>\n  );\n}}\n\nexport default App;\n'


H1_LINE = f'      <h1 className="{H1}">우리 카페 메뉴</h1>\n'
HOURS_LINE = f'      <p className="{HOURS}">매일 9시부터 21시까지 열어요</p>\n'
FOOT_LINE = f'      <footer className="{FOOT}">우리구 커피로 1 · 전화 02-123-4567</footer>\n'

S = {}
# 84's last App.tsx
S["base84"] = {"App.tsx": app(H1_LINE + "".join(card(n, p_) for n, p_ in MENU))}
# a 담기 button pasted into every card
S["add"] = {"App.tsx": app(H1_LINE + "".join(card(n, p_, raw_btn(OLD_BTN)) for n, p_ in MENU))}
# asked for a green round button: two changed, the third forgotten
S["miss"] = {"App.tsx": app(H1_LINE + "".join(card(n, p_, raw_btn(BTN if k < 2 else OLD_BTN)) for k, (n, p_) in enumerate(MENU)))}
# the same with the opening line and the footer: one long App.tsx (under-split)
S["under"] = {"App.tsx": app(H1_LINE + HOURS_LINE + "".join(card(n, p_, raw_btn(BTN)) for n, p_ in MENU) + FOOT_LINE)}

BTN_FN = f'function OrderButton() {{\n  return <button className="{BTN}">담기</button>;\n}}\n\n'
# smallest component: in App.tsx
S["inline"] = {"App.tsx": app(H1_LINE + "".join(card(n, p_, "<OrderButton />") for n, p_ in MENU), before=BTN_FN)}
# the same before the button changed, to show "one place"
S["inline_old"] = {"App.tsx": app(H1_LINE + "".join(card(n, p_, "<OrderButton />") for n, p_ in MENU), before=BTN_FN.replace(BTN, OLD_BTN))}
# moved to its own file
OB = BTN_FN + "export default OrderButton;\n"
S["file"] = {"App.tsx": app(H1_LINE + "".join(card(n, p_, "<OrderButton />") for n, p_ in MENU), imports='import OrderButton from "./components/OrderButton";\n\n'),
             "components/OrderButton.tsx": OB}

HEADER = f'export default function Header() {{\n  return (\n    <header>\n{H1_LINE.replace("      ", "      ")}{HOURS_LINE}    </header>\n  );\n}}\n'
MENULIST = ('import OrderButton from "./OrderButton";\n\nfunction MenuList() {\n  return (\n    <section>\n'
            + "".join(card(n, p_, "<OrderButton />") for n, p_ in MENU) + "    </section>\n  );\n}\n\nexport default MenuList;\n")
FOOTER = f'function Footer() {{\n  return (\n    <footer className="{FOOT}">\n      우리구 커피로 1 · 전화 02-123-4567\n    </footer>\n  );\n}}\n\nexport default Footer;\n'
FOOTER_NAMED = f'export function Footer() {{\n  return (\n    <footer className="{FOOT}">\n      우리구 커피로 1 · 전화 02-123-4567\n    </footer>\n  );\n}}\n'
SPLIT_APP = ('import Header from "./components/Header";\nimport MenuList from "./components/MenuList";\nimport Footer from "./components/Footer";\n\n'
             f'function App() {{\n  return (\n    <main className="{MAIN}">\n      <Header />\n      <MenuList />\n      <Footer />\n    </main>\n  );\n}}\n\nexport default App;\n')
SPLIT = {"App.tsx": SPLIT_APP, "components/Header.tsx": HEADER, "components/MenuList.tsx": MENULIST,
         "components/OrderButton.tsx": OB, "components/Footer.tsx": FOOTER}
S["split"] = dict(SPLIT)
# named export version of Footer
S["named"] = dict(SPLIT, **{"components/Footer.tsx": FOOTER_NAMED,
                            "App.tsx": SPLIT_APP.replace('import Footer from "./components/Footer";', 'import { Footer } from "./components/Footer";')})

# over-split: one tiny file for every piece
def comp(name, body, imports=""):
    return f"{imports}function {name}() {{\n  return {body};\n}}\n\nexport default {name};\n"


OVER = {
    "components/Title.tsx": comp("Title", f'<h1 className="{H1}">우리 카페 메뉴</h1>'),
    "components/Hours.tsx": comp("Hours", f'<p className="{HOURS}">매일 9시부터 21시까지 열어요</p>'),
    "components/Header.tsx": comp("Header", "(\n    <header>\n      <Title />\n      <Hours />\n    </header>\n  )", 'import Title from "./Title";\nimport Hours from "./Hours";\n\n'),
    "components/ButtonText.tsx": comp("ButtonText", "<>담기</>"),
    "components/OrderButton.tsx": comp("OrderButton", f'(\n    <button className="{BTN}">\n      <ButtonText />\n    </button>\n  )', 'import ButtonText from "./ButtonText";\n\n'),
    "components/Address.tsx": comp("Address", "<>우리구 커피로 1</>"),
    "components/Phone.tsx": comp("Phone", "<>전화 02-123-4567</>"),
    "components/Footer.tsx": comp("Footer", f'(\n    <footer className="{FOOT}">\n      <Address /> · <Phone />\n    </footer>\n  )', 'import Address from "./Address";\nimport Phone from "./Phone";\n\n'),
}
for n, p_ in MENU:
    cn = {"아메리카노": "AmericanoCard", "라떼": "LatteCard", "모카": "MochaCard"}[n]
    OVER[f"components/{cn}.tsx"] = comp(cn, "(\n" + card(n, p_, "<OrderButton />", "    ").rstrip("\n") + "\n  )", 'import OrderButton from "./OrderButton";\n\n')
OVER["components/MenuList.tsx"] = comp("MenuList", "(\n    <section>\n      <AmericanoCard />\n      <LatteCard />\n      <MochaCard />\n    </section>\n  )",
                                       'import AmericanoCard from "./AmericanoCard";\nimport LatteCard from "./LatteCard";\nimport MochaCard from "./MochaCard";\n\n')
OVER["App.tsx"] = SPLIT_APP
S["over"] = OVER

# ---------- errors ----------
S["e_lower"] = dict(SPLIT, **{"components/MenuList.tsx": MENULIST.replace("<OrderButton", "<orderButton").replace("import OrderButton", "import orderButton"),
                              "components/OrderButton.tsx": OB.replace("OrderButton", "orderButton")})
S["e_noexport"] = dict(SPLIT, **{"components/OrderButton.tsx": BTN_FN})
S["e_named"] = dict(S["named"], **{"App.tsx": SPLIT_APP})                    # Footer is named, App imports it as default
S["e_named2"] = dict(SPLIT, **{"App.tsx": SPLIT_APP.replace("import Header from", "import { Header } from")})
S["e_path"] = dict(SPLIT, **{"App.tsx": SPLIT_APP.replace("./components/Header", "./components/Heder")})
S["e_path2"] = dict(SPLIT, **{"components/MenuList.tsx": MENULIST.replace('"./OrderButton"', '"./components/OrderButton"')})
S["e_roots"] = dict(SPLIT, **{"components/Header.tsx": f'export default function Header() {{\n  return (\n{H1_LINE.replace("      ", "    ")}{HOURS_LINE.replace("      ", "    ")}  );\n}}\n'})
S["e_noreturn"] = dict(SPLIT, **{"components/Header.tsx": f'export default function Header() {{\n  <header>\n{H1_LINE.replace("      ", "    ")}{HOURS_LINE.replace("      ", "    ")}  </header>;\n}}\n'})
S["e_roots_fix"] = dict(SPLIT, **{"components/Header.tsx": f'export default function Header() {{\n  return (\n    <>\n{H1_LINE}{HOURS_LINE}    </>\n  );\n}}\n'})

# ---------- real situations ----------
BANNER = ('function TodayBanner() {\n  return (\n    <p className="mx-auto mt-6 max-w-sm rounded-xl bg-amber-900 p-4 text-center font-bold text-white">\n'
          "      오늘의 추천: 바닐라 라떼 10% 할인\n    </p>\n  );\n}\n\nexport default TodayBanner;\n")
S["x_banner"] = dict(SPLIT, **{"components/TodayBanner.tsx": BANNER,
                              "App.tsx": SPLIT_APP.replace('import MenuList', 'import TodayBanner from "./components/TodayBanner";\nimport MenuList')
                              .replace("<Header />\n", "<Header />\n      <TodayBanner />\n")})
DLIST = ('import OrderButton from "./OrderButton";\n\nfunction DessertList() {\n  return (\n    <section>\n'
         f'      <h2 className="mt-10 text-center text-2xl font-bold text-amber-900">디저트</h2>\n'
         + "".join(card(n, p_, "<OrderButton />") for n, p_ in DESSERT) + "    </section>\n  );\n}\n\nexport default DessertList;\n")
S["x_dessert"] = dict(S["x_banner"], **{"components/DessertList.tsx": DLIST,
                                         "App.tsx": S["x_banner"]["App.tsx"].replace('import Footer', 'import DessertList from "./components/DessertList";\nimport Footer')
                                         .replace("<MenuList />\n", "<MenuList />\n      <DessertList />\n")})
NEW_BTN = "mt-4 w-full rounded-full bg-amber-900 px-5 py-3 font-bold text-white"
S["x_restyle"] = dict(S["x_dessert"], **{"components/OrderButton.tsx": OB.replace(BTN, NEW_BTN).replace(">담기<", ">담기 +<")})

SCN = {}
for name, files in S.items():
    d = os.path.join(OUT, name)
    for f, txt in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
        open(os.path.join(d, f), "w").write(txt)
    SCN[name] = sorted(files)
json.dump(SCN, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
