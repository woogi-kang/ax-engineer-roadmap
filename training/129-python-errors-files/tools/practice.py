"""이 강의의 직접 해 보기 문제예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 만들어요)"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P2, P3, P4, P5 = "2 · try와 except", "3 · 파일 읽고 쓰기", "4 · JSON 파일", "5 · 타입 힌트"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


# ---- try와 except
LOOP = '''
qtys = ["2", "두 개", "1"]
for q in qtys:
    print(int(q), "개 접수")
print("오늘 주문 끝")
'''
LOOP_FIX = '''
qtys = ["2", "두 개", "1"]
for q in qtys:
    try:
        print(int(q), "개 접수")
    except ValueError:
        print("숫자가 아니에요:", q)
print("오늘 주문 끝")
'''
cell("t1", "t1", 8, P2, "수량이 잘못된 주문만 건너뛰기", LOOP, fix=LOOP_FIX, wrong=[
    '''
qtys = ["2", "두 개", "1"]
try:
    for q in qtys:
        print(int(q), "개 접수")
except ValueError:
    print("숫자가 아니에요:", q)
print("오늘 주문 끝")
''', LOOP_FIX.replace("ValueError", "KeyError")],
     hint="지금은 두 번째 수량에서 멈춰요. \"숫자가 아니에요: 두 개\"를 출력하고 \"1 개 접수\"와 \"오늘 주문 끝\"까지 나오게 고치세요.")

MANY = '''
product = {"스프링노트": 4500, "볼펜": 5000}
orders = [("볼펜", "2"), ("필통", "1"), ("볼펜", "두 개")]
for name, q in orders:
    try:
        print(name, product[name] * int(q), "원")
    except ValueError as e:
        print("수량 오류:", e)
'''
MANY_FIX = MANY.rstrip("\n") + '''
    except KeyError as e:
        print("없는 상품:", e)
'''
cell("t2", "t2", 11, P2, "가격표에 없는 상품도 처리하기", MANY, fix=MANY_FIX, wrong=[
    MANY.replace("ValueError", "KeyError").replace("수량 오류", "없는 상품"),
    MANY.replace("ValueError as e", "Exception as e")],
     hint="필통에서 멈추지 않게 고치세요. \"없는 상품: '필통'\"이 나오고, 이어서 수량 오류도 나와야 해요.")

RAISE = '''
def check_qty(qty):
    if qty < 1:
        raise ValueError("수량은 1개 이상이에요")
    return qty


for qty in [2, 0, 101]:
    try:
        print(check_qty(qty), "개 접수")
    except ValueError as e:
        print("접수 안 함:", e)
'''
RAISE_FIX = RAISE.replace("    return qty\n", '''    if qty > 100:
        raise ValueError("한 번에 100개까지예요")
    return qty
''')
cell("t3", "t3", 13, P2, "100개가 넘는 주문 막기", RAISE, fix=RAISE_FIX, wrong=[
    RAISE_FIX.replace("raise ValueError(\"한 번에 100개까지예요\")", "print(\"한 번에 100개까지예요\")"),
    RAISE_FIX.replace("raise ValueError(\"한 번에", "return ValueError(\"한 번에")],
     hint="check_qty에 조건을 하나 추가하세요. 수량이 101이면 \"접수 안 함: 한 번에 100개까지예요\"가 나와야 해요.")

# ---- 파일
cell("f0", "f", 18, P3, "준비", '''
with open("orders.txt", "w", encoding="utf-8") as f:
    f.write("스프링노트 2\\n")
    f.write("볼펜 1\\n")
''', hidden=True)
APPEND = '''
with open("orders.txt", "w", encoding="utf-8") as f:
    f.write("필통 1\\n")

with open("orders.txt", encoding="utf-8") as f:
    print(f.read())
'''
cell("f1", "f", 18, P3, "있던 두 줄 뒤에 필통 추가하기", APPEND, fix=APPEND.replace('"w"', '"a"'), wrong=[
    APPEND.replace('"w", ', ""), APPEND.replace('"w"', '"r"')],
     hint="orders.txt에는 스프링노트 2와 볼펜 1이 이미 적혀 있어요. 필통을 추가한 뒤 세 줄이 모두 나오게 고치세요.")
READ = '''
total = 0
with open("orders.txt", encoding="utf-8") as f:
    for line in f:
        product, qty = line.strip().split()
        total = total + qty
print("모두", total, "개")
'''
cell("g0", "g", 19, P3, "준비", '''
with open("orders.txt", "w", encoding="utf-8") as f:
    f.write("스프링노트 2\\n볼펜 1\\n필통 3\\n")
''', hidden=True)
cell("g1", "g", 19, P3, "파일에서 읽은 수량 더하기", READ, fix=READ.replace("+ qty", "+ int(qty)"), wrong=[
    READ.replace("total = 0", 'total = ""')],
     hint="orders.txt에는 스프링노트 2, 볼펜 1, 필통 3이 적혀 있어요. \"모두 6 개\"가 나오게 고치세요.")

# ---- JSON
cell("j0", "j", 25, P4, "준비", '''
import json

with open("orders.json", "w", encoding="utf-8") as f:
    json.dump([{"product": "스프링노트", "qty": 2}, {"product": "볼펜", "qty": 1}], f, ensure_ascii=False)
''', hidden=True)
CYCLE = '''
import json

orders = []
orders.append({"product": "필통", "qty": 1})

with open("orders.json", "w", encoding="utf-8") as f:
    json.dump(orders, f, ensure_ascii=False, indent=2)

print("지금까지", len(orders), "건")
for o in orders:
    print(o["product"], o["qty"])
'''
CYCLE_FIX = CYCLE.replace("orders = []\n", '''with open("orders.json", encoding="utf-8") as f:
    orders = json.load(f)
''')
cell("j1", "j", 25, P4, "orders.json에 주문 추가하기", CYCLE, fix=CYCLE_FIX, wrong=[
    CYCLE.replace('"orders.json", "w"', '"orders.json", "a"'),
    CYCLE_FIX.replace("json.load(f)", "f.read()")],
     hint="orders.json에는 주문 두 건이 이미 저장돼 있어요. \"지금까지 3 건\"과 세 상품이 모두 나오게 고치세요.")

# ---- 타입 힌트
HINT = '''
def total(price: int, qty: int) -> int:
    return price * qty


line = "가위 4800"
product, price = line.split()
print(product, total(price, 2), "원")
'''
cell("h1", "h1", 26, P5, "타입 힌트에 맞는 값 넣기", HINT, fix=HINT.replace("total(price, 2)", "total(int(price), 2)"), wrong=[
    HINT.replace("price: int, qty", "price: str, qty"), HINT.replace("total(price, 2)", 'total(price, "2")')],
     hint="price의 힌트는 int인데 문자열이 들어가고 있어요. \"가위 9600 원\"이 나오게 total에 넣는 값을 고치세요.")

build(HERE, "129-python-errors-files/tools/practice.py의 맞는 답을 실제 파이썬(CPython 3.14)으로 실행한 출력이에요.", C)
