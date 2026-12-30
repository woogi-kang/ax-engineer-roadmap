# 파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위

> 두 번째 주문부터 합계가 틀리는 함수의 원인을 찾아 고쳐요. 먼저 자주 쓰는 값을 기본값으로 정하고 키워드 인자로 필요한 값만 바꿔요. 그다음 함수 안(지역)과 밖(전역)의 변수를 구분하고, 바깥 값을 바꿀 때 `global`과 `return` 중 무엇을 쓸지 비교해요. 리스트와 딕셔너리를 넘겼을 때 원본이 바뀌는 경우도 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/20-python-scope/python-scope-slides.html) · [PDF 받기](https://axroadmap.com/decks/20-python-scope/python-scope-slides.pdf) | [파이썬 프로그래밍 8강 · 함수 정의와 반환값](../19-python-functions) | [파이썬 프로그래밍 10강 · 람다와 map, filter](../21-python-lambda) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- `def order(product_name, size="A5"):`처럼 기본값을 정하고, 호출할 때 생략하거나 다른 값을 넣어요.
- `order("note", qty=3)`처럼 매개변수 이름을 붙인 키워드 인자를 쓰고, 위치 인자와 순서에 맞게 섞어 써요.
- `print`의 `sep`, `end`와 `sorted`의 `reverse`가 기본값이 있는 키워드 인자라는 것을 설명해요.
- 함수 안에서 만든 변수와 매개변수(지역 변수)는 호출할 때마다 새로 생기고, 밖에서 쓸 수 없다는 것을 설명해요.
- 함수 안에서 바깥 변수(전역 변수)를 읽고, 같은 이름에 값을 넣으면 새 지역 변수가 생기는 것을 확인해요.
- `UnboundLocalError`가 나는 이유를 설명하고, `global`과 `return` 두 방법으로 바깥 값을 바꿔요. `return`을 권하는 이유도 말해요.
- 함수에 넘긴 리스트와 딕셔너리는 원본이 바뀔 수 있고 숫자는 그대로인 것을 확인해요. 원본을 지키려면 `copy()`를 써요.

## 시작하기 전에

1~8강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| `print`의 `sep` `end`, `copy()`, `append` | 2강 |
| 딕셔너리 `get(키, 기본값)`, `items()` | 4강 |
| `sorted(..., reverse=True)` | 5강 |
| `if`, `for` | 6, 7강 |
| `def`, 매개변수, `return`, `None` | 8강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열고 Restart |
| 1. 왜 필요한가 | 4–6 | 매번 적는 크기 A5와 밖에서 못 쓰는 `total`(왜 필요한가), 기본값과 함수 안팎의 변수 그림(큰 그림), 가장 짧은 기본값 |
| 2. 기본값과 키워드 인자 | 7–10 | 기본값이 여러 개일 때, 매개변수 이름을 붙여 순서 바꾸기, 기본값과 키워드 인자의 순서 규칙(`SyntaxError`), `print`와 `sorted`에서 쓴 키워드 인자 |
| 3. 지역 변수 | 11–13 | 함수 안에서 만든 변수는 밖에서 `NameError`, `return`과 `total = calc()`로 저장하기, 매개변수도 지역 변수, 호출할 때마다 1로 돌아가는 주문 수 |
| 4. 전역 변수 | 14–18 | 밖의 변수를 안에서 읽기, 이름이 같은 지역 변수, `UnboundLocalError`, `global`, `global`과 `return` 비교 |
| 5. 리스트와 딕셔너리 넘기기 | 19–22 | 넘긴 리스트에 `append`하면 원본이 바뀌기, 숫자의 `+=`는 그대로이고 리스트의 `+=`는 원본이 바뀌기, 재고 딕셔너리 줄이기, `copy()`로 원본 지키기 |
| 6. 실습 | 23–25 | 기본값이 있는 주문 함수, 함수 안에서 함수를 호출하는 주문 내역, `get`과 기본값으로 포인트 적립 |
| 정리 | 26–27 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

우리 문구의 주문 금액 계산이 첫 번째 주문에서는 맞았는데 두 번째 주문부터 틀리기 시작했어요. 4,500원짜리 스프링노트와 6,500원짜리 스탬프를 주문한 첫 번째 고객에게는 11,000원이 나왔지만, 5,000원짜리 볼펜 하나를 주문한 두 번째 고객에게는 16,000원이 나왔어요.

```python
total = 0

def order_total(prices):
    global total
    for price in prices:
        total += price
    return total

print(order_total([4500, 6500]))    # 11000
print(order_total([5000]))          # 16000
```

`global total`은 함수 안에서 바깥의 `total`을 쓰겠다는 뜻이에요. 첫 번째 주문의 11,000원이 바깥 `total`에 남아 있어서, 두 번째 주문의 5,000원이 거기에 더해졌어요. 첫 번째 결과는 맞게 나오기 때문에 함수를 두 번 이상 호출해 봐야 문제를 찾을 수 있어요.

### 배우는 내용 (5쪽)

변수를 어디에서 읽고 바꿀 수 있는지 정한 규칙을 변수의 범위(scope)라고 해요. 함수 안에서 만든 변수는 지역 변수, 함수 밖에서 만든 변수는 전역 변수예요. 두 변수가 어떻게 다른지 확인하고, 함수에 넘긴 리스트와 딕셔너리가 언제 바뀌는지도 알아봐요.

그 전에 매개변수의 기본값을 배워요. 기본값은 호출할 때 인자를 생략하면 대신 들어가는 값이에요. 자주 쓰는 값을 정해 두면 호출할 때마다 적지 않아도 돼요.

### 필요한 이유 (4쪽)

위 코드의 `total`을 지역 변수로 바꾸면 주문마다 맞는 금액이 나와요. `global total`을 지우고 `total = 0`을 함수 안으로 옮기면, 호출할 때마다 0부터 더해서 두 번째 주문도 5,000원으로 나와요.

```python
def order_total(prices):
    total = 0
    for price in prices:
        total += price
    return total
```

기본값은 같은 인자를 반복해서 적는 일을 줄여요. 우리 문구의 노트와 메모지 주문은 대부분 A5 크기인데, 기본값이 없으면 주문마다 `order("note", "A5")`라고 적어야 하고 크기를 빼면 `TypeError`가 나요. `size="A5"`를 기본값으로 정하면 `order("note")`만 적어도 A5로 주문돼요.

### 기본값과 키워드 인자 (6~10쪽)

기본값은 `def order(product_name, size="A5", qty=1):`처럼 매개변수 뒤에 `=`로 적어요. 이 함수를 호출하는 방법에 따라 `size`와 `qty`에 들어가는 값은 다음과 같아요.

| 호출 | `size` | `qty` |
| --- | --- | --- |
| `order("note")` | `"A5"` | `1` |
| `order("note", "A4", 2)` | `"A4"` | `2` |
| `order("note", qty=3)` | `"A5"` | `3` |
| `order(size="A4", product_name="memo")` | `"A4"` | `1` |

`"note"`처럼 값만 적는 인자를 위치 인자, `qty=3`처럼 매개변수 이름을 붙이는 인자를 키워드 인자라고 해요. 위치 인자는 앞 매개변수부터 차례로 들어가요. 그래서 수량을 바꾸려고 `order("note", 3)`이라고 적으면 3이 두 번째 매개변수인 `size`에 들어가요. `size`를 생략하고 수량만 바꾸려면 `qty=3`으로 적어야 해요.

적는 순서에는 규칙이 두 가지 있고, 어기면 `SyntaxError`가 나요. 함수를 만들 때는 기본값이 있는 매개변수를 뒤에 두고, 호출할 때는 키워드 인자를 위치 인자 뒤에 적어요.

2강의 `print(..., sep=" / ")`와 5강의 `sorted(..., reverse=True)`도 키워드 인자였어요. `sep`의 기본값은 빈칸 하나, `reverse`의 기본값은 `False`예요.

### 지역 변수와 전역 변수 (11~15쪽)

```mermaid
flowchart TB
    subgraph G["밖: 노트북 전체 (전역)"]
        A["shop = #quot;우리 문구#quot;"]
        B["count = 0"]
        subgraph L["안: 함수 (지역)"]
            C["total = 9000"]:::hot
            D["매개변수"]:::hot
        end
        A ~~~ C
        B ~~~ D
    end
```

색을 칠한 부분이 지역 변수이고, 매개변수도 지역 변수예요. 지역 변수는 함수를 호출할 때 새로 생기고 함수가 끝나면 사라져서, 밖에서 쓰면 `NameError`가 나요. 함수 안의 값을 밖에서 쓰려면 안에서 `return total`로 반환하고, 밖에서 `total = calc()`로 저장해요. `calc()`만 적으면 반환한 값이 저장되지 않아요.

반대로 함수 안에서는 전역 변수를 읽을 수 있어요. 파이썬은 이름을 함수 안에서 먼저 찾고, 없으면 밖에서 찾아요. 다만 함수 안에서 `price = 5000`처럼 값을 넣으면 바깥 `price`는 그대로 있고, 이름이 같은 지역 변수가 새로 생겨요.

### 바깥 값 바꾸기 (16~18쪽)

방문자 수를 세려고 함수 안에서 `count = count + 1`을 실행하면 `UnboundLocalError`가 나요. 함수 안에 `count =`이 있어서 `count`가 지역 변수로 정해졌는데, 오른쪽에서 1을 더할 `count`에는 아직 값이 없기 때문이에요. 바깥 값을 바꾸는 방법은 두 가지예요.

| 방법 | 함수 | 호출 |
| --- | --- | --- |
| `global` 쓰기 | `global count`<br>`count = count + 1` | `visit()` |
| 반환한 값 저장하기 | `return count + 1` | `count = visit(count)` |

두 방법 모두 세 번 호출하면 `count`가 3이 돼요. 이 강의에서는 두 번째 방법을 권해요. `visit()`만 봐서는 `count`가 바뀌는지 알 수 없지만, `count = visit(count)`라고 적혀 있으면 이 줄에서 바뀐다는 것을 알 수 있어요.

### 리스트와 딕셔너리 넘기기 (19~22쪽)

리스트를 함수에 넘기면 복사되지 않고 같은 리스트가 들어가요. 그래서 함수 안에서 `append`하면 `return`이나 `global`이 없어도 밖의 원본이 바뀌어요.

| 함수 안의 코드 | 밖의 원본 |
| --- | --- |
| `n += 1` (숫자) | 그대로 |
| `cart = ["scissors"]` | 그대로 |
| `cart.append("stamp")` | 바뀌어요 |
| `cart += ["stamp"]` (리스트) | 바뀌어요 |
| `stock["pen"] -= 1` | 바뀌어요 |

`+=`는 숫자나 문자열에 쓰면 새 값을 만들어 저장하고, 리스트에 쓰면 받은 리스트에 값을 추가해요. 원본을 남겨야 하면 `new_cart = cart.copy()`로 복사한 다음 `new_cart`를 고쳐서 반환해요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 매개변수의 기본값 | 자주 쓰는 값을 생략하고, 다른 값이 필요할 때만 적어요 | 인자를 빠뜨려도 오류가 안 나요. A4를 적는 걸 잊으면 A5로 주문돼요 |
| 반환한 값 저장하기 | 값이 바뀌는 줄을 호출하는 쪽에서 찾을 수 있어요 | `count =`을 빼고 `visit(count)`만 적으면 결과가 사라져요 |
| `global` | 인자로 넘기지 않고 바깥 변수를 바꿔요 | 앞에서 실행한 결과가 남아서, 같은 주문도 몇 번째로 계산하는지에 따라 금액이 달라져요 |
| 받은 리스트나 딕셔너리 고치기 | 재고처럼 값이 여러 개인 데이터를 그 자리에서 바꿔요 | 호출한 쪽의 원본이 바뀌어요. 원래 값이 필요하면 미리 복사해야 해요 |

### 선택 기준

| 상황 | 쓰는 방법 | 예 |
| --- | --- | --- |
| 대부분 같은 값을 넣어요 | 기본값 | 노트 크기 A5, 주문 수량 1개, 할인율 0% |
| 빠뜨리면 안 되는 값이에요 | 기본값 없는 매개변수 | 상품 이름, 결제 금액 |
| 여러 함수가 읽기만 하는 값이에요 | 전역 변수 | 쇼핑몰 이름 |
| 숫자를 계산해서 바꿔요 | 인자로 넘기고 `return` | 주문 합계, 방문자 수 |
| 원본을 바꾸는 것이 목적이에요 | 받은 리스트나 딕셔너리 고치기 | 주문이 들어올 때 재고 줄이기 |
| 원본도 나중에 써야 해요 | `copy()`로 복사해서 고치기 | 상품을 하나 추가했을 때의 장바구니를 따로 만들기 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인하고, 위쪽의 `Restart`를 눌러요. 앞 강의 셀에서 만든 `total`이나 `name`이 커널에 남아 있으면, 이번 강의에서 볼 `NameError` 대신 예전 값이 출력돼요.

아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

### 1. 기본값과 키워드 인자

```python
def order(product_name, size="A5", qty=1):
    print(f"{product_name} {size} {qty}개")

order("note")
order("note", "A4", 2)
order("note", qty=3)
order(size="A4", product_name="memo")
# note A5 1개
# note A4 2개
# note A5 3개
# memo A4 1개
```

### 2. 지역 변수를 밖에서 쓰면

```python
def calc():
    total = 4500 * 2
    print("안:", total)

calc()
print("밖:", total)
# 안: 9000
# NameError: name 'total' is not defined
```

이번에는 밖에 `total`을 만들고 다시 호출해요. 다음 셀에 이어서 적어요.

```python
total = 100
calc()
print("밖:", total)
# 안: 9000
# 밖: 100
```

100은 방금 밖에서 만든 `total`의 값이고, 함수 안의 9000과는 상관이 없어요. `NameError`가 나야 하는데 모르는 숫자가 출력되면, 전에 실행한 셀에서 만든 같은 이름의 변수가 남아 있는 거예요. `Restart`를 누르고 첫 셀만 다시 실행하면 `NameError`가 나와요.

함수 안의 값을 밖에서 쓰려면 안에서 `return total`로 반환하고, 밖에서 `total = calc()`로 저장해요.

```python
def calc():
    total = 4500 * 2
    return total

total = calc()
print("밖:", total)
# 밖: 9000
```

### 3. 이름이 같은 지역 변수와 전역 변수

```python
price = 4500

def set_price():
    price = 5000
    print("안:", price)

set_price()
print("밖:", price)
# 안: 5000
# 밖: 4500
```

### 4. global과 return

```python
count = 0

def visit():
    count = count + 1

visit()
# UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

```python
def visit(count):
    return count + 1

count = 0
count = visit(count)
count = visit(count)
count = visit(count)
print(count)
# 3
```

### 5. 넘긴 리스트와 딕셔너리

```python
def add_item(cart, name):
    cart.append(name)

def sell(stock, name):
    stock[name] -= 1

my_cart = ["note"]
add_item(my_cart, "stamp")
print(my_cart)
stock = {"note": 3, "pen": 1}
sell(stock, "pen")
print(stock)
# ['note', 'stamp']
# {'note': 3, 'pen': 0}
```

### 6. 실습: 주문 함수

```python
def take_order(stock, name, qty=1):
    if stock[name] < qty:
        print(f"{name} {qty}개: 재고가 {stock[name]}개뿐이에요")
        return False
    stock[name] -= qty
    print(f"{name} {qty}개 주문 완료")
    return True

stock = {"note": 3, "pen": 1, "stamp": 2}
take_order(stock, "note", 2)
take_order(stock, "pen")
take_order(stock, "pen")
take_order(stock, "stamp", qty=3)
print(stock)
# note 2개 주문 완료
# pen 1개 주문 완료
# pen 1개: 재고가 0개뿐이에요
# stamp 3개: 재고가 2개뿐이에요
# {'note': 1, 'pen': 0, 'stamp': 2}
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `def f(a, b="A5"):` | `b`에 기본값 정하기. 기본값이 있는 매개변수는 뒤에 |
| `f(1)` `f(1, "A4")` | `b`를 빼면 기본값, 넣으면 넣은 값 |
| `f(1, b="A4")` `f(b="A4", a=1)` | 키워드 인자. 순서를 바꿔도 되고, 위치 인자가 있으면 그 뒤에 |
| `print(..., sep=" / ", end=" ")` | `print`의 키워드 인자 (2강) |
| `sorted(xs, reverse=True)` | `sorted`의 키워드 인자 (5강) |
| `global x` | 함수 안에서 바깥 `x`를 바꾸기. 되도록 쓰지 마세요 |
| `x = f(x)` | 인자로 넣고 `return`한 값을 저장해서 바꾸기 |
| `cart.copy()` | 리스트를 복사해서 원본을 그대로 두고 고치기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `SyntaxError: parameter without a default follows parameter with a default` | `def` 줄에서 기본값이 있는 매개변수를 앞에 적었어요. 뒤로 옮겨요 |
| `SyntaxError: positional argument follows keyword argument` | 호출할 때 위치 인자를 키워드 인자 뒤에 적었어요. 앞으로 옮겨요 |
| `TypeError: order() got an unexpected keyword argument 'siz'. Did you mean 'size'?` | 매개변수 이름이 틀렸어요. `def` 줄에 적은 이름과 똑같이 적어요 |
| `TypeError: order() got multiple values for argument 'product_name'` | `order("note", product_name="memo")`처럼 한 매개변수에 값을 두 번 넣었어요. 위치 인자 `"note"`가 이미 첫 번째 매개변수 `product_name`에 들어갔어요. 하나만 남겨요 |
| `NameError: name 'total' is not defined` | 함수 안의 지역 변수를 밖에서 썼어요. 안에 `return total`을 적고, 밖에서 `total = calc()`로 저장해요 |
| `NameError`가 안 나고 다른 숫자가 나와요 | 전에 실행한 셀에서 만든 같은 이름의 변수가 커널에 남아 있어요. `Restart`를 누르고 그 셀만 다시 실행해요 |
| `UnboundLocalError: cannot access local variable 'count' ...` | 함수 안에서 바깥 변수를 바꾸려고 했어요. 인자로 받고 바꾼 값을 `return`해요 |
| 함수 안에서 바꿨는데 밖이 그대로예요 | 안에서 `=`로 새 지역 변수를 만들었어요. 바꾼 값을 `return`하고 `x = f(x)`로 저장해요 |
| 함수에 넘긴 리스트가 바뀌었어요 | 받은 리스트를 `append`로 고쳤어요. 원본을 지키려면 `copy()`로 복사해서 고쳐요 |
| 호출할 때마다 값이 처음으로 돌아가요 | 지역 변수는 호출할 때마다 새로 생겨요. 값을 밖에 두고 인자로 넘겨요 |

`SyntaxError` 메시지 끝에는 셀마다 다른 파일 이름과 줄 번호가 괄호로 붙어요. 슬라이드에서는 그 부분을 빼고 옮겼어요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 함수 안팎 그림, 변수 그림, 리스트를 가리키는 화살표)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-scope-slides.html  배포용 HTML
python-scope-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/scope-demo > /tmp/scope-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-scope-slides.html
node ../tools/export.js slides python-scope-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. 18쪽 왼쪽 셀은 17쪽의 [4]를 다시 보여 준 거예요. "실무 상황"의 두 코드는 슬라이드에 없고 `run_nb.py`의 8번에서 실행해요.

범위: `global`은 쓰는 방법만 짧게 보여 주고 `return`을 권해요. `nonlocal`(함수 안의 함수가 필요해요), `*args`, `**kwargs`, `lambda`, 재귀, 데코레이터, 타입 힌트, docstring, 기본값에 리스트를 넣을 때의 함정은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 8강 · 함수 정의와 반환값](../19-python-functions) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 10강 · 람다와 map, filter →](../21-python-lambda)

<!-- /curriculum:nav -->
