# 파이썬 프로그래밍 14강 · 객체를 글자로 보여 주기 (__str__, __repr__)

> 객체를 `print`하면 `<__main__.Product object at 0x...>`처럼 클래스 이름과 주소만 나와요. 오류 기록에 이 출력만 남아 있으면 어느 주문에서 문제가 생겼는지 알 수 없어요. 13강의 `Product`에 `__str__`과 `__repr__`을 추가해 이름과 가격이 보이게 하고, 두 메서드가 언제 호출되는지 비교해요. 이어서 상품 여러 개를 정렬하고, 판매할 때마다 재고가 줄어드는 클래스를 만들어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/25-python-str-repr/python-str-repr-slides.html) · [PDF 받기](https://axroadmap.com/decks/25-python-str-repr/python-str-repr-slides.pdf) | [파이썬 프로그래밍 13강 · 클래스와 객체](../24-python-class) | [파이썬 프로그래밍 15강 · 상속과 클래스 변수](../26-python-inheritance) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 앞뒤에 밑줄이 두 개씩 붙은 메서드는 정해진 순간에 파이썬이 호출한다는 점을 설명해요.
- `__str__`을 만들어 `print(a)`, `str(a)`, f-string에서 상품 이름과 가격이 나오게 해요.
- `__repr__`을 만들어 셀 마지막 줄과 리스트 안에서도 이름과 가격이 보이게 해요.
- 셀에 나온 `'연필'`과 `print`로 출력한 `연필`을 비교해 repr과 str의 차이를 설명하고, 하나만 만든다면 왜 `__repr__`인지 말해요.
- 상품 객체가 담긴 리스트에서 컴프리헨션으로 필요한 상품만 고르고, `sorted(key=lambda ...)`로 가격순으로 정렬해요.
- 재고처럼 계속 바뀌는 값을 메서드로 고치고, 재고보다 많이 팔지 못하게 `if`와 `return`으로 막아요.

## 시작하기 전에

13강에서 만든 `Product` 클래스와 `basics.ipynb`를 이어서 써요. 아래 내용이 기억나지 않으면 오른쪽에 적힌 강의를 먼저 다시 보세요.

| 알고 있어야 하는 것 | 배운 곳 |
| --- | :---: |
| `class`, `__init__`, `self`, 메서드 | 13강 |
| f-string, 칸 맞추기, 천 단위 콤마 | 2강 |
| `if`와 `return` | 6, 8강 |
| `sorted`, `max`의 `key=lambda` | 11강 |
| 컴프리헨션 | 12강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 값이 그대로 보이는 숫자·리스트와 주소만 나오는 상품 객체, 정해진 순간에 파이썬이 호출하는 메서드, 가장 짧은 `__str__` |
| 2. `__str__` | 7–9 | `self`의 속성으로 상품마다 다른 문자열 만들기, `str()`과 f-string에서도 호출되는 `__str__`, 13강의 `intro()`와 비교 |
| 3. `__repr__` | 10–16 | `__str__`을 쓰지 않는 곳(셀 마지막 줄, 리스트 안), `연필`과 `'연필'`의 차이, `__repr__` 만들기, 호출되는 메서드를 모은 표, 눌러 보기(어느 메서드가 호출될까요), 하나만 만든다면 `__repr__`, `len`과 `+`에서 호출되는 메서드(읽기만) |
| 4. 상품 여러 개 다루기 | 17–21 | 리스트와 `for`, 컴프리헨션, `key=lambda`로 정렬하고 `max`로 고르기, 재고를 줄이는 메서드, 재고가 모자라면 `if`로 막기 |
| 5. 오류와 함정 | 22–25 | `return` 대신 `print`를 쓴 `__str__`, 숫자 반환하기, 밑줄을 하나씩만 적기, 문자열에 객체 더하기 |
| 6. 실습 | 26–28 | 상품 재고 관리 두 장, 노트 상품 목록 |
| 정리 | 29–30 | 자주 나는 오류와 고치는 법, 한 장 요약 |

## 핵심 개념

### 실무 상황

새벽에 결제가 몇 건 실패했다는 연락을 받고 서버의 오류 기록을 열었어요. 결제가 실패하면 주문 객체도 함께 기록하도록 만들어 뒀는데, 막상 열어 보니 주문 번호는 없고 클래스 이름과 주소만 적혀 있었어요.

```python
class Order:
    def __init__(self, number, total):
        self.number = number
        self.total = total

order = Order(1042, 15500)
print("결제 실패:", order)
# 결제 실패: <__main__.Order object at 0x7f2fb64dee40>
```

`0x`로 시작하는 값은 객체가 저장된 메모리 주소예요. 프로그램을 실행할 때마다 달라지기 때문에 이 값으로는 어느 주문인지 찾을 수 없어요. 고객에게 연락하려면 주문 번호 1042가 필요한데 기록에는 남아 있지 않아요.

### 배우는 내용 (5쪽)

`__str__`과 `__repr__`은 객체를 문자열로 바꿔 보여 줘야 할 때 파이썬이 자동으로 호출하는 메서드예요. 13강의 `__init__`처럼 이름은 정해져 있고, 어떤 문자열을 반환할지는 클래스를 만드는 사람이 적어요. `__str__`에는 고객처럼 결과를 읽는 사람에게 보여 줄 문구를, `__repr__`에는 개발자가 값을 확인할 때 볼 내용을 적어요.

| 실행하는 코드 | 호출되는 메서드 | 메서드가 없으면 |
| --- | --- | --- |
| `Product("연필", 1000)` | `__init__` | `TypeError: Product() takes no arguments` |
| `print(a)`, `str(a)`, `f"{a}"` | `__str__` (없으면 `__repr__`) | `<__main__.Product object at 0x...>` |
| 셀 마지막 줄의 `a` | `__repr__` | `<__main__.Product at 0x...>` |
| `print([a, b])` | 리스트 안의 값마다 `__repr__` | `[<__main__.Product object at 0x...>, ...]` |

먼저 13강의 `Product` 클래스에 두 메서드를 추가해요. 그다음 여러 상품 가운데 필요한 것만 고르고 가격순으로 정렬해 본 뒤, 판매할 때마다 재고가 줄어드는 클래스를 만들어요.

### 필요한 이유 (4, 15쪽)

앞에서 본 `Order` 클래스에 `__repr__`을 추가하면, 결제 실패를 기록하는 코드는 그대로 두어도 주문 번호와 금액이 함께 남아요.

```python
    def __repr__(self):
        return f"Order({self.number}, {self.total})"
```

| 코드 | 추가하기 전 | 추가한 뒤 |
| --- | --- | --- |
| `print("결제 실패:", order)` | `결제 실패: <__main__.Order object at 0x...>` | `결제 실패: Order(1042, 15500)` |
| `print([order])` | `[<__main__.Order object at 0x...>]` | `[Order(1042, 15500)]` |

`print(order.number, order.total)`처럼 속성을 하나씩 적어도 값은 보여요. 하지만 기록을 남기는 곳마다 같은 코드를 적어야 하고, 주문 여러 개가 담긴 리스트라면 `for`로 하나씩 꺼내야 해요. `__repr__`은 클래스에 한 번만 적어 두면 리스트를 그대로 출력해도 값이 보여요.

### 고객에게 보여 줄 문구 만들기 (6~9쪽)

`__str__`에서 `self`의 속성을 f-string에 넣어 반환하면 상품마다 다른 문구가 나와요.

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} {self.price:,}원"

