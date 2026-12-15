"""Builds every my-cafe state of the deck (91) from the 89 mini app (pages/base89) and writes pages/scenarios.json.
Usage (chapter folder): python3 tools/pages.py && node tools/demo.js"""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
PG = os.path.join(HERE, "pages")
BASE = os.path.join(PG, "base89")
FILES = ["App.tsx", "components/Cart.tsx", "components/Footer.tsx", "components/Header.tsx", "components/MenuCard.tsx",
         "components/MenuList.tsx", "components/OrderButton.tsx", "components/SearchBox.tsx", "data/menu.ts"]
base_app = open(os.path.join(BASE, "App.tsx")).read()
base_list = open(os.path.join(BASE, "components/MenuList.tsx")).read()
ADD = [["button:text-is('담기')", 0], ["button:text-is('담기')", 0], ["button:text-is('담기')", 1]]
RELOAD = [["reload"]]
SC = {}


def state(name, app=None, mlist=None, shots=None):
    d = os.path.join(PG, name)
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
        if d != BASE:
            shutil.copy(os.path.join(BASE, f), os.path.join(d, f))
    if app is not None:
        open(os.path.join(d, "App.tsx"), "w").write(app)
    if mlist is not None:
        open(os.path.join(d, "components/MenuList.tsx"), "w").write(mlist)
    SC[name] = {"files": FILES, "shots": shots}


SAVE = '''  useEffect(() => {
    localStorage.setItem("cart", JSON.stringify(cart));
  }, [cart]);
'''
IMP = 'import { useEffect, useState } from "react";'


def app_with(init=None, effects="", imp=IMP):
    a = base_app.replace('import { useState } from "react";', imp)
    a = a.replace("  const [cart, setCart] = useState<CartItem[]>([]);\n", (init or "  const [cart, setCart] = useState<CartItem[]>([]);\n") + effects)
    return a


# the 89 app as it was: nothing is kept
state("base89", shots={"base89_added": ADD, "base89_reload": ADD + RELOAD})

# why: App runs again from the top after F5 (a log in App shows it)
why = base_app.replace('''  const count = cart.reduce((sum, c) => sum + c.qty, 0);
''', '''  const count = cart.reduce((sum, c) => sum + c.qty, 0);
  console.log("App 실행, 장바구니", count, "잔");
''')
state("why_log", app=why, shots={"why_log": ADD + RELOAD})

# Console: the five lines of the storage API
state("consoleapi", shots={"api": [
    ["eval", "localStorage.setItem('cart', 'latte')"],
    ["eval", "localStorage.getItem('cart')"],
    ["eval", "localStorage.getItem('menu')"],
    ["eval", "localStorage.setItem('count', 3)"],
    ["eval", "localStorage.getItem('count')"],
    ["eval", "typeof localStorage.getItem('count')"],
    ["eval", "localStorage.getItem('count') + 1"],
    ["eval", "localStorage.removeItem('cart')"],
    ["eval", "localStorage.getItem('cart')"],
], "persist": [
    ["eval", "localStorage.setItem('cart', 'latte')"],
    ["eval", "localStorage.getItem('cart')"],
    ["reload"],
    ["eval", "localStorage.getItem('cart')"],
], "api2": [
    ["eval", "localStorage.setItem('cart', [{ name: '라떼', qty: 2 }])"],
    ["eval", "localStorage.getItem('cart')"],
    ["eval", "localStorage.setItem('cart', { name: '라떼', qty: 2 })"],
    ["eval", "localStorage.getItem('cart')"],
    ["eval", "JSON.stringify([{ name: '라떼', qty: 2 }])"],
    ["eval", "localStorage.setItem('cart', JSON.stringify([{ name: '라떼', qty: 2 }]))"],
    ["eval", "JSON.parse(localStorage.getItem('cart'))"],
    ["eval", "typeof JSON.parse(localStorage.getItem('cart'))"],
]})

# useEffect review: three effects that tell when they run
eff = base_app.replace('import { useState } from "react";', IMP).replace(
    "  const [cart, setCart] = useState<CartItem[]>([]);\n",
    '''  const [cart, setCart] = useState<CartItem[]>([]);

  useEffect(() => {
    console.log("A 매번");
  });

  useEffect(() => {
    console.log("B 처음 한 번");
  }, []);

  useEffect(() => {
    console.log("C cart가 바뀔 때");
  }, [cart]);
''')
state("eff", app=eff, shots={"eff_load": [], "eff_click": [["button:text-is('담기')", 0]]})

