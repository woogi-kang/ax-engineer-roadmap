# 파이썬 프로그래밍 2강 · 문자열과 리스트, for 반복문

> 1강에서는 변수 하나에 값 하나를 저장하고 계산했어요. 이번 강의에서는 주문 확인 메일에 넣을 주문 내역을 만들면서, 문자열을 자르고 변수 값을 문장에 넣어 출력하는 방법을 배워요. 주문 여러 건은 리스트와 튜플에 담고, `for`로 하나씩 꺼내 금액과 합계를 구해요. 예제는 1강에서 쓰던 노트북에 이어서 실행해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/13-python-strings-lists/python-strings-lists-slides.html) · [PDF 받기](https://axroadmap.com/decks/13-python-strings-lists/python-strings-lists-slides.pdf) | [파이썬 프로그래밍 1강 · 변수와 자료형, 연산자](../12-python-basics) | [파이썬 프로그래밍 3강 · 2차원 리스트와 in 연산자](../14-python-2d-lists) |

<!-- /curriculum:top -->

## 학습 목표

- 문자열에서 글자를 꺼내고 자르며, `print()`의 `sep`, `end`와 `\n`, `\t`로 출력 모양을 바꿔요.
- f-string으로 변수 값을 문장에 넣고 칸 수, 소수점 자리, 천 단위 콤마를 지정해요. `%`와 `format()`을 쓴 옛 코드도 읽어요.
- 리스트에 값을 추가하고 삭제하고 정렬하며, 원본을 남겨야 할 때 복사본을 만들어요.
- 바꾸지 않을 값을 튜플로 묶고, 변수 여러 개에 나눠 담아요.
- `split`과 `join`으로 문자열과 리스트를 서로 바꿔요.
- `for`로 주문을 하나씩 꺼내 주문 내역과 합계를 출력해요.
- 오류 메시지의 마지막 줄을 읽고 `IndexError`, `TypeError`, `ValueError`, `SyntaxError`, `IndentationError`의 원인을 찾아요.

## 시작하기 전에

1강에서 쓰던 `hello-uv` 폴더의 `basics.ipynb`에 이어서 적어요. 아래 내용 가운데 기억나지 않는 것이 있으면 오른쪽에 적힌 슬라이드를 먼저 봐요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 변수 할당, `print("설명", 값)`, 타입과 `type()`, `int()` `str()` | 1강 · 1–2파트 |
| 사칙연산과 `+=`, 문자열의 `+`와 `*`, 비교와 `True`·`False` | 1강 · 3–4파트 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–4 | 표지, 오늘의 순서와 준비, 1강에서 배운 방법으로 출력한 주문 세 건, 주문 데이터를 주문 내역으로 만드는 순서 |
| 1. 문자열과 출력 | 5–17 | 따옴표와 `len()`, 인덱스와 `IndexError`, 슬라이싱, `print()`의 `sep` `end`와 `\n` `\t`, 문장에 변수 값을 넣는 세 방식, `%s` `%d`와 f-string, `format()`의 `{0}` `{1}` `{2}`, 칸 수, 소수점, 천 단위 콤마, 표처럼 맞추기, 세 방식 비교, 포맷팅 오류 |
| 2. 리스트, 튜플, for | 18–35 | `[ ]`로 담기, 꺼내기와 자르기, 값 바꾸기와 `sum` `max` `min`, 넣고 빼는 메서드, 찾고 세고 정렬하는 메서드, `[시작:끝:간격]`, 안쪽 리스트, `+` `*` `extend` `sorted` `reverse` `copy` `clear`, `split`과 `join`, 문자열과 리스트 비교, 튜플, 주문 데이터 `orders`, 나눠 담기와 `a, b = b, a`, `for`로 하나씩 꺼내기, `for`로 합계 구하기, 리스트 오류, 콜론과 들여쓰기 오류 |
| 3. 주문 내역 만들기 | 36–38 | 주문 한 줄 칸 맞추기와 한글 머리글, `for`로 주문 내역 한 장, 주문 메모 고치기 |
| 정리 | 39–40 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3쪽)