a = Product("연필", 1000)
print(a)                  # 연필 1,000원
print(f"주문: {a}")       # 주문: 연필 1,000원
```

`print`, `str()`, f-string에서는 모두 객체를 문자열로 바꿔야 해서 `__str__`이 호출돼요. 13강의 `intro`는 `a.intro()`라고 직접 호출해야 했어요. 게다가 문자열을 반환하지 않고 바로 출력하기 때문에 그 내용을 주문 확인 메일에 넣을 수도 없었어요. `__str__`이 반환한 문자열은 변수에 담거나 다른 문자열과 이어서 쓸 수 있어요.

### 셀과 리스트에서 값 확인하기 (10~15쪽)

`__str__`만 만들면 셀 마지막 줄과 리스트 안에서는 여전히 주소가 나와요. 두 곳에서는 `__str__` 대신 `__repr__`이 호출되기 때문이에요. 문자열도 어디에서 보느냐에 따라 모양이 달라요. `print("연필")`을 실행하면 `연필`이 나오지만, 셀 마지막 줄에 `"연필"`만 적으면 따옴표까지 붙은 `'연필'`이 나와요.

`__repr__`에는 보통 그 객체를 다시 만드는 코드를 적어요. 출력에 나온 `Product('연필', 1000)`을 복사해 셀에서 실행하면 이름과 가격이 같은 상품이 만들어져요. 오류가 난 상품을 똑같이 만들어 다시 확인할 때 편해요.

| 클래스에 있는 메서드 | `print(a)` | `print([a, b])` |
| --- | --- | --- |
| 둘 다 없음 | `<__main__.Product object at 0x...>` | `[<__main__.Product object at 0x...>, ...]` |
| `__str__`만 | `연필 1,000원` | `[<__main__.Product object at 0x...>, ...]` |
| `__repr__`만 | `Product('연필', 1000)` | `[Product('연필', 1000), Product('지우개', 1200)]` |
| 둘 다 있음 | `연필 1,000원` | `[Product('연필', 1000), Product('지우개', 1200)]` |

`print`에서는 `__str__`이 없으면 `__repr__`이 대신 호출돼요. 반대로 리스트 안에서는 `__repr__`이 없어도 `__str__`을 쓰지 않고 주소가 나와요. 그래서 하나만 만든다면 두 곳에서 모두 값이 보이는 `__repr__`을 만들어요.

### 상품 여러 개를 고르고 정렬하기 (17~19쪽)

객체가 담긴 리스트에도 12강의 컴프리헨션과 11강의 `key`를 그대로 쓸 수 있어요. 아래 두 결과는 모두 리스트라서 상품이 `__repr__`에 적은 모양으로 나와요.

```python
products = [Product("연필", 1000), Product("지우개", 1200), Product("자", 1500)]
print([p for p in products if p.price >= 1200])
# [Product('지우개', 1200), Product('자', 1500)]
print(sorted(products, key=lambda p: p.price, reverse=True))
# [Product('자', 1500), Product('지우개', 1200), Product('연필', 1000)]
```

`key` 없이 `sorted(products)`를 실행하면 `TypeError`가 나요. 상품끼리 비교할 때 이름을 볼지 가격을 볼지 `Product` 클래스에 정해져 있지 않기 때문이에요.

### 메서드로 재고 바꾸기 (20~21쪽)

객체의 속성에 지금 들어 있는 값을 상태라고 해요. 재고처럼 계속 바뀌는 상태는 메서드로 고치고, 고쳐도 되는지도 그 메서드 안에서 먼저 확인해요.

```python
    def sell(self, qty):
        if qty > self.stock:
            return "재고가 모자라요"
        self.stock = self.stock - qty
        self.sold = self.sold + qty
        return "판매 완료"
