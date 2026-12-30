"""Runs every terminal scene of the deck in a copy of my-cafe and saves the real output to tools/out/<name>.txt.

Usage: APP=~/my-cafe python3 tools/demo.py        (APP has node_modules with the packages of 실습 1)
Each scene starts from start/ + project/, changes one thing, runs `npx vitest run`, and puts everything back.
Times are what this computer took, so they change from run to run.
"""
import concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LESSON = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
APP = os.path.expanduser(os.environ.get("APP", "~/my-cafe"))
CART, LIST, CARD = "src/components/Cart.tsx", "src/components/MenuList.tsx", "src/components/MenuCard.tsx"
TA, TC, CONF, SETUP = "src/App.test.tsx", "src/components/Cart.test.tsx", "vite.config.ts", "src/setup.ts"

ONE = '''import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import Cart from "./Cart";

const items = [
  { id: 1, name: "아메리카노", price: 4500, qty: 2 },
  { id: 3, name: "모카", price: 5500, qty: 1 },
];

test("합계는 가격과 수량을 곱해 더해요", () => {
  render(<Cart items={items} onRemove={() => {}} onClear={() => {}} />);
  expect(screen.getByText("합계 14500원")).toBeInTheDocument();
});
'''
HEAD = '''import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import App from "./App";
'''
with open(os.path.join(LESSON, "project", TA), encoding="utf-8") as f:
    FULL = f.read()
TOP = FULL[:FULL.index('test("같은')]     # imports, menus, ask, beforeEach

# name: (files to write, [(file, old, new)], arguments of vitest)
S = {
    "first": ({TC: ONE}, [], [TC]),
    "first_red": ({TC: ONE}, [(CART, "sum + c.price * c.qty", "sum + c.price")], [TC]),
    "no_env": ({TC: ONE}, [(CONF, '    environment: "jsdom",\n', "")], [TC]),
    "no_setup": ({TC: ONE}, [(CONF, '    setupFiles: "./src/setup.ts",\n', "")], [TC]),
    "cart": ({}, [], [TC]),
    "remove_red": ({}, [(CART, "onRemove(c.id)", "onRemove(c.qty)")], [TC]),
    "class_ok": ({"src/components/Class.test.tsx": '''import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import MenuCard from "./MenuCard";

test("클래스로 찾기", () => {
  const { container } = render(
    <MenuCard id={1} name="아메리카노" price={4500} soldOut={false} onAdd={() => {}} />,
  );
  expect(container.querySelector(".bg-green-700")).toBeInTheDocument();
});

test("역할과 글자로 찾기", () => {
  render(<MenuCard id={1} name="아메리카노" price={4500} soldOut={false} onAdd={() => {}} />);
  expect(screen.getByRole("button", { name: "담기" })).toBeInTheDocument();
});
'''}, [(CARD, "bg-green-700", "bg-amber-700")], ["src/components/Class.test.tsx"]),
    "no_server": ({TA: HEAD + '''
test("메뉴가 나와요", async () => {
  render(<App />);
  const tea = await screen.findByRole("heading", { name: "녹차" });
  expect(tea).toBeInTheDocument();
});
'''}, [], [TA]),
    "getby_now": ({TA: TOP.replace('import userEvent from "@testing-library/user-event";\n', "") + '''test("메뉴가 나와요", () => {
  render(<App />);
  const tea = screen.getByRole("heading", { name: "녹차" });
  expect(tea).toBeInTheDocument();
});
'''}, [], [TA]),
    "no_await": ({TA: TOP.replace('import userEvent from "@testing-library/user-event";\n', "") + '''test("없는 메뉴를 찾아요", () => {
  render(<App />);
  const bread = screen.findByRole("heading", { name: "붕어빵" });
  expect(bread).toBeTruthy();
});
'''}, [], [TA]),
    "yes_await": ({TA: TOP.replace('import userEvent from "@testing-library/user-event";\n', "") + '''test("없는 메뉴를 찾아요", async () => {
  render(<App />);
  const bread = await screen.findByRole("heading", { name: "붕어빵" });
  expect(bread).toBeTruthy();
});
'''}, [], [TA]),
    "no_cleanup": ({}, [(SETUP, "  cleanup();\n", "")], [TA]),
    "leak": ({TA: TOP + '''for (const n of [1, 2]) {
  test(`${n}번째 손님이 한 잔 담아요`, async () => {
    render(<App />);
    const [americano] = await screen.findAllByRole("button", { name: "담기" });
    await userEvent.click(americano);
    expect(screen.getByText("장바구니 1잔")).toBeInTheDocument();
  });
}
'''}, [(SETUP, "  localStorage.clear();\n", "")], [TA]),
    "all": ({}, [], []),
    "m_qty": ({}, [("src/App.tsx", "qty: c.qty + 1", "qty: c.qty")], []),
    "m_reset": ({}, [(LIST, '    setCategory("전체");\n    setHideSold', "    setHideSold")], []),
    "m_total": ({}, [(CART, "sum + c.price * c.qty", "sum + c.price")], []),
    "m_url": ({}, [(LIST, "/api/menus.json", "/api/menu.json")], []),
    "m_hidden": ({}, [(CARD, "mt-4 rounded-full bg-green-700", "hidden mt-4 rounded-full bg-green-700")], []),
    "m_resok": ({}, [(LIST, "if (!res.ok)", "if (false)")], []),
    "url_checked": ({}, [(TA, 'expect(screen.getByText("장바구니 2잔"))', 'expect(ask.mock.calls[0][0]).toBe("/api/menus.json");\n  expect(screen.getByText("장바구니 2잔"))'),
                         (LIST, "/api/menus.json", "/api/menu.json")], []),
}