주문이 들어오면 쇼핑몰은 고객에게 주문 확인 메일을 보내요. 인사말과 표의 모양은 모두 같고 고객 이름과 상품, 금액만 달라요. 지난 메일을 복사해서 고쳐 쓰면 앞 고객의 이름이나 금액이 남은 채로 나갈 수 있어요. 그래서 메일에 넣을 주문 내역을 코드로 출력하려는데, 1강에서 배운 방법만으로는 아래처럼 나와요.

```python
print("note", 4500, 2, 4500 * 2)     # note 4500 2 9000
print("pen", 5000, 1, 5000 * 1)      # pen 5000 1 5000
print("stamp", 6500, 3, 6500 * 3)    # stamp 6500 3 19500
```

상품 이름의 길이가 달라서 숫자가 줄마다 다른 자리에서 시작해요. 게다가 주문이 열 건이면 `print`도 열 줄 써야 해요.

### 배우는 내용 (4쪽)

문자열(str)은 따옴표로 감싼 글자이고, 리스트(list)는 여러 값을 순서대로 담는 자료형이에요. `for`를 쓰면 리스트에서 값을 하나씩 꺼내 값마다 같은 코드를 실행해요. 문자열을 자르고 변수 값을 문장에 넣는 방법부터 익힌 뒤, 주문을 리스트와 튜플에 담고 `for`로 꺼내 합계까지 구해요. 아래 코드에서 중괄호 안의 `:<6`과 `:>7,`은 칸 수와 맞출 방향, 콤마를 정하는 표시이고, 9~17쪽에서 하나씩 배워요.

```python
orders = [("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]
for product, price, qty in orders:
    print(f"{product:<6}{price * qty:>7,}원")
# note    9,000원
# pen     5,000원
# stamp  19,500원
```

### 필요한 이유

주문 데이터와 출력하는 코드를 나눠 두면 주문이 바뀌어도 출력하는 코드는 고치지 않아도 돼요. 위 코드에서는 `orders`에 주문을 추가하면 출력도 한 줄 늘어나고, 수량을 고치면 금액이 다시 계산돼요. 이름에 여섯 칸을 정해 두어서, 이름이 여섯 글자를 넘지 않으면 길이가 달라도 금액의 끝자리가 맞아요. f-string은 보고서에 매출을 `1,234,567원`으로 적거나, 서버 기록에 시각과 요청 주소를 남기거나, 파일 이름에 날짜를 넣을 때도 써요.

### 문자열 자르고 출력하기 (5~8쪽)

`word = "python"`일 때의 결과예요. 글자의 자리를 나타내는 번호를 인덱스라고 하고, 0부터 세요. `[시작:끝]`으로 일부를 잘라 내는 문법은 슬라이싱이라고 해요.

| 코드 | 결과 | 설명 |
| --- | --- | --- |
| `word[0]`, `word[-1]` | `'p'`, `'n'` | 첫 글자와 마지막 글자. 음수는 뒤에서부터 세요 |
| `word[0:2]` | `'py'` | 0번부터 2번 앞까지. 2번 글자는 들어가지 않아요 |
| `word[2:]` | `'thon'` | 2번부터 끝까지 |
| `word[6]` | `IndexError` | 번호가 5번까지만 있어서 오류가 나요 |

주문 번호가 `"20261102-015"`라면 `[0:8]`로 잘라 날짜 `20261102`만 꺼낼 수 있어요. `print`는 값 사이에 빈칸을 넣고, 다 출력한 뒤에 줄을 바꿔요. `sep="-"`를 추가하면 값 사이에 빈칸 대신 `-`가 들어가요. `end=" "`를 추가하면 줄을 바꾸는 대신 빈칸을 넣어서 다음 `print`의 출력이 같은 줄에 이어져요. 따옴표 안의 `\n`은 줄바꿈, `\t`는 탭이에요.

### 문장에 변수 값 넣기 (9~17쪽)

`name = "kim"`, `count = 3`일 때 아래 세 코드의 결과는 모두 `kim님, 주문 3건`이에요.

