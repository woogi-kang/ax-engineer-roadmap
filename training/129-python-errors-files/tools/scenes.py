"""Every file and command the deck shows, as scenes. tools/demo.sh runs them with uv (Python 3.15.3)
and writes tools/out.json. tools/gen.py reads the same texts, so the code on a slide and the code that
produced its output are one text.

Each scene starts from a fresh copy of an empty uv project (cafe-orders, made by uv init), writes its
files, runs its commands in order and records each output. "after" lists files whose contents are saved
after the last command (to draw the file in the editor).
"""

SCENES = {}


def S(name, files, cmds, after=()):
    SCENES[name] = {"files": files, "cmds": cmds, "after": list(after)}


def M(text):
    return {"main.py": text}


RUN = "uv run main.py"

# ---------- 1. why ----------
W_LOST = '''orders = []
orders.append("아메리카노 2")
print("오늘 주문:", len(orders), "건")
print(orders)
'''
S("w-lost", M(W_LOST), [RUN, RUN])

W_CRASH = '''qtys = ["2", "두 잔", "1"]
for q in qtys:
    print(int(q), "잔 접수")
print("오늘 주문 끝")
'''
S("w-crash", M(W_CRASH), [RUN])

W_TYPE = '''def total(price, qty):
    return price * qty


print(total(4500, 2))
print(total("4500", 2))
'''
S("w-type", M(W_TYPE), [RUN])

# ---------- 2. try / except ----------
T_MIN = '''qtys = ["2", "두 잔", "1"]
for q in qtys:
    try:
        print(int(q), "잔 접수")
    except ValueError:
        print("숫자가 아니에요:", q)
print("오늘 주문 끝")
'''
S("t-min", M(T_MIN), [RUN])

T_FLOW = '''try:
    print("1. 바꾸기 전")
    qty = int("{v}")
    print("2. 바꾼 뒤")
except ValueError:
    print("3. except 안")
print("4. 다음 줄")
'''
S("t-flow-bad", M(T_FLOW.replace("{v}", "두 잔")), [RUN])
S("t-flow-ok", M(T_FLOW.replace("{v}", "2")), [RUN])

T_KIND = '''menu = {"아메리카노": 4500, "라떼": 5000}
try:
    qty = int("2")
    price = menu["모카"]
except ValueError:
    print("숫자가 아니에요")
print("다음 줄")
'''
S("t-kind", M(T_KIND), [RUN])

T_MANY = '''menu = {"아메리카노": 4500, "라떼": 5000}
orders = [("라떼", "2"), ("라떼", "두 잔"), ("모카", "1")]
for name, q in orders:
    try:
        print(name, menu[name] * int(q), "원")
    except ValueError as e:
        print("수량 오류:", e)
    except KeyError as e:
        print("없는 메뉴:", e)
'''
S("t-many", M(T_MANY), [RUN])

T_FINALLY = '''menu = {"라떼": 5000}


def take(name, q):
    try:
        print(menu[name] * int(q), "원")
    except ValueError:
        print("다시 적어 주세요:", q)
    finally:
        print("진동벨을 드려요")


take("라떼", "2")
take("라떼", "두 잔")
take("모카", "1")
'''
S("t-finally", M(T_FINALLY), [RUN])
# the same print without finally, right after the try box: the last call stops before it
T_FINALLY_OFF = T_FINALLY.replace("    finally:\n        print(\"진동벨을 드려요\")", "    print(\"진동벨을 드려요\")")
S("t-finally-off", M(T_FINALLY_OFF), [RUN])

T_RAISE = '''def check_qty(qty):
    if qty < 1:
        raise ValueError("수량은 1잔 이상이에요")
    return qty


for qty in [2, 0, -3]:
    try:
        print(check_qty(qty), "잔 접수")
    except ValueError as e:
        print("접수 안 함:", e)
'''
S("t-raise", M(T_RAISE), [RUN])
T_RAISE_BARE = '''def check_qty(qty):
    if qty < 1:
        raise ValueError("수량은 1잔 이상이에요")
    return qty


print(check_qty(0))
'''
S("t-raise-bare", M(T_RAISE_BARE), [RUN])

# ---------- 3. files ----------
F_WRITE = '''with open("orders.txt", "w", encoding="utf-8") as f:
    f.write("아메리카노 2\\n")
    f.write("라떼 1\\n")
print("저장했어요")
'''
S("f-write", M(F_WRITE), [RUN, "cat orders.txt"], after=["orders.txt"])

