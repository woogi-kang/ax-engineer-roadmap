# 파이썬 프로그래밍 8강 · 함수 정의와 반환값

> 할인 계산 코드를 결제 화면과 주문 확인 메일에 따로 적어 두면, 한쪽만 고쳤을 때 두 금액이 달라져요. 이번 강의에서는 `def`를 써서 이런 계산을 함수 하나로 만들고 필요한 곳마다 호출해요. 함수에 값을 넘기고 `return`으로 결과를 받는 방법, `print`와 `return`의 차이를 익힌 다음 4~6강에서 쓴 쇼핑몰 코드를 함수로 바꿔 봐요. 기본값과 지역 변수, 전역 변수는 9강에서 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/19-python-functions/python-functions-slides.html) · [PDF 받기](https://axroadmap.com/decks/19-python-functions/python-functions-slides.pdf) | [파이썬 프로그래밍 7강 · 반복문 (while, break)](../18-python-while) | [파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위](../20-python-scope) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 같은 계산을 여러 번 복사하면 고칠 때 어떤 문제가 생기는지 설명하고, 그 계산을 함수로 만들어요.
- `def 이름():`으로 함수를 만들고(정의), `이름()`으로 실행해요(호출). 정의만 하면 본문이 실행되지 않는다는 점을 설명해요.
- 매개변수가 하나인 함수와 여러 개인 함수를 만들고, 호출할 때 인자를 순서대로 넣어요.
- 함수가 `return`으로 반환한 값을 변수에 담거나 다음 계산에 쓰고, `print`와 `return`의 차이를 설명해요.
- `return`이 없는 함수는 무엇을 반환하는지, `return` 아래에 적은 줄은 왜 실행되지 않는지 설명해요.
- `return a, b`로 값 두 개를 반환하고 `x, y = 함수()`로 나눠 받아요.
- 호출할 때 괄호를 빠뜨리거나 인자 수를 잘못 넣은 코드, `None`으로 계산해 `TypeError`가 난 코드, 정의하기 전에 호출해 `NameError`가 난 코드를 고쳐요.

## 시작하기 전에

1~7강에서 쓰던 `hello-uv` 폴더의 `basics.ipynb`를 이어서 써요. 아래 내용이 기억나지 않으면 오른쪽에 적힌 강의를 먼저 다시 보세요.

| 알고 있어야 하는 것 | 배운 곳 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 변수 이름 규칙, Restart | 터미널과 Git 11강 |
| f-string과 천 단위 콤마, 리스트, `for`, `len` `sum` `sorted`, 튜플 꺼내 담기 | 2강 |
| 딕셔너리 `prices["pen"]`, `None` | 4강 |
| `if`, `elif`, `else` | 6강 |
| `range`, `while`, `break` | 7강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 고객마다 복사한 합계 계산, `len` `sorted` `sum`에 넣는 값과 나오는 결과, 처음 만드는 함수 `hello` |
| 2. 정의와 호출 | 7–9 | `def` 문의 다섯 부분, 정의만 했을 때 출력이 없는 이유, 호출했을 때의 실행 순서 |
| 3. 매개변수와 인자 | 10–12 | 매개변수가 하나인 `greet(name)`, 두 개인 `order(product_name, qty)`, 인자의 순서를 바꿔 넣은 결과 |
| 4. return | 13–17 | 호출한 곳으로 값 반환하기, `print`와 `return`의 차이, `return`이 없는 함수와 `None`, `return`에서 끝나는 함수, 값 두 개를 반환하는 `return a, b` |
| 5. 오류와 함정 | 18–22 | 괄호를 빠뜨린 호출, 인자 수가 맞지 않는 호출, `return` 아래에 적은 줄, 출력만 하는 함수로 계산하기, 정의하기 전에 호출하기 |
| 6. 실습 | 23–26 | 장바구니 총액, 주문할 수 있는지 True나 False로 반환하기, 6강에서 만든 성적 등급과 할인 결제를 함수로 바꾸기 |
| 정리 | 27–28 | 자주 나는 오류와 고치는 법, 한 장 요약 |

## 핵심 개념

### 실무 상황

쇼핑몰에서 상품을 주문하면 결제 화면과 주문 확인 메일에 같은 결제 금액이 나와야 해요. 그래서 처음 개발할 때 결제 화면의 할인 계산 코드를 메일 파일에도 그대로 복사했어요. 얼마 뒤 할인율이 5%에서 10%로 올랐는데, 결제 화면만 고치고 메일 쪽은 빠뜨렸어요.

```python
total = 15500

# 결제 화면. 10%로 고쳤어요
print(total - total * 10 // 100)    # 13950

# 주문 확인 메일. 아직 5%예요
print(total - total * 5 // 100)     # 14725
```

고객은 13,950원을 결제했는데 메일에는 14,725원이라고 적혔어요. 두 파일 모두 문제없이 실행되기 때문에, 할인 계산을 복사해 둔 곳이 더 있는지 알려면 파일을 하나씩 열어 봐야 해요.

### 배우는 내용 (5~6쪽)

함수(function)는 코드 여러 줄을 묶어 이름을 붙이고, 그 이름으로 실행하는 기능이에요. 2강에서 쓴 `len`, `sorted`, `sum`도 함수예요. 괄호에 값을 넣으면 함수마다 정해진 계산을 하고, 그 결과가 나와요.

| 넣는 값 | 함수 | 나오는 결과 |
| --- | --- | --- |
| `["note", "stamp"]` | `len` | `2` |
| `[6500, 4500, 5000]` | `sorted` | `[4500, 5000, 6500]` |
| `[4500, 6500]` | `sum` | `11000` |

이번에는 `def`로 함수를 직접 만들어요. 값을 넘기고 결과를 받는 방법을 익힌 다음, 장바구니 합계와 할인 계산을 함수로 바꿔 봐요.

### 필요한 이유 (4, 23쪽)

할인 계산을 함수 하나로 만들어 결제 화면과 메일에서 함께 쓰면, 할인율이 바뀌어도 그 함수만 고치면 돼요. 슬라이드에 나오는 장바구니 합계 계산도 함수로 만들면 복사할 때보다 할 일이 줄어요.

| | 계산을 복사했을 때 | 함수로 만들었을 때 |
| --- | --- | --- |
| 고객이 한 명 늘면 | 계산 4줄을 다시 복사해요 | 호출하는 한 줄을 추가해요 |
| 할인 규칙이 생기면 | 복사한 곳을 모두 찾아 고쳐요 | 함수 하나만 고쳐요 |

### 정의하고 호출하기 (7~9쪽)

함수를 만드는 일을 정의, 만들어 둔 함수를 실행하는 일을 호출이라고 해요. `def` 줄 아래에 4칸 들여쓴 코드는 함수의 본문이고, 호출할 때마다 실행돼요.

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

`def`에서는 본문을 저장하기만 하고 실행하지 않아서, `첫 번째 고객`이 가장 먼저 출력됐어요. 본문은 `hello()`에서 실행되고, 본문이 끝나면 그다음 줄인 `print("다음 고객")`으로 넘어가요.

`def`보다 먼저 호출하면 `hello`가 아직 없는 이름이라서 `NameError`가 나요. 괄호 없이 `hello`만 적어도 함수가 실행되지 않으니, 넣을 값이 없더라도 괄호는 적어야 해요.

### 함수에 값 넘기기 (10~12쪽)

`def` 줄의 괄호 안에 적은 이름을 매개변수, 호출할 때 괄호에 넣는 값을 인자라고 해요. 아래 함수의 매개변수는 `product_name`과 `qty`예요. 이 함수를 `order("pen", 2)`로 호출하면 `"pen"`과 `2`가 인자예요.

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

인자는 적은 순서대로 매개변수에 들어가요. 개수가 맞지 않으면 `TypeError`가 나지만, 순서를 바꿔 넣으면 오류 없이 `2 pen개`처럼 틀린 문장이 출력돼요.

### 결과 반환하기 (13~15쪽)

함수에서 계산한 값을 호출한 자리로 보내는 일을 반환이라고 하고, 반환할 값은 `return` 뒤에 적어요. 반환한 값은 변수에 담거나 다음 계산에 쓸 수 있어요. 반면 `print`는 화면에 출력만 해서, 화면에 9000이 보여도 변수에는 9000이 담기지 않아요.

| | `print(4500 * qty)`만 있는 `show` | `return 4500 * qty`가 있는 `calc` |
| --- | --- | --- |
| `x = 함수(2)`를 실행하면 화면에 | `9000`이 출력돼요 | 아무것도 출력되지 않아요 |
| 그때 `x`에 담기는 값 | `None` | `9000` |
| `함수(2) + 1000` | `TypeError` | `10000` |

`return`이 없는 함수는 값이 없다는 뜻의 `None`을 반환해요. 오류 메시지에는 `None` 대신 자료형 이름인 `NoneType`이 나와요. `NoneType`이 보이면 호출한 함수에 `return`이 빠졌는지 확인하세요.

### return으로 함수 끝내기 (16~17, 20쪽)

`return`을 만나면 함수가 바로 끝나서, 그 아래에 적은 줄은 실행되지 않아요.

```python
def check(stock):
    if stock == 0:
        return "품절"
    return "주문 가능"
```

`check(0)`은 `if` 조건에 맞아서 `"품절"`을 반환하고 거기서 끝나요. `check(3)`은 조건에 맞지 않아서 마지막 줄까지 내려가 `"주문 가능"`을 반환하고요.

반복문과 함께 쓸 때는 `return`의 들여쓰기를 꼭 확인하세요. 합계를 구하는 함수에서 `return total`을 `for` 안쪽에 적으면, 첫 번째 가격만 더하고 함수가 끝나요.

합계와 개수처럼 결과가 두 개 필요할 때는 `return sum(prices), len(prices)`처럼 쉼표로 이어 적어요. 두 값은 튜플 하나로 묶여 나와요. 이 함수의 이름이 `summary`라면 `total, n = summary(prices)`라고 적어 변수 두 개에 나눠 담아요.

### 실무 예제 (26쪽)

실무 상황에 나온 할인 계산을 함수 두 개로 나눴어요. `discount_rate`에서 할인율을 정하고, `pay`에서 그 할인율로 결제 금액을 계산해요.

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

결제 화면과 메일에서 모두 `pay(15500)`을 호출하면 금액은 똑같이 14,725원이에요. 10,000원 이상일 때의 할인율을 10%로 올리려면 `return 5`를 `return 10`으로 고치면 돼요. 한 줄만 고쳐도 두 곳의 금액이 함께 13,950원으로 바뀌어요.

### 장단점

**장점**

- 할인 규칙을 한 번만 고치면 `pay`를 호출하는 모든 곳의 금액이 함께 바뀌어요.
- 결제 화면을 띄우지 않고도 계산이 맞는지 확인할 수 있어요. `pay`에 할인이 없는 8,000원, 5% 할인되는 15,500원, 10% 할인되는 22,000원을 하나씩 넣어 보면 돼요.

**단점**

- 함수를 잘못 고치면 그 함수를 호출하는 모든 곳에서 금액이 틀리게 나와요. 그래서 고친 뒤에는 할인 구간마다 금액을 넣어 다시 확인해야 해요.
- `pay(total)`이라고 적힌 줄만 봐서는 할인율을 알 수 없어서, 함수를 정의한 곳을 찾아가 읽어야 해요. 함수를 잘게 나눌수록 찾아갈 곳도 늘어나요.

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 같은 계산을 두 곳 이상에서 써요 | 함수로 만들어요 | 결제 금액, 장바구니 합계 |
| 한 곳에서만 쓰지만, 여러 값을 넣어 결과를 확인하고 싶어요 | 함수로 만들어요 | 점수로 등급 정하기 |
| 한 번만 실행하는 짧은 코드예요 | 그대로 둬요 | 가격표를 한 번 출력하기 |
| 계산식은 같지만 나중에 따로 바뀔 규칙이에요 | 함수를 따로 만들어요 | 지금은 둘 다 5%인 할인율과 적립률 |

## 실습

VS Code로 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위에 보이는 커널이 `.venv`인지 확인한 다음, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. `#`으로 시작하는 줄은 실제로 실행해서 나온 출력이에요.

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

다 했으면 `Ctrl+S`(Mac은 `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `def 이름():` | 함수 만들기(정의). 다음 줄부터 4칸 들여써서 본문을 적어요 |
| `이름()` | 함수 실행하기(호출) |
| `def 이름(a, b):` | 매개변수가 두 개인 함수 만들기 |
| `이름(1, 2)` | 인자를 순서대로 넣어 호출하기 |
| `return 값` | 값을 반환하고 함수 끝내기 |
| `None` | `return`이 없는 함수가 반환하는 값 |
| `return a, b` | 값 두 개를 튜플로 반환하기 |
| `x, y = 이름()` | 반환한 값 두 개를 변수에 나눠 담기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `<function hello at 0x...>`가 나와요 | 괄호를 빠뜨려서 함수가 실행되지 않았어요. `hello()`처럼 괄호를 적어요. `0x` 뒤 숫자는 실행할 때마다 달라요 |
| `TypeError: order() missing 1 required positional argument: 'qty'` | 인자가 모자라요. `def` 줄에 적힌 매개변수 수만큼 넣어요 |
| `TypeError: order() takes 2 positional arguments but 3 were given` | 인자가 더 많아요. `def` 줄의 매개변수가 몇 개인지 세어 보고 그만큼만 넣어요 |
| `NameError: name 'welcome' is not defined` | `def` 셀보다 먼저 호출했어요. `def` 셀을 먼저 실행해요 |
| 함수의 결과가 `None`이에요 | 함수에 `return`이 없으면 `print` 대신 `return`을 써요. `return`이 `if` 안에만 있다면 조건이 False일 때 `None`을 반환하니, 맨 아래에 나머지 경우의 `return`을 적어요 |
| 합계를 구했는데 첫 번째 값만 나와요 | `return total`이 `for` 안에 있어서 첫 번째 반복에서 함수가 끝났어요. `return`의 들여쓰기를 `for`와 맞춰요 |
| `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'` | 함수가 반환한 `None`으로 계산했어요. 함수에서 `print` 대신 `return`을 써요 |
| `return` 아래의 `print`가 실행되지 않아요 | `return`에서 함수가 끝났어요. `print`를 `return` 위로 옮겨요 |
| `2 pen개`처럼 값이 서로 바뀌어 나와요 | 인자를 넣은 순서가 `def` 줄과 달라요. 매개변수 순서에 맞춰 넣어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 줄 옆 설명, 인자가 매개변수에 들어가는 그림, 실행 순서 번호)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-functions-slides.html  배포용 HTML
python-functions-slides.pdf   슬라이드 PDF
```

슬라이드를 검사하고 HTML과 PDF로 만드는 도구(`check.js`, `build_player.js`, `export.js`)는 여러 강의가 함께 쓰기 때문에 [tools/](../tools)에 있어요. 아래 명령은 이 강의 폴더에서 실행해요.

슬라이드 HTML은 직접 고치지 말고 `gen.py`를 고친 뒤 다시 만들어요. 장마다 코드 셀 하나를 크게 두고, 설명은 카드 대신 줄 옆에 짧게 적었어요. 강조 효과는 [tools/HIGHLIGHT.md](../tools/HIGHLIGHT.md)의 상황별 표에서 장마다 알맞은 것을 골랐어요. 실행 순서에는 실행 막대(9쪽), 고친 코드에는 코드 모핑(12, 18, 21쪽), 값이 바뀌는 곳에는 값 바꾸기(13, 21쪽), print와 return 비교에는 배경 흐리기(14쪽), 합계에는 숫자 올라가기(23쪽)를 썼어요. 클릭은 한 장에 다섯 번을 넘지 않고, 글자가 한 자씩 나타나는 효과는 쓰지 않아요.

```bash
bash tools/demo.sh /tmp/func-demo > /tmp/func-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-functions-slides.html
node ../tools/export.js slides python-functions-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널을 띄워 위에서부터 차례로 실행했기 때문에 셀 번호도 파트마다 [1]부터 시작해요. 오류가 난 셀은 Traceback에서 마지막 줄만 옮겼어요. 22쪽의 `NameError` 두 셀은 따로 띄운 새 커널에서 실행했어요.

18쪽 `print(hello)`의 `0x` 뒤 숫자는 함수가 저장된 메모리 위치라서 실행할 때마다 달라요. 수강생 화면에 다른 숫자가 나와도 괜찮다고 알려 주세요.

범위: 기본값, 키워드 인자, 지역 변수와 전역 변수, `global`, 리스트를 넘겼을 때 원본이 바뀌는 일은 9강에서 다뤄요. `*args`, `**kwargs`, `lambda`, 재귀, 데코레이터, 타입 힌트, docstring은 다루지 않아요. 6파트에 나오는 `calc_total(cart, prices)`의 매개변수 `prices`는 함수 밖의 `prices`와 이름이 같은데, 이름이 같아도 되는 이유는 9강에서 설명해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 7강 · 반복문 (while, break)](../18-python-while) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위 →](../20-python-scope)

<!-- /curriculum:nav -->
