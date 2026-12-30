"""practice.json(바로 쳐 보기)을 만들어요. 챕터 폴더에서 `python3 tools/practice.py`로 실행해요.

브라우저의 파이썬에는 shopping-cart 폴더가 없어요. 그래서 import가 나오는 칸은 chain "shop"으로 묶고,
맨 앞 숨은 칸이 product.py, cart.py, coupon.py를 써 넣어요. 파일 내용은 scenes.py의 것을 그대로 써요.
같은 chain의 앞 칸이 먼저 실행되니, 칸마다 앞에 _fresh를 부르는 숨은 칸을 둬서 이름과 상품 번호를 처음으로 되돌려요.
expect는 칸마다 새 폴더에서 이 스크립트를 실행한 파이썬으로 돌린 출력이에요. 오류는 사이트처럼 마지막 줄만 남겨요.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import CART, CART_GUARDED, COUPON, PRODUCT, SCENES

HOME = "/home/pyodide"  # 브라우저 파이썬의 작업 폴더
P1 = "1. 왜 필요한가"
P2, P3 = "2. 들여쓰기와 블록", "3. `for p, q in items()`"
P4, P5, P6 = "4. 모듈과 `import`", '5. `if __name__ == "__main__"`', "6. 실습"
SHOP = {"product.py": PRODUCT, "cart.py": CART_GUARDED, "coupon.py": COUPON}
TEST_LEFT = {"product.py": PRODUCT, "cart.py": CART}  # 테스트 코드가 맨 왼쪽에 있는 cart.py

SETUP = '''import importlib as _il
import sys as _sys

_sys.dont_write_bytecode = True
if "" not in _sys.path:
    _sys.path.insert(0, "")
_files = %s
for _name, _text in _files:
    with open(_name, "w", encoding="utf-8") as _f:
        _f.write(_text)

def _fresh(names):
    for n in [n for n in names if not n.startswith("_")]:
        del names[n]
    for name, text in _files:
        _sys.modules.pop(name[:-3], None)
    _il.invalidate_caches()'''


def scene(name, file="play.py"):
    return SCENES[name]["files"][file].rstrip("\n")


SHOW = '''items = {"텀블러": 1, "무선 이어폰": 2}
line = "-" * 20

print(line)
for name, qty in items.items():
    print(name, qty)
%sprint(line)'''

ADD = '''class Cart:
    def __init__(self):
        self.items = {}

    def add(self, name, qty, stock):
        if stock == 0:
            print("품절된 상품입니다.")
%sreturn
        self.items[name] = qty
        print(f"{name} {qty}개를 담았습니다.")

cart = Cart()
cart.add("텀블러", 1, 10)
cart.add("마우스패드", 1, 0)
print(cart.items)'''

# (id, 쪽, 파트, 제목, 코드, 먼저 써 둘 파일)
CELLS = [
    ("w-run", 5, P1, "텀블러 하나를 담으면 결제 금액은 얼마일까요?", '''from product import Product
from cart import Cart

tumbler = Product("텀블러", 15_000, 10)

cart = Cart()
cart.add(tumbler, 1)
cart.show()''', SHOP),
    ("i-show-out", 7, P2, "print(line)이 for 밖에 있으면 줄이 몇 번 출력될까요?", SHOW % "", None),
    ("i-show-in", 7, P2, "print(line)을 4칸 더 들여쓰면 줄이 몇 번 출력될까요?", SHOW % "    ", None),
    ("i-return-out", 8, P2, "return이 if 밖에 있으면 장바구니에 무엇이 담길까요?", ADD % (" " * 8), None),
    ("i-return-in", 8, P2, "return을 if 안에 넣으면 장바구니에 무엇이 담길까요?", ADD % (" " * 12), None),
    ("i-error-in", 10, P2, "def 다음 줄을 들여쓰지 않으면 어떤 오류가 날까요?", '''def is_empty(items):
return len(items) == 0

print(is_empty({}))''', None),
    ("i-error-un", 10, P2, "4칸이어야 할 줄을 2칸으로 적으면 어떤 오류가 날까요?", '''qty = 3
if qty > 1:
    qty = qty - 1
  print("1개를 뺐습니다.")''', None),
    ("u-tuple", 12, P3, "a, b = (1, 2)는 두 값을 두 변수에 나눠 담아요", scene("tuple"), None),
    ("u-pairs", 13, P3, "items()는 키와 값을 한 쌍씩 튜플로 묶어요", scene("pairs"), None),
    ("u-for", 14, P3, "for로 한 쌍씩 꺼내 name과 qty에 나눠 담기", scene("for"), None),
    ("u-long", 15, P3, "pair[0], pair[1]로 꺼내도 결과가 같을까요?", scene("long"), None),
    ("u-two", 16, P3, "cart.items.items()를 for에 넣으면 p와 q에 무엇이 담길까요?", scene("twoitems"), SHOP),
    ("u-sum", 17, P3, "장바구니 합계를 구하는 세 가지 방법", scene("subtotal"), SHOP),
    ("u-error-obj", 18, P3, "키가 Product 객체일 때 .items()를 빠뜨리면 어떻게 될까요?", scene("err-noitems"), SHOP),
    ("u-error-str", 18, P3, "키가 문자열일 때 .items()를 빠뜨리면 어떻게 될까요?", scene("err-str"), None),
    ("m-import", 21, P4, "import product로 모듈 전체를 가져와요", scene("import", "main.py"), SHOP),
    ("m-from", 22, P4, "from product import Product로 하나만 가져와요", scene("from", "main.py"), SHOP),
    ("m-many", 23, P4, "없는 쿠폰 HELLO를 넣으면 할인은 얼마일까요?", scene("from-many", "main.py"), SHOP),
    ("m-as", 24, P4, "as로 모듈에 짧은 별명 정하기", scene("as", "main.py"), SHOP),
    ("m-error-file", 26, P4, "파일 이름을 틀리면 어떤 오류가 날까요?", scene("err-typo", "main.py"), SHOP),
    ("m-error-name", 26, P4, "모듈 안의 이름을 틀리면 어떤 오류가 날까요?", scene("err-name", "main.py"), SHOP),
    ("m-error-dot", 27, P4, "import product만 하고 Product라고 쓰면 어떤 오류가 날까요?", scene("err-noname", "main.py"), SHOP),
    ("n-leak", 28, P5, "cart.py 맨 아래에 테스트 코드를 그냥 두면 무엇이 먼저 출력될까요?", scene("leak", "main.py"), TEST_LEFT),
    ("n-name", 29, P5, "직접 실행한 파일과 import한 모듈의 __name__ 비교하기", '''import product

print("직접 실행한 코드:", __name__)
print("import한 product.py:", product.__name__)''', SHOP),
    ("n-fix", 30, P5, "cart.py의 테스트 코드를 if 안에 넣으면 무엇이 출력될까요?", scene("guarded", "main.py"), SHOP),
    ("n-self", 30, P5, "coupon.py를 직접 실행하면 if 안의 줄도 실행될까요?",
     COUPON + '\n\nif __name__ == "__main__":\n    print(discount("VIP"))', None),
    ("x-shop", 31, P6, "main.py에서 상품과 장바구니를 가져와 주문하기", scene("shop", "main.py"), SHOP),
    ("x-coupon", 32, P6, "coupon.py를 추가해 쿠폰 할인 적용하기", scene("coupon", "main.py"), SHOP),
]


def run(code, files):
    with tempfile.TemporaryDirectory() as d:
        d = os.path.realpath(d)
        for name, text in {**(files or {}), "main.py": code + "\n"}.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"}
        r = subprocess.run([sys.executable, "-B", "main.py"], cwd=d, env=env, capture_output=True, text=True)
    out = r.stdout.splitlines()
    if r.returncode:
        last = r.stderr.strip().splitlines()[-1].replace(d, HOME)
        out.append(re.sub(r"\. Did you mean: .*$", "", last))
    return out, r.returncode != 0


cells = []


def hidden(cid, chain, code):
    cells.append({"id": cid, "chain": chain, "code": code, "expect": [], "hidden": True})


hidden("shop-files", "shop", SETUP % repr(list(SHOP.items())))
for cid, page, part, title, code, files in CELLS:
    chain = "shop" if files is SHOP else cid
    if files is SHOP:
        hidden(cid + "-fresh", chain, "_fresh(globals())")
    elif files:
        hidden(cid + "-files", chain, SETUP % repr(list(files.items())) + "\n\n_fresh(globals())")
    expect, err = run(code, files)
    cell = {"id": cid, "chain": chain, "code": code, "expect": expect}
    if err:
        cell["err"] = True
    cells.append({**cell, "page": page, "title": title, "part": part})

data = {"v": 1, "kind": "python", "source": "tools/practice.py가 칸마다 실제로 실행한 출력", "cells": cells}
with open("practice.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
print(f"practice.json: 보이는 칸 {len(CELLS)}개, 파이썬 {sys.version.split()[0]}")
