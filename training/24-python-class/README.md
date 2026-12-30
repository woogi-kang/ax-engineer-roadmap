# 파이썬 프로그래밍 13강 · 클래스와 객체

> 상품 정보를 딕셔너리에 저장하면 키 이름을 잘못 써도 그 값을 꺼낼 때까지 알 수 없어요. 이번 강의에서는 상품에 필요한 값과 기능을 `Product` 클래스로 정의하고 상품 객체를 여러 개 만들어요. 8강에서 배운 함수를 조금씩 고치면서 `__init__`과 `self`를 익히고, 할인과 합계 계산을 메서드로 추가해요. 객체를 `print`로 보기 좋게 출력하는 방법은 14강, 상속은 15강에서 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/24-python-class/python-class-slides.html) · [PDF 받기](https://axroadmap.com/decks/24-python-class/python-class-slides.pdf) | [파이썬 프로그래밍 12강 · 리스트 컴프리헨션](../23-python-comprehension) | [파이썬 프로그래밍 14강 · 객체를 글자로 보여 주기 (__str__, __repr__)](../25-python-str-repr) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 클래스, 객체, 속성, 메서드가 무엇인지 `Product` 클래스로 설명해요.
- `class Product:`로 클래스를 정의하고 `Product("연필", 1000)`으로 객체를 만들어요.
- 객체를 만들면 `__init__`이 자동으로 호출되고, 괄호 안의 인자가 `self` 다음 매개변수부터 순서대로 들어간다는 걸 설명해요.
- `self`가 가리키는 객체를 찾고, `self.name = name`에서 속성과 매개변수를 구분해요.
- `def intro(self):`로 메서드를 정의하고 `a.intro()`로 호출해요. `a.intro()`가 `Product.intro(a)`와 같다는 걸 알아요.
- 인자 수가 맞지 않을 때, `self`를 빠뜨렸을 때, `__init__`의 이름을 잘못 적었을 때 나는 오류를 읽고 고쳐요.

## 시작하기 전에

1~12강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요. 특히 8, 9강의 함수를 많이 써요.

| 할 일 | 챕터 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10, 11강 |
| 변수, 타입, `type()` | 1강 |
| 리스트, f-string, `for` | 2강 |
| 딕셔너리 | 4강 |
| `def`, 매개변수, `return` | 8강 |
| 기본값, 지역 변수 | 9강 |
| 컴프리헨션 | 12강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 상품을 딕셔너리와 함수로 다룰 때의 문제, 클래스와 객체의 관계, `type()`으로 본 int, str, list 클래스 |
| 2. 가장 작은 클래스 | 7–9 | `class`와 `pass`, 점으로 속성 추가하기, 속성을 빠뜨렸을 때의 `AttributeError` |
| 3. self와 `__init__` | 10–20 | 8강의 함수 `setup(product, ...)`로 속성 추가하기, 클래스 안으로 옮겨 `__init__`으로 바꾸기, 인자가 매개변수로 들어가는 그림, 자동으로 호출되는지 확인, `self`가 가리키는 객체 두 장, 한 줄의 실행 순서 다섯 단계, 눌러 보기(객체가 만들어지는 순서), `self.name = name`의 왼쪽과 오른쪽, `self.`를 뺐을 때, 인자로 받지 않는 속성 |
| 4. 메서드 | 21–24 | `intro` 만들기, `a.intro()`와 `Product.intro(a)`, 속성 바꾸기와 `return`, 딕셔너리와 비교 |
| 5. 오류와 함정 | 25–28 | 인자가 모자랄 때, 메서드에 `self`가 없을 때, `_init_` 밑줄, 객체를 print했을 때 |
| 6. 실습 | 29–31 | 상품 주문과 합계, 노트 상품 이름표, 회원 적립 |
| 정리 | 32–33 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4쪽)

새 상품을 등록하던 담당자가 상품 정보를 딕셔너리로 저장하면서 `name`을 `nmae`로 잘못 적었어요. 저장할 때는 아무 문제가 없었는데, 나중에 상품을 소개하는 함수를 호출하자 `KeyError`가 났어요.

