# 파이썬 프로그래밍 17강 · 미니 프로젝트: 장바구니 만들기

> 코드가 파일 하나에 모두 있으면 맡은 기능이 달라도 같은 줄을 고치다가 충돌이 나기 쉬워요. 이번 강의에서는 장바구니 프로젝트를 `product.py`, `cart.py`, `main.py`로 나누고 `import`로 연결해요. 들여쓰기로 블록을 읽는 방법과 `for p, q in self.items.items()`로 상품과 수량을 꺼내는 방법도 함께 익혀요. 2강의 튜플, 4강의 딕셔너리, 6강의 `if`, 13~15강의 클래스를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/28-python-modules/python-modules-slides.html) · [PDF 받기](https://axroadmap.com/decks/28-python-modules/python-modules-slides.pdf) | [파이썬 프로그래밍 16강 · 캡슐화와 property](../27-python-encapsulation) | [파이썬 프로그래밍 18강 · 파이썬 명령줄 도구](../175-python-cli) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 상품 클래스 `Product`와 장바구니 클래스 `Cart`를 두 파일에 나눠 만들고 `uv run`으로 실행해요.
- 들여쓰기를 보고 그 줄이 `class`, `def`, `if`, `for` 중 어느 블록에 속하는지 알아요.
- VS Code에서 `Tab`과 `Shift+Tab`으로 여러 줄의 들여쓰기를 한꺼번에 맞춰요.
- `cart.items`(`Cart`의 속성)와 `.items()`(딕셔너리 메서드)를 구별하고, `for p, q in cart.items.items():`에서 `p`와 `q`에 무엇이 담기는지 설명해요.
- 어떤 코드를 다른 파일로 나누는지, 왜 나누는지 설명해요.
- `import 모듈`, `from 모듈 import 이름`, `from 모듈 import 이름1, 이름2`, `import 모듈 as 별명`을 골라 써요.
- 테스트 코드를 `if __name__ == "__main__":` 안에 넣어, import할 때는 실행되지 않게 해요.

## 시작하기 전에

2강의 튜플 꺼내 담기, 4강의 딕셔너리(`items()`, `get()`), 6강의 `if`와 들여쓰기, 한 줄 `if else`, 8강의 `def`와 `return`, 13~15강의 클래스와 클래스 변수가 다시 나와요. 기억나지 않는 내용이 있으면 그 강의를 먼저 훑어보세요.

`shopping-cart` 폴더는 오늘 새로 만들어요. 아래 [실습](#실습) 1~5번을 먼저 하면 슬라이드에 나오는 `product.py`와 `cart.py`가 내 폴더에도 생겨요. 작성하다가 막히면 완성한 [product.py](./examples/shopping-cart/product.py), [cart.py](./examples/shopping-cart/cart.py)와 비교해 보세요. 12~18쪽의 `play.py`는 `shopping-cart` 폴더에 새로 만들고 `uv run play.py`로 실행해요.

내 화면의 출력이 슬라이드보다 길 때도 있어요. `uv run cart.py`는 주문 내역을 세 번 출력하니, 7, 8, 30쪽에서는 마지막 것만 비교하세요. 실습 7번을 하기 전에는 16~18쪽의 `play.py`와 29쪽의 `main.py`를 실행해도 테스트 주문 내역이 먼저 나와요. 오류에 나오는 폴더 경로(`/home/kim/shopping-cart`)도 내 화면과 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `shopping-cart` 폴더 준비 |
| 1. 왜 필요한가 | 4–5 | `cart.py`에서 자주 막히는 세 곳, 들여쓰기와 `items()`, `import`를 쓰는 파일 |
| 2. 들여쓰기와 블록 | 6–11 | 블록 안의 블록, `print(line)`이 `for` 안과 밖일 때, `if` 밖으로 나온 `return`, 한 줄 `if`, `IndentationError` 두 가지, `Tab`과 `Shift+Tab` |
| 3. `for p, q in items()` | 12–18 | `a, b = (1, 2)`, `items()`가 묶어 주는 튜플, `for`로 한 쌍씩 꺼내기, `pair[0]`으로 꺼내기, `cart.items.items()`, 합계 세 가지, `.items()`를 빠뜨린 오류 |
| 4. 모듈과 `import` | 19–27 | 파일을 나누는 이유, 파일 하나가 모듈 하나, `import`, `from`, 여러 개 가져오기, `as`, 다섯 가지 비교표, `ModuleNotFoundError`, `ImportError`, `NameError` |
| 5. `if __name__ == "__main__"` | 28–30 | import할 때 먼저 나오는 테스트 출력, `__name__` 값, 고치기 |
| 6. 실습 | 31–32 | `main.py`에서 주문하기, `coupon.py` 모듈 추가하기 |
| 정리 | 33–34 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

kim과 lee는 쇼핑몰의 장바구니 코드를 함께 고치고 있어요. 코드 139줄은 모두 `shop.py` 파일 하나에 있어요. kim은 품절 표시를, lee는 배송비 계산을 고쳤는데 두 브랜치를 병합할 때 충돌이 났어요.

```
<<<<<<< HEAD
tumbler = Product("텀블러", 15_000, 0)
=======
tumbler = Product("텀블러", 29_000, 10)
>>>>>>> lee
```

충돌한 줄은 기능이 잘 동작하는지 확인하려고 파일 맨 아래에 적어 둔 테스트 코드예요. kim은 품절 상품을 담아 보려고 재고를 0으로, lee는 배송비를 확인하려고 가격을 29,000원으로 바꿨어요. 맡은 기능은 달랐지만 테스트 코드가 한 파일에 하나뿐이라 둘 다 텀블러 줄을 고쳤어요.

### 배우는 내용 (4~5쪽)

파이썬에서는 `.py` 파일 하나를 모듈이라고 하고, 다른 모듈의 코드는 `import`로 가져와요. 이번 강의에서는 장바구니 코드를 아래처럼 세 파일로 나눠요.

| 파일 | 들어 있는 것 | 가져오는 것 |
| --- | --- | --- |
| `product.py` | 상품 클래스 `Product`. 이름, 가격, 재고와 품절 확인 | 없음 |
| `cart.py` | 장바구니 클래스 `Cart`. 담기, 빼기, 합계, 배송비, 결제 | `Product` |
| `main.py` | 상품을 만들고 주문하는 코드 | `Product`, `Cart` |

`cart.py`를 읽으려면 들여쓰기를 보고 각 줄이 어느 블록에 속하는지 알아야 하고, `for p, q in self.items.items():`에서 상품과 수량이 어떻게 나오는지도 알아야 해요. 그래서 `import`에 앞서 이 두 가지를 먼저 다뤄요.

### 필요한 이유 (19쪽)

파일을 나누면 고칠 곳을 찾을 때 읽을 코드가 줄어요. 상품의 출력 형식을 고친다면 139줄짜리 `shop.py` 대신 35줄짜리 `product.py`만 열면 돼요. 다른 파일에서 `Product`가 필요할 때도 클래스를 복사하지 않고 `from product import Product` 한 줄로 가져와요. kim은 `product.py`, lee는 `cart.py`를 맡고 테스트 코드도 각자 파일에 두면, 앞의 텀블러 줄처럼 두 사람이 같은 줄을 고칠 일도 줄어요.

### 들여쓰기로 블록 읽기 (6~11쪽)

콜론(`:`)으로 끝난 줄 다음에 4칸 들여쓴 줄들을 블록이라고 해요. 들여쓰기가 다시 왼쪽으로 나오면 블록은 그 앞줄에서 끝나요. 실습 3번의 `add`에서 `def`는 4칸이라 `Cart` 블록에, `if`는 8칸이라 `add` 블록에 속해요. 첫 번째 `return`은 12칸이라 `if` 블록에 속하고, 품절일 때만 실행돼요.

이 `return`을 8칸으로 옮기면 조건과 관계없이 실행돼서, 재고가 10개인 텀블러도 장바구니에 담기지 않아요. 문법은 맞아서 오류가 나지 않으니 상품이 담겼는지 출력으로 확인해야 해요. 반면 콜론 다음 줄을 들여쓰지 않거나 위 줄들과 맞지 않는 칸에 두면 `IndentationError`가 나요.

### 키와 값을 함께 꺼내기 (12~18쪽)

장바구니 `self.items`는 상품이 키, 수량이 값인 딕셔너리예요. `items()`는 키와 값을 한 쌍씩 튜플로 묶어서 반환해요. `for`에 변수를 두 개 적으면 `a, b = (1, 2)`를 실행할 때처럼 키와 값이 각각 담겨요.

| 코드 | 결과 |
| --- | --- |
| `cart_items.items()` | `("텀블러", 1)`, `("무선 이어폰", 2)`처럼 묶인 튜플이 나와요 |
| `for name, qty in cart_items.items():` | 반복할 때마다 이름은 `name`, 수량은 `qty`에 담겨요 |
| `for p, q in self.items.items():` | `Product` 객체는 `p`, 수량은 `q`에 담겨요 |

표의 마지막 코드에는 `items`가 두 번 나와요. 앞의 `self.items`는 `__init__`에서 만든 속성이고, 뒤의 `.items()`는 딕셔너리 메서드예요. `.items()`를 빠뜨리면 키인 `Product` 객체 하나만 나오는데, 객체 하나는 `p`와 `q`에 나눠 담을 수 없어서 `TypeError`가 나요.

### 다른 파일의 코드 가져오기 (20~27쪽)

모듈 이름은 파일 이름에서 `.py`를 뺀 부분이에요. `import` 뒤에는 띄어쓰기나 `-`가 든 이름을 적을 수 없어서, 파일 이름은 `shop_cart.py`처럼 영문 소문자와 밑줄로 지어요. 실행한 파일과 같은 폴더에 있는 모듈은 이름만 적으면 가져와요.

| import 문 | 쓰는 법 | 쓰는 경우 |
| --- | --- | --- |
| `import product` | `product.Product(...)` | 모듈 이름을 함께 적고 싶을 때 |
| `from product import Product` | `Product(...)` | 하나를 여러 번 쓸 때 |
| `from coupon import COUPONS, discount` | `discount("VIP")` | 몇 개만 골라 쓸 때 |
| `import coupon as cp` | `cp.discount("VIP")` | 모듈 이름이 길 때 |

`from coupon import *`는 모듈 안의 이름을 모두 가져와요. 어떤 이름을 가져왔는지 코드만 보고는 알 수 없고, 앞에서 만든 변수와 이름이 겹치면 그 값을 덮어써요. 그래서 이 방법은 쓰지 마세요.

### 테스트 코드 따로 실행하기 (28~30쪽)

`import`는 가져올 파일을 위에서부터 한 번 실행해요. `cart.py` 맨 아래에 테스트 코드를 그대로 두면, `main.py`에서 `from cart import Cart`만 적어도 테스트 주문 내역이 출력돼요. 테스트 코드를 `if __name__ == "__main__":` 안에 넣으면 `cart.py`를 직접 실행할 때만 출력돼요.

`__name__`은 파이썬이 파일마다 자동으로 만드는 변수예요. `uv run cart.py`로 직접 실행하면 `cart.py`의 `__name__`이 `"__main__"`이라서 테스트 코드가 실행돼요. `main.py`에서 import하면 `__name__`이 모듈 이름인 `"cart"`라서 조건이 False이고, 테스트 코드를 건너뛰어요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 한 파일에 모두 적기 | 파일을 옮겨 다니지 않고 처음부터 끝까지 읽을 수 있어요 | 함께 고칠 때 같은 줄에서 충돌하기 쉬워요 |
| 파일로 나누기 | 배송비 규칙이 바뀌면 `cart.py`만 고치고, `uv run cart.py`로 장바구니만 테스트해요 | `product.py`의 이름을 바꾸면 `cart.py`와 `main.py`의 import 문도 고쳐야 해요. 두 파일이 서로 `from`으로 가져오면 `ImportError`가 나요 |

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 클래스나 함수를 여러 파일에서 써요 | 파일을 나눠요 | `Product`, 쿠폰 할인 `discount` |
| 고치는 사람이나 고치는 이유가 달라요 | 파일을 나눠요 | 상품 출력 형식과 배송비 계산 |
| 한쪽을 고치면 다른 쪽도 거의 항상 고쳐요 | 한 파일에 둬요 | `subtotal`과 `total` |
| 한 번 실행하고 끝나는 짧은 코드예요 | 한 파일에 둬요 | 문법을 연습하는 `play.py` |

## 실습

### 1. 프로젝트 만들기

`hello-uv` 안이 아니라 홈 폴더에서 시작해요.

```bash
cd ~
uv init --no-package shopping-cart
cd shopping-cart
uv run main.py
```

`Hello from shopping-cart!`가 나오면 VS Code에서 File > Open Folder로 `shopping-cart` 폴더를 열어요. 이다음 명령은 모두 이 폴더에서 연 터미널에 입력해요.

### 2. 상품 클래스 만들기

`product.py`를 새로 만들어요. 15강에서 배운 클래스 변수 `next_id`로 상품마다 번호를 하나씩 늘려 매겨요.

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

`main.py`에 있던 내용을 지우고 아래 코드를 적은 뒤 `uv run main.py`를 실행해요. `15_000`은 읽기 쉽게 천 단위를 밑줄로 끊어 적은 것으로 15000과 같은 숫자예요. 코드 맨 아래 주석(`#`)은 실행했을 때 나오는 출력이에요.

```python
from product import Product

print(Product("텀블러", 15_000, 10))
print(Product("마우스패드", 9_000, 0))
# 1: 텀블러          15,000 재고 10개
# 2: 마우스패드         9,000 품절
```

### 3. 장바구니에 담기

`cart.py`를 새로 만들어요. 장바구니 `self.items`는 상품 객체가 키, 담은 수량이 값인 딕셔너리예요.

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

`main.py`를 아래 코드로 바꿔요. 재고가 10개인 텀블러를 처음에 2개, 이어서 9개 담으려고 하고, 재고가 0개인 마우스패드도 1개 담아 봐요. 무엇이 출력될지 먼저 예상하고 `uv run main.py`를 실행해요.

```python
from product import Product
from cart import Cart

tumbler = Product("텀블러", 15_000, 10)
pad = Product("마우스패드", 9_000, 0)

cart = Cart()
cart.add(tumbler, 2)
cart.add(tumbler, 9)
cart.add(pad, 1)
# 텀블러 2개를 담았습니다.
# 재고가 부족합니다. (담을 수 있는 수량:8개)
# 품절된 상품입니다.
```

### 4. 합계와 주문 내역

아래 메서드를 `cart.py` 맨 아래에 이어서 적어요. 모두 `Cart`의 메서드라서 `add`와 마찬가지로 `def`를 4칸 들여써요. `sum()` 안의 식은 12강에서 배운 컴프리헨션에서 대괄호만 뺀 것이고, 결과는 대괄호가 있을 때와 같아요.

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

`main.py` 맨 아래에 `cart.show()`를 추가하고 `uv run main.py`를 실행하면, 앞의 세 줄 뒤에 주문 내역이 나와요. 텀블러 2개의 상품 합계가 30,000원이라 배송비는 0원이고, 결제 금액도 30,000원이에요. 이번에는 `cart.add(tumbler, 2)`의 2를 1로 바꾸면 주문 내역의 수량이 몇 개가 될지 예상하고 실행해 보세요. 재고 10개 가운데 1개만 담았으니 이어서 9개를 더 담을 수 있고, 수량은 10이 돼요. 확인한 뒤에는 2로 되돌려요.

### 5. 결제, 빼기, 테스트 코드

`cart.py` 맨 아래에 결제 메서드를 이어 적어요. 이 메서드는 주문 내역을 출력하고, 담은 수량만큼 재고를 줄인 뒤 `clear()`로 장바구니를 비워요.

```python
    def checkout(self):
        if self.is_empty(): return
        self.show()
        for p, q in self.items.items():
            p.stock -= q
        self.items.clear()
        print("결제가 완료되었습니다. 감사합니다!")
```

`main.py`의 `cart.show()`를 `cart.checkout()`으로 바꾸고 그 아래에 `print(tumbler)`를 적어요. 다시 실행하면 주문 내역 아래에 결제 안내가 나오고, 마지막 줄의 텀블러 재고가 10개에서 8개로 줄어요.

빼기 메서드 `remove(self, product, qty)`는 직접 만들어 보세요. 장바구니에 없는 상품이면 안내만 출력하고 끝내요. 담은 수량보다 적게 빼면 수량만 줄이고, 담은 수량 이상을 빼면 `del self.items[product]`로 상품을 삭제해요. 다 만들면 [완성한 cart.py](./examples/shopping-cart/cart.py)의 26~39번 줄과 비교해요.

마지막으로 `cart.py` 맨 아래에 테스트 코드를 추가해요. `Cart` 클래스에 속하지 않으니 들여쓰지 않고 맨 왼쪽에서 시작해요.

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

`uv run cart.py`를 실행하면 주문 내역이 세 번 출력돼요. 텀블러 1개만 담은 두 번째 주문 내역에는 상품 합계가 3만 원보다 적어서 배송비 3,000원이 추가돼요. 슬라이드에 나오는 줄 번호(`cart.py` 51번 줄 등)는 주석까지 적힌 완성 파일을 기준으로 해요. 내 화면에서도 번호를 맞추고 싶으면 완성 파일의 내용을 그대로 붙여 넣으세요.

### 6. import할 때 테스트 코드도 실행되는지 확인하기

`main.py`를 아래 코드로 바꿔요. `print`는 한 번뿐인데 몇 줄이 출력될지 예상하고 `uv run main.py`를 실행해요.

```python
from cart import Cart

print("main.py 시작")
cart = Cart()
```

`cart.py`의 테스트 주문 내역이 모두 나온 뒤에야 `main.py 시작`이 출력돼요.

### 7. 테스트 코드를 `if __name__ == "__main__":` 안에 넣기

`cart.py`에서 테스트 코드 바로 위에 `if __name__ == "__main__":`을 적어요. 그 아래에 있는 테스트 코드를 모두 고르고 `Tab`을 한 번 누르면 모든 줄이 4칸씩 안으로 들어가요. 이제 `uv run main.py`를 실행하면 `main.py 시작` 한 줄만 나와요. `uv run cart.py`로 직접 실행하면 테스트 주문 내역도 전처럼 나와요.

### 8. 쿠폰 모듈 추가하기

`coupon.py`를 새로 만들어요.

```python
COUPONS = {"WELCOME": 3_000, "VIP": 5_000}

def discount(code):
    return COUPONS.get(code, 0)
```

`main.py`를 아래 코드로 바꾸고 `uv run main.py`를 실행해요. 결과를 확인한 뒤에는 `COUPONS`에 쿠폰을 하나 더 추가하고, `discount`에 그 쿠폰 코드를 넣어 보세요.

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
# WELCOME   3,000원 할인
# VIP       5,000원 할인
# 텀블러 3개를 담았습니다.
# 결제할 금액: 40,000원
```

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `Tab` / `Shift+Tab` | VS Code에서 고른 줄을 4칸 안으로, 밖으로 옮기기. 한 줄만 옮길 때는 줄 번호를 눌러 줄 전체를 골라요 |
| `a, b = (1, 2)` | 튜플을 두 변수에 나눠 담기 |
| `for p, q in d.items():` | 키와 값을 한 쌍씩 꺼내기 |
| `import product` | 모듈을 가져와서 `product.Product`로 쓰기 |
| `from product import Product` | 이름 하나를 가져와서 `Product`로 바로 쓰기 |
| `from coupon import COUPONS, discount` | 쉼표로 여러 개 가져오기 |
| `import coupon as cp` | 모듈에 별명 정하기 |
| `if __name__ == "__main__":` | 파일을 직접 실행할 때만 블록 안의 코드 실행하기 |
| `uv run 파일.py` | 프로젝트 폴더에서 파일 실행하기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `IndentationError: expected an indented block after function definition on line 42` | 콜론 다음 줄을 들여쓰지 않았어요 | 그 줄을 4칸 더 들여써요 |
| `IndentationError: unindent does not match any outer indentation level` | 위 줄들과 칸 수가 맞지 않아요 | `Tab`, `Shift+Tab`으로 위 줄과 같은 칸에 맞춰요 |
| 오류는 없는데 줄(`-----`)이 상품마다 출력돼요 | `print(line)`이 `for` 블록 안에 있어요 | `print(line)`의 들여쓰기를 `for`와 맞춰요 |
| `TypeError: cannot unpack non-iterable Product object` | `for`에 딕셔너리를 `.items()` 없이 넣어서 키인 `Product` 객체만 나왔어요 | `for p, q in cart.items.items():`로 써요 |
| `ValueError: too many values to unpack (expected 2)` | 키가 문자열인 딕셔너리를 `.items()` 없이 넣어서, 키가 한 글자씩 나뉘었어요 | `.items()`를 추가해요 |
| `ModuleNotFoundError: No module named 'prodcut'` | 파일 이름 오타이거나, 모듈 파일이 실행한 파일과 다른 폴더에 있어요 | 파일 이름을 확인하고 두 파일을 같은 폴더에 둬요 |
| ``error: Failed to spawn: `main.py` `` | 그 파일이 없는 폴더에서 실행했어요 | `cd ~/shopping-cart`로 이동해서 다시 실행해요 |
| `ImportError: cannot import name 'product' from 'product'` | 모듈 안에 그 이름이 없어요. 여기서는 대소문자가 달라요 | `Did you mean`에 나온 이름(`Product`)으로 고쳐요 |
| `NameError: name 'Product' is not defined. Did you mean: 'product'?` | `import product`만 하고 `Product`라고 썼어요 | `product.Product(...)`로 쓰거나 `from product import Product`로 바꿔요 |
| import했더니 테스트 출력이 먼저 나와요 | 테스트 코드가 `if __name__ == "__main__":` 밖에 있어요 | 테스트 코드를 그 안에 4칸 들여써요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

슬라이드에 나오는 코드의 원본은 `examples/shopping-cart/`의 `product.py`와 `cart.py`예요. 장마다 보여 줄 파일과 명령은 `tools/scenes.py`에 있어요. `demo.sh`가 `/home/kim/shopping-cart`에 uv 프로젝트(Python 3.14.6)를 만들어 이 장면을 모두 실행하고 출력을 `tools/out.json`에 저장하면, `gen.py`가 그 출력으로 `slides/`의 모든 장과 `deck.json`을 만들어요. 검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

```bash
bash tools/demo.sh
python3 tools/gen.py slides
python3 tools/practice.py
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-modules-slides.html
node ../tools/export.js slides python-modules-slides.pdf
```

2파트부터는 테스트 코드를 `if __name__ == "__main__":` 안에 넣은 `cart.py`를 쓰고, 그 이유는 5파트에서 설명해요. 수업 코드의 `sum(p.price * q for p, q in ...)`은 대괄호를 넣은 리스트 컴프리헨션과 결과가 같다고만 설명하고 제너레이터 문법은 다루지 않아요. 패키지(폴더와 `__init__.py`), 상대 import, `sys.path`도 다루지 않아요.

6쪽은 블록이 바깥부터, 25쪽은 표가 한 줄씩 나타나고, 8쪽은 실행 막대가 줄을 따라 내려가요. 9, 15쪽은 코드가 그 자리에서 바뀌고, 12, 14쪽은 변수에 담기는 값이, 22쪽은 `Product`가 제자리로 옮겨 가요. 16, 17, 23, 24, 31, 32쪽에서는 같은 색으로 칠한 코드와 그림, 코드와 출력을 짝지어 설명해요. 28쪽은 터미널이 아래로 스크롤되고, 29쪽은 터미널 하나가 확대돼요. 나머지 장의 효과는 `gen.py`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 16강 · 캡슐화와 property](../27-python-encapsulation) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 18강 · 파이썬 명령줄 도구 →](../175-python-cli)

<!-- /curriculum:nav -->