| 방식 | 코드 | 설명 |
| --- | --- | --- |
| `%` 포맷팅 | `"%s님, 주문 %d건" % (name, count)` | 가장 오래된 방식이에요. `%s`는 글자 자리, `%d`는 정수 자리이고, 뒤 괄호의 값이 순서대로 들어가요 |
| `format()` | `"{0}님, 주문 {1}건".format(name, count)` | 파이썬 2.6과 3.0부터 있어요. 0부터 세는 번호로 값을 고르고, 같은 번호를 여러 번 써도 돼요 |
| f-string | `f"{name}님, 주문 {count}건"` | 파이썬 3.6부터 있어요. 변수 이름이나 계산식을 중괄호 안에 바로 적어요 |

중괄호 안에 콜론을 적고 그 뒤에 칸 수와 소수점 자리, 콤마를 정해요. 끝에 적는 `d`는 정수로, `f`는 실수로 출력하라는 뜻이에요. 콜론 뒤에 적는 방법은 `format()`과 f-string이 같아요. 아래는 `pi = 3.141592`, `price = 1234567`, `fee = 35000`일 때의 결과예요.

| f-string | `%` 포맷팅 | 결과 | 설명 |
| --- | --- | --- | --- |
| `f"[{42:5d}]"` | `"[%5d]" % 42` | `[   42]` | 다섯 칸. 숫자는 오른쪽에 맞춰요 |
| `f"[{42:<5d}]"` | `"[%-5d]" % 42` | `[42   ]` | 다섯 칸, 왼쪽 맞춤 |
| `f"[{42:05d}]"` | `"[%05d]" % 42` | `[00042]` | 빈칸을 0으로 채워요 |
| `f"[{'kim':>5}]"` | `"[%5s]" % "kim"` | `[  kim]` | 글자는 따로 정하지 않으면 왼쪽에 맞춰져서 `>`를 적어요 |
| `f"{pi:.2f}"` | `"%.2f" % pi` | `3.14` | 소수점 아래 두 자리까지 반올림해요 |
| `f"{price:,}"` | 없음 | `1,234,567` | 천 단위 콤마 |
| `f"[{fee:8,}]"` | 없음 | `[  35,000]` | 콤마까지 합쳐 여덟 칸 |

### 리스트 만들고 고치기 (18~27쪽)

`cart = ["note", "pen"]`에서 시작해 한 줄씩 이어서 실행한 결과예요. `append`처럼 리스트 이름 뒤에 점을 찍고 쓰는 함수를 메서드라고 해요.

| 코드 | 실행한 뒤의 `cart` | 하는 일 |
| --- | --- | --- |
| `cart.append("stamp")` | `['note', 'pen', 'stamp']` | 맨 뒤에 추가해요 |
| `cart.insert(0, "scissors")` | `['scissors', 'note', 'pen', 'stamp']` | 0번 자리에 넣고 나머지를 뒤로 밀어요 |
| `cart.remove("pen")` | `['scissors', 'note', 'stamp']` | 맨 앞의 `pen` 하나를 지워요. 없으면 `ValueError`가 나요 |
| `last = cart.pop()` | `['scissors', 'note']` | 맨 뒤 값을 빼서 `last`에 담아요. `pop(0)`은 0번 값을 빼요 |
| `cart[0] = "tape"` | `['tape', 'note']` | 0번 값을 바꿔요 |

`len`은 담긴 값의 개수를 구하고, `sum`, `max`, `min`은 숫자가 담긴 리스트에서 합계, 최댓값, 최솟값을 구해요. `scores = [70, 95, 80, 95]`일 때 `scores.count(95)`는 95의 개수인 `2`이고, `scores.index(80)`은 80이 있는 자리 번호인 `2`예요. `95 in scores`는 95가 들어 있는지 확인하는 식이라 결과가 `True`예요. 꺼내고 자르는 방법은 문자열과 같아요. `[시작:끝:간격]`처럼 셋째 숫자를 적으면 간격도 정해요. `scores[::2]`는 하나씩 건너뛴 `[70, 80]`이고, `scores[::-1]`은 거꾸로 꺼낸 `[95, 80, 95, 70]`이에요.