# vitest prints a shorter report when it thinks an AI agent runs it, so those variables are left out
ENV = {k: v for k, v in os.environ.items() if not re.search("CLAUDE|AGENT|^CI$", k)} | {"NO_COLOR": "1"}


def run(name):
    files, edits, args = S[name]
    d = tempfile.mkdtemp(prefix="cafe-")
    app = os.path.join(d, "my-cafe")
    os.makedirs(app)
    for f in ("package.json", "index.html", "tsconfig.json", "tsconfig.app.json", "tsconfig.node.json"):
        shutil.copy(os.path.join(APP, f), app)
    os.symlink(os.path.join(os.path.realpath(APP), "node_modules"), os.path.join(app, "node_modules"))
    shutil.copy(os.path.join(APP, "src", "main.tsx"), d)
    for part in ("start", "project"):
        shutil.copytree(os.path.join(LESSON, part), app, dirs_exist_ok=True)
    shutil.copy(os.path.join(d, "main.tsx"), os.path.join(app, "src"))
    for f, text in files.items():
        with open(os.path.join(app, f), "w", encoding="utf-8") as h:
            h.write(text)
    for f, old, new in edits:
        p = os.path.join(app, f)
        s = open(p, encoding="utf-8").read()
        assert s.count(old) == 1, (name, f, old, s.count(old))
        open(p, "w", encoding="utf-8").write(s.replace(old, new))
    r = subprocess.run(["npx", "vitest", "run", *args], cwd=app, capture_output=True, text=True, timeout=100,
                       env=ENV)
    text = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr).replace(app, "/home/me/my-cafe")
    text = re.sub(r"(file://)?[./]*" + re.escape(os.path.realpath(APP).lstrip("/")) + "/", "", text)
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as h:
        h.write(text.strip("\n") + f"\n[exit {r.returncode}]\n")
    shutil.rmtree(d)
    m = re.search(r"Tests .*", text)
    return name, r.returncode, m[0] if m else "?"


if __name__ == "__main__":
    names = sys.argv[1:] or list(S)
    with cf.ThreadPoolExecutor(3) as ex:
        for n, code, t in ex.map(run, names):
            print(f"{n:12} exit {code}  {t}")