```python
def intro(product):
    print(product["name"], product["price"], "원")

p3 = {"nmae": "자", "price": 1500}    # 오류 없이 저장돼요
intro(p3)                             # KeyError: 'name'
```

오류는 `intro` 함수에서 났지만 고쳐야 할 곳은 `p3`를 만든 줄이에요. 상품 수백 개를 반복문으로 출력하던 중이었다면 어느 상품의 키가 틀렸는지도 따로 찾아야 해요. 파이썬은 상품에 `name`과 `price`가 꼭 있어야 한다는 것을 모르기 때문에, 저장할 때 키를 확인해 주지 않아요.

### 배우는 내용 (5~6쪽)

클래스(class)는 어떤 값과 기능이 필요한지 정의해 둔 코드예요. 클래스로 만든 값 하나하나를 객체(object)라고 하고, 인스턴스(instance)라고도 불러요. 아래 표는 이번 강의에서 만들 `Product` 클래스로 설명한 용어예요.

| 용어 | 뜻 | 코드 |
| --- | --- | --- |
| 클래스 | 상품에 필요한 값과 기능을 정의한 코드 | `class Product:` |
| 객체 | 클래스로 만든 상품 하나 | `a = Product("연필", 1000)` |
| 속성 | 객체에 저장된 값 | `a.name`, `a.price` |
| 메서드 | 클래스 안에 정의한 함수 | `a.intro()` |

지금까지 쓴 숫자, 문자열, 리스트도 객체예요. `type(3)`을 출력하면 `<class 'int'>`가 나오고, 2강에서 쓴 `append`는 `list` 클래스의 메서드예요. 이번에는 클래스를 직접 정의하고 `__init__`과 `self`, 메서드를 차례로 추가해요.

### 필요한 이유 (24~25쪽)

클래스에는 객체를 만들 때 꼭 받아야 하는 값을 정해 둘 수 있어요. 가격을 빠뜨리고 `Product("연필")`을 실행하면 바로 그 줄에서 `TypeError`가 나요.

| | 딕셔너리와 함수 | 클래스 |
| --- | --- | --- |
| 가격을 빠뜨렸을 때 | 오류 없이 저장되고, 가격을 꺼낼 때 `KeyError`가 나요 | 객체를 만들 때 `TypeError`가 나요 |
| 상품을 소개하는 기능 | 딕셔너리와 따로 있는 함수예요. `intro(p1)` | 클래스 안의 메서드예요. `a.intro()` |
| 이름 꺼내기 | `p1["name"]` | `a.name` |

값과 기능을 함께 정의하는 것도 장점이에요. 상품을 소개하고 할인하고 합계를 구하는 코드가 모두 `Product` 안에 있어서, 상품에 관한 기능을 고칠 때 클래스 하나만 보면 돼요.

### 클래스 정의하고 객체 만들기 (7~9쪽)

```python
class Product:
    pass

a = Product()
a.name = "연필"
a.price = 1000
print(a.name, a.price)    # 연필 1000
```

`class` 뒤에 클래스 이름과 콜론을 적어요. 이름은 대문자로 시작하는 것이 관례예요. 클래스 안에 아직 적을 내용이 없으면 `pass`를 적어요. `Product()`를 실행할 때마다 객체가 하나씩 만들어지고, `a.name = "연필"`처럼 점 뒤에 이름을 적어 속성을 추가해요.

속성을 직접 추가하면 상품 하나에 세 줄이 필요하고, 그중 `a.price` 줄을 빠뜨려도 오류가 나지 않아요. 나중에 `a.price`를 꺼낼 때에야 `AttributeError`가 나니, 딕셔너리를 쓸 때와 같은 문제가 남아요.

### `__init__`으로 값 받기 (10~13쪽)

속성을 추가하는 두 줄은 8강에서 배운 함수로 묶을 수 있어요. 첫 번째 매개변수 `product`는 속성을 추가할 객체예요.