```

재고가 5개일 때 `sell(3)`을 실행하면 2개가 남아요. 이어서 `sell(4)`를 실행하면 `if` 안의 `return`에서 메서드가 끝나기 때문에 재고는 2개, 판매 개수는 3개 그대로예요. `if`가 없었다면 재고가 -2개로 기록됐을 거예요.

### 문자열을 반환하지 않았을 때 (22~24쪽)

두 메서드는 꼭 문자열을 `return`해야 해요. `return` 대신 `print`를 쓰거나 가격을 숫자 그대로 반환하면 `TypeError: __str__ returned non-string`이 나요. 문자열이 아닌 값을 반환했다는 뜻이에요. 무엇을 반환했는지는 뒤에 붙은 `(type NoneType)`이나 `(type int)`에 나와 있어요.

밑줄을 하나씩만 붙여 `_str_`이라고 적으면 오류도 없이 주소가 나와요. `print`가 찾는 이름은 `__str__`이라서 `_str_`은 호출되지 않아요. 메서드를 만들었는데도 주소가 나오면 밑줄 개수부터 확인하세요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `print(order.number)`처럼 속성을 직접 출력하기 | 클래스를 고치지 않고 필요한 값만 출력할 수 있어요 | 출력하는 곳마다 적어야 하고, 리스트에 담긴 객체는 `for`로 하나씩 꺼내야 해요 |
| `__repr__`만 만들기 | 메서드 하나로 오류 기록, 셀, 리스트에서 모두 값이 보여요 | `Order(1042, 15500)`처럼 코드 모양이라서 고객에게 보여 줄 문구로는 맞지 않아요 |
| `__repr__`과 `__str__` 만들기 | 고객에게 보여 줄 문구를 바꿔도 `__repr__`로 남긴 기록의 모양은 바뀌지 않아요 | 출력할 속성이 늘어나면 두 메서드를 모두 고쳐야 해요 |

클래스에 속성을 새로 추가했다면 두 메서드에도 적어야 출력에 나와요. 전화번호나 비밀번호는 `__repr__`에 넣지 마세요. 객체를 기록할 때마다 오류 기록에 그대로 남아요.

### 선택 기준

| 상황 | 만드는 메서드 | 예 |
| --- | --- | --- |
| 개발하거나 오류를 찾으면서 값을 확인해요 | `__repr__` | 주문, 재고, 회원 |
| 값도 확인하고, 고객이 읽을 문구로도 출력해요 | `__repr__`과 `__str__` | 상품 목록, 주문 확인 메일 |
| 화면마다 다른 문구를 보여 줘요 | 이름을 직접 지은 메서드 | 목록에는 이름만, 상세 화면에는 가격까지 |
| 객체를 출력할 일이 없어요 | 만들지 않아요 | 한 번 실행하고 버리는 코드 |

## 실습

VS Code로 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. `#`으로 시작하는 줄은 실제로 실행해서 나온 출력이에요. 그중 `0x`로 시작하는 주소는 실행할 때마다 달라요.

