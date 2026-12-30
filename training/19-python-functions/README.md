# 파이썬 프로그래밍 8강 · 함수 정의와 반환값

> 할인 계산 코드가 결제 화면과 주문 확인 메일에 따로 적혀 있으면, 한 곳만 고쳤을 때 두 금액이 달라져요. 이번 강의에서는 이런 계산을 `def`로 함수 하나로 만들고, 필요한 곳에서 호출해요. 함수에 값을 넘기고 `return`으로 결과를 받는 방법과 `print`와 `return`의 차이를 익힌 뒤, 4~6강에서 쓴 쇼핑몰 코드를 함수로 바꿔요. 기본값과 지역 변수, 전역 변수는 9강에서 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/19-python-functions/python-functions-slides.html) · [PDF 받기](https://axroadmap.com/decks/19-python-functions/python-functions-slides.pdf) | [파이썬 프로그래밍 7강 · 반복문 (while, break)](../18-python-while) | [파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위](../20-python-scope) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 같은 계산을 여러 번 복사하면 고칠 때 어떤 문제가 생기는지 설명하고, 그 계산을 함수로 만들어요.
- `def 이름():`으로 함수를 만들고(정의), `이름()`으로 실행해요(호출). 정의만 하면 본문이 실행되지 않는다는 걸 알아요.
- 매개변수를 하나나 여러 개 적고, 호출할 때 인자를 순서대로 넣어요.
- `return`으로 값을 반환해 변수에 담거나 계산에 쓰고, `print`와 `return`의 차이를 설명해요.
- `return`이 없으면 `None`을 반환하고, `return`을 만나면 함수가 바로 끝난다는 걸 알아요.
- `return a, b`로 값 두 개를 반환하고 `x, y = 함수()`로 나눠 받아요.
- 괄호 빼기, 인자 수가 다를 때의 `TypeError`, `return` 아래에 적은 줄, `None`으로 계산하기, 정의하기 전에 호출할 때의 `NameError`를 고쳐요.

## 시작하기 전에

1~7강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 변수 이름 규칙, Restart | 터미널과 Git 11강 |
| f-string과 천 단위 콤마, 리스트, `for`, `len` `sum` `sorted`, 튜플 꺼내 담기 | 2강 |
| 딕셔너리 `prices["pen"]`, `None` | 4강 |
| `if`, `elif`, `else` | 6강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 고객마다 복사한 합계 계산, `len` `sorted` `sum`에 넣는 값과 결과, 가장 짧은 `def hello():` |
| 2. 정의와 호출 | 7–9 | `def` 문의 다섯 부분, 정의만 하면 출력이 없는 이유, 호출했을 때의 실행 순서 |
| 3. 매개변수와 인자 | 10–12 | 매개변수 하나 `greet(name)`, 여러 개 `order(product_name, qty)`, 인자의 순서를 바꿨을 때 |
| 4. return | 13–17 | 호출한 곳으로 값 반환하기, `print`와 `return` 비교, `return`이 없으면 `None`, `return`을 만나면 바로 끝, `return a, b` |
| 5. 오류와 함정 | 18–22 | 괄호 빼기, 인자 수가 다른 `TypeError`, `return` 아래 줄, 출력만 하는 함수로 계산하기, 정의하기 전에 호출하는 `NameError` |
| 6. 실습 | 23–26 | 장바구니 총액, 주문할 수 있는지 True와 False로 반환하기, 6강의 성적 등급, 6강의 할인 결제를 함수 두 개로 |
| 정리 | 27–28 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

쇼핑몰의 결제 화면과 주문 확인 메일은 같은 결제 금액을 보여 줘요. 처음 만들 때 결제 화면의 할인 계산 코드를 메일 파일에도 그대로 복사해 뒀어요. 얼마 뒤 할인율이 5%에서 10%로 바뀌었는데 결제 화면만 고치고 메일은 빠뜨렸어요.

```python
total = 15500

# 결제 화면. 10%로 고쳤어요
print(total - total * 10 // 100)    # 13950

# 주문 확인 메일. 아직 5%예요
print(total - total * 5 // 100)     # 14725
```

고객은 13,950원을 결제했는데 메일에는 14,725원이 적혔어요. 두 파일 모두 문제없이 실행되기 때문에, 같은 계산이 어느 파일에 더 있는지는 직접 찾아봐야 해요.

### 배우는 내용 (5~6쪽)

함수(function)는 코드 여러 줄에 이름을 붙여 두고 그 이름으로 실행하는 기능이에요. 값을 넣으면 정해진 일을 하고 결과를 내놓아요. 2강에서 쓴 `len`, `sorted`, `sum`도 함수예요.

| 넣는 값 | 함수 | 결과 |
| --- | --- | --- |
| `["note", "stamp"]` | `len` | `2` |
| `[6500, 4500, 5000]` | `sorted` | `[4500, 5000, 6500]` |
| `[4500, 6500]` | `sum` | `11000` |

이 강의에서는 함수를 `def`로 직접 만들어요. 함수에 값을 넘기고 결과를 받는 방법을 익힌 다음, 장바구니 합계와 할인 계산을 함수로 바꿔요.

### 필요한 이유 (4, 23쪽)

할인 계산을 함수로 만들어 결제 화면과 메일에서 함께 쓰면, 할인율이 바뀌었을 때 함수만 고치면 돼요. 슬라이드의 장바구니 합계 계산으로 비교하면 차이는 다음과 같아요.

| | 계산을 복사했을 때 | 함수로 만들었을 때 |
| --- | --- | --- |
| 고객이 한 명 늘면 | 계산 4줄을 다시 복사해요 | 호출하는 한 줄을 추가해요 |
| 할인 규칙이 생기면 | 복사한 곳을 모두 찾아 고쳐요 | 함수 하나를 고쳐요 |

### 정의하고 호출하기 (7~9쪽)

함수를 만드는 것을 정의, 만든 함수를 실행하는 것을 호출이라고 해요. `def` 줄 아래에 4칸 들여쓴 코드가 함수의 본문이에요.

```python
def hello():
    print("어서 오세요")

print("첫 번째 고객")
hello()
print("다음 고객")
# 첫 번째 고객
# 어서 오세요
# 다음 고객
```

파이썬은 `def`를 만나면 본문을 저장만 하고 실행하지 않아요. `hello()`에서 본문을 실행하고, 끝나면 바로 다음 줄인 `print("다음 고객")`으로 넘어가요. `def`보다 먼저 호출하면 아직 없는 이름이라서 `NameError`가 나요. 괄호를 빼고 `hello`만 적으면 함수가 실행되지 않으니, 넣을 값이 없어도 괄호는 적어야 해요.

### 함수에 값 넘기기 (10~12쪽)

`def` 줄의 괄호에 적은 이름을 매개변수, 호출할 때 넣는 값을 인자라고 해요. 아래에서 `product_name`과 `qty`가 매개변수이고 `"pen"`과 `2`가 인자예요.

```python
def order(product_name, qty):
    print(f"{product_name} {qty}개 주문 받았어요")
```

| 호출 | 결과 |
| --- | --- |
| `order("pen", 2)` | `pen 2개 주문 받았어요` |
| `order(2, "pen")` | `2 pen개 주문 받았어요` |
| `order("pen")` | `TypeError`. `qty`에 넣을 값이 없어요 |
| `order("pen", 2, "red")` | `TypeError`. 매개변수는 두 개인데 인자가 세 개예요 |

인자는 적은 순서대로 매개변수에 들어가요. 개수가 다르면 오류로 알려 주지만, 순서가 바뀐 것은 파이썬이 알 수 없어서 `2 pen개`처럼 잘못된 결과가 그대로 나와요.

### 결과 반환하기 (13~15쪽)

`return`은 뒤에 적은 값을 함수를 호출한 자리로 보내요. 이것을 값을 반환한다고 해요. `print`는 화면에 출력만 하기 때문에, 화면에 9000이 보여도 그 값을 변수에 담거나 계산에 쓸 수 없어요.

| | `print(4500 * qty)`만 있는 `show` | `return 4500 * qty`가 있는 `calc` |
| --- | --- | --- |
| `x = 함수(2)`를 실행하면 화면에 | `9000`이 출력돼요 | 아무것도 출력되지 않아요 |
| 그때 `x`에 담기는 값 | `None` | `9000` |
| `함수(2) + 1000` | `TypeError` | `10000` |

`return`이 없는 함수는 값이 없다는 뜻의 `None`을 반환해요. 오류 메시지에 `NoneType`이 나오면 호출한 함수에서 `return`이 빠졌는지 확인하세요.

### return으로 함수 끝내기 (16~17, 20쪽)

함수는 `return`을 만나는 순간 끝나고, 그 아래 줄은 실행하지 않아요.

```python
def check(stock):
    if stock == 0:
        return "품절"
    return "주문 가능"
```

`check(0)`은 첫 번째 `return`에서 끝나서 `"품절"`을 반환해요. `check(3)`은 조건에 맞지 않아 아래로 내려가 `"주문 가능"`을 반환하고요. 반복문에서 `return`을 쓸 때는 들여쓰기를 확인해야 해요. 합계를 구하는 `for` 안에 `return total`을 넣으면 첫 번째 가격만 더하고 함수가 끝나요.

합계와 개수처럼 결과가 두 개 필요하면 `return sum(prices), len(prices)`로 적어요. 두 값이 튜플로 묶여 나오니 `total, n = summary(prices)`처럼 나눠 받을 수 있어요.

### 실무 예제 (26쪽)

처음에 본 할인 계산을 함수 두 개로 나눴어요. `discount_rate`는 할인율을 정하고, `pay`는 그 할인율로 결제 금액을 계산해요.

```python
def discount_rate(total):
    if total >= 20000:
        return 10
    elif total >= 10000:
        return 5
    return 0

def pay(total):
    rate = discount_rate(total)
    return total - total * rate // 100

print(pay(8000), pay(15500), pay(22000))    # 8000 14725 19800
```

결제 화면과 메일에서 모두 `pay(15500)`을 호출하면 금액이 14,725원으로 같아요. 10,000원 이상의 할인율을 10%로 올릴 때는 `return 5`를 `return 10`으로 고쳐요. 그러면 두 곳 모두 13,950원으로 바뀌어요.

### 장단점

**장점**

- 할인 규칙을 한 번 고치면 `pay`를 호출하는 모든 화면의 금액이 함께 바뀌어요.
- 화면을 열지 않고 계산만 확인할 수 있어요. 할인이 없는 8,000원, 5%인 15,500원, 10%인 22,000원을 `pay`에 하나씩 넣어 보면 돼요.

**단점**

- 함수를 잘못 고치면 호출하는 모든 곳의 금액이 함께 틀려요. 고친 뒤에는 할인 구간마다 금액을 넣어 다시 확인해야 해요.
- `pay(total)`만 읽어서는 할인율을 알 수 없어요. 함수가 정의된 곳을 찾아가야 하고, 함수를 잘게 나눌수록 찾아갈 곳이 늘어나요.

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 같은 계산을 두 곳 이상에서 써요 | 함수로 만들어요 | 결제 금액, 장바구니 합계 |
| 한 곳에서만 쓰지만 여러 값을 넣어 확인하고 싶어요 | 함수로 만들어요 | 점수로 등급 정하기 |
| 한 번만 실행하는 짧은 코드예요 | 그대로 둬요 | 가격표를 한 번 출력하기 |
| 지금은 식이 같지만 따로 바뀔 규칙이에요 | 함수를 따로 만들어요 | 둘 다 5%인 할인율과 적립률 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 본 뒤, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

### 1. 함수를 만들고 호출하기

```python
def hello():
    print("어서 오세요")

hello()
hello()
# 어서 오세요
# 어서 오세요
```

### 2. 매개변수와 인자

```python
def order(product_name, qty):
    print(f"{product_name} {qty}개 주문 받았어요")

order("pen", 2)
order(2, "pen")
# pen 2개 주문 받았어요
# 2 pen개 주문 받았어요
```

### 3. print와 return

```python
def show(qty):
    print(4500 * qty)

def calc(qty):
    return 4500 * qty

a = show(2)
b = calc(2)
print("a:", a)
print("b:", b)
print(b + 1000)
# 9000
# a: None
# b: 9000
# 10000
```

### 4. return이 없으면 None

```python
def hi():
    print("안녕")

print(hi())
# 안녕
# None
```

### 5. return에서 함수 끝내기

```python
def check(stock):
    if stock == 0:
        return "품절"
    return "주문 가능"

print(check(0))
print(check(3))
# 품절
# 주문 가능
```

### 6. 실습: 장바구니 총액

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}

