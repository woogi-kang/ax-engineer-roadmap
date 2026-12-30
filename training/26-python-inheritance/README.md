# 파이썬 프로그래밍 15강 · 상속과 클래스 변수

> 결제 수단마다 클래스를 복사해서 만들면 금액을 계산하는 코드가 여러 벌 생겨요. 이 코드를 고칠 때 하나라도 빠뜨리면 같은 상품인데도 결제 수단에 따라 받는 금액이 달라져요. 이번 강의에서는 공통 코드를 부모 클래스에 한 번만 적고 자식 클래스가 물려받게 하는 상속과, 값을 클래스에 하나만 두고 모든 객체가 함께 쓰는 클래스 변수를 배워요. 클래스 변수는 13강의 `Product` 클래스로, 상속은 `Animal`, `Dog`, `Cat`으로 익힌 다음 결제 클래스를 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/26-python-inheritance/python-inheritance-slides.html) · [PDF 받기](https://axroadmap.com/decks/26-python-inheritance/python-inheritance-slides.pdf) | [파이썬 프로그래밍 14강 · 객체를 글자로 보여 주기 (__str__, __repr__)](../25-python-str-repr) | [파이썬 프로그래밍 16강 · 캡슐화와 property](../27-python-encapsulation) |

<!-- /curriculum:top -->

## 학습 목표

- 클래스 변수(`shop`, `count`)와 `self.`로 저장한 인스턴스 변수의 차이를 설명해요.
- 클래스 변수의 값을 `Product.shop =`처럼 클래스 이름으로 바꾸고, 만든 객체가 몇 개인지 세어요.
- `class Dog(Animal):`로 부모 클래스를 물려받고, 자식 클래스에 메서드를 추가해요.
- 부모의 `speak`를 자식 클래스에서 재정의하고, `super().eat()`로 부모의 `eat`를 호출해요.
- 자식 클래스에 속성을 추가할 때 `super().__init__(name)`으로 부모의 `__init__`을 호출해요.
- 새 클래스가 기존 클래스의 한 종류인지 확인해서 상속할지 정해요.

## 시작하기 전에

| 할 일 | 챕터 |
| --- | :---: |
| `class`, `__init__`, `self`, 메서드 | 13강 |
| `__str__`, `__repr__` | 14강 |
| 기본값, 지역 변수와 전역 변수 | 9강 |
| `for`, 컴프리헨션 | 2, 12강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–5 | 복사해서 만든 `Dog`와 `Cat`, 클래스 변수와 상속을 한 장에 그린 그림 |
| 2. 클래스 변수 | 6–9 | 클래스에 적은 값, 한 번에 바꾸기, 객체를 만들 때마다 개수 세기, 인스턴스 변수와 비교 |
| 3. 상속 | 10–17 | `pass`만 적고 전부 물려받기(10), 자식에 메서드 추가하기(11), 재정의(12), `super().eat()`(13), `super().__init__`(14), 객체를 만드는 다섯 단계(15), 리스트에 섞어 담기와 `isinstance`(16), 눌러 보기(17) |
| 4. 복사와 상속 비교 | 18–19 | 고칠 곳 비교, "~는 ~의 한 종류"일 때만 상속하기 |
| 5. 오류와 함정 | 20–24 | `super().__init__` 빠짐, `self` 두 번, 자식 `__init__`의 인자 수, `a.shop =`, `self.count` |
| 6. 실습 | 25–28 | 회원과 VIP 회원 적립, 상품과 묶음 상품 목록 |
| 정리 | 29–30 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

카드 결제만 받던 쇼핑몰에 계좌 이체와 간편 결제를 추가하면서, 카드 결제 클래스를 두 번 복사해 이름과 출력 문구만 바꿨어요. 그래서 상품 금액을 저장하는 `__init__`과 배송비를 더하는 `total`이 세 클래스에 똑같이 들어 있어요. `total`의 본문은 세 곳 모두 `return self.amount + 3000`이에요.

배송비가 3,500원으로 오르자 카드 결제와 계좌 이체의 `total`만 고치고 간편 결제는 빠뜨렸어요. 20,000원짜리 상품을 간편 결제로 산 고객에게 23,500원을 받아야 하는데 23,000원만 받아서, 간편 결제 주문 한 건마다 500원씩 덜 받게 됐어요.

### 배우는 내용 (5쪽)

상속(inheritance)은 이미 있는 클래스의 메서드를 물려받아 새 클래스를 만드는 문법이에요. 물려주는 클래스를 부모 클래스, 물려받는 클래스를 자식 클래스라고 해요. 클래스 변수는 클래스에 하나만 두고 모든 객체가 함께 쓰는 값이에요. 이 두 문법을 쓰면 결제 클래스의 `total`은 부모에 한 번만 적고, 배송비는 클래스 변수 하나로 관리해요. 클래스 변수는 13강의 `Product`로, 상속은 `Animal`, `Dog`, `Cat`이라는 짧은 클래스로 익힌 다음 결제 클래스를 고쳐요.

### 필요한 이유 (4, 18쪽)

| | 클래스를 복사했을 때 | 상속했을 때 |
| --- | --- | --- |
| 배송비 계산이 바뀌면 | 세 클래스의 `total`을 모두 고쳐요 | 부모 클래스 한 곳만 고쳐요 |
| 결제 수단을 추가하면 | `__init__`과 `total`까지 다시 적어요 | 결제 수단마다 다른 메서드만 적어요 |
| 일부만 고치는 실수 | 빠뜨린 결제 수단만 예전 배송비로 계산돼요 | `total`이 부모에 하나뿐이라 생기지 않아요 |

### 클래스 변수 만들고 바꾸기 (6~9, 23~24쪽)

`class` 바로 아래, 메서드 밖에 적은 변수를 클래스 변수라고 해요. `__init__`에서 `self.name`처럼 객체에 저장한 값은 인스턴스 변수라고 하는데, 인스턴스는 객체와 같은 말이에요. 상품 이름과 가격은 객체마다 다르니 인스턴스 변수에, 가게 이름은 모든 상품이 같으니 클래스 변수에 저장해요.

`a.shop`을 조회하면 파이썬은 객체 `a`에서 먼저 찾고, 없으면 클래스 `Product`에서 찾아요. 값을 바꿀 때는 `Product.shop`과 `a.shop` 가운데 어느 쪽으로 적었는지에 따라 결과가 달라요. 아래 표는 가게 이름이 `우리 문구 1호점`일 때 한 줄씩 따로 실행한 결과예요.

| 실행한 코드 | `a.shop` | `b.shop` | `Product.shop` |
| --- | --- | --- | --- |
| `Product.shop = "우리 문구 2호점"` | `우리 문구 2호점` | `우리 문구 2호점` | `우리 문구 2호점` |
| `a.shop = "다른 가게"` | `다른 가게` | `우리 문구 1호점` | `우리 문구 1호점` |

`a.shop = ...`은 `a`에 `shop` 속성을 새로 만들 뿐이라 클래스의 값은 그대로예요. 객체 수를 셀 때도 마찬가지예요. `self.count = self.count + 1`이라고 적으면 객체마다 값이 1인 `count` 속성이 생기고, `Product.count`는 계속 0이에요. 그래서 클래스 변수를 바꿀 때는 `Product.count`처럼 클래스 이름으로 적어야 해요.

### 상속하고 메서드 재정의하기 (10~13쪽)

`class Dog(Animal):`처럼 괄호에 부모 클래스를 적으면 `Animal`의 메서드를 그대로 쓸 수 있어요. 표에 나오는 `Animal`에는 이름을 저장하는 `__init__`과 `eat`, `speak`가 있어요. 줄마다 `Dog`를 다시 정의하고 `d = Dog("초코")`로 만든 객체에서 메서드를 호출했어요.

| `Dog`에 적은 내용 | 호출 | 결과 |
| --- | --- | --- |
| `pass`만 적기 | `d.speak()` | `초코가 소리를 내요`. 부모의 `speak`가 실행돼요 |
| `fetch`를 새로 적기 | `d.fetch()` | `초코가 공을 물어 와요`. `Animal`로 만든 객체에는 `fetch`가 없어요 |
| `speak`를 다시 적기 | `d.speak()` | `초코가 멍멍 짖어요`. 자식의 `speak`가 실행돼요 |
| `eat` 안에서 `super().eat()` 호출하기 | `d.eat()` | `초코가 밥을 먹어요`가 나온 다음 `Dog`에 추가한 줄이 나와요 |

부모에 있는 메서드를 자식 클래스에서 같은 이름으로 다시 적는 것을 재정의 또는 오버라이딩(overriding)이라고 해요. 파이썬은 메서드를 자식 클래스에서 먼저 찾고, 없을 때만 부모 클래스에서 찾아요. 그래서 재정의하면 부모의 메서드는 실행되지 않아요. 부모의 메서드까지 실행하려면 재정의한 메서드 안에서 `super().eat()`처럼 호출하세요.

### 부모의 `__init__` 호출하기 (14~15, 20쪽)

`Dog`에 견종(`breed`) 속성을 추가하려면 `Dog`에도 `__init__`을 적어야 해요. 이름을 저장하는 코드는 부모의 `__init__`에 이미 있으니, 자식에서는 `super().__init__(name)`으로 부모의 `__init__`을 호출한 다음 `self.breed`만 저장해요. `self`는 파이썬이 넣어 주니 괄호에 적지 마세요. `Dog("초코", "푸들")`을 실행하면 `Dog`의 `__init__`이 먼저 실행되고, 그 안에서 호출한 부모의 `__init__`이 `name`을 저장해요. 부모의 `__init__`이 끝나면 같은 객체에 `breed`를 저장해요.

`super().__init__(name)`을 빠뜨리면 `name`이 저장되지 않아요. 객체를 만드는 줄에서는 오류가 나지 않고, 나중에 `d.eat()`를 호출해 `self.name`을 읽을 때 `AttributeError`가 나요. 오류가 난 줄은 `Animal`에 있지만 고칠 곳은 `Dog`의 `__init__`이에요.

### 실무 예제

세 결제 클래스에 똑같이 있던 `__init__`과 `total`을 `Payment`에 모으고, 배송비는 클래스 변수로 옮겼어요. 계좌 이체 클래스는 아래 코드에서 뺐는데, `CardPayment`처럼 `pay`만 적으면 돼요.

```python
class Payment:
    shipping_fee = 3000

    def __init__(self, amount):
        self.amount = amount

    def total(self):
        return self.amount + Payment.shipping_fee

class CardPayment(Payment):
    def pay(self):
        print(f"카드 {self.total():,}원")

class EasyPayment(Payment):
    def pay(self):
        print(f"간편 결제 {self.total():,}원")

payments = [CardPayment(20000), EasyPayment(20000)]
Payment.shipping_fee = 3500
for payment in payments:
    payment.pay()
# 카드 23,500원
# 간편 결제 23,500원
```

`Payment.shipping_fee`를 한 번 바꾸자 이미 만든 객체 두 개의 결제 금액이 모두 23,500원이 됐어요. `for` 안에서는 결제 수단을 `if`로 구분하지 않고 `payment.pay()`만 호출하기 때문에, 결제 수단을 추가해도 반복문은 고치지 않아도 돼요.

### 장단점

| | 장점 | 단점 |
| --- | --- | --- |
| 상속 | `total`을 한 번 고치면 모든 결제 수단에 적용돼요. 자식 클래스에는 결제 수단마다 다른 `pay`만 적어요 | `Payment`를 잘못 고치면 모든 결제 수단의 금액이 틀려요. `EasyPayment`만 읽어서는 `total`이 무엇을 더하는지 알 수 없어서 `Payment`도 열어 봐야 해요 |
| 클래스 변수 | `Payment.shipping_fee`만 바꾸면 이미 만든 객체에도 새 배송비가 적용돼요 | 주문 하나만 무료 배송으로 만들려고 `Payment.shipping_fee = 0`이라고 적으면 다른 주문의 배송비도 0원이 돼요 |

### 선택 기준 (9, 19쪽)

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 새 클래스가 기존 클래스의 한 종류일 때 | 상속해요 | 카드 결제는 결제의 한 종류, 묶음 상품은 상품의 한 종류 |
| 한 객체 안에 다른 객체를 담을 때 | 클래스를 따로 만들고 속성에 저장해요 | 장바구니에 담은 상품 목록 |
| 종류는 다르고 계산 하나만 같을 때 | 8강에서 배운 함수로 만들어요 | 상품 가격과 배송비에 모두 쓰는 부가세 계산 |
| 모든 객체에서 값이 같을 때 | 클래스 변수로 둬요 | 배송비, 가게 이름 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 아래 코드를 셀 하나에 한 블록씩 적고 `Shift+Enter`로 실행해요. `#` 뒤에 적은 주석은 셀을 실행했을 때 나오는 출력이에요.

### 1. 클래스 변수

```python
class Product:
    shop = "우리 문구 1호점"
    count = 0

    def __init__(self, name, price):
        self.name = name
        self.price = price
        Product.count = Product.count + 1

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a.shop, b.shop)
Product.shop = "우리 문구 2호점"
print(a.shop, b.shop)
print(Product.count)
# 우리 문구 1호점 우리 문구 1호점
# 우리 문구 2호점 우리 문구 2호점
# 2
```

### 2. 상속, 재정의, `super()`

```python
class Animal:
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

class Cat(Animal):
    def speak(self):
        print(f"{self.name}가 야옹 울어요")

animals = [Dog("초코", "푸들"), Cat("나비"), Animal("하마")]
for x in animals:
    x.speak()
# 초코가 멍멍 짖어요
# 나비가 야옹 울어요
# 하마가 소리를 내요
```

### 3. `super().메서드()`와 `isinstance`

```python
class Dog(Animal):
    def eat(self):
        super().eat()
        print(f"{self.name}가 꼬리를 흔들어요")

d = Dog("초코")
d.eat()
# 초코가 밥을 먹어요
# 초코가 꼬리를 흔들어요

a = Animal("하마")
print(isinstance(d, Dog))
print(isinstance(d, Animal))
print(isinstance(a, Dog))
# True
# True
# False
```

### 4. 부모만 고치고 다시 실행하기

`eat`는 `Animal`에만 있으니 문구를 바꿀 때 `Animal`만 고치면 돼요. 다만 노트북에서는 어느 셀을 다시 실행하는지에 따라 출력이 달라져요. 아래 코드를 셀 세 개에 나눠 적고 차례로 실행해 보세요.

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name}가 밥을 먹어요")
```

```python
class Dog(Animal):
    pass