`sort`는 값을 정렬하고, `extend`는 다른 리스트의 값을 뒤에 모두 추가해요. `reverse`는 순서를 거꾸로 바꾸고, `clear`는 리스트를 비워요. 이 네 메서드와 `append`는 원래 리스트만 바꾸고 결과로 나오는 값이 없어요. 그래서 `b = a.sort()`로 적으면 `a`만 정렬되고 `b`에는 값이 없다는 뜻의 `None`이 들어가요. 큰 수부터 정렬할 때는 `a.sort(reverse=True)`로 적고, 정렬하기 전의 순서도 필요하면 새 리스트를 만드는 `b = sorted(a)`를 써요. `a + b`와 `a * 2`도 새 리스트를 만들어요.

`backup = cart`로 적으면 리스트가 복사되지 않고 두 이름이 같은 리스트를 가리켜요. `cart.clear()`로 비우면 `backup`도 비니까, 따로 남겨 두려면 `backup = cart.copy()`로 적어요.

쉼표로 이어진 문자열은 `"note,pen".split(",")`으로 잘라 리스트 `['note', 'pen']`으로 만들어요. 반대로 `" / ".join(cart)`는 리스트의 값 사이에 ` / `를 넣어 문자열 하나로 이어요.

### 주문 한 건을 튜플로 묶기 (28~30쪽)

튜플은 `("note", 4500, 2)`처럼 여러 값을 소괄호로 묶은 자료형이고, 만든 뒤에는 값을 바꿀 수 없어요. 주문 한 건을 튜플 하나로 묶고, 여러 건은 그 튜플을 리스트에 담아요. 앞에서 만든 `orders`에서 `orders[1]`은 두 번째 주문이고, `orders[1][0]`은 그 주문의 0번 값인 `'pen'`이에요. 번호만으로는 가격인지 수량인지 알기 어려우니 `product, price, qty = orders[2]`처럼 변수에 나눠 담아요. 그러면 `price * qty`로 금액 `19500`을 구할 수 있어요.

왼쪽의 변수 수와 튜플의 값 수가 다르면 `ValueError`가 나요. 같은 문법으로 `a, b = b, a`라고 적으면 두 변수의 값을 맞바꿔요.

### for로 반복하기 (31~37쪽)

`for product, price, qty in orders:`는 주문을 한 건씩 꺼내 변수 세 개에 나눠 담고, 아래에 네 칸 들여 쓴 줄을 주문마다 실행해요. 고객 이름과 합계를 넣어 주문 확인 메일의 본문을 출력하면 다음과 같아요.

```python
name = "kim"
total = 0
print(f"{name}님, 주문해 주셔서 감사합니다.")
for product, price, qty in orders:
    print(f"{product:<10}{qty:>3}개{price * qty:>10,}원")
    total += price * qty
print(f"{'합계':<13}{total:>10,}원")
# kim님, 주문해 주셔서 감사합니다.
# note        2개     9,000원
# pen         1개     5,000원
# stamp       3개    19,500원
# 합계               33,500원
```

`total = 0`은 `for` 앞에 한 번만 적어요. `for` 안에 넣으면 주문마다 0으로 돌아가서 합계가 마지막 주문 금액인 19,500원으로 나와요. 다른 고객의 메일을 만들 때는 `name`과 `orders`만 바꿔서 다시 실행해요.

파이썬은 한글 한 글자를 한 칸으로 세지만 화면에서는 두 칸을 차지해요. 주문 줄에서 금액 앞까지의 너비는 이름 10칸, 수량 3칸, `개` 2칸을 합쳐 15칸이에요. `합계`도 화면에서 15칸을 차지하게 하려면 한글 글자 수인 2를 빼고 `<13`으로 적어요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| f-string | 값이 들어갈 자리에 변수 이름이 있어서 `%`처럼 값의 순서를 맞추지 않아도 돼요 | 그 줄을 실행할 때 값이 바로 들어가서, 문장의 틀만 먼저 저장해 둘 수 없어요 |
| 리스트 | 값을 추가하고 지우고 정렬할 수 있어요 | `b = a`로 적으면 `b`를 고칠 때 `a`도 함께 바뀌어요 |
| 튜플 | 값을 바꾸려고 하면 `TypeError`가 나서 주문 금액이 실수로 바뀌지 않아요 | 하나만 고치려 해도 `list()`로 바꾸거나 새로 만들어야 해요 |