### 1. 메서드를 추가하기 전에 출력하기

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)
print(a)
# <__main__.Product object at 0x7f6735bb38c0>
```

### 2. `__str__` 추가하기

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} {self.price:,}원"

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a)
print(f"주문: {a}")
print("오늘의 상품:", b)
print([a, b])
# 연필 1,000원
# 주문: 연필 1,000원
# 오늘의 상품: 지우개 1,200원
# [<__main__.Product object at 0x7febaa53c6e0>, <__main__.Product object at 0x7febaa7fb890>]
```

### 3. `__repr__`까지 추가하기

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} {self.price:,}원"

    def __repr__(self):
        return f"Product('{self.name}', {self.price})"

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a)
print([a, b])
# 연필 1,000원
# [Product('연필', 1000), Product('지우개', 1200)]
```

`print` 없이 셀 마지막 줄에 `a`만 적어도 `Product('연필', 1000)`이 나와요.

### 4. 상품 여러 개를 고르고 정렬하기

3번 셀의 `Product` 클래스를 그대로 써요.

```python
products = [Product("연필", 1000), Product("지우개", 1200), Product("자", 1500)]
for p in products:
    print(p)
print([p for p in products if p.price >= 1200])
print(sorted(products, key=lambda p: p.price, reverse=True))
print(max(products, key=lambda p: p.price))
# 연필 1,000원
# 지우개 1,200원
# 자 1,500원
# [Product('지우개', 1200), Product('자', 1500)]
# [Product('자', 1500), Product('지우개', 1200), Product('연필', 1000)]
# 자 1,500원
```

### 5. 실습: 상품 재고 관리

```python
class Inventory:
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
        return f"{self.name}: 판매 {self.sold}개, 매출 {self.sold * self.price:,}원"
```

```python
pencil = Inventory("연필", 1000, 20)
eraser = Inventory("지우개", 1200, 10)
print(pencil.sell(5))
print(eraser.sell(12))
print(eraser.sell(4))
print(pencil)
print(eraser)
# 연필 5개 판매
# 지우개 재고가 모자라요
# 지우개 4개 판매
# 연필: 판매 5개, 매출 5,000원
# 지우개: 판매 4개, 매출 4,800원
```

### 6. 실습: 노트 상품 목록

```python
class Notebook:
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
print([n for n in products if n.price < 5000])
# grid    4,000원
# plain   4,500원
# lined   5,000원
# [Notebook('grid', 4000), Notebook('plain', 4500)]
```

다 했으면 `Ctrl+S`(Mac은 `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `def __str__(self):` | `print`, `str()`, f-string에서 보일 문자열 정하기 |
| `def __repr__(self):` | 셀 마지막 줄과 리스트 안에서 보일 문자열 정하기 |
| `return f"..."` | 문자열 반환하기. 두 메서드에 모두 꼭 있어야 해요 |
| `str(a)` `repr(a)` | 객체를 문자열로 바꾸기. `str`은 `__str__`을, `repr`은 `__repr__`을 호출해요 |
| `sorted(products, key=lambda p: p.price)` | 상품을 가격순으로 정렬하기 |
| `self.stock = self.stock - qty` | 메서드 안에서 재고 줄이기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `<__main__.Product object at 0x...>` | `__str__`과 `__repr__`을 만들지 않았거나, 이름에 밑줄을 하나씩만 붙였어요 | 앞뒤에 밑줄을 두 개씩 붙여 `__repr__`을 만들어요 |
| 이름을 고쳤는데도 주소가 나와요 | 고치기 전 클래스로 만든 객체이거나, `def`가 클래스 밖에 있어요 | 클래스 셀을 실행한 뒤 객체를 다시 만들어요. `def`가 클래스 안에 4칸 들여쓰여 있는지도 확인해요 |
| 리스트 안에서만 `<... object ...>`가 나와요 | `__str__`만 만들었어요 | `__repr__`도 만들어요 |
| `TypeError: __str__ returned non-string (type NoneType)` | `__str__` 안에서 `return` 대신 `print`를 썼어요 | 문자열을 `return`해요 |
| `TypeError: __str__ returned non-string (type int)` | 숫자를 그대로 반환했어요 | `str()`로 바꾸거나 f-string에 넣어 반환해요 |
| `TypeError: can only concatenate str (not "Product") to str` | 문자열에 객체를 바로 더했어요 | `str(a)`로 바꿔서 더하거나, `f"{a}"`나 `print("주문:", a)`로 적어요 |
| `TypeError: '<' not supported between instances of 'Product' and 'Product'` | 상품끼리 비교할 기준이 없어요 | `key=lambda p: p.price`처럼 비교할 값을 정해요 |
| 재고가 마이너스가 돼요 | 재고보다 많이 파는지 확인하지 않았어요 | 메서드에 `if`와 `return`을 넣어 막아요 |

