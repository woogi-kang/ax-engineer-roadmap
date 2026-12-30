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




print("=== 1. 왜 필요한가")
run(['''p1 = {"name": "연필", "price": 1000}
p2 = {"name": "지우개", "price": 1200}

def intro(product):
    print(product["name"], product["price"], "원")

intro(p1)
intro(p2)''',
     '''p3 = {"nmae": "자", "price": 1500}
intro(p3)''',
     '''print(type(3))
print(type("연필"))
print(type([1, 2]))''',
     '''xs = [1, 2]
xs.append(3)
print(xs)
print("Pat".lower())'''])

print("=== 2. 가장 작은 클래스")
run(['''class Product:
    pass

a = Product()
b = Product()
print(type(a))''',
     '''a.name = "연필"
a.price = 1000
b.name = "지우개"
b.price = 1200
print(a.name, a.price)
print(b.name, b.price)''',
     '''c = Product()
c.name = "자"
print(c.price)'''])

print("=== 3. self와 __init__")
run(['''class Product:
    pass

def setup(product, name, price):
    product.name = name
    product.price = price

a = Product()
setup(a, "연필", 1000)
print(a.name, a.price)''',
     '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)
print(a.name, a.price)''',
     '''class Product:
    def __init__(self, name, price):
        print("상품 만드는 중:", name)
        self.name = name
        self.price = price

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a.name, b.name)''',
     '''class Product:
    def __init__(self, name, price):
        name = name
        price = price

a = Product("연필", 1000)
print(a.name)''',
     '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price
        self.sold_out = False

a = Product("연필", 1000)
print(a.name, a.price, a.sold_out)'''])

print("=== 4. 메서드")
run(['''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def intro(self):
        print(self.name, self.price, "원")

a = Product("연필", 1000)
b = Product("지우개", 1200)
a.intro()
b.intro()''',
     '''Product.intro(a)
Product.intro(b)''',
     '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def discount(self, won):
        self.price = self.price - won

    def total(self, qty):
        return self.price * qty

a = Product("연필", 1000)
b = Product("지우개", 1200)
a.discount(200)
print(a.price, b.price)
print(a.total(3))'''])

print("=== 5. 오류와 함정")
run(['''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def intro():
        print("상품")

a = Product("연필")''',
     '''a = Product("연필", 1000)
a.intro()''',
     '''class Product:
    def _init_(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)''',
     '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)
print(a)''',
     '''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def intro(self):
        print(price, "원")

a = Product("연필", 1000)
a.intro()''',
     '''a = Product
a.intro()''',
     '''a = Product("연필", 1000)
print(a.nmae)'''])

print("=== 6. 실습")
run(['''class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def intro(self):
        print(self.name, self.price, "원")

order = [Product("연필", 1000), Product("지우개", 1200), Product("연필", 1000)]
for p in order:
    p.intro()
total = sum([p.price for p in order])
print("합계", total, "원")''',
     '''class Notebook:
    def __init__(self, name, price, size="A5"):
        self.name = name
        self.price = price
        self.size = size

    def label(self):
        return f"{self.name}({self.size}) {self.price:,}원"

n1 = Notebook("lined", 5000)
n2 = Notebook("grid", 4000, "A4")
print(n1.label())
print(n2.label())''',
     '''class Member:
    def __init__(self, name):
        self.name = name
        self.points = 0

    def add(self):
        self.points = self.points + 1

kim = Member("kim")
lee = Member("lee")
kim.add()
kim.add()
kim.add()
lee.add()
print(kim.name, kim.points)
print(lee.name, lee.points)'''])
