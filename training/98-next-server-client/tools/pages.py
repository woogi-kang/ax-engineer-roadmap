"""Writes every state of the next-cafe project used by deck 98 into tools/pages/<state>/ and tools/pages/scenarios.json.

The project is ~/next-cafe as 95 made it (create-next-app 16.5.1, recommended defaults: TypeScript, Tailwind, App Router,
Cache Components on, alias @/*) with 97's end shape (read from the 97 handoff folder: nav-only layout, <main className="p-10"> pages,
app/about/map, loading/error/not-found). Each state lists only the files the deck changes; demo.js puts the base files
back first. Usage: python3 tools/pages.py
"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
shutil.rmtree(OUT, ignore_errors=True)

BTN = "rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"

# ---------------- base (96's end shape) ----------------
MENUS = '''export type Menu = {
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

NOTICE_TXT = "이번 주는 모카 원두를 바꿨어요.\n"

H97 = "/mnt/project-files/97-next-special-files-preview/handoff"
BASE = {}
for root, _, fs_ in os.walk(H97):
    for f in fs_:
        full = os.path.join(root, f)
        BASE[os.path.relpath(full, H97)] = open(full).read()
BASE["data/notice.txt"] = NOTICE_TXT

# ---------------- menu page variants ----------------
def menu_page(card_props="id={m.id} name={m.name} price={m.price} soldOut={m.soldOut}", top="", extra_import="", before="", fn=""):
    before = "".join("  " + l + "\n" for l in before.splitlines())
    return f'''{top}import MenuCard from "@/components/MenuCard";
{extra_import}import {{ getMenus }} from "@/data/menus";

export default async function MenuPage() {{
  const list = await getMenus();
{fn}  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
{before}        {{list.map((m) => (
          <MenuCard key={{m.id}} {card_props} />
        ))}}
      </div>
    </main>
  );
}}
'''


PAGE = menu_page()

# 88's MenuCard moved as it is (with the id prop and 96's Link added)
CARD88 = f'''import {{ useState }} from "react";
import Link from "next/link";

type MenuCardProps = {{
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
}};

export default function MenuCard({{ id, name, price, soldOut }}: MenuCardProps) {{
  const [qty, setQty] = useState(0);

  function minus() {{
    if (qty > 0) {{
      setQty(qty - 1);
    }}
  }}

  return (
    <div className="rounded-xl border border-amber-200 bg-white p-4">
      <h2 className="text-2xl font-bold text-amber-900">
        <Link href={{`/menu/${{id}}`}}>{{name}}</Link>
        {{soldOut && <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm text-red-700">품절</span>}}
      </h2>
      <p className="mt-2 text-lg text-amber-700">{{price}}원</p>
      {{soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        <div className="mt-4">
          <button className="{BTN}" onClick={{() => minus()}}>
            −
          </button>
          <span className="mx-4 text-xl font-bold text-amber-900">{{qty}}잔</span>
          <button className="{BTN}" onClick={{() => setQty(qty + 1)}}>
            +
          </button>
        </div>
      )}}
    </div>
  );
}}
'''

# server card: no state, the button part goes to QtyButton
def server_card(log=False, body_btn='<QtyButton price={price} />', imp='import QtyButton from "./QtyButton";\n', top=""):
    lg = '  console.log("MenuCard를 그려요:", name);\n\n' if log else ""
    return f'''{top}import Link from "next/link";
{imp}
type MenuCardProps = {{
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
}};

export default function MenuCard({{ id, name, price, soldOut }}: MenuCardProps) {{
{lg}  return (
    <div className="rounded-xl border border-amber-200 bg-white p-4">
      <h2 className="text-2xl font-bold text-amber-900">
        <Link href={{`/menu/${{id}}`}}>{{name}}</Link>
        {{soldOut && <span className="ml-2 rounded-full bg-red-100 px-3 py-1 text-sm text-red-700">품절</span>}}
      </h2>
      <p className="mt-2 text-lg text-amber-700">{{price}}원</p>
      {{soldOut ? (
        <p className="mt-4 font-bold text-gray-400">오늘은 품절이에요</p>
      ) : (
        {body_btn}
      )}}
    </div>
  );
}}
'''

QTY = f'''"use client";

import {{ useState }} from "react";

type QtyButtonProps = {{
  price: number;
}};

export default function QtyButton({{ price }}: QtyButtonProps) {{
  const [qty, setQty] = useState(0);

  function minus() {{
    if (qty > 0) {{
      setQty(qty - 1);
    }}
  }}

  return (
    <div className="mt-4 flex items-center">
      <button className="{BTN}" onClick={{() => minus()}}>
        −
      </button>
      <span className="mx-4 text-xl font-bold text-amber-900">{{qty}}잔</span>
      <button className="{BTN}" onClick={{() => setQty(qty + 1)}}>
        +
      </button>
      <span className="ml-auto text-lg font-bold text-amber-900">{{qty * price}}원</span>
    </div>
  );
}}
'''

NOTICE = '''import { readFileSync } from "fs";

export default function Notice() {
  const text = readFileSync("data/notice.txt", "utf8");

  return <p className="mt-4 rounded-xl bg-amber-100 p-4 text-amber-900">{text}</p>;
}
'''

FOLD = f'''"use client";

import {{ useState }} from "react";
import type {{ ReactNode }} from "react";

type FoldProps = {{
  children: ReactNode;
}};

export default function Fold({{ children }}: FoldProps) {{
  const [open, setOpen] = useState(false);

  return (
    <div>
      <button className="{BTN}" onClick={{() => setOpen(!open)}}>
        {{open ? "공지 접기" : "공지 펼치기"}}
      </button>
      {{open && children}}
    </div>
  );
}}
'''

FOLD_IMPORT = f'''"use client";

import {{ useState }} from "react";
import Notice from "./Notice";

export default function Fold() {{
  const [open, setOpen] = useState(false);

  return (
    <div>
      <button className="{BTN}" onClick={{() => setOpen(!open)}}>
        {{open ? "공지 접기" : "공지 펼치기"}}
      </button>
      {{open && <Notice />}}
    </div>
  );
}}
'''

SEARCH = '''"use client";

import { useState } from "react";
import type { Menu } from "@/data/menus";

type MenuSearchProps = {
  menus: Menu[];
};

export default function MenuSearch({ menus }: MenuSearchProps) {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.name.includes(keyword));

  return (
    <div>
      <input
        className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="메뉴 이름으로 찾기"
      />
      <ul className="mt-4">
        {shown.map((m) => (
          <li key={m.id} className="border-b border-amber-200 py-2 text-lg text-amber-900">
            {m.name} {m.price}원
          </li>
        ))}
      </ul>
    </div>
  );
}
'''

def card_client(extra_top='"use client";\n\n', log=False):
    c = CARD88
    if log:
        c = c.replace("  const [qty, setQty] = useState(0);\n", '  const [qty, setQty] = useState(0);\n  console.log("MenuCard를 그려요:", name, qty);\n')
    return extra_top + c

STATES = {
    # why: 88's card moved as it is
    "why": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": CARD88},
    # server card that only logs (no buttons): where does it run?
    "srvlog": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": server_card(log=True, body_btn='<p className="mt-4 text-amber-700">수량 버튼 자리</p>', imp="")},
    # a server component reads a file with fs (72)
    "notice": {"app/menu/page.tsx": menu_page(extra_import='import Notice from "@/components/Notice";\n', before="      <Notice />\n"),
               "components/MenuCard.tsx": server_card(body_btn='<p className="mt-4 text-amber-700">수량 버튼 자리</p>', imp=""),
               "components/Notice.tsx": NOTICE},
    # onClick on a server component
    "onclick": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": server_card(body_btn='<button className="' + BTN + '" onClick={() => console.log("눌렀어요")}>\n          담기\n        </button>', imp="")},
    # 'use client' on the whole card (88 card + one line)
    "useclient": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": card_client()},
    "clog": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": card_client(log=True)},
    # the whole page client: an async page can't be a client component
    "pageclient": {"app/menu/page.tsx": menu_page(top='"use client";\n\n'), "components/MenuCard.tsx": server_card(), "components/QtyButton.tsx": QTY},
    # the good boundary: only QtyButton is client
    "good": {"app/menu/page.tsx": menu_page(extra_import='import Notice from "@/components/Notice";\n', before="      <Notice />\n"),
             "components/MenuCard.tsx": server_card(), "components/QtyButton.tsx": QTY, "components/Notice.tsx": NOTICE},
    # function props from server to client
    "fnprop": {"app/menu/page.tsx": menu_page(card_props="id={m.id} name={m.name} price={m.price} soldOut={m.soldOut} onAdd={handleAdd}",
                                              fn='  function handleAdd() {\n    console.log("담았어요");\n  }\n\n'),
               "components/MenuCard.tsx": '"use client";\n\n' + server_card(body_btn='<button className="' + BTN + '" onClick={onAdd}>\n          담기\n        </button>', imp="").replace("  soldOut: boolean;\n};", "  soldOut: boolean;\n  onAdd: () => void;\n};").replace("{ id, name, price, soldOut }", "{ id, name, price, soldOut, onAdd }")},
    # Fold with the server Notice as children
    "fold": {"app/menu/page.tsx": menu_page(extra_import='import Fold from "@/components/Fold";\nimport Notice from "@/components/Notice";\n', before="      <Fold>\n        <Notice />\n      </Fold>\n"),
             "components/MenuCard.tsx": server_card(), "components/QtyButton.tsx": QTY, "components/Notice.tsx": NOTICE, "components/Fold.tsx": FOLD},
    # Fold importing Notice itself
    "foldimport": {"app/menu/page.tsx": menu_page(extra_import='import Fold from "@/components/Fold";\n', before="      <Fold />\n"),
                   "components/MenuCard.tsx": server_card(), "components/QtyButton.tsx": QTY, "components/Notice.tsx": NOTICE, "components/Fold.tsx": FOLD_IMPORT},
    # 'use client' under the imports
    "after": {"app/menu/page.tsx": PAGE, "components/QtyButton.tsx": QTY.replace('"use client";\n\nimport { useState } from "react";\n', 'import { useState } from "react";\n"use client";\n'), "components/MenuCard.tsx": server_card()},
    # a typo in the directive
    "typo": {"app/menu/page.tsx": PAGE, "components/QtyButton.tsx": QTY.replace('"use client";', '"use clinet";'), "components/MenuCard.tsx": server_card()},
    # window (localStorage, 91) read while rendering
    "window": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": server_card(),
               "components/QtyButton.tsx": QTY.replace("  const [qty, setQty] = useState(0);\n", '  const saved = window.localStorage.getItem("qty");\n  const [qty, setQty] = useState(Number(saved ?? 0));\n')},
    "windowfix": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": server_card(),
               "components/QtyButton.tsx": QTY.replace('import { useState } from "react";', 'import { useEffect, useState } from "react";').replace("  function minus() {", '  useEffect(() => {\n    const saved = window.localStorage.getItem("qty");\n    setQty(Number(saved ?? 0));\n  }, []);\n\n  function save(next: number) {\n    setQty(next);\n    window.localStorage.setItem("qty", String(next));\n  }\n\n  function minus() {').replace("      setQty(qty - 1);", "      save(qty - 1);").replace("onClick={() => setQty(qty + 1)}", "onClick={() => save(qty + 1)}")},
    # 97's error.tsx without "use client"
    "errnouse": {"app/menu/page.tsx": PAGE, "components/MenuCard.tsx": server_card(), "components/QtyButton.tsx": QTY,
                 "app/menu/error.tsx": BASE["app/menu/error.tsx"].replace('"use client";\n\n', '')},
    # real situation: search, data from the server as props
    "search": {"app/menu/page.tsx": '''import MenuSearch from "@/components/MenuSearch";
import { getMenus } from "@/data/menus";

export default async function MenuPage() {
  const list = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <MenuSearch menus={list} />
    </main>
  );
}
''', "components/MenuSearch.tsx": SEARCH},
}

for name, files in STATES.items():
    for f, body in {**BASE, **files}.items():
        p = os.path.join(OUT, name, f)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(body)

# shots: name, path, actions (click: text of a button, nth; type: selector + text), js on/off, overlay
SC = {
    "why": {"shots": [{"name": "why", "path": "/menu"}]},
    "srvlog": {"shots": [{"name": "srvlog", "path": "/menu", "source": True}]},
    "notice": {"shots": [{"name": "notice", "path": "/menu", "source": True}]},
    "onclick": {"shots": [{"name": "onclick", "path": "/menu"}, {"name": "onclickov", "path": "/menu", "actions": [["issues"]]}]},
    "useclient": {"shots": [{"name": "useclient0", "path": "/menu", "source": True},
                            {"name": "useclient2", "path": "/menu", "actions": [["click", "+", 0], ["click", "+", 0], ["click", "+", 2]]},
                            {"name": "nojs", "path": "/menu", "js": False, "actions": [["click", "+", 0], ["click", "+", 0]]}]},
    "clog": {"shots": [{"name": "clog", "path": "/menu", "actions": [["click", "+", 0]]}]},
    "pageclient": {"shots": [{"name": "pageclient", "path": "/menu"}, {"name": "pageclientov", "path": "/menu", "actions": [["issues"]]}]},
    "good": {"shots": [{"name": "good0", "path": "/menu", "source": True},
                       {"name": "good2", "path": "/menu", "actions": [["click", "+", 0], ["click", "+", 0], ["click", "+", 1]]}]},
    "fnprop": {"shots": [{"name": "fnprop", "path": "/menu"}, {"name": "fnpropov", "path": "/menu", "actions": [["issues"]]}]},
    "fold": {"shots": [{"name": "fold0", "path": "/menu", "source": True}, {"name": "fold1", "path": "/menu", "actions": [["click", "공지 펼치기", 0]]}]},
    "foldimport": {"shots": [{"name": "foldimport", "path": "/menu"}]},
    "after": {"shots": [{"name": "after", "path": "/menu"}]},
    "typo": {"shots": [{"name": "typo", "path": "/menu"}]},
    "window": {"shots": [{"name": "window", "path": "/menu"}, {"name": "windowov", "path": "/menu", "actions": [["issues"]]}, {"name": "windowov2", "path": "/menu", "actions": [["issues"], ["next"]]}]},
    "windowfix": {"shots": [{"name": "windowfix", "path": "/menu"}]},
    "errnouse": {"shots": [{"name": "errnouse", "path": "/menu"}]},
    "search": {"shots": [{"name": "search0", "path": "/menu"}, {"name": "search1", "path": "/menu", "actions": [["type", "input", "카"]]}]},
}
json.dump(SC, open(os.path.join(OUT, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(STATES), "states")