F_APPEND = '''with open("orders.txt", "a", encoding="utf-8") as f:
    f.write("아메리카노 2\\n")
print("한 줄 더했어요")
'''
S("f-append", M(F_APPEND), [RUN, RUN, "cat orders.txt"], after=["orders.txt"])
F_W2 = F_APPEND.replace('"a"', '"w"').replace("한 줄 더했어요", "한 줄 적었어요")
S("f-w2", M(F_W2), [RUN, RUN, "cat orders.txt"], after=["orders.txt"])

ORD_TXT = "아메리카노 2\n라떼 1\n모카 3\n"
F_READ = '''with open("orders.txt", encoding="utf-8") as f:
    text = f.read()
print(text)
'''
S("f-read", {"main.py": F_READ, "orders.txt": ORD_TXT}, [RUN])
F_LINES_RAW = '''with open("orders.txt", encoding="utf-8") as f:
    for line in f:
        print(line)
'''
S("f-lines-raw", {"main.py": F_LINES_RAW, "orders.txt": ORD_TXT}, [RUN])
F_LINES = '''with open("orders.txt", encoding="utf-8") as f:
    for line in f:
        menu, qty = line.strip().split()
        print(f"{menu}: {int(qty)}잔")
'''
S("f-lines", {"main.py": F_LINES, "orders.txt": ORD_TXT}, [RUN])

F_NOTFOUND = '''try:
    with open("orders.txt", encoding="utf-8") as f:
        text = f.read()
except FileNotFoundError:
    text = ""
    print("아직 주문이 없어요")
print("읽은 글자 수:", len(text))
'''
S("f-notfound", M(F_NOTFOUND), [RUN])
F_NOTFOUND_BARE = '''with open("orders.txt", encoding="utf-8") as f:
    text = f.read()
print("읽은 글자 수:", len(text))
'''
S("f-notfound-bare", M(F_NOTFOUND_BARE), [RUN])

# ---------- 4. JSON ----------
J_WHY = '''order = {"menu": "라떼", "qty": 2}
with open("order.txt", "w", encoding="utf-8") as f:
    f.write(str(order))

with open("order.txt", encoding="utf-8") as f:
    back = f.read()
print(back)
print(back["menu"])
'''
S("j-why", M(J_WHY), [RUN])

J_DUMP = '''import json

orders = [{"menu": "아메리카노", "qty": 2}, {"menu": "라떼", "qty": 1}]
with open("orders.json", "w", encoding="utf-8") as f:
    json.dump(orders, f, ensure_ascii=False, indent=2)
print("저장했어요")
'''
S("j-dump", M(J_DUMP), [RUN], after=["orders.json"])
S("j-dump-plain", M(J_DUMP.replace(", ensure_ascii=False, indent=2", "")), [RUN], after=["orders.json"])

ORD_JSON = '''[
  {
    "menu": "아메리카노",
    "qty": 2
  },
  {
    "menu": "라떼",
    "qty": 1
  }
]'''
J_LOAD = '''import json

with open("orders.json", encoding="utf-8") as f:
    orders = json.load(f)
print(type(orders))
print(orders[1]["menu"], orders[1]["qty"], "잔")
print("모두", sum([o["qty"] for o in orders]), "잔")
'''
S("j-load", {"main.py": J_LOAD, "orders.json": ORD_JSON}, [RUN])

J_DUMPS = '''import json

order = {"menu": "라떼", "qty": 2}
text = json.dumps(order, ensure_ascii=False)
print(text, type(text))
back = json.loads(text)
print(back["menu"], type(back))
'''
S("j-dumps", M(J_DUMPS), [RUN])

J_CYCLE = '''import json

try:
    with open("orders.json", encoding="utf-8") as f:
        orders = json.load(f)
except FileNotFoundError:
    orders = []

orders.append({"menu": "아메리카노", "qty": 2})

with open("orders.json", "w", encoding="utf-8") as f:
    json.dump(orders, f, ensure_ascii=False, indent=2)
print("지금까지", len(orders), "건")
'''
S("j-cycle", M(J_CYCLE), [RUN, RUN, RUN])

# ---------- 5. type hints ----------
H_MIN = '''def total(price: int, qty: int) -> int:
    return price * qty


print(total(4500, 2))
print(total("4500", 2))
'''
S("h-min", M(H_MIN), [RUN])

H_TYPES = '''name: str = "라떼"
price: int = 5000
hot: bool = True
menus: list[str] = ["아메리카노", "라떼"]
stock: dict[str, int] = {"아메리카노": 30, "라떼": 12}
print(name, price, hot)
print(menus, stock)
'''
S("h-types", M(H_TYPES), [RUN])

H_NONE = '''MENU: dict[str, int] = {"아메리카노": 4500, "라떼": 5000}


def find_price(name: str) -> int | None:
    return MENU.get(name)


def order_line(menu: str, qty: int = 1, memo: str | None = None) -> str:
    line = f"{menu} {qty}잔"
    if memo:
        line = line + f" ({memo})"
    return line


print(find_price("라떼"), find_price("모카"))
print(order_line("라떼"))
print(order_line("라떼", 2, "얼음 적게"))
'''
S("h-none", M(H_NONE), [RUN])