d = Dog("초코")
```

```python
d.eat()
# 초코가 밥을 먹어요
```

첫 셀의 `밥을`을 `사료를`로 고쳐요. 첫 셀과 셋째 셀만 다시 실행하면 무엇이 출력될지 먼저 예상해 보고 실행해요.

<details>
<summary>결과와 이유 보기</summary>

`초코가 밥을 먹어요`가 그대로 나와요. 첫 셀을 다시 실행하면 새 `Animal`이 만들어지지만, `Dog`는 고치기 전의 `Animal`을 물려받은 상태 그대로예요. 둘째 셀과 셋째 셀까지 차례로 다시 실행하면 `초코가 사료를 먹어요`로 바뀌어요. 부모를 고쳤으면 고친 셀부터 아래로 차례로 실행하세요.

</details>

### 5. 실습: 회원과 VIP 회원 적립

```python
class Member:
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
        self.points = self.points + 2

kim = Member("kim")
lee = VipMember("lee")
kim.add()
kim.add()
lee.add()
lee.add()
print(kim)
print(lee)
# [우리 문구] kim: 적립 2점, 8점 남음
# [우리 문구] lee: 적립 4점, 6점 남음
```

### 6. 실습: 상품과 묶음 상품 목록

```python
class Product:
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
        return f"묶음 {self.name} {self.qty}개 {self.price * self.qty:,}원"