```python
def setup(product, name, price):
    product.name = name
    product.price = price

a = Product()
setup(a, "연필", 1000)
```

이 함수를 클래스 안으로 옮기고 이름을 `__init__`으로 바꾸면, 객체를 만들 때 파이썬이 자동으로 호출해요.

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

a = Product("연필", 1000)
print(a.name, a.price)    # 연필 1000
```

`product`가 `self`로 바뀌었지만 속성을 추가할 객체를 받는다는 점은 같아요. 다만 `setup`에는 `a`를 직접 넘겼고, `__init__`의 `self`에는 파이썬이 새로 만든 객체를 넣어요. 그래서 매개변수는 세 개인데 괄호에 적는 인자는 두 개예요.

### self가 가리키는 객체 (14~20쪽)

`a = Product("연필", 1000)`은 다음 순서로 실행돼요.

1. 속성이 없는 빈 객체를 만들어요.
2. 빈 객체를 `self`에, `"연필"`과 `1000`을 `name`과 `price`에 넣어 `__init__`을 호출해요.
3. `self.name = name`이 객체에 `name` 속성을 추가해요.
4. `self.price = price`가 `price` 속성을 추가해요.
5. `__init__`이 끝나면 완성된 객체를 변수 `a`에 저장해요.

이어서 `b = Product("지우개", 1200)`을 실행하면 `self`는 새로 만든 두 번째 객체를 가리켜요. 같은 `__init__`을 쓰지만 `a`와 `b`의 이름과 가격은 따로 저장돼요.

`self.name = name`에서 왼쪽 `self.name`은 객체에 저장되는 속성이고, 오른쪽 `name`은 인자를 받은 매개변수예요. 매개변수는 9강에서 배운 지역 변수라서 `__init__`이 끝나면 사라져요. `self.`를 빼고 `name = name`이라고 적으면 객체에 아무것도 저장되지 않아서, `a.name`을 꺼낼 때 `AttributeError`가 나요.

처음 값이 모든 객체에서 같은 속성은 인자로 받을 필요가 없어요. 품절 여부라면 `__init__` 안에 `self.sold_out = False`라고 적어요.

### 메서드로 기능 추가하기 (21~23쪽)

```python
class Product:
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
print(a.price, b.price)    # 800 1200
print(a.total(3))          # 2400
```

메서드의 첫 번째 매개변수도 `self`예요. `a.discount(200)`을 호출하면 점 앞의 `a`가 `self`로 들어가서 `Product.discount(a, 200)`과 똑같이 동작해요. `b`의 가격이 1,200원 그대로인 것도 이번 호출의 `self`가 `a`이기 때문이에요. `discount`는 속성을 바꾸고 끝나지만, `total`은 `return`으로 계산한 금액을 반환해서 그 값을 변수에 담거나 다른 계산에 쓸 수 있어요.

`def intro():`처럼 `self`를 빠뜨리면 `a.intro()`를 호출할 때 `takes 0 positional arguments but 1 was given` 오류가 나요. 괄호는 비어 있지만 점 앞의 `a`가 인자로 하나 들어가기 때문이에요.

### 장단점

**장점**

- 값을 빠뜨리거나 하나 더 넣으면 객체를 만드는 줄에서 `TypeError`가 나서, 잘못 등록한 상품을 바로 찾을 수 있어요.
- 가격을 바꾸는 코드가 `discount` 메서드에 있으니, 할인 규칙이 바뀌면 이 메서드만 고치면 돼요.

**단점**

- 객체를 만든 뒤에 생긴 오타는 알려 주지 않아요. `a.prcie = 800`이라고 적으면 `prcie` 속성이 새로 생기고 `a.price`는 1000 그대로예요.
- `__init__`은 인자의 개수만 확인해요. `Product(1000, "연필")`처럼 순서를 바꿔 적어도 오류 없이 객체가 만들어져요.
- 딕셔너리는 `print`하면 내용이 보이지만, 객체는 `<__main__.Product object at 0x...>`처럼 클래스 이름과 주소만 나와요. 출력 모양은 14강에서 배울 `__str__`로 정해야 해요.

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 필요한 값이 정해져 있고 같은 형식의 데이터가 여러 개예요 | 클래스 | 상품, 회원, 주문 |
| 처음 값에서 계속 바뀌는 상태를 하나씩 따로 관리해요 | 클래스 | 회원별 적립 점수, 상품별 재고 |
| 키가 실행할 때마다 달라져요 | 딕셔너리 | 상품별 판매량 세기 |
| 잠깐 저장했다가 바로 꺼내 써요 | 딕셔너리 | 함수에 넘길 설정값 |
| 저장할 값 없이 계산만 해요 | 함수 | 결제 금액의 할인율 정하기 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 본 뒤, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

### 1. 빈 클래스에 속성 추가하기

```python
class Product:
    pass