H_CLASS = '''class Order:
    def __init__(self, menu: str, qty: int = 1) -> None:
        self.menu = menu
        self.qty = qty

    def total(self, price: int) -> int:
        return price * self.qty


o = Order("라떼", 2)
print(o.menu, o.total(5000))
'''
S("h-class", M(H_CLASS), [RUN])

# ---------- 6. errors ----------
E_OVER = '''with open("orders.txt", "w", encoding="utf-8") as f:
    f.write("모카 1\\n")
'''
S("e-over", {"main.py": E_OVER, "orders.txt": "아메리카노 2\n라떼 1\n"}, ["cat orders.txt", RUN, "cat orders.txt"])

E_NOTW = '''with open("orders.txt", encoding="utf-8") as f:
    f.write("모카 1\\n")
'''
S("e-notw", {"main.py": E_NOTW, "orders.txt": "아메리카노 2\n"}, [RUN])
E_CLOSED = '''with open("orders.txt", "w", encoding="utf-8") as f:
    f.write("아메리카노 2\\n")
f.write("라떼 1\\n")
'''
S("e-closed", M(E_CLOSED), [RUN])
E_INT = '''qty = 2
with open("orders.txt", "w", encoding="utf-8") as f:
    f.write(qty)
'''
S("e-int", M(E_INT), [RUN])
E_INT_FIX = E_INT.replace("f.write(qty)", 'f.write(f"{qty}\\n")')
S("e-int-fix", M(E_INT_FIX), [RUN, "cat orders.txt"])

E_JSON_LOAD = '''import json

with open("orders.json", encoding="utf-8") as f:
    orders = json.load(f)
print(orders)
'''
S("e-comma", {"main.py": E_JSON_LOAD, "orders.json": '[{"menu": "라떼", "qty": 2},]'}, [RUN])
S("e-quote", {"main.py": E_JSON_LOAD, "orders.json": "[{'menu': '라떼', 'qty': 2}]"}, [RUN])

E_BROAD = '''import json

try:
    with open("orders.json", encoding="utf-8") as f:
        orders = json.laod(f)
except Exception:
    print("orders.json이 깨졌어요")
'''
S("e-broad", {"main.py": E_BROAD, "orders.json": ORD_JSON}, [RUN])
E_NARROW = E_BROAD.replace("except Exception:\n    print(\"orders.json이 깨졌어요\")",
                           "except json.JSONDecodeError as e:\n    print(\"orders.json이 깨졌어요:\", e)")
S("e-narrow", {"main.py": E_NARROW, "orders.json": ORD_JSON}, [RUN])

# ---------- 7. real situations ----------
STORE = '''import json

FILE = "orders.json"


def load_orders() -> list[dict]:
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_orders(orders: list[dict]) -> None:
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)
'''
X_MAIN = '''from store import load_orders, save_orders


def add_order(menu: str, qty: int) -> int:
    if qty < 1:
        raise ValueError("수량은 1잔 이상이에요")
    orders = load_orders()
    orders.append({"menu": menu, "qty": qty})
    save_orders(orders)
    return len(orders)


for menu, qty in [("아메리카노", 2), ("라떼", 0), ("모카", 1)]:
    try:
        count = add_order(menu, qty)
        print(f"{menu} 접수, 지금까지 {count}건")
    except ValueError as e:
        print(f"{menu} 접수 안 함: {e}")
'''
S("x-orders", {"store.py": STORE, "main.py": X_MAIN}, [RUN, RUN], after=["orders.json"])

X_SUM = '''import json

from store import load_orders


def count_by_menu(orders: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for o in orders:
        counts[o["menu"]] = counts.get(o["menu"], 0) + o["qty"]
    return counts


try:
    print(count_by_menu(load_orders()))
except json.JSONDecodeError as e:
    print("orders.json이 깨졌어요:", e)
'''
X_JSON_OK = '''[
  {"menu": "아메리카노", "qty": 2},
  {"menu": "모카", "qty": 1},
  {"menu": "아메리카노", "qty": 2},
  {"menu": "모카", "qty": 1}
]'''
X_JSON_BAD = X_JSON_OK.replace('"qty": 1}\n]', '"qty": 1},\n]')
S("x-sum", {"store.py": STORE, "summary.py": X_SUM, "orders.json": X_JSON_OK}, ["uv run summary.py"])
S("x-sum-bad", {"store.py": STORE, "summary.py": X_SUM, "orders.json": X_JSON_BAD}, ["uv run summary.py"])