# save only
state("save_only", app=app_with(effects="\n" + SAVE), shots={"save_added": ADD, "save_reload": ADD + RELOAD})

# load with an effect (the class way), load first and save second
LOAD_EFFECT = '''
  useEffect(() => {
    const saved = localStorage.getItem("cart");
    if (saved) {
      setCart(JSON.parse(saved));
    }
  }, []);
'''
state("load_effect", app=app_with(effects=LOAD_EFFECT + "\n" + SAVE), shots={"le_added": ADD, "le_reload": ADD + RELOAD})

# the same code with a log in each step, to check the order the slides draw
LOG_LOAD = '''
  useEffect(() => {
    const saved = localStorage.getItem("cart");
    console.log("불러오기 effect: 서랍에서 꺼낸 글자", saved === null ? "null" : saved.slice(0, 12));
    if (saved) {
      setCart(JSON.parse(saved));
    }
  }, []);

  useEffect(() => {
    console.log("저장 effect: 저장하는 글자", JSON.stringify(cart).slice(0, 12));
    localStorage.setItem("cart", JSON.stringify(cart));
  }, [cart]);
'''
state("le_log", app=app_with(effects=LOG_LOAD), shots={"le_log": ADD + RELOAD})

# initial value function
LAZY = '''  const [cart, setCart] = useState<CartItem[]>(() => {
    const saved = localStorage.getItem("cart");
    return saved ? JSON.parse(saved) : [];
  });
'''
state("lazy", app=app_with(init=LAZY, effects="\n" + SAVE), shots={"lazy_added": ADD, "lazy_reload": ADD + RELOAD,
      "lazy_clear": ADD + [["button:text-is('비우기')", 0]] + RELOAD})

# errors
LAZY_NULL = '''  const [cart, setCart] = useState<CartItem[]>(() => {
    return JSON.parse(localStorage.getItem("cart"));
  });
'''
state("e_null", app=app_with(init=LAZY_NULL, effects="\n" + SAVE), shots={"e_null": []})
OBJ = '''  useEffect(() => {
    localStorage.setItem("cart", cart);
  }, [cart]);
'''
state("e_object", app=app_with(effects="\n" + OBJ), shots={"e_object": ADD})
state("e_broken", app=app_with(init=LAZY, effects="\n" + SAVE), shots={"e_broken": [["eval", "localStorage.setItem('cart', '[object Object]')"], ["reload"]]})
LAZY_TRY = '''  const [cart, setCart] = useState<CartItem[]>(() => {
    try {
      const saved = localStorage.getItem("cart");
      return saved ? JSON.parse(saved) : [];
    } catch (error) {
      return [];
    }
  });
'''
state("e_try", app=app_with(init=LAZY_TRY, effects="\n" + SAVE), shots={"e_try": [["eval", "localStorage.setItem('cart', '[object Object]')"], ["reload"]],
      "e_try_ok": ADD + RELOAD})
TYPO = LAZY.replace('getItem("cart")', 'getItem("carts")')
state("e_key", app=app_with(init=TYPO, effects="\n" + SAVE), shots={"e_key": ADD + RELOAD})

# real life: the search word is kept too
ml = base_list.replace('  const [keyword, setKeyword] = useState("");\n', '''  const [keyword, setKeyword] = useState(() => localStorage.getItem("keyword") ?? "");
''').replace('''  useEffect(() => {
    document.title''', '''  useEffect(() => {
    localStorage.setItem("keyword", keyword);
  }, [keyword]);

  useEffect(() => {
    document.title''')
state("ex_search", app=app_with(init=LAZY, effects="\n" + SAVE), mlist=ml, shots={"ex_search": [["type", "input", "라"], ["reload"]]})
state("ex_search_full", app=app_with(init=LAZY, effects="\n" + SAVE), mlist=ml, shots={"ex_search_full": ADD + [["type", "input", "모"], ["reload"]]})

json.dump(SC, open(os.path.join(PG, "scenarios.json"), "w"), ensure_ascii=False, indent=1)
print(len(SC), "states")