a = Product()
a.name = "연필"
a.price = 1000
print(a.name, a.price)
# 연필 1000
```

### 2. `__init__`으로 값 받기

```python
class Product:
    def __init__(self, name, price):
        print("상품 만드는 중:", name)
        self.name = name
        self.price = price

a = Product("연필", 1000)
b = Product("지우개", 1200)
print(a.name, b.name)
# 상품 만드는 중: 연필
# 상품 만드는 중: 지우개
# 연필 지우개
```

### 3. 메서드

```python
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def intro(self):
        print(self.name, self.price, "원")

    def discount(self, won):
        self.price = self.price - won

    def total(self, qty):
        return self.price * qty

a = Product("연필", 1000)
b = Product("지우개", 1200)
a.discount(200)
a.intro()
b.intro()
print(a.total(3))
# 연필 800 원
# 지우개 1200 원
# 2400
```

### 4. 실습: 상품 주문과 합계

```python
order = [Product("연필", 1000), Product("지우개", 1200), Product("연필", 1000)]
for p in order:
    p.intro()
total = sum([p.price for p in order])
print("합계", total, "원")
# 연필 1000 원
# 지우개 1200 원
# 연필 1000 원
# 합계 3200 원
```

3번 셀의 `Product` 클래스를 그대로 써요. 3번에서 할인한 가격은 객체 `a`에만 저장돼 있어서, 새로 만든 연필은 원래 가격인 1,000원이에요.

### 5. 실습: 노트 상품 이름표

```python
class Notebook:
    def __init__(self, name, price, size="A5"):
        self.name = name
        self.price = price
        self.size = size

    def label(self):
        return f"{self.name}({self.size}) {self.price:,}원"

