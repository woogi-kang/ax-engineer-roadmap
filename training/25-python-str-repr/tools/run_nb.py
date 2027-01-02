"""Runs the notebook cells shown in the deck with the project's own kernel and prints each output.
Used by tools/demo.sh. Each run() is one fresh kernel, like opening the notebook and pressing Run All.
Error lines keep only the last line of the traceback."""
import re

import nbclient
import nbformat


def run(cells, timeout=None):
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_code_cell(c) for c in cells]
    kw = dict(timeout=timeout, interrupt_on_timeout=True) if timeout else {}
    nbclient.NotebookClient(nb, kernel_name="python3", allow_errors=True, **kw).execute()
    for c in nb.cells:
        print(f"--- [{c.execution_count}] {c.source!r}")
        for o in c.outputs:
            if o.output_type == "error":
                last = re.sub(r"\x1b\[[0-9;]*m", "", "\n".join(o.traceback)).strip().splitlines()[-1]
                print(last)   # last traceback line, with hints like "Did you mean"
            else:
                t = o.get("text") or o.get("data", {}).get("text/plain")
                lines = t.splitlines()
                if len(lines) > 12:
                    t = "\n".join(lines[:5]) + f"\n... ({len(lines)} lines)"
                print(t)




B = '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price
'''
STR = '''
    def __str__(self):
        return f"{self.name} {self.price:,}원"
'''
REPR = '''
    def __repr__(self):
        return f"Product('{self.name}', {self.price})"
'''
AB = '''
a = Product("연필", 1000)
b = Product("지우개", 1200)'''

print("=== 1. 왜 필요한가")
run(['''print(3)
print("연필")
print([1, 2])''',
     B + AB + '''
print(a)
print([a, b])''',
     '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return "상품이에요"

a = Product("연필", 1000)
print(a)'''])

print("=== 2. __str__")
run([B + STR + AB + '''
print(a)
print(b)''',
     '''print(str(a))
print(f"주문: {a}")
print("오늘의 상품:", b)''',
     '''msg = "출고할 상품: " + str(a)
print(msg)
print(len(str(a)))'''])

print("=== 3. __repr__")
run([B + STR + AB + '''
a''',
     '''print([a, b])''',
     '''"연필"''',
     '''print("연필")
print(["연필", "지우개"])
print(str("연필"))
print(repr("연필"))''',
     B + STR + REPR + AB + '''
a''',
     '''print(a)
print([a, b])''',
     B + REPR + AB + '''
print(a)
print([a, b])''',
     '''print(len([1, 2, 3]))
print([1, 2, 3].__len__())
print(3 + 4)
print((3).__add__(4))'''])

print("=== 4. 상품 여러 개 다루기")
run([B + STR + REPR + '''
products = [Product("연필", 1000), Product("지우개", 1200), Product("자", 1500)]
for p in products:
    print(p)''',
     '''print([p.name for p in products])
print(sum([p.price for p in products]))
print([p for p in products if p.price >= 1200])''',
     '''print(sorted(products, key=lambda p: p.price, reverse=True))
print(max(products, key=lambda p: p.price))''',
     '''print(sorted(products))''',
     '''class Inventory:
    def __init__(self, name, stock):
        self.name = name
        self.stock = stock
        self.sold = 0

    def sell(self, qty):
        self.stock = self.stock - qty
        self.sold = self.sold + qty

    def __str__(self):
        return f"{self.name}: 남은 {self.stock}개, 판매 {self.sold}개"

s = Inventory("연필", 10)
print(s)
s.sell(3)
print(s)''',
     '''class Inventory:
    def __init__(self, name, stock):
        self.name = name
        self.stock = stock
        self.sold = 0

    def sell(self, qty):
        if qty > self.stock:
            return "재고가 모자라요"
        self.stock = self.stock - qty
        self.sold = self.sold + qty
        return "판매 완료"

s = Inventory("연필", 5)
print(s.sell(3))
print(s.sell(4))
print(s.stock, s.sold)'''])

print("=== 5. 오류와 함정")
run([B + '''
    def __str__(self):
        print(self.name, self.price, "원")
''' + AB + '''
print(a)''',
     B + '''
    def __str__(self):
        return self.price
''' + AB + '''
print(a)''',
     B + '''
    def _str_(self):
        return f"{self.name} {self.price:,}원"
''' + AB + '''
print(a)''',
     B + STR + AB + '''
print("주문: " + a)'''])

print("=== 6. 실습")
run(['''class Inventory:
    def __init__(self, name, price, stock):
        self.name = name
        self.price = price
        self.stock = stock
        self.sold = 0

    def sell(self, qty):
        if qty > self.stock:
            return f"{self.name} 재고가 모자라요"
        self.stock = self.stock - qty
        self.sold = self.sold + qty
        return f"{self.name} {qty}개 판매"

    def __str__(self):
        return f"{self.name}: 판매 {self.sold}개, 매출 {self.sold * self.price:,}원"''',
     '''pencil = Inventory("연필", 1000, 20)
eraser = Inventory("지우개", 1200, 10)
print(pencil.sell(5))
print(eraser.sell(12))
print(eraser.sell(4))
print(pencil)
print(eraser)''',
     '''class Notebook:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name:<7}{self.price:>6,}원"

    def __repr__(self):
        return f"Notebook('{self.name}', {self.price})"

products = [Notebook("lined", 5000), Notebook("grid", 4000), Notebook("plain", 4500)]
for n in sorted(products, key=lambda n: n.price):
    print(n)
print([n for n in products if n.price < 5000])'''])
