"""Writes every my-cafe state the props deck (86) shows into tools/pages/NAME/ (only the files under src/ the student types;
main.tsx and index.css stay as 81 and 84 left them). tools/demo.js copies each state into a real Vite project, saves the
files through Prettier, runs tsc and opens the page in Chromium.
85 ends with App.tsx = Header, MenuList, Footer and MenuList holding three copies of one card; 86 starts there and ends
with MenuList = three <MenuCard name=... price={...} /> lines, which 87 turns into a map."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

MAIN = "min-h-screen bg-amber-50 p-10"
H1 = "text-center text-4xl font-bold text-amber-900"
CARD = "mx-auto mt-6 max-w-sm rounded-2xl border border-amber-200 bg-white p-6 shadow-md hover:bg-amber-100"
H2 = "text-2xl font-bold text-amber-900"
PRICE = "mt-2 text-lg text-amber-700"
SIZE = "mt-1 text-sm text-amber-600"
BTN = "mt-4 rounded-full bg-green-700 px-5 py-2 font-bold text-white"
HOURS = "mt-2 text-center text-amber-700"
FOOT = "mt-10 text-center text-sm text-amber-700"
SECT_H = "mt-10 text-center text-2xl font-bold text-amber-900"
MENU = [("아메리카노", 4500), ("라떼", 5000), ("모카", 5500)]
DESSERT = [("치즈케이크", 6000), ("쿠키", 3000)]

H1_LINE = f'      <h1 className="{H1}">우리 카페 메뉴</h1>\n'
HOURS_LINE = f'      <p className="{HOURS}">매일 9시부터 21시까지 열어요</p>\n'
HEADER = f'export default function Header() {{\n  return (\n    <header>\n{H1_LINE}{HOURS_LINE}    </header>\n  );\n}}\n'
FOOTER = f'function Footer() {{\n  return (\n    <footer className="{FOOT}">\n      우리구 커피로 1 · 전화 02-123-4567\n    </footer>\n  );\n}}\n\nexport default Footer;\n'
OB = f'function OrderButton() {{\n  return <button className="{BTN}">담기</button>;\n}}\n\nexport default OrderButton;\n'
APP = ('import Header from "./components/Header";\nimport MenuList from "./components/MenuList";\nimport Footer from "./components/Footer";\n\n'
       f'function App() {{\n  return (\n    <main className="{MAIN}">\n      <Header />\n      <MenuList />\n      <Footer />\n    </main>\n  );\n}}\n\nexport default App;\n')
BASE = {"App.tsx": APP, "components/Header.tsx": HEADER, "components/Footer.tsx": FOOTER, "components/OrderButton.tsx": OB}


def card_raw(name, price):
    return (f'      <div className="{CARD}">\n        <h2 className="{H2}">{name}</h2>\n'
            f'        <p className="{PRICE}">{price}원</p>\n        <OrderButton />\n      </div>\n')


def menulist(body, imports='import MenuCard from "./MenuCard";\n\n'):
    return f"{imports}function MenuList() {{\n  return (\n    <section>\n{body}    </section>\n  );\n}}\n\nexport default MenuList;\n"


def card_file(sig, name_expr, price_expr, pre="", extra="", button="<OrderButton />", before=""):
    return (f'import OrderButton from "./OrderButton";\n\n{pre}function MenuCard({sig}) {{\n{before}  return (\n    <div className="{CARD}">\n'
            f'      <h2 className="{H2}">{name_expr}</h2>\n      <p className="{PRICE}">{price_expr}원</p>\n{extra}      {button}\n    </div>\n  );\n}}\n\nexport default MenuCard;\n')


TYPE = "type MenuCardProps = {\n  name: string;\n  price: number;\n};\n\n"
USES = "".join(f'      <MenuCard name="{n}" price={{{p}}} />\n' for n, p in MENU)

S = {}
# 85's end: MenuList with three copies of the card
S["base85"] = dict(BASE, **{"components/MenuList.tsx": menulist("".join(card_raw(n, p) for n, p in MENU), 'import OrderButton from "./OrderButton";\n\n')})
# a card component without props: three cards, all the same
S["noprop"] = dict(BASE, **{"components/MenuCard.tsx": card_file("", "아메리카노", "4500"),
                            "components/MenuList.tsx": menulist("      <MenuCard />\n" * 3)})
# props: the object, with its type
PROPS_CARD = card_file("props: MenuCardProps", "{props.name}", "{props.price}", TYPE)
S["props"] = dict(BASE, **{"components/MenuCard.tsx": PROPS_CARD, "components/MenuList.tsx": menulist(USES)})
# without a type: works on screen, red underline in VS Code
S["notype"] = dict(BASE, **{"components/MenuCard.tsx": card_file("props", "{props.name}", "{props.price}"), "components/MenuList.tsx": menulist(USES)})
# console.log(props)
S["log"] = dict(S["props"], **{"components/MenuCard.tsx": card_file("props: MenuCardProps", "{props.name}", "{props.price}", TYPE, before="  console.log(props);\n")})
# destructured: the chapter's main shape (87, 88, 89 start here)
DCARD = card_file("{ name, price }: MenuCardProps", "{name}", "{price}", TYPE)
S["destr"] = dict(BASE, **{"components/MenuCard.tsx": DCARD, "components/MenuList.tsx": menulist(USES)})
# default value for an optional prop
TYPE_SIZE = "type MenuCardProps = {\n  name: string;\n  price: number;\n  size?: string;\n};\n\n"
SIZE_LINE = f'      <p className="{SIZE}">{{size}} 사이즈</p>\n'
USES_SIZE = (f'      <MenuCard name="아메리카노" price={{4500}} />\n      <MenuCard name="라떼" price={{5000}} size="L" />\n'
             f'      <MenuCard name="모카" price={{5500}} />\n')
S["default"] = dict(BASE, **{"components/MenuCard.tsx": card_file('{ name, price, size = "M" }: MenuCardProps', "{name}", "{price}", TYPE_SIZE, SIZE_LINE),
                             "components/MenuList.tsx": menulist(USES_SIZE)})
# children: a section with a title, the cards between its tags
SECTION = (f'import type {{ ReactNode }} from "react";\n\ntype MenuSectionProps = {{\n  title: string;\n  children: ReactNode;\n}};\n\n'
           f'function MenuSection({{ title, children }}: MenuSectionProps) {{\n  return (\n    <section>\n      <h2 className="{SECT_H}">{{title}}</h2>\n'
           f'      {{children}}\n    </section>\n  );\n}}\n\nexport default MenuSection;\n')
ML_SECTION = ('import MenuCard from "./MenuCard";\nimport MenuSection from "./MenuSection";\n\nfunction MenuList() {\n  return (\n    <MenuSection title="커피">\n'
              + "".join(f'      <MenuCard name="{n}" price={{{p}}} />\n' for n, p in MENU) + "    </MenuSection>\n  );\n}\n\nexport default MenuList;\n")
S["children"] = dict(S["destr"], **{"components/MenuSection.tsx": SECTION, "components/MenuList.tsx": ML_SECTION})
# children left out of the section: the title shows, the cards don't
S["nochildren"] = dict(S["children"], **{"components/MenuSection.tsx": SECTION.replace("      {children}\n", "")})
# props are read-only: assigning to props throws
S["readonly"] = dict(S["props"], **{"components/MenuCard.tsx": card_file("props: MenuCardProps", "{props.name}", "{props.price}", TYPE, before="  props.price = props.price - 500;\n")})
S["readonly_fix"] = dict(S["destr"], **{"components/MenuCard.tsx": card_file("{ name, price }: MenuCardProps", "{name}", "{salePrice}", TYPE, before="  const salePrice = price - 500;\n")})

# ---------- errors ----------
S["e_string"] = dict(S["destr"], **{"components/MenuList.tsx": menulist(USES.replace("price={4500}", 'price="4500"'))})
S["e_string_add"] = dict(S["e_string"], **{"components/MenuCard.tsx": card_file("{ name, price }: MenuCardProps", "{name}", "{price + 500}", TYPE)})
S["e_missing"] = dict(S["destr"], **{"components/MenuList.tsx": menulist(USES.replace(' price={5000}', ""))})
S["e_typo"] = dict(S["destr"], **{"components/MenuList.tsx": menulist(USES.replace('MenuCard name="모카"', 'MenuCard nmae="모카"'))})
S["e_nobrace"] = dict(S["destr"], **{"components/MenuCard.tsx": card_file("name: string, price: number", "{name}", "{price}")})
S["e_bare"] = dict(S["destr"], **{"components/MenuList.tsx": menulist(USES.replace("price={4500}", "price=4500"))})

# ---------- real situations ----------
DES_USES = "".join(f'      <MenuCard name="{n}" price={{{p}}} />\n' for n, p in DESSERT)
ML_TWO = ('import MenuCard from "./MenuCard";\nimport MenuSection from "./MenuSection";\n\nfunction MenuList() {\n  return (\n    <>\n      <MenuSection title="커피">\n'
          + "".join(f'        <MenuCard name="{n}" price={{{p}}} />\n' for n, p in MENU) + '      </MenuSection>\n      <MenuSection title="디저트">\n'
          + "".join(f'        <MenuCard name="{n}" price={{{p}}} />\n' for n, p in DESSERT) + "      </MenuSection>\n    </>\n  );\n}\n\nexport default MenuList;\n")
S["x_dessert"] = dict(S["children"], **{"components/MenuList.tsx": ML_TWO})
# weekend discount: one more prop with a default, the new price in a new const
TYPE_SALE = "type MenuCardProps = {\n  name: string;\n  price: number;\n  discount?: number;\n};\n\n"
ML_SALE = ML_TWO.replace('price={4500} />', 'price={4500} discount={500} />').replace('price={5000} />', 'price={5000} discount={500} />').replace('price={5500} />', 'price={5500} discount={500} />')
S["x_sale"] = dict(S["x_dessert"], **{"components/MenuCard.tsx": card_file("{ name, price, discount = 0 }: MenuCardProps", "{name}", "{salePrice}", TYPE_SALE, before="  const salePrice = price - discount;\n"),
                                       "components/MenuList.tsx": ML_SALE})
# button text: MenuCard passes a prop on to OrderButton
OB_TEXT = f'type OrderButtonProps = {{\n  text: string;\n}};\n\nfunction OrderButton({{ text }}: OrderButtonProps) {{\n  return <button className="{BTN}">{{text}}</button>;\n}}\n\nexport default OrderButton;\n'
TYPE_BTN = "type MenuCardProps = {\n  name: string;\n  price: number;\n  buttonText?: string;\n};\n\n"
ML_BTN = ML_TWO.replace('price={6000} />', 'price={6000} buttonText="예약" />').replace('price={3000} />', 'price={3000} buttonText="예약" />')
S["x_button"] = dict(S["x_dessert"], **{"components/OrderButton.tsx": OB_TEXT,
                                         "components/MenuCard.tsx": card_file('{ name, price, buttonText = "담기" }: MenuCardProps', "{name}", "{price}", TYPE_BTN, button="<OrderButton text={buttonText} />"),
                                         "components/MenuList.tsx": ML_BTN})

SCN = {}
for name, files in S.items():
    d = os.path.join(OUT, name)
    for f, txt in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
        open(os.path.join(d, f), "w").write(txt)
    SCN[name] = sorted(files)
json.dump(SCN, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "states")