n1 = Notebook("lined", 5000)
n2 = Notebook("grid", 4000, "A4")
print(n1.label())
print(n2.label())
# lined(A5) 5,000원
# grid(A4) 4,000원
```

### 6. 실습: 회원 적립

```python
class Member:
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
print(lee.name, lee.points)
# kim 3
# lee 1
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class Product:` | 클래스 정의하기. 이름의 첫 글자는 대문자 |
| `pass` | 아직 적을 내용이 없다는 표시 |
| `Product("연필", 1000)` | 객체 만들기 |
| `def __init__(self, name, price):` | 객체를 만들 때 자동으로 호출되는 메서드 |
| `self.name = name` | 객체에 속성 저장하기 |
| `self.points = 0` | 인자로 받지 않고 처음 값 정하기 |
| `def intro(self):` | 메서드 정의하기. 첫 매개변수는 `self` |
| `a.intro()` | 메서드 호출하기. `Product.intro(a)`와 같아요 |
| `a.name` | 속성 꺼내기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `TypeError: Product.__init__() missing 1 required positional argument: 'price'` | 객체를 만들 때 인자가 모자라요 | `self`를 뺀 매개변수 수만큼 인자를 넣어요 |
| `TypeError: Product.__init__() takes 3 positional arguments but 4 were given` | 인자를 하나 더 넣었어요. 3과 4는 `self`까지 센 수예요 | `self`를 뺀 매개변수 수만큼 인자를 넣어요 |
| `TypeError: Product.intro() takes 0 positional arguments but 1 was given` | 메서드를 정의할 때 `self`를 빠뜨렸어요 | `def intro(self):` |
| `TypeError: Product() takes no arguments` | `_init_`, `__int__`처럼 이름을 잘못 적었어요 | 앞뒤에 밑줄을 두 개씩 적어 `__init__` |
| `AttributeError: 'Product' object has no attribute 'name'` | 속성 이름을 잘못 적었거나 `__init__`에서 `self.`를 뺐어요 | `self.name = name` |
| `AttributeError: 'Product' object has no attribute 'intro'` | 클래스에 메서드를 추가했는데 그 전에 만든 객체를 썼어요 | 클래스를 고친 뒤에는 `a = Product("연필", 1000)`부터 다시 실행해요 |
| `NameError: name 'price' is not defined` | 메서드 안에서 `self.price` 대신 `price`를 썼어요 | `self.price` |
| `<__main__.Product object at 0x...>` | 객체를 그대로 print했어요. 오류는 아니에요 | 지금은 `a.name`으로 출력하고, 14강에서 `__str__`을 써요 |
| `TypeError: Product.intro() missing 1 required positional argument: 'self'` | `a = Product`처럼 괄호를 빠뜨려서 객체 대신 클래스를 저장했어요 | `Product("연필", 1000)` |

`self`가 헷갈리면 `self` 자리에 객체 이름 `a`를 넣어 `a.name = "연필"`처럼 읽어 보세요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 클래스와 객체 그림, self 따라가기)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
  lab_stamp.js     17쪽 눌러 보기의 버튼 동작 (gen.py가 그 장에 넣어요)
python-class-slides.html  배포용 HTML
python-class-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/class-demo > /tmp/class-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-class-slides.html
node ../tools/export.js slides python-class-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 마지막 줄만 옮겼어요. 28쪽의 `0x` 주소는 실행할 때마다 달라지니, 출력을 다시 받으면 gen.py의 `ADDR`도 같이 바꿔요.

강조는 맨 위 `tools/HIGHLIGHT.md` 상황별 표에서 장마다 골랐어요. 코드를 한 줄씩 설명하는 줄 스포트라이트(4, 7, 11, 23, 30쪽), 실행 순서를 따라가는 실행 막대(21, 29, 31쪽), 속성 값이 바뀌는 값 바꾸기(23쪽 가격, 31쪽 적립 점수), 값과 객체가 이동하는 `fly`, 14~15쪽 self 이름표가 옮겨 가는 magic 전환, 16쪽 지난 단계 흐리기, 8·24쪽 표의 스포트라이트, 17쪽 버튼을 가리키는 커서, 오류 장의 펜 밑줄·네모와 고친 글자만 칠하기, 25쪽 실패할 때 흔들기, 29쪽 합계 숫자 올라가기를 써요. 글자가 입력되는 것처럼 보이는 효과는 쓰지 않아요. `gen.py`는 `tools/highlight.py`를 불러와요.

눌러 보기 장은 장 안의 `<script type="text/slide-js">`를 `build_player.js`가 실행해서 움직여요. 그래서 버튼은 배포용 HTML에서만 눌러지고, PDF에는 처음 화면이 들어가요.

범위: `pass`와 클래스, `__init__`, `self`, 메서드를 처음 다뤄요. `__str__`, `__repr__`은 14강, 클래스 변수와 상속은 15강, `_`로 숨기기와 `@property`는 16강에서 다뤄요. `classmethod`, `staticmethod`, `dataclass`, 타입 힌트는 다루지 않아요. VS Code 디버거로 `self`가 생기는 과정을 따라가는 자료는 번외로 따로 만들 예정이에요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 12강 · 리스트 컴프리헨션](../23-python-comprehension) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 14강 · 객체를 글자로 보여 주기 (__str__, __repr__) →](../25-python-str-repr)

<!-- /curriculum:nav -->