### 선택 기준

| 하려는 일 | 쓰는 것 |
| --- | --- |
| 장바구니처럼 개수와 내용이 계속 바뀌는 값 저장 | 리스트 |
| 상품·가격·수량, 연·월·일처럼 함께 묶어 두고 바꾸지 않을 값 저장 | 튜플 |
| 새 코드에서 변수 값을 문장에 넣기 | f-string |
| 문장의 틀을 먼저 저장해 두고 값은 나중에 넣기 | `format()` |
| 값이 몇 개든 하나씩 꺼내 같은 작업 반복 | `for` |
| 가격표처럼 상품 이름으로 찾을 값 저장 | 리스트 대신 4강에서 배울 딕셔너리 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 1강에서 쓰던 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 아래 코드를 한 블록씩 새 셀에 적고 `Shift+Enter`로 실행해요. `#` 뒤에 적은 주석은 실제로 실행한 출력이에요.

### 1. 문자열과 출력

```python
word = "python"
print(word[0])      # p
print(word[-1])     # n
print(word[0:2])    # py
print(word[2:])     # thon

print("kim", "lee", sep="-")    # kim-lee
print("hello", end=" ")
print("world")                  # hello world
print("첫째 줄\n둘째 줄")
# 첫째 줄
# 둘째 줄
```

```python
product = "볼펜"
price = 5000
qty = 2
print("주문내역은 : %s, %d, %d" % (product, price, qty))          # 주문내역은 : 볼펜, 5000, 2
print("주문내역은 : {0}, {1}, {2}".format(product, price, qty))   # 주문내역은 : 볼펜, 5000, 2
print(f"주문내역은 : {product}, {price}, {qty}")                  # 주문내역은 : 볼펜, 5000, 2
print(f"{product} {qty}개, 합계 {price * qty:,}원")               # 볼펜 2개, 합계 10,000원
```

```python
pi = 3.141592
print("%0.2f" % pi)       # 3.14
print(f"{pi:.2f}")        # 3.14
print("[%5d]" % 42)       # [   42]
print(f"[{42:5d}]")       # [   42]

price = 1234567
print(f"{price:,}원")     # 1,234,567원
fee = 35000
print(f"[{fee:8,}]")      # [  35,000]
```

### 2. 리스트, 튜플, for

```python
cart = ["note", "pen"]
cart.append("stamp")
cart.insert(0, "scissors")
cart.remove("pen")
print(cart)          # ['scissors', 'note', 'stamp']
last = cart.pop()
first = cart.pop(0)
print(last, first)   # stamp scissors
print(cart)          # ['note']
```

```python
nums = [10, 20, 30, 40, 50, 60]
print(nums[1:4])    # [20, 30, 40]
print(nums[::2])    # [10, 30, 50]
print(nums[::-1])   # [60, 50, 40, 30, 20, 10]
words = "note,pen,stamp".split(",")
print(" / ".join(words))   # note / pen / stamp

scores = [70, 95, 80, 95]
print(scores.count(95))   # 2
print(scores.index(80))   # 2
scores.sort(reverse=True)
print(scores)             # [95, 95, 80, 70]
```

`same = cart`와 `saved = cart.copy()`를 함께 적고 `cart`에만 값을 추가한 뒤 두 변수를 비교해요.

```python
cart = ["note", "pen"]
same = cart
saved = cart.copy()
result = cart.append("stamp")
print(same)     # ['note', 'pen', 'stamp']
print(saved)    # ['note', 'pen']
print(result)   # None
```

```python
orders = [("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]
print(len(orders))                    # 3
print(orders[1][0])                   # pen
product, price, qty = orders[2]
print(f"{product} {qty}개, {price * qty:,}원")   # stamp 3개, 19,500원

total = 0
for product, price, qty in orders:
    total += price * qty
    print(product, total)
print("합계:", total)
# note 9000
# pen 14000
# stamp 33500
# 합계: 33500
```

