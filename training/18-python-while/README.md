# 파이썬 프로그래밍 7강 · 반복문 (while, break)

> 결제가 끝났는지 몇 번이나 확인해야 할지, 사용자가 비밀번호를 몇 번 만에 맞힐지는 코드를 쓸 때 알 수 없어요. 이번 강의에서는 이렇게 횟수를 모르는 일을 `while`로 반복하고, 필요하면 `break`로 끝내거나 `continue`로 건너뛰어요. `range()`와 `enumerate()`로 번호를 만드는 방법도 배우고, 합계와 최댓값은 직접 구한 다음 `sum()`, `max()`의 결과와 비교해요. 예제는 1~6강에서 쓰던 노트북에 이어서 실행해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/18-python-while/python-while-slides.html) · [PDF 받기](https://axroadmap.com/decks/18-python-while/python-while-slides.pdf) | [파이썬 프로그래밍 6강 · 조건문 (if)](../17-python-if) | [파이썬 프로그래밍 8강 · 함수 정의와 반환값](../19-python-functions) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 횟수를 미리 알 수 없는 일을 골라내고, 그런 일에 `for` 대신 `while`을 쓰는 이유를 설명해요.
- `range(5)`, `range(1, 6)`, `range(0, 10, 2)`, `range(5, 0, -1)`을 `list()`로 확인하고, 끝 숫자가 빠진다는 것을 설명해요.
- `for i in range(len(xs))`와 `enumerate(xs)`로 번호와 값을 함께 꺼내요.
- `while`에서 시작값, 조건, 값을 바꾸는 줄을 찾고, 무한 반복을 멈춰요.
- `break`로 반복을 끝내고 `continue`로 이번 차례만 건너뛰어요. `while True`와 `break`를 함께 써요.
- 합계, 개수, 최댓값을 반복으로 직접 구하고 `sum()`, `count()`, `max()`와 비교해요.
- 반복 안에 반복을 넣어 표를 만들고, 안쪽 `break`는 안쪽 반복만 끝낸다는 것을 확인해요.
- 반복 중인 리스트에서 값을 지우는 실수, 들여쓰기를 한 단계 잘못 넣은 실수, `range(len(xs) + 1)`로 없는 번호를 꺼내는 실수를 고쳐요.

## 시작하기 전에

1~6강에서 쓰던 `hello-uv` 폴더의 `basics.ipynb`를 그대로 써요. 아래는 앞에서 이미 배운 내용이라 다시 설명하지 않으니, 기억이 안 나면 적힌 강의를 먼저 보세요.

| 필요한 내용 | 배운 곳 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| `+=`, `-=` | 1강 |
| 리스트, `for`, f-string 칸 맞추기, `print`의 `end`, `sum` `max` `min` `count` | 2강 |
| 2차원 리스트 `scores[i][j]` | 3강 |
| 딕셔너리 값 바꾸기 `stock[o] -= 1` | 4강 |
| `if`, `elif`, `else` | 6강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 10000원으로 스프링노트를 세 개 사서 남은 돈이 음수가 되는 `for`, `for`와 `while`의 실행 순서 그림, `while`로 몇 개 살 수 있는지 구하기 |
| 2. range와 번호 | 7–11 | `range(5)`와 `list()`, 시작과 끝과 간격, 거꾸로 세기, `for i in range(3):`, `range(len(products))`와 직접 번호 세기, `enumerate(products, 1)` |
| 3. while | 12–15 | 시작값, 조건 확인, 실행, 값 바꾸기, 재고가 0이 될 때까지 주문 받기와 한 번도 실행하지 않는 `while`, 무한 반복과 멈추는 방법(■, Interrupt, `Ctrl+C`), `for`와 `while` 고르기 |
| 4. break와 continue | 16–20 | 같은 주문 리스트에서 품절을 만나면 끝내기(`break`)와 품절만 건너뛰기(`continue`), 1부터 5까지 반복하며 다음에 실행되는 줄 비교, `continue`를 `if`, `else`로 바꿔 쓰기, `while True`와 `break` |
| 5. 합계와 중첩 반복 | 21–26 | 합계와 `sum()`, 조건에 맞는 값을 세고 모으기, 최댓값과 `max()` `min()`, 구구단 2·3단, 3강의 성적표를 행과 열 번호로, 안쪽 `break` |
| 6. 자주 하는 실수와 실습 | 27–33 | 반복하면서 `remove`, 들여쓰기 한 단계 차이 세 가지, `range(len(products) + 1)`의 `IndexError`, 재고가 모자랄 때까지 주문 받기, 처음 품절에서 주문 멈추기, 구구단 표, 숫자 맞히기 |
| 정리 | 34–35 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

고객이 결제 버튼을 누르면 쇼핑몰 서버는 카드 승인을 대신 처리하는 결제 대행사에 결제가 끝났는지 물어봐요. 바로 "완료"라는 응답이 올 때도 있지만, "처리 중"을 몇 번 받은 뒤에야 끝날 때도 있어요. 아래는 2강에서 배운 `for`로 세 번 확인하는 코드예요. 실제로 물어보는 대신, 확인할 때마다 받을 응답을 `replies`에 순서대로 적어 뒀어요.

```python
replies = ["처리 중", "처리 중", "처리 중", "완료"]
for i in [0, 1, 2]:
    print(f"{i + 1}번째 확인: {replies[i]}")
# 1번째 확인: 처리 중
# 2번째 확인: 처리 중
# 3번째 확인: 처리 중
```

이 결제는 네 번째 확인에서 끝나는데 코드가 세 번만 확인하고 멈춰서, 고객은 돈을 냈는데도 주문은 결제 대기로 남아요. 확인 횟수를 열 번으로 늘려도, 열한 번째에 끝나는 결제에서는 같은 문제가 생겨요.

### 배우는 내용 (5~6쪽)

`while`은 조건이 `True`인 동안 들여쓴 줄을 반복하는 문법이에요. 몇 번 반복할지 적는 대신 반복을 계속할 조건을 적어요. 아래 코드는 응답이 "완료"가 아닌 동안 다음 응답으로 넘어가요.

```python
i = 0
while replies[i] != "완료":
    i += 1
print(f"{i + 1}번째 확인에서 결제가 끝났어요")
# 4번째 확인에서 결제가 끝났어요
```

`for`에서는 리스트를 적는 대신 `range()`로 횟수를 정하고, `enumerate()`로 번호와 값을 함께 꺼내요. 그다음 `break`와 `continue`로 반복을 도중에 끝내거나 건너뛰고, 합계와 최댓값을 직접 구해 봐요.

### 필요한 이유 (4, 6쪽)

10000원으로 4500원짜리 스프링노트를 몇 개 살 수 있는지 구할 때도 횟수를 미리 적을 수 없어요. 한 개씩 사면서 세면 반복한 횟수가 곧 답이기 때문이에요. 세 번으로 정해 둔 `for`와 조건을 적은 `while`로 각각 계산하면 남은 돈이 달라져요.

| 코드 | 반복한 횟수 | 남은 돈 |
| --- | :---: | ---: |
| `for n in [1, 2, 3]:` | 3번 | -3500원 |
| `while money >= 4500:` | 2번 | 1000원 |

`for`는 돈이 모자라도 적어 둔 세 번을 모두 실행해요. `while`은 한 개를 사기 전에 매번 4500원 이상 남았는지 확인하고, 모자라면 더 사지 않고 멈춰요.

### range로 횟수 정하기 (7~11쪽)

횟수를 알 때는 `for`와 `range()`를 써요. `range()`는 일정한 간격으로 숫자를 만들어요. `for i in range(10):`이라고 적으면 `i`에 0부터 9까지 차례로 들어가면서 열 번 반복해요.

| 코드 | 만들어지는 숫자 |
| --- | --- |
| `range(5)` | 0, 1, 2, 3, 4 |
| `range(1, 6)` | 1, 2, 3, 4, 5 |
| `range(0, 10, 2)` | 0, 2, 4, 6, 8 |
| `range(5, 0, -1)` | 5, 4, 3, 2, 1 |

괄호 안에는 시작, 끝, 간격을 차례로 적고, 숫자를 하나만 적으면 0부터 시작해요. 2강에서 리스트를 `[시작:끝:간격]`으로 자를 때처럼 끝에 적은 숫자는 빠져요. 그래서 1부터 5까지 필요한데 `range(1, 5)`라고 적으면 4에서 끝나요.

상품 이름 앞에 번호를 붙이려면 값과 번호가 함께 필요해요. `for i in range(len(products)):`로 번호를 만든 다음 `products[i]`로 값을 꺼내도 되고, `for i, name in enumerate(products, 1):`로 둘을 한 번에 꺼내도 돼요. `enumerate`의 두 번째 자리에 적은 1은 번호를 1부터 세라는 뜻이고, 적지 않으면 0부터 세요.

### while로 반복하기 (12~14쪽)

재고가 있는 동안 주문을 한 건씩 받는 코드예요.

```python
stock = 3                 # 시작값
while stock > 0:          # 조건
    stock -= 1            # 값 바꾸기
    print(f"주문 받았어요. 남은 재고 {stock}")
print("품절이에요")
```

`while`은 들여쓴 줄을 실행하기 전에 조건부터 확인해요. 재고가 0이 되면 `stock > 0`이 `False`라서 반복을 끝내고 `품절이에요`를 출력해요. 처음부터 재고가 0이었다면 주문을 한 건도 받지 않아요.

`stock -= 1`을 빠뜨리면 재고가 계속 3이라서 반복이 끝나지 않는데, 이것을 무한 반복이라고 해요. 노트북에서는 셀 왼쪽의 ■ 버튼이나 위쪽의 Interrupt를 눌러 멈추고, 터미널에서는 `Ctrl+C`(Mac `control+C`)를 눌러요.

### break와 continue로 끝내거나 건너뛰기 (16~20쪽)

주문을 하나씩 처리하다가 품절 상품을 만났을 때, 어느 쪽을 쓰는지에 따라 남은 주문의 처리가 달라져요.

| 코드 | 하는 일 | 품절 상품을 만났을 때 |
| --- | --- | --- |
| `break` | 가장 가까운 반복 하나를 바로 끝내요 | 그 뒤의 주문은 확인하지 않아요 |
| `continue` | 이번 차례의 남은 줄을 건너뛰고 다음 차례로 가요 | 품절 상품만 빼고 나머지 주문을 받아요 |

`while`에서 `continue`를 쓸 때는 `continue` 위에서 값을 먼저 바꿔야 해요. `for`는 반복할 때마다 다음 값으로 넘어가지만, `while`에서는 번호를 직접 늘려야 해서 그 줄이 아래에만 있으면 함께 건너뛰기 때문이에요. 아래는 5개 넘게 주문한 고객을 건너뛰는 코드예요. `continue` 위의 `i += 1`을 빼면 `2번 고객은 건너뛰어요`가 끝없이 출력돼요.

```python
orders = [2, 9, 1]
i = 0
while i < len(orders):
    if orders[i] > 5:
        print(f"{i + 1}번 고객은 건너뛰어요")
        i += 1
        continue
    print(f"{i + 1}번 고객 {orders[i]}개")
    i += 1
# 1번 고객 2개
# 2번 고객은 건너뛰어요
# 3번 고객 1개
```

### 합계와 최댓값 구하기 (21~23쪽)

합계, 개수, 최댓값은 구하는 순서가 같아요. 반복하기 전에 변수에 시작값을 넣고, 값을 하나씩 꺼내면서 그 변수를 바꿔요. 아래 표의 `prices`는 `[4500, 5000, 6500, 4500]`이에요.

| 구하는 값 | 직접 쓴 코드 | 한 줄로 쓰면 |
| --- | --- | --- |
| 합계 `20500` | `total = 0`, 반복 안에서 `total += p` | `sum(prices)` |
| 4500원인 상품 수 `2` | `n = 0`, `if p == 4500:` 안에서 `n += 1` | `prices.count(4500)` |
| 5000원 이상인 상품 수 `2` | `n = 0`, `if p >= 5000:` 안에서 `n += 1` | `count()`는 같은 값만 세서 쓸 수 없어요 |
| 가장 비싼 가격 `6500` | `big = prices[0]`, 더 큰 값을 만나면 `big = p` | `max(prices)` |

`total = 0`을 `for` 안에 적으면 상품마다 합계가 0으로 돌아가서 마지막 상품의 가격만 남아요. 4500원, 5000원, 6500원을 더해 16000원이 나와야 하는데 6500원이 나와요.

### 반복 중인 리스트에서 값 지우기 (27쪽)

주문 목록에서 볼펜(`pen`)을 모두 지우려고 `for` 안에서 `remove`를 썼는데 하나가 남았어요.

```python
orders = ["pen", "pen", "note", "pen", "stamp"]
for o in orders:
    if o == "pen":
        orders.remove(o)
print(orders)    # ['note', 'pen', 'stamp']
```

0번 pen을 지우면 뒤의 값이 한 자리씩 앞으로 당겨져서 1번이던 pen이 0번이 돼요. `for`는 0번을 이미 확인했으니 다음으로 1번 note를 꺼내고, 당겨진 pen은 확인하지 않아요. 그다음 2번 pen을 꺼냈을 때도 `remove`는 리스트의 맨 앞에서부터 찾기 때문에, 0번 pen이 지워지고 뒤쪽 pen이 남아요. 모두 지우려면 원래 리스트는 그대로 두고, 남길 값만 새 리스트에 `append`하세요.

### 실무 예제

로그인 화면에서 비밀번호를 맞히면 바로 로그인하고, 세 번 틀리면 더 입력하지 못하게 막는 코드예요. 두 경우 모두 `break`로 반복을 끝내요. `pins`에는 사용자가 차례로 입력한 값을 적어 뒀어요.

```python
pins = ["1111", "2222", "3333", "1234"]
for count, pin in enumerate(pins, 1):
    if pin == "1234":
        print("로그인했어요")
        break
    print(f"{count}번 틀렸어요")
    if count == 3:
        print("더 시도할 수 없어요")
        break
# 1번 틀렸어요
# 2번 틀렸어요
# 3번 틀렸어요
# 더 시도할 수 없어요
```

네 번째 값이 맞는 비밀번호지만, 세 번째에서 반복이 끝나서 확인하지 않아요. 맨 앞에서 본 결제 확인에도 이렇게 최대 횟수를 정해 둬야 해요. 결제 대행사가 계속 "처리 중"만 보내면 `while`이 끝나지 않기 때문이에요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `for` | 값을 바꾸는 줄을 적지 않아도 다음 값으로 넘어가요. 1부터 3까지 출력하는 데 두 줄이면 돼요 | 횟수나 꺼낼 값이 정해져 있어야 해요 |
| `while` | 횟수를 몰라도 조건만 알면 반복할 수 있어요 | 시작값과 값을 바꾸는 줄을 직접 적어서 1부터 3까지 출력하는 데 네 줄이 필요해요. 값을 바꾸는 줄을 빠뜨리면 끝나지 않아요 |
| `while True`와 `break` | 끝낼 조건을 반복 중간에서 확인할 수 있어요 | 첫 줄에 조건이 없어서, 언제 끝나는지 알려면 안쪽의 `break`를 찾아야 해요 |

### 선택 기준 (15쪽)

| 하려는 일 | 쓰는 코드 | 예 |
| --- | --- | --- |
| 리스트의 값을 하나씩 처리해요 | `for` | 주문마다 확인 메일 보내기 |
| 합계나 최댓값만 구해요 | `sum()`, `max()` | 주문 금액 합계 |
| 횟수가 정해져 있어요 | `for`와 `range()` | 구구단 2단부터 9단까지 출력하기 |
| 최대 횟수가 있고, 그 전에 끝날 수도 있어요 | `for`와 `break` | 비밀번호를 세 번까지만 입력받기 |
| 횟수는 모르고 끝낼 조건만 알아요 | `while` | 재고가 떨어질 때까지 주문 받기 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 코드 블록마다 새 셀에 적고 `Shift+Enter`로 실행해요. `#` 뒤에 적은 것은 실제로 나온 출력이에요.

### 1. while로 몇 개 살 수 있는지 구하기

```python
money = 10000
count = 0
while money >= 4500:
    money -= 4500
    count += 1
print(f"{count}개, 남은 돈 {money}원")
# 2개, 남은 돈 1000원
```

### 2. range와 enumerate

```python
print(list(range(5)))            # [0, 1, 2, 3, 4]
print(list(range(1, 6)))         # [1, 2, 3, 4, 5]
print(list(range(5, 0, -1)))     # [5, 4, 3, 2, 1]
products = ["note", "pen", "stamp"]
for i, name in enumerate(products, 1):
    print(f"{i}. {name}")
# 1. note
# 2. pen
# 3. stamp
```

### 3. break와 continue

```python
orders = ["note", "stamp", "pen", "scissors", "stamp"]
soldout = ["pen"]
for o in orders:
    if o in soldout:
        print(f"{o} 품절, 주문을 멈춰요")
        break
    print(f"{o} 주문 받았어요")
print("끝")
# note 주문 받았어요
# stamp 주문 받았어요
# pen 품절, 주문을 멈춰요
# 끝
```

같은 셀에서 `break`를 `continue`로, 메시지의 `주문을 멈춰요`를 `건너뛰어요`로 바꾸면 pen만 건너뛰고 scissors와 stamp까지 주문을 받아요.

```python
for o in orders:
    if o in soldout:
        print(f"{o} 품절, 건너뛰어요")
        continue
    print(f"{o} 주문 받았어요")
print("끝")
# note 주문 받았어요
# stamp 주문 받았어요
# pen 품절, 건너뛰어요
# scissors 주문 받았어요
# stamp 주문 받았어요
# 끝
```

`break`를 만나면 반복을 끝내고 바로 `print("끝")`으로 가요. `continue`를 만나면 반복 맨 위로 돌아가 다음 값을 꺼내요.

### 4. 최댓값 구하기

```python
prices = [4500, 5000, 6500, 4500]
big = prices[0]
for p in prices:
    if p > big:
        big = p
print(big)                       # 6500
print(max(prices), min(prices))  # 6500 4500
```

### 5. 실습: 구구단 표

```python
for dan in range(2, 10):
    print(f"{dan}단", end=" ")
    for i in range(1, 10):
        print(f"{dan * i:>3}", end="")
    print()
# 2단   2  4  6  8 10 12 14 16 18
# 3단   3  6  9 12 15 18 21 24 27
# (9단까지 이어져요)
```

### 6. 실습: 숫자 맞히기

```python
answer = 37
guesses = [50, 25, 37, 40]
tries = 0
for g in guesses:
    tries += 1
    if g == answer:
        print(f"{g}: 정답이에요. {tries}번 만에 맞혔어요")
        break
    elif g > answer:
        print(f"{g}: 더 작아요")
    else:
        print(f"{g}: 더 커요")
# 50: 더 작아요
# 25: 더 커요
# 37: 정답이에요. 3번 만에 맞혔어요
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `range(끝)` `range(시작, 끝)` `range(시작, 끝, 간격)` | 일정한 간격으로 숫자 만들기, 끝은 빠져요 |
| `list(range(5))` | `range`가 만든 숫자 확인하기 |
| `for i in range(n):` | n번 반복하기 |
| `for i in range(len(xs)):` | 번호로 반복하고 `xs[i]`로 값 꺼내기 |
| `for i, x in enumerate(xs, 1):` | 1부터 센 번호와 값을 함께 꺼내기 |
| `while 조건:` | 조건이 True인 동안 반복하기 |
| `while True:` | `break`를 만날 때까지 반복하기 |
| `break` | 반복 끝내기 |
| `continue` | 이번 차례만 건너뛰기 |
| `print()` | 줄만 바꾸기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| 셀이 끝나지 않고 출력이 계속 나와요 | `while` 조건이 늘 True예요. ■ 버튼이나 Interrupt로 멈추고, 조건에 쓴 변수를 바꾸는 줄을 넣어요 |
| 값을 바꾸는 줄이 있는데도 끝나지 않아요 | `while` 안에서 `continue`가 아래의 `i += 1`까지 건너뛰었어요. `continue` 위에도 `i += 1`을 적어요 |
| `KeyboardInterrupt` | 실행을 직접 멈췄다는 표시예요. 끝나지 않던 반복만 고치면 돼요 |
| `IndexError: list index out of range` | `range(len(products) + 1)`처럼 적어서 없는 번호를 꺼냈어요. `range(len(products))`로 고쳐요 |
| 1부터 5까지 세려는데 4에서 끝나요 | `range`의 끝 숫자는 빠져요. `range(1, 6)`으로 적어요 |
| `remove`로 지웠는데 하나가 남아요 | 반복 중인 리스트에서 지워서, 앞으로 당겨진 값을 건너뛰었어요. 남길 값만 새 리스트에 `append`해요 |
| 합계에 마지막 값만 남아요 | `total = 0`을 `for` 안에 넣었어요. `for` 위로 옮겨요 |
| 합계가 여러 줄 출력돼요 | `print`가 `for` 안에 있어요. 들여쓰기를 빼요 |
| 바깥 반복이 멈추지 않아요 | `break`는 가장 가까운 반복 하나만 끝내요. 어느 `for` 안에 적었는지 확인해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 실행한 줄 표시, 반복 그림, 값이 바뀌는 표)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-while-slides.html  배포용 HTML
python-while-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요. 슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/while-demo > /tmp/while-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-while-slides.html
node ../tools/export.js slides python-while-slides.pdf
```

핵심 개념의 결제 확인, 로그인, `while`과 `continue` 예제는 슬라이드에 없고 `tools/run_nb.py` 맨 끝에서 실행해요. 셀 출력은 `tools/demo.sh`가 hello-uv를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 커널을 새로 시작하고 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요.

14쪽의 무한 반복은 따로 띄운 커널에서 1초 뒤 멈춰(`interrupt_on_timeout`) 실제로 받은 출력이에요. 1초 동안 `1`이 17만 줄 넘게 출력돼서 앞의 네 줄과 마지막 `KeyboardInterrupt`만 옮겼어요. 수강생이 따라 할 때는 바로 멈추라고 알려 주세요. 6파트의 실습 셀 [8]~[11]도 따로 띄운 커널에서 실행했어요. 앞 셀의 값을 쓰지 않아서 결과는 같아요. `for ... else`, `zip()`, `input()`, 바깥 반복까지 한 번에 멈추는 방법은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 6강 · 조건문 (if)](../17-python-if) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 8강 · 함수 정의와 반환값 →](../19-python-functions)

<!-- /curriculum:nav -->
