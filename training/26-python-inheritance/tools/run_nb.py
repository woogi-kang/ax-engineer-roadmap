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



A = '''class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name}가 밥을 먹어요")

    def speak(self):
        print(f"{self.name}가 소리를 내요")
'''

print("=== 1. 왜 필요한가")
run(['''class Dog:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name}가 밥을 먹어요")

    def speak(self):
        print(f"{self.name}가 멍멍 짖어요")

d = Dog("초코")
d.speak()''',
     '''class Cat:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name}가 밥을 먹어요")

    def speak(self):
        print(f"{self.name}가 야옹 울어요")

c = Cat("나비")
c.speak()'''])

print("=== 2. 클래스 변수")
run(['''class Product:
    shop = "우리 문구 1호점"

    def __init__(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a.shop)
print(b.shop)
print(Product.shop)''',
     '''Product.shop = "우리 문구 2호점"
print(a.shop)
print(b.shop)''',
     '''class Product:
    count = 0

    def __init__(self, name, price):
        self.name = name
        self.price = price
        Product.count = Product.count + 1

a = Product("연필", 1000)
b = Product("지우개", 1200)
c = Product("자", 1500)
print(Product.count)'''])

print("=== 3. 상속")
run([A,
     '''class Dog(Animal):
    pass

d = Dog("초코")
d.eat()
d.speak()''',
     '''class Dog(Animal):
    def fetch(self):
        print(f"{self.name}가 공을 물어 와요")

a = Animal("하마")
d = Dog("초코")
d.eat()
d.fetch()''',
     '''a.fetch()''',
     '''class Dog(Animal):
    def speak(self):
        print(f"{self.name}가 멍멍 짖어요")

d = Dog("초코")
d.speak()''',
     '''class Cat(Animal):
    def speak(self):
        print(f"{self.name}가 야옹 울어요")

c = Cat("나비")
c.speak()''',
     '''a.speak()''',
     '''class Dog(Animal):
    def eat(self):
        super().eat()
        print(f"{self.name}가 꼬리를 흔들어요")

d = Dog("초코")
d.eat()''',
     '''class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed

    def speak(self):
        print(f"{self.name}가 멍멍 짖어요")

d = Dog("초코", "푸들")
print(d.name, d.breed)
d.speak()''',
     '''animals = [Dog("초코", "푸들"), Cat("나비"), Animal("하마")]
for x in animals:
    x.speak()''',
     '''print(isinstance(d, Dog))
print(isinstance(d, Animal))
print(isinstance(a, Dog))'''])

print("=== 5. 오류와 함정 (4파트 비교는 셀 없음)")
run([A + '''
class Dog(Animal):
    def __init__(self, name, breed):
        self.breed = breed

d = Dog("초코", "푸들")
d.eat()''',
     '''class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(self, name)
        self.breed = breed

d = Dog("초코", "푸들")''',
     '''class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed

d = Dog("초코")''',
     '''class Product:
    shop = "우리 문구 1호점"

    def __init__(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)
b = Product("지우개", 1200)
a.shop = "다른 가게"
print(a.shop)
print(b.shop)
print(Product.shop)''',
     '''class Product:
    count = 0

    def __init__(self, name, price):
        self.name = name
        self.price = price
        self.count = self.count + 1

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a.count, b.count)
print(Product.count)''',
     '''class Dog(Anmal):
    pass'''])

print("=== 6. 실습")
run(['''class Member:
    shop = "우리 문구"
    goal = 10

    def __init__(self, name):
        self.name = name
        self.points = 0

    def add(self):
        self.points = self.points + 1

    def __str__(self):
        left = Member.goal - self.points
        return f"[{Member.shop}] {self.name}: 적립 {self.points}점, {left}점 남음"

class VipMember(Member):
    def add(self):
        self.points = self.points + 2''',
     '''kim = Member("kim")
lee = VipMember("lee")
kim.add()
kim.add()
lee.add()
lee.add()
print(kim)
print(lee)''',
     '''class Product:
    count = 0

    def __init__(self, name, price):
        self.name = name
        self.price = price
        Product.count = Product.count + 1

    def __str__(self):
        return f"{self.name} {self.price:,}원"

class BundleProduct(Product):
    def __init__(self, name, price, qty):
        super().__init__(name, price)
        self.qty = qty

    def __str__(self):
        return f"묶음 {self.name} {self.qty}개 {self.price * self.qty:,}원"''',
     '''products = [Product("연필", 1000), BundleProduct("연필", 300, 5),
            Product("지우개", 1200), BundleProduct("지우개", 400, 5)]
for product in products:
    print(product)
print("만든 상품:", Product.count)
print([product.name for product in products if isinstance(product, BundleProduct)])'''])

print("=== 눌러 보기 (메서드 찾기 장의 출력)")
run(['''class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name}가 밥을 먹어요")

    def speak(self):
        print(f"{self.name}가 소리를 내요")

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed

    def speak(self):
        print(f"{self.name}가 멍멍 짖어요")

    def fetch(self):
        print(f"{self.name}가 공을 물어 와요")

a = Animal("하마")
d = Dog("초코", "푸들")''',
     '''a.speak()''',
     '''d.speak()''',
     '''a.eat()''',
     '''d.eat()''',
     '''a.fetch()''',
     '''d.fetch()''',
     '''print(a.breed)''',
     '''print(d.breed)''',
     '''print(a.name)''',
     '''print(d.name)'''])