products = [Product("연필", 1000), BundleProduct("연필", 300, 5),
            Product("지우개", 1200), BundleProduct("지우개", 400, 5)]
for product in products:
    print(product)
print("만든 상품:", Product.count)
print([product.name for product in products if isinstance(product, BundleProduct)])
# 연필 1,000원
# 묶음 연필 5개 1,500원
# 지우개 1,200원
# 묶음 지우개 5개 2,000원
# 만든 상품: 4
# ['연필', '지우개']
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `shop = "우리 문구 1호점"` (class 바로 아래) | 클래스 변수. 모든 객체가 함께 써요 |
| `Product.shop = ...` | 클래스 변수 바꾸기. 클래스 이름으로 적어요 |
| `class Dog(Animal):` | 부모 클래스 물려받기 |
| 같은 이름 `def speak(self):` | 부모 메서드 재정의하기 |
| `super().eat()` | 부모 메서드 호출하기 |
| `super().__init__(name)` | 부모의 `__init__` 호출하기. `self`는 적지 않아요 |
| `isinstance(d, Animal)` | `d`를 `Animal`이나 그 자식 클래스로 만들었으면 `True`, 아니면 `False` |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `AttributeError: 'Dog' object has no attribute 'name'` | 자식 `__init__`에서 `super().__init__`을 호출하지 않았어요 | 자식 `__init__` 첫 줄에 `super().__init__(name)`을 적어요 |
| `TypeError: Animal.__init__() takes 2 positional arguments but 3 were given` | `super().__init__`에 `self`를 넣었어요 | `self`를 빼요 |
| `TypeError: Dog.__init__() missing 1 required positional argument: 'breed'` | 자식 `__init__`에 넣을 인자가 모자라요 | 매개변수 수에 맞춰 인자를 넣거나 기본값을 둬요 |
| `NameError: name 'Anmal' is not defined` | 괄호 안의 부모 클래스 이름을 잘못 적었거나 부모 셀을 아직 실행하지 않았어요 | 이름을 고치거나 부모 셀을 먼저 실행해요 |
| 객체 하나만 값이 달라요 | `a.shop =`으로 바꿔서 `a`에만 새 속성이 생겼어요 | `Product.shop =`으로 바꿔요 |
| 개수가 0에서 늘지 않아요 | `self.count = self.count + 1`로 셌어요 | `Product.count = Product.count + 1`로 고쳐요 |
| 개수가 실행할 때마다 4, 8, 12로 늘어요 | 상품 목록 셀만 다시 실행해서 클래스에 남아 있던 `count`에 4가 또 더해졌어요 | 클래스 셀부터 다시 실행해요 |
| 부모의 메서드를 고쳤는데 자식은 그대로예요 | 자식 클래스에서 그 메서드를 재정의했어요 | 자식에서 `super().메서드()`로 호출해요 |
| 부모 셀을 고쳐 다시 실행했는데 출력이 그대로예요 | 부모 셀만 다시 실행해서 자식은 아직 고치기 전 부모를 물려받고 있어요 | 자식 셀과 객체를 만드는 셀도 차례로 다시 실행해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 부모와 자식 클래스 그림, super 단계)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 실행해요)
  lab_find.js      17쪽 "속성과 메서드를 찾는 순서"의 버튼 동작 (gen.py가 그 장에 넣어요)