### 3. 주문 내역 만들기

`for` 안의 두 줄이 주문마다 실행되니 주문이 늘어도 이 셀은 고치지 않아도 돼요. 제목에 쓴 `^25`는 25칸의 가운데에 맞추라는 뜻이에요.

```python
print("=" * 33)
print(f"{'우리 문구 주문 내역':^25}")
print("=" * 33)
print(f"{'상품명':<7}{'단가':>6}{'수량':>3}{'금액':>8}")
print("-" * 33)
total = 0
for product, price, qty in orders:
    print(f"{product:<10}{price:>8,}{qty:>5}{price * qty:>10,}")
    total += price * qty
print("-" * 33)
print(f"{'합계':<6}{total:>25,}")
print("=" * 33)
# =================================
#        우리 문구 주문 내역
# =================================
# 상품명        단가 수량      금액
# ---------------------------------
# note         4,500    2     9,000
# pen          5,000    1     5,000
# stamp        6,500    3    19,500
# ---------------------------------
# 합계                       33,500
# =================================
```

쉼표로 이어 적은 주문 메모를 리스트로 바꿔 고친 뒤 다시 문자열 하나로 이어요.

```python
memo = "pen,stamp,pen,note,pen"
items = memo.split(",")
items.remove("note")
items.append("scissors")
print(f"주문 {len(items)}건, pen {items.count('pen')}개")   # 주문 5건, pen 3개
items.sort()
print(" / ".join(items))   # pen / pen / pen / scissors / stamp
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `word[0:2]` | 0번부터 2번 앞까지 잘라요 |
| `f"{price:,}원"`, `f"{pi:.2f}"` | 천 단위 콤마를 넣거나 소수점 아래 두 자리까지 출력해요 |
| `f"{product:<10}{price:>8,}"` | 이름은 열 칸 왼쪽 맞춤, 가격은 여덟 칸 오른쪽 맞춤으로 출력해요 |
| `prices.append(3000)` | 맨 뒤에 하나 추가해요 |
| `cart.remove("pen")`, `cart.pop()` | `remove`는 맨 앞의 `pen` 하나를 지우고, `pop`은 맨 뒤 값을 빼요 |
| `scores.sort()`, `sorted(scores)` | `sort`는 원래 리스트를 작은 수부터 정렬하고, `sorted`는 정렬한 새 리스트를 만들어요 |
| `cart.copy()` | 따로 고칠 복사본을 만들어요 |
| `text.split(",")`, `" / ".join(words)` | `split`은 쉼표에서 잘라 리스트로 바꾸고, `join`은 리스트의 값을 문자열 하나로 이어요 |
| `product, price, qty = orders[2]` | 튜플 값을 변수 세 개에 나눠 담아요 |
| `for product, price, qty in orders:` | 주문을 한 건씩 꺼내 들여 쓴 줄을 반복해요 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `IndexError: string index out of range`<br>`IndexError: list index out of range` | 없는 번호예요. 번호는 0부터 `len(값) - 1`까지라서 값이 세 개면 마지막 번호는 2예요 |
| `TypeError: not enough arguments for format string` | `%s`, `%d` 자리보다 뒤에 적은 값이 모자라요. 값을 더 적거나 f-string으로 바꿔요 |
| `ValueError: unsupported format character ','` | `%`에는 콤마 옵션이 없어요. `f"{price:,}"`로 써요 |
| `ValueError: list.remove(x): x not in list` | 리스트에 없는 값을 지우려 했어요. `값 in 리스트`로 먼저 확인해요 |
| `ValueError: too many values to unpack (expected 2, got 3)`<br>`ValueError: not enough values to unpack (expected 3, got 2)` | 왼쪽 변수의 수와 튜플의 값 수가 달라요. too many는 변수가, not enough는 값이 모자라요. `product, price, qty`처럼 수를 맞춰요. 첫 번째 메시지의 `got 3`은 파이썬 3.14부터 나와요 |
| `AttributeError: 'NoneType' object has no attribute 'append'` | `cart = cart.append("scissors")`로 적어서 `cart`가 `None`이 됐어요. 앞의 `cart =`를 지워요 |
| 한쪽 리스트만 고쳤는데 다른 쪽도 바뀌어요 | `c = a`로 적으면 두 이름이 같은 리스트를 가리켜요. `c = a.copy()`로 적어요 |
| `TypeError: 'tuple' object does not support item assignment`<br>`TypeError: 'str' object does not support item assignment` | 튜플과 문자열은 값을 바꿀 수 없어요. 바꿀 값은 리스트에 담고, 문자열은 새로 만들어요 |
| `SyntaxError: expected ':'` | `for` 줄 끝에 콜론을 빠뜨렸어요 |
| `IndentationError: expected an indented block after 'for' statement on line 1` | 반복할 줄을 네 칸 들여 써요 |
| 합계가 마지막 주문 금액으로 나와요 | `total = 0`을 `for` 안에 넣었어요. `for` 앞으로 옮겨요 |
| 한글 머리글만 자리가 밀려요 | 한글은 화면에서 두 칸을 차지해요. 칸 수에서 한글 글자 수를 빼거나 머리글을 영어로 적어요 |
| `ValueError: Unknown format code 'd' for object of type 'str'` | 글자 값에 정수용 `d`를 적었어요. `type()`으로 타입을 확인하고 `int()`로 바꾸거나 `d`를 지워요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  cells.py         슬라이드에 나오는 노트북 셀 전부 (파트마다 한 목록)
  run_nb.py        cells.py의 셀을 파트마다 새 커널로 실행하고 outputs.json에 저장
  outputs.json     실제 실행 결과 (gen.py가 읽어요)
  demo.sh          hello-uv를 새로 만들고 run_nb.py로 셀을 실행
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 강조, 글자 칸, 리스트 칸, 주문 내역)
python-strings-lists-slides.html  배포용 HTML
python-strings-lists-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요. 슬라이드 HTML을 직접 고치지 말고 셀은 `cells.py`, 장은 `gen.py`를 고친 뒤 다시 만들어요. 셀을 고쳤으면 `demo.sh`부터 다시 돌려 `outputs.json`을 새로 만들어요.

```bash
bash tools/demo.sh /tmp/strings-lists-demo > /tmp/strings-lists-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-strings-lists-slides.html
node ../tools/export.js slides python-strings-lists-slides.pdf
```

셀 출력은 `tools/demo.sh`가 uv 0.11.32로 hello-uv를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 슬라이드의 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄과 괄호 안의 위치 표시를 빼고 마지막 줄만 옮겼어요. demo.sh 환경의 커널은 Python 3.14였어요. f-string은 이 챕터 1파트에서 처음 배우고, `for`는 2파트에서 처음 배워요. `input()`, `if`, `range()`는 아직 배우지 않아서 쓰지 않았어요. 주문 내역 출력의 한글은 슬라이드에서 영어 두 칸 너비로 그렸어요.

2026-11-08에 덱을 다시 짰어요. 장 구성은 Stageshow 원칙(장마다 주인공 하나, 코드에 붙인 설명, 같은 색 짝, 값이 날아가는 움직임)을, 강조는 맨 위 `tools/HIGHLIGHT.md`를 따랐어요. 2026-11-09에 새 플레이어의 강조 기법으로 다시 입혔어요. 줄 스포트라이트(인덱스, 콤마), 실행 막대(for 반복), 값 바뀜(리스트 칸, total), 흐리게 하기(메서드, 메모 예제), 흔들기(튜플 자물쇠, 오류), 키 누름(for 오류), 숫자 올라가기(주문 내역 합계), 같은 색 짝(포맷 자리와 값), 차례로 나오기(목차, 문제 해결 표)를 장마다 골라 썼어요. 글자가 한 자씩 찍히는 효과는 쓰지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 1강 · 변수와 자료형, 연산자](../12-python-basics) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 3강 · 2차원 리스트와 in 연산자 →](../14-python-2d-lists)

<!-- /curriculum:nav -->
