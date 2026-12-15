"""Writes the next-cafe states deck 109 shows into tools/pages/NAME/ (app/, components/, data/, stores/ as the student
types them). tools/demo.js copies each state over the project and opens it in Chromium under `next dev`.

s108   108's end (../108-next-url-state/tools/start): each QtyButton counts its own cups with useState
ctx    the Context version (tools/variants/ctx): CartProvider in layout, CartCount and QtyButton log each render
global a module store made with create() (tools/variants/global), selectors, the same logs
whole  global, but QtyButton takes the whole store: const { items, add, remove } = useCartStore();
persist global wrapped in persist({ name: "cart" })
final  109's end (tools/start) with a log in CartCount that prints the count
ctxls  ctx whose useState reads localStorage the way 91 did, skipping the server with typeof window
norehy final without the useEffect that calls store.persist.rehydrate()
objsel final whose QtyButton picks an object in one selector (a new object every call)
shallow objsel wrapped in useShallow
outside final with CartCount left outside CartStoreProvider
Usage: python3 tools/pages.py"""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
S108 = os.path.join(HERE, "..", "..", "108-next-url-state", "tools", "start")
VAR = os.path.join(HERE, "variants")
shutil.rmtree(OUT, ignore_errors=True)


def read(d):
    out = {}
    for root, _, fs_ in os.walk(d):
        for f in fs_:
            full = os.path.join(root, f)
            out[os.path.relpath(full, d)] = open(full, encoding="utf8").read() if not f.endswith(".png") else open(full, "rb").read()
    return out


BASE, OLD = read(START), read(S108)
S = {}


def sub(text, a, b):
    assert a in text, a
    return text.replace(a, b, 1)


S["s108"] = dict(OLD)
ctx = dict(OLD)
ctx["components/MenuCard.tsx"] = BASE["components/MenuCard.tsx"]
ctx.update({k: v for k, v in read(os.path.join(VAR, "ctx")).items()})
S["ctx"] = ctx
glob = dict(OLD)
glob["components/MenuCard.tsx"] = BASE["components/MenuCard.tsx"]
glob.update(read(os.path.join(VAR, "global")))
S["global"] = glob
whole = dict(glob)
whole["components/QtyButton.tsx"] = sub(glob["components/QtyButton.tsx"], """  const qty = useCartStore(
    (s) => s.items.find((i) => i.menuId === id)?.qty ?? 0,
  );
  const add = useCartStore((s) => s.add);
  const remove = useCartStore((s) => s.remove);
""", """  const { items, add, remove } = useCartStore();
  const qty = items.find((i) => i.menuId === id)?.qty ?? 0;
""")
S["whole"] = whole
per = dict(glob)
per.update(read(os.path.join(VAR, "persist")))
S["persist"] = per

fin = dict(BASE)
fin["components/CartCount.tsx"] = sub(BASE["components/CartCount.tsx"], "  const count = useCartStore((s) => s.items.reduce((sum, i) => sum + i.qty, 0));\n",
                                      "  const count = useCartStore((s) => s.items.reduce((sum, i) => sum + i.qty, 0));\n  console.log(`CartCount 그려요: ${count}잔`);\n")
S["final"] = fin

cl = dict(ctx)
cl["components/CartContext.tsx"] = sub(ctx["components/CartContext.tsx"], "  const [items, setItems] = useState<CartItem[]>([]);\n", """  const [items, setItems] = useState<CartItem[]>(() => {
    if (typeof window === "undefined") {
      return [];
    }
    const saved = localStorage.getItem("cart");
    return saved ? JSON.parse(saved) : [];
  });
""")
cl["components/CartCount.tsx"] = sub(ctx["components/CartCount.tsx"], '  console.log("CartCount 그려요");\n', "")
cl["components/QtyButton.tsx"] = sub(ctx["components/QtyButton.tsx"], "  console.log(`QtyButton ${name} 그려요`);\n", "")
S["ctxls"] = cl

nr = dict(fin)
nr["components/CartStoreProvider.tsx"] = sub(sub(BASE["components/CartStoreProvider.tsx"], """  useEffect(() => {
    store.persist.rehydrate();
  }, [store]);

""", ""), "createContext, useContext, useEffect, useState", "createContext, useContext, useState")
S["norehy"] = nr

OBJ_A = """  const qty = useCartStore(
    (s) => s.items.find((i) => i.menuId === id)?.qty ?? 0,
  );
  const add = useCartStore((s) => s.add);
  const remove = useCartStore((s) => s.remove);
"""
OBJ_B = """  const { qty, add, remove } = useCartStore((s) => ({
    qty: s.items.find((i) => i.menuId === id)?.qty ?? 0,
    add: s.add,
    remove: s.remove,
  }));
"""
ob = dict(BASE)
ob["components/QtyButton.tsx"] = sub(BASE["components/QtyButton.tsx"], OBJ_A, OBJ_B)
S["objsel"] = ob
sh = dict(BASE)
sh["components/QtyButton.tsx"] = sub(sub(BASE["components/QtyButton.tsx"], OBJ_A, """  const { qty, add, remove } = useCartStore(
    useShallow((s) => ({
      qty: s.items.find((i) => i.menuId === id)?.qty ?? 0,
      add: s.add,
      remove: s.remove,
    })),
  );
"""), 'import { useCartStore } from "./CartStoreProvider";\n', 'import { useShallow } from "zustand/react/shallow";\nimport { useCartStore } from "./CartStoreProvider";\n')
S["shallow"] = sh

ou = dict(BASE)
ou["app/layout.tsx"] = sub(BASE["app/layout.tsx"], """        <CartStoreProvider>
          <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
            <Link href="/">홈</Link>
            <Link href="/menu">메뉴</Link>
            <Link href="/about">소개</Link>
            <Link href="/admin">관리</Link>
            <CartCount />
          </nav>
          {children}
        </CartStoreProvider>
""", """        <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
          <Link href="/">홈</Link>
          <Link href="/menu">메뉴</Link>
          <Link href="/about">소개</Link>
          <Link href="/admin">관리</Link>
          <CartCount />
        </nav>
        <CartStoreProvider>{children}</CartStoreProvider>
""")
S["outside"] = ou

for name, files in S.items():
    for p_, body in files.items():
        full = os.path.join(OUT, name, p_)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "wb" if isinstance(body, bytes) else "w", **({} if isinstance(body, bytes) else {"encoding": "utf8"})).write(body)
print(len(S), "states:", " ".join(S))