파이썬 3.15부터는 `returned non-string` 오류가 `Product.__str__() must return a str, not NoneType`이라는 문장으로 나와요. 원인과 해결은 같아요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 파이썬이 호출하는 메서드 그림, 호출되는 메서드를 모은 표)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 실행해요)
  lab_who.js       14쪽 눌러 보기의 버튼 동작 (gen.py가 그 장에 넣어요)
python-str-repr-slides.html  배포용 HTML
python-str-repr-slides.pdf   슬라이드 PDF
```

슬라이드를 검사하고 HTML과 PDF로 만드는 도구(`check.js`, `build_player.js`, `export.js`)는 여러 강의가 함께 쓰기 때문에 [tools/](../tools)에 있어요. 아래 명령은 이 강의 폴더에서 실행해요.

```bash
bash tools/demo.sh /tmp/str-repr-demo > /tmp/str-repr-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-str-repr-slides.html
node ../tools/export.js slides python-str-repr-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널을 띄워 위에서부터 차례로 실행했기 때문에 셀 번호도 파트마다 [1]부터 시작해요. 오류가 난 셀은 Traceback에서 마지막 줄만 옮겼어요. `0x` 주소는 실행할 때마다 달라지니, 출력을 다시 받으면 `gen.py`에 적힌 주소도 함께 바꾸세요. 10쪽처럼 셀 마지막 줄에 적은 객체는 노트북에서 `object`가 빠진 `<__main__.Product at 0x...>` 모양으로 나와요. 14쪽 눌러 보기의 버튼은 장 안의 `<script type="text/slide-js">`로 움직여요. `build_player.js`로 만든 배포용 HTML에서만 누를 수 있고, PDF에는 처음 화면만 들어가요. 버튼을 눌렀을 때 나오는 출력도 `tools/run_nb.py`로 실제로 실행한 결과예요.

슬라이드 HTML은 직접 고치지 말고 `gen.py`를 고친 뒤 다시 만들어요. 장 디자인은 `tools/DESIGN.md`(Stageshow 원칙)와 `tools/HIGHLIGHT.md`를 따라요. 장마다 노트북 셀 하나를 크게 두고, 셀 옆에 "← 짧은 글"로 설명을 적어요. 긴 설명은 발표자 노트에 있어요. 오류를 다루는 장에서는 틀린 줄에 줄을 긋고 고친 줄을 옆에 적어요. 22쪽과 23쪽에서는 틀린 줄이 고친 줄로 바뀌는 코드 모핑을 써요. 강조 효과는 장마다 달라요. 표지에는 제목 들어오기와 빛 훑기, 7쪽에는 같은 색 짝 맞추기, 8쪽에는 줄 스포트라이트, 9쪽에는 배경 흐리기, 12쪽에는 확대, 17쪽에는 실행 막대, 18쪽에는 숫자 올라가기, 20쪽에는 값 바꾸기, 22쪽에는 흔들기를 썼어요. 14쪽의 출력은 한 줄이 한 번에 나타나요.

범위: `__str__`, `__repr__`, `repr()`, 메서드로 상태 바꾸기를 처음 다뤄요. `__len__`, `__add__`는 16쪽에서 읽어 보기만 해요. `__eq__`를 비롯한 다른 매직 메서드(앞뒤에 밑줄이 두 개씩 붙은 메서드)와 f-string의 `!r`은 다루지 않아요. `@property`는 16강에서 다뤄요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 13강 · 클래스와 객체](../24-python-class) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 15강 · 상속과 클래스 변수 →](../26-python-inheritance)

<!-- /curriculum:nav -->