def calc_total(cart, prices):
    total = 0
    for name in cart:
        total += prices[name]
    return total

cart1 = ["note", "stamp"]
cart2 = ["pen", "pen", "stamp"]
print(f"합계 {calc_total(cart1, prices):,}원")
print(f"합계 {calc_total(cart2, prices):,}원")
# 합계 11,000원
# 합계 16,500원
```

### 7. 실습: 할인 결제

```python
def discount_rate(total):
    if total >= 20000:
        return 10
    elif total >= 10000:
        return 5
    return 0

def pay(total):
    rate = discount_rate(total)
    sale = total * rate // 100
    return total - sale

print(pay(8000))
print(pay(15500))
print(pay(22000))
# 8000
# 14725
# 19800
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `def 이름():` | 함수 만들기(정의). 다음 줄부터 4칸 들여써서 본문을 적어요 |
| `이름()` | 함수 실행하기(호출) |
| `def 이름(a, b):` | 매개변수 두 개 적기 |
| `이름(1, 2)` | 인자를 순서대로 넣기 |
| `return 값` | 값을 반환하고 함수 끝내기 |
| `None` | `return`이 없는 함수가 반환하는 값 |
| `return a, b` | 값 두 개를 튜플로 반환하기 |
| `x, y = 이름()` | 반환한 값을 나눠 담기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `<function hello at 0x...>`가 나와요 | 괄호를 빼서 함수가 실행되지 않았어요. `hello()`처럼 괄호를 적어요. `0x` 뒤 숫자는 실행할 때마다 달라요 |
| `TypeError: order() missing 1 required positional argument: 'qty'` | 인자를 덜 넣었어요. `def` 줄에 적힌 매개변수 수만큼 넣어요 |
| `TypeError: order() takes 2 positional arguments but 3 were given` | 인자를 더 넣었어요. `def` 줄의 매개변수가 몇 개인지 확인해요 |
| `NameError: name 'welcome' is not defined` | `def` 셀보다 먼저 호출했어요. `def` 셀을 먼저 실행해요 |
| 함수의 결과가 `None`이에요 | 함수에 `return`이 없어요. `print` 대신 `return`을 써요. `return`이 `if` 안에만 있으면 조건이 False일 때 `None`을 반환해요. 맨 아래에 나머지 경우의 `return`을 적어요 |
| 합계가 첫 값만 나와요 | `return total`이 `for` 안에 있어서 첫 번째 반복에서 함수가 끝났어요. `return`의 들여쓰기를 `for`와 맞춰요 |
| `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'` | `None`으로 계산했어요. 함수에서 `print` 대신 `return`을 써요 |
| `return` 아래의 `print`가 실행되지 않아요 | `return`에서 함수가 끝났어요. `print`를 `return` 위로 옮겨요 |
| `2 pen개`처럼 값이 서로 바뀌어 나와요 | 인자 순서가 `def` 줄과 달라요. 매개변수 순서대로 넣어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 줄 옆 설명, 인자가 매개변수로 이동하는 그림, 실행 순서 번호)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-functions-slides.html  배포용 HTML
python-functions-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요. 장마다 코드 셀 하나를 크게 두고, 설명은 카드 대신 줄 옆 짧은 글로 달았어요. 강조는 장마다 [tools/HIGHLIGHT.md](../tools/HIGHLIGHT.md) 상황별 표에서 골랐어요. 실행 순서는 실행 막대(9쪽), 고친 코드는 코드 모핑(12, 18, 21쪽), 값이 바뀌는 곳은 값 바꾸기(13, 21쪽), print와 return 비교는 배경 흐리기(14쪽), 합계는 숫자 올라가기(23쪽)처럼 상황마다 달라요. 장마다 클릭은 다섯 번 이하이고, 글자가 한 자씩 나타나는 효과는 쓰지 않아요.

```bash
bash tools/demo.sh /tmp/func-demo > /tmp/func-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-functions-slides.html
node ../tools/export.js slides python-functions-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. 22쪽의 `NameError` 두 셀은 따로 띄운 새 커널에서 실행했어요.

18쪽 `print(hello)`의 `0x` 뒤 숫자는 함수가 저장된 메모리 위치라서 실행할 때마다 달라요. 수강생 화면과 달라도 괜찮다고 알려 줘요.

범위: 기본값, 키워드 인자, 지역 변수와 전역 변수, `global`, 리스트를 넘겼을 때 원본이 바뀌는 일은 9강에서 다뤄요. `*args`, `**kwargs`, `lambda`, 재귀, 데코레이터, 타입 힌트, docstring은 다루지 않아요. 6파트에서 `calc_total(cart, prices)`의 매개변수 `prices`는 함수 밖의 `prices`와 이름이 같아요. 이름이 같아도 괜찮은 이유는 9강에서 설명해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 7강 · 반복문 (while, break)](../18-python-while) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위 →](../20-python-scope)

<!-- /curriculum:nav -->
