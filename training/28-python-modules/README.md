# 파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기

> `product.py`, `cart.py`, `main.py` 세 파일로 장바구니 프로젝트를 만들고, 그 코드에서 자주 막히는 세 가지를 풀어요. 들여쓰기가 어느 상자 소속인지 정하는 규칙, `for p, q in self.items.items()`에 무엇이 담기는지, 파일을 나누고 `import`하는 이유예요. 2강의 꺼내 담기, 4강의 `items()`, 6강의 들여쓰기, 13~15강의 클래스를 그대로 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/28-python-modules/python-modules-slides.html) · [PDF 받기](https://axroadmap.com/decks/28-python-modules/python-modules-slides.pdf) | [파이썬 프로그래밍 16강 · 캡슐화와 property](../27-python-encapsulation) | [Docker와 데이터베이스 1강 · 컨테이너 실행하기](../29-docker-basics) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 상품 틀 `Product`와 장바구니 틀 `Cart`를 두 파일에 나눠 만들고 `uv run`으로 실행해요.
- 줄의 칸 수를 보고 그 줄이 `class`, `def`, `if`, `for` 중 어느 상자 안에 있는지 말해요.
- VS Code에서 `Tab`과 `Shift+Tab`으로 여러 줄의 칸을 한꺼번에 맞춰요.
- `a, b = (1, 2)`에서 출발해 `for p, q in cart.items.items():`에 무엇이 담기는지 설명해요.
- `cart.items`(Cart 안의 칸)와 `.items()`(딕셔너리 메서드)를 구별해요.
- 파일을 나누는 이유 세 가지(찾기, 같이 쓰기, 나눠 일하기)를 말해요.
- `import 모듈`, `from 모듈 import 이름`, `from 모듈 import 이름1, 이름2`, `import 모듈 as 별명`을 골라 써요.
- 테스트 코드를 `if __name__ == "__main__":` 안에 넣어서 import할 때 실행되지 않게 해요.

## 시작하기 전에

| 할 일 | 챕터 |
| --- | :---: |
| `a, b, c = 튜플`로 꺼내 담기 | 2강 |
| 딕셔너리 `items()`, `for k, v in d.items():`, `get()` | 4강 |
| `if`와 4칸 들여쓰기, 한 줄 `if else` | 6강 |
| `def`, `return` | 8강 |
| `class`, `__init__`, 메서드, `__str__` | 13, 14강 |
| 클래스 변수 | 15강 |

`shopping-cart` 폴더는 오늘 새로 만들어요. 아래 [실습](#실습) 1~5번을 먼저 하면 슬라이드에 나오는 `product.py`와 `cart.py`가 내 폴더에도 생겨요. 치다가 막히면 완성한 [product.py](./examples/shopping-cart/product.py), [cart.py](./examples/shopping-cart/cart.py)를 받아서 견줘 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `shopping-cart` 폴더 준비 |
| 1. 왜 필요한가 | 4–5 | `cart.py`에서 자주 막히는 세 곳, 세 가지가 프로젝트 어디에 있는지 |
| 2. 들여쓰기는 상자 | 6–11 | 상자 안의 상자, `print(line)`이 `for` 안과 밖일 때, `if` 밖으로 나온 `return`, 한 줄 `if`, `IndentationError` 두 가지, `Tab`과 `Shift+Tab` |
| 3. `for p, q in items()` | 12–18 | `a, b = (1, 2)`, `items()`가 주는 튜플 쌍, `for`로 한 쌍씩, `pair[0]` 긴 방법, `cart.items.items()`, 합계 세 가지, `.items()`를 빠뜨린 오류 |
| 4. 모듈과 `import` | 19–27 | 파일을 나누는 이유, 파일 하나가 모듈 하나, `import`, `from`, 여러 개 꺼내기, `as`, 다섯 가지 비교표, `ModuleNotFoundError`, `ImportError`, `NameError` |
| 5. `if __name__ == "__main__"` | 28–30 | import했더니 섞여 나오는 테스트 출력, `__name__` 값, 고치기 |
| 6. 실습 | 31–32 | `main.py`에서 주문하기, `coupon.py` 모듈 더하기 |
| 정리 | 33–34 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 들여쓰기는 상자

콜론(`:`)으로 끝난 줄 다음은 4칸 더 들어가서 그 상자 안이 돼요. 같은 칸에서 시작하는 줄은 같은 상자이고, 왼쪽으로 나오면 그 상자가 끝나요.

실습 3번의 `add`에서 `def`는 4칸이라 `Cart` 안이고, `if`는 8칸이라 `add` 안이에요. `return`은 12칸이라 `if` 안이고, 품절일 때만 실행돼요. `return`을 8칸으로 꺼내면 `if` 밖이라 언제나 실행돼서, 아무것도 담기지 않아요.

### `for p, q in 딕셔너리.items()`

| 코드 | 담기는 것 |
| --- | --- |
| `a, b = (1, 2)` | `a`에 1, `b`에 2 |
| `cart_items.items()` | `("텀블러", 1)`, `("무선 이어폰", 2)` 같은 튜플 쌍 |
| `for name, qty in cart_items.items():` | 바퀴마다 한 쌍을 `name`, `qty`에 나눠 담아요 |
| `for p, q in self.items.items():` | `p`에 `Product` 객체, `q`에 수량 |

앞의 `self.items`는 `__init__`에서 만든 칸 이름이고, 뒤의 `.items()`는 딕셔너리 메서드예요. 12~18쪽의 `play.py`는 `shopping-cart` 폴더에 새 파일로 만들고 `uv run play.py`로 실행해요. 실습 5번까지 한 `cart.py`는 `uv run cart.py`를 치면 영수증이 세 장 나와요. 7, 8, 29쪽은 마지막 장을 화면과 견줘요. 실습 7번을 하기 전이면 16~18쪽과 29쪽의 `uv run main.py`에서도 테스트 영수증이 먼저 찍혀요.

### 파일을 나누는 이유와 import 모양

상품을 고칠 때 `product.py`만 열면 돼서 찾기 쉬워요. `Product` 하나를 `cart.py`와 `main.py`가 복사 없이 같이 써요. 여럿이 일할 때 다른 파일을 맡으면 같은 줄을 동시에 고칠 일이 줄어요. 나눈 파일은 `import`로 이어요.

| 모양 | 쓰는 법 | 고르는 때 |
| --- | --- | --- |
| `import product` | `product.Product(...)` | 어느 모듈 것인지 보이게 |
| `from product import Product` | `Product(...)` | 하나를 여러 번 쓸 때 |
| `from coupon import COUPONS, discount` | `discount("VIP")` | 몇 개만 골라 쓸 때 |
| `import coupon as cp` | `cp.discount("VIP")` | 모듈 이름이 길 때 |
| `from coupon import *` | 쓰지 않아요 | 무엇이 왔는지 안 보여요 |

모듈 이름은 파일 이름에서 `.py`를 뺀 부분이에요. 파일 이름은 영문 소문자와 밑줄로 지어요(`shop_cart.py`).

## 실습

5번까지 장바구니를 만들고, 6번부터 파일을 나눠 쓰는 법을 연습해요.

### 1. 프로젝트 만들기

`hello-uv` 안이 아니라 홈 폴더에서 시작해요.

```bash
cd ~
uv init --no-package shopping-cart
cd shopping-cart
uv run main.py
```

`Hello from shopping-cart!`가 나오면 VS Code에서 File > Open Folder로 `shopping-cart` 폴더를 열어요. 이제부터 명령은 이 폴더의 터미널에서 쳐요.

### 2. 상품 틀 만들기

`product.py`를 새로 만들어요. 상품 번호는 15강의 클래스 변수로 하나씩 늘려요. `15_000`은 15000과 같은 숫자이고, 읽기 쉽게 끊어 적은 거예요.

```python
class Product:
    next_id = 1

    def __init__(self, name, price, stock):
        self.id = Product.next_id
        Product.next_id += 1
        self.name = name
        self.price = price
        self.stock = stock

    def is_sold_out(self):
        return self.stock == 0

    def __str__(self):
        stock_text = "품절" if self.is_sold_out() else f"재고 {self.stock}개"
        return f"{self.id}: {self.name:<10} {self.price:>8,} {stock_text}"
```

`main.py`에 있던 내용을 지우고 이렇게 적어요.

```python
from product import Product

print(Product("텀블러", 15_000, 10))
print(Product("마우스패드", 9_000, 0))
```

`uv run main.py`를 치면 두 상품이 번호와 함께 나와요.

```
1: 텀블러          15,000 재고 10개
2: 마우스패드         9,000 품절
```

### 3. 장바구니에 담기

`cart.py`를 새로 만들어요. 장바구니 `self.items`는 딕셔너리예요. 키는 상품 객체, 값은 담은 수량이에요.

```python
from product import Product


class Cart:
    def __init__(self):
        self.items = {}

    def add(self, product, qty):
        if product.is_sold_out():
            print("품절된 상품입니다.")
            return

        in_cart_qty = self.items.get(product, 0)
        extra_qty = product.stock - in_cart_qty
        if qty > extra_qty:
            print(f"재고가 부족합니다. (담을 수 있는 수량:{extra_qty}개)")
            return

        self.items[product] = self.items.get(product, 0) + qty
        print(f"{product.name} {qty}개를 담았습니다.")
```

`main.py`를 이렇게 바꿔요. 재고가 10개인 텀블러를 2개, 9개 차례로 담아요. 무엇이 찍힐지 먼저 예상하고 `uv run main.py`를 쳐요.

```python
from product import Product
from cart import Cart

tumbler = Product("텀블러", 15_000, 10)
pad = Product("마우스패드", 9_000, 0)

cart = Cart()
cart.add(tumbler, 2)
cart.add(tumbler, 9)
cart.add(pad, 1)
```

```
텀블러 2개를 담았습니다.
재고가 부족합니다. (담을 수 있는 수량:8개)
품절된 상품입니다.
```

### 4. 합계와 영수증

`cart.py` 맨 아래에 이어서 적어요. 모두 `Cart`의 메서드라서 `def`를 `add`의 `def`와 같은 4칸에 맞춰요. `sum()` 안은 12강의 컴프리헨션에서 대괄호를 뺀 모양이고 결과는 같아요.

```python
    def is_empty(self):
        return len(self.items) == 0

    def subtotal(self):
        return sum(p.price * q for p, q in self.items.items())

    def shipping(self):
        if self.is_empty(): return 0
        return 0 if self.subtotal() >= 30_000 else 3_000

    def total(self):
        return self.subtotal() + self.shipping()

    def show(self):
        line = "-" * 40
        print(line)
        if self.is_empty():
            print("장바구니 비어있습니다.")
        for p, q in self.items.items():
            print(f"{p.name:<10} x {q:<3} = {p.price * q:>12,}원")
        print(line)
        print(f"{'상품 합계':<10} {self.subtotal():>15,}원")
        print(f"{'배송비':<10} {self.shipping():>15,}원")
        print(f"{'결제 금액':<10} {self.total():>15,}원")
        print(line)
```

`main.py` 맨 아래에 `cart.show()`를 더하고 `uv run main.py`를 치면, 앞의 세 줄 뒤에 영수증이 나와요.

```
----------------------------------------
텀블러        x 2   =       30,000원
----------------------------------------
상품 합계               30,000원
배송비                      0원
결제 금액               30,000원
----------------------------------------
```

첫 `cart.add(tumbler, 2)`의 2를 1로 바꾸면 영수증의 수량은 몇일까요? 먼저 예상하고 실행해 봐요. 1개만 담으면 9개를 더 담을 수 있어서 이번에는 10이 나와요. 확인했으면 다시 2로 되돌려요.

### 5. 결제, 빼기, 테스트 코드

`cart.py` 맨 아래에 결제를 이어 적어요. 영수증을 찍고, 담은 수량만큼 재고를 줄이고, `clear()`로 장바구니를 비워요.

```python
    def checkout(self):
        if self.is_empty(): return

        self.show()
        for p, q in self.items.items():
            p.stock -= q
        self.items.clear()
        print("결제가 완료되었습니다. 감사합니다!")
```

`main.py`의 `cart.show()`를 `cart.checkout()`으로 바꾸고 그 아래에 `print(tumbler)`를 적어요. 다시 실행하면 영수증 아래에 결제 안내가 나오고, 마지막 줄의 텀블러 재고가 10개에서 8개로 줄어요.

빼기 `remove(self, product, qty)`는 직접 만들어 봐요. 장바구니에 없는 상품이면 안내만 찍고 끝내요. 담은 수량보다 적게 빼면 수량만 줄이고, 그 밖에는 `del self.items[product]`로 상품을 통째로 빼요. 다 만들면 [완성한 cart.py](./examples/shopping-cart/cart.py)의 26~40번 줄과 견줘요.

끝으로 `cart.py` 맨 아래에 테스트 코드를 붙여요. 이번에는 `Cart` 밖이라 맨 왼쪽에서 시작해요.

```python
tumbler = Product("텀블러", 15_000, 10)
earphone = Product("무선 이어폰", 89_000, 3)

cart = Cart()
cart.show()
cart.add(tumbler, 1)
cart.show()
cart.add(earphone, 2)
cart.show()
```

`uv run cart.py`를 치면 영수증이 세 장 찍혀요. 텀블러 1개만 담은 둘째 영수증에는 합계가 3만 원보다 적어서 배송비 3,000원이 붙어요.

슬라이드는 `cart.py` 51번 줄처럼 줄 번호로 코드를 가리켜요. 주석까지 적힌 완성 파일의 번호라서, 맞춰 보려면 내 파일의 내용을 완성 파일의 내용으로 바꿔요.

### 6. import하면 테스트 코드가 같이 실행돼요

`main.py`를 이렇게 바꾸고 `uv run main.py`를 쳐요. 몇 줄이 나올까요?

```python
from cart import Cart

print("main.py 시작")
cart = Cart()
```

`cart.py`의 테스트 출력이 먼저 줄줄이 나오고, `main.py 시작`은 맨 끝에 나와요.

### 7. 테스트 코드를 `if __name__ == "__main__":` 안에 넣기

`cart.py`에서 테스트 코드 바로 위에 `if __name__ == "__main__":`을 적어요. 그 아래 테스트 코드를 모두 고르고 `Tab`을 한 번 누르면 4칸씩 들어가요. 앞부분은 이런 모양이에요.

```python
if __name__ == "__main__":
    tumbler = Product("텀블러", 15_000, 10)
    earphone = Product("무선 이어폰", 89_000, 3)
```

이제 `uv run main.py`를 치면 `main.py 시작` 한 줄만 나와요. `uv run cart.py`로 직접 실행하면 테스트는 그대로 돌아요.

### 8. 쿠폰 모듈 더하기

`coupon.py`를 새로 만들어요.

```python
COUPONS = {"WELCOME": 3_000, "VIP": 5_000}


def discount(code):
    return COUPONS.get(code, 0)
```

`main.py`를 이렇게 바꾸고 `uv run main.py`를 쳐요.

```python
from product import Product
from cart import Cart
from coupon import COUPONS, discount

for code, amount in COUPONS.items():
    print(f"{code:<8} {amount:>6,}원 할인")

tumbler = Product("텀블러", 15_000, 10)
cart = Cart()
cart.add(tumbler, 3)

pay = cart.total() - discount("VIP")
print(f"결제할 금액: {pay:,}원")
```

```
WELCOME   3,000원 할인
VIP       5,000원 할인
텀블러 3개를 담았습니다.
결제할 금액: 40,000원
```

쿠폰을 하나 더 넣고 `discount`에 그 코드를 넘겨 보세요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `Tab` / `Shift+Tab` | 고른 줄을 4칸 안으로, 밖으로 (VS Code). 한 줄이면 줄 번호를 눌러 줄 전체를 골라요 |
| `a, b = (1, 2)` | 튜플을 두 칸에 나눠 담기 |
| `for p, q in d.items():` | 키와 값을 한 쌍씩 꺼내기 |
| `import product` | 모듈을 통째로 불러와서 `product.Product`로 쓰기 |
| `from product import Product` | 이름 하나를 꺼내 와서 `Product`로 바로 쓰기 |
| `from coupon import COUPONS, discount` | 쉼표로 여러 개 꺼내기 |
| `import coupon as cp` | 모듈에 별명 붙이기 |
| `if __name__ == "__main__":` | 직접 실행할 때만 아래 코드 실행 |
| `uv run 파일.py` | 프로젝트 폴더에서 파일 실행 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `IndentationError: expected an indented block after function definition on line 42` | 콜론 다음 줄이 안으로 안 들어갔어요 | 그 줄 앞에 4칸 더 넣어요 |
| `IndentationError: unindent does not match any outer indentation level` | 위 줄들과 칸 수가 안 맞아요 | `Tab`, `Shift+Tab`으로 위 줄과 같은 칸에 맞춰요 |
| 오류는 없는데 줄(`-----`)이 상품마다 찍혀요 | `print(line)`이 `for` 상자 안에 들어갔어요 | `for`와 같은 칸으로 꺼내요 |
| `TypeError: cannot unpack non-iterable Product object` | 딕셔너리를 `.items()` 없이 돌아서 키 하나만 나왔어요 | `for p, q in cart.items.items():` |
| `ValueError: too many values to unpack (expected 2)` | 글자 키를 `.items()` 없이 돌아서 글자로 쪼개졌어요 | `.items()`를 붙여요 |
| `ModuleNotFoundError: No module named 'prodcut'` | 파일 이름 오타이거나, 모듈 파일이 실행한 파일과 다른 폴더에 있어요 | 파일 이름을 확인하고 두 파일을 같은 폴더에 둬요 |
| ``error: Failed to spawn: `main.py` `` | 그 파일이 없는 폴더에서 쳤어요 | `cd ~/shopping-cart`로 옮겨서 다시 쳐요 |
| `ImportError: cannot import name 'product' from 'product'` | 모듈 안에 그 이름이 없어요. 대소문자가 달라요 | `Did you mean`에 나온 이름(`Product`)으로 고쳐요 |
| `NameError: name 'Product' is not defined. Did you mean: 'product'?` | `import product`만 하고 `Product`라고 썼어요 | `product.Product(...)`로 쓰거나 `from product import Product`로 바꿔요 |
| import했더니 테스트 출력이 먼저 나와요 | 테스트 코드가 `if __name__ == "__main__":` 밖에 있어요 | 테스트 코드를 그 안에 4칸 들여 넣어요 |

오류에 적힌 경로(`/home/kim/shopping-cart`)는 실습 폴더라서 내 화면에서는 다르게 보여요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

슬라이드에 나오는 코드의 원본은 `examples/shopping-cart/`의 `product.py`와 `cart.py`예요. `tools/scenes.py`에 장마다 보여 줄 파일과 명령이 있고, `gen.py`와 `demo.sh`가 이 파일을 같이 읽어요. `demo.sh`는 uv 프로젝트를 만들고 `run_scenes.py`로 모든 장면을 실제로 실행해서 `tools/out.json`에 저장해요. `gen.py`는 `slides/`의 모든 장과 `deck.json`을 만들어요.

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh
python3 tools/gen.py slides
python3 tools/practice.py
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-modules-slides.html
node ../tools/export.js slides python-modules-slides.pdf
```

출력은 `tools/demo.sh`가 `/home/kim/shopping-cart`에 uv 프로젝트(Python 3.14.6)를 만들고 `tools/scenes.py`의 장면마다 실제로 실행한 결과예요. 슬라이드의 코드와 실행한 코드는 `scenes.py` 한 곳에서 나와서 서로 어긋나지 않아요. 2파트부터는 테스트 코드를 `if __name__ == "__main__":` 안에 넣은 `cart.py`를 써요. 5파트에서 그 이유를 보여 줘요.

장마다 강조는 `tools/HIGHLIGHT.md`에서 골랐어요. 표지는 제목이 크게 들어오고 코드 칸에 빛이 지나가요. 4쪽은 질문 세 개를 펜 상자로 두르고 지난 질문이 흐려져요. 6쪽은 들여쓰기 상자가 바깥부터 차례로 켜져요. 8쪽은 실행 막대가 줄을 따라 내려가요. 9, 15쪽은 코드가 그 자리에서 바뀌어요(코드 모핑). 11쪽은 키캡이 눌려요. 12, 22쪽은 값이 제자리로 날아와요. 14쪽은 바퀴마다 name, qty 값이 바뀌어요. 16, 23, 24, 32쪽은 코드와 그림을 같은 색으로 짝지어요. 17, 31쪽은 코드 줄과 출력 줄을 같은 색 띠로 짝지어요. 19, 20쪽 화살표는 왼쪽부터 그려져요. 25쪽 표는 한 줄씩 스포트라이트로 비춰요. 28쪽 터미널은 한 번 흔들리고 아래로 밀려 올라가요. 29쪽은 터미널 하나를 확대해요.

범위: 들여쓰기 상자 읽기, `Tab`과 `Shift+Tab`, `items()`와 꺼내 담기, 모듈과 `import`, `from ... import`, 쉼표로 여러 개, `as`, `if __name__ == "__main__":`을 다뤄요. 패키지(폴더와 `__init__.py`), 상대 import, `sys.path`, 제너레이터 문법은 다루지 않아요. 수업 코드의 `sum(p.price * q for p, q in ...)`은 대괄호를 넣은 리스트 컴프리헨션과 결과가 같다고만 보여 줘요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 16강 · 캡슐화와 property](../27-python-encapsulation) · [커리큘럼](../README.md) · [다음: Docker와 데이터베이스 1강 · 컨테이너 실행하기 →](../29-docker-basics)

<!-- /curriculum:nav -->