python-inheritance-slides.html  배포용 HTML
python-inheritance-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

```bash
bash tools/demo.sh /tmp/inheritance-demo > /tmp/inheritance-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-inheritance-slides.html
node ../tools/export.js slides python-inheritance-slides.pdf
```

- 셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 차례로 실행해서 셀 번호가 파트마다 [1]부터 시작해요. 4파트는 셀 없이 그림과 표만 있어요. 오류는 Traceback의 마지막 줄만 옮겼어요.
- 장마다 강조는 `tools/HIGHLIGHT.md`에서 골랐어요. 표지는 제목이 크게 들어오고 코드 블록에 빛이 지나가요. 목차, 들어가기, 19, 29, 30쪽 목록은 한 번 누르면 차례로 나와요(시차). 5쪽 화살표는 왼쪽부터 그려지고, 6쪽과 15쪽은 지난 단계가 흐려져요. 7쪽 객체의 가게 이름과 8쪽 개수는 값이 바뀌고, 8쪽과 26쪽은 실행 막대가 줄을 따라 내려가요. 9쪽 표는 스포트라이트로, 25, 27쪽 코드는 줄 스포트라이트로 한 부분씩 비춰요. 10쪽은 코드의 클래스 이름과 그림의 클래스가 같은 색으로 짝지어지고, 11쪽은 호출한 줄과 출력을 선으로 이어요. 12쪽은 개와 고양이 출력에 차례로 밑줄이 그어지고 찾는 순서가 차례로 나와요. 17쪽은 커서가 누를 곳을 짚어요. 20쪽 오류는 한 번 흔들리고, 21, 24쪽은 틀린 줄이 그 자리에서 고친 줄로 바뀌어요(코드 모핑). 22쪽은 추가한 글자만 칠하고, 23, 24쪽은 값이 그대로인 클래스를 두 번 깜빡여요.
- 눌러 보기 장은 장 안의 `<script type="text/slide-js">`를 `build_player.js`가 실행해서 움직여요. 그래서 버튼은 배포용 HTML에서만 동작하고, PDF에는 처음 화면이 들어가요. 눌러 보기에 나오는 출력도 `tools/run_nb.py`로 실제로 실행한 결과예요.
- 범위: 클래스 변수, 상속, `super()`, 재정의, `isinstance`를 처음 다뤄요. 다중 상속, `classmethod`, `staticmethod`, 추상 클래스는 다루지 않아요. `_`로 속성 보호하기와 `@property`는 16강에서 다뤄요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 14강 · 객체를 글자로 보여 주기 (__str__, __repr__)](../25-python-str-repr) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 16강 · 캡슐화와 property →](../27-python-encapsulation)

<!-- /curriculum:nav -->
