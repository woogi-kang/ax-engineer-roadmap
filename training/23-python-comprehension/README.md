# 파이썬 프로그래밍 12강 · 리스트 컴프리헨션

> 서버 기록에서 오류가 난 주소만 모으거나 재고에서 품절 상품만 찾는 코드를 `for` 문으로 적으면 빈 리스트와 `append`까지 네 줄이 돼요. 이번 강의에서 배우는 리스트 컴프리헨션은 같은 일을 `[p + 500 for p in prices]`처럼 대괄호 안에 한 줄로 적는 문법이에요. 10강의 `map`, `filter`와 비교한 다음, 딕셔너리와 집합도 같은 방법으로 만들어요. 만든 리스트를 11강의 `sorted`, `max`에 넘겨서 정렬하거나 가장 큰 값을 찾는 코드도 써 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/23-python-comprehension/python-comprehension-slides.html) · [PDF 받기](https://axroadmap.com/decks/23-python-comprehension/python-comprehension-slides.pdf) | [파이썬 프로그래밍 11강 · 정렬 (sorted, max, min)](../22-python-sorting) | [파이썬 프로그래밍 13강 · 클래스와 객체](../24-python-class) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- `for`와 `append`로 새 리스트를 만드는 코드를 `[넣을 값 for 이름 in 리스트]`로 바꿔요.
- 같은 리스트를 `for`, `map`/`filter`, 컴프리헨션으로 만들고 비교해요.
- `for` 뒤의 `if`로 값을 고르고, `for` 앞의 한 줄 `if else`로 값을 바꿔요. 두 `if`의 결과가 어떻게 다른지도 설명해요.
- 튜플에 든 값을 `for buyer, product, qty in orders`처럼 이름을 붙여 꺼내고, `in` 뒤에 `range()`와 문자열도 써요.
- `{키: 값 for ...}`로 딕셔너리를, `{값 for ...}`로 집합을 만들어요.
- 만든 리스트를 `sum`, `max`, `sorted`에 넘겨 합계, 가장 큰 값, 정렬한 결과를 구해요.
- 출력만 하거나, 한 번 반복할 때 여러 줄을 실행하거나, `break`가 필요하면 컴프리헨션 대신 `for` 문을 써요.

## 시작하기 전에

1~11강에서 쓰던 `hello-uv` 폴더의 `basics.ipynb`에 이어서 적어요. 아래 내용이 기억나지 않으면 오른쪽에 적힌 강의를 먼저 다시 보세요.

| 알고 있어야 하는 것 | 배운 곳 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 리스트, 튜플, `for`, `append`, `join`, f-string | 2강 |
| 2차원 리스트 | 3강 |
| 딕셔너리 `items()`, 집합 | 4, 5강 |
| `if`, 한 줄 `값1 if 조건 else 값2` | 6강 |
| `range()` | 7강 |
| `lambda`, `map`, `filter`, `sorted`의 `key` | 10, 11강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 세 줄을 매번 적는 `for`와 `lambda`까지 읽어야 하는 `map`, `for`의 세 부분을 대괄호 안으로 옮기는 그림, 가장 짧은 컴프리헨션 |
| 2. 만들기와 고르기 | 7–12 | 세 방법 비교, 읽는 순서, 뒤의 `if`로 고르기, 고르기와 바꾸기를 한 번에 하기, 앞의 `if else`로 바꾸기, `if`를 적는 자리 비교 |
| 3. 여러 데이터에 쓰기 | 13–16 | `len`, 글자, `range`, 튜플에 든 값 꺼내기, 딕셔너리 컴프리헨션, 집합 컴프리헨션 |
| 4. 함수와 함께 쓰기 | 17–19 | `sum`, `max`에 넘기기, `sorted`와 `min`에 넘기기, `for`가 더 읽기 쉬운 경우 (`for`를 두 번 쓴 컴프리헨션은 읽기만) |
| 5. 오류와 함정 | 20–23 | 뒤의 `if`에 `else`를 적었을 때, 대괄호 안에서 `print`를 했을 때, 소괄호로 감쌌을 때, 앞과 뒤의 이름이 다를 때 |
| 6. 실습 | 24–26 | 장바구니 주문 내역, 품절 목록과 새 가격표, 성적표 |
| 정리 | 27–28 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

주문이 안 된다는 고객 문의가 들어와서 쇼핑몰의 서버 기록을 열었어요. 서버에는 요청이 들어올 때마다 주소와 상태 코드가 한 줄씩 기록돼요. 상태 코드는 요청을 처리한 결과를 나타내는 숫자이고, 500번대는 서버에서 오류가 났다는 뜻이에요. 기록을 `(주소, 상태 코드)` 튜플의 리스트로 읽어 온 다음, 500번대가 나온 주소만 모으면 어디에서 오류가 났는지 알 수 있어요.

```python
logs = [("/products", 200), ("/orders", 500), ("/cart", 404), ("/orders", 500)]

errors = []
for path, status in logs:
    if status >= 500:
        errors.append(path)
print(errors)    # ['/orders', '/orders']
```

오류가 난 곳은 `/orders`예요. 이 목록 하나를 만드는 데 빈 리스트, `for`, `if`, `append`까지 네 줄을 적었어요. 정상으로 처리된 200과 주소를 찾지 못한 404도 같은 방법으로 모으면, 조건만 바꾼 네 줄을 두 번 더 적어 모두 열두 줄이 돼요.

### 배우는 내용 (4~6쪽)

리스트 컴프리헨션(list comprehension)은 `for`로 꺼낸 값을 고르거나 바꿔서 새 리스트를 만드는 문법이에요. 앞에서 적은 네 줄이 한 줄로 줄어요.

```python
errors = [path for path, status in logs if status >= 500]
print(errors)    # ['/orders', '/orders']
```

대괄호 안에는 리스트에 넣을 값, `for`, `if`를 차례로 적고, 값을 고르지 않고 모두 쓸 때는 `if`를 빼요. 먼저 가격 목록으로 값을 바꾸고 고르는 연습을 해요. 그다음 주문 튜플에서 상품 이름을 꺼내고, 재고에서 품절 상품을 찾고, 딕셔너리와 집합도 만들어요.

### 필요한 이유 (7, 9~10쪽)

10강의 `map`과 `filter`를 써도 오류가 난 주소를 한 줄로 모을 수 있어요. 결과는 컴프리헨션과 같아요.

| 방법 | 코드 |
| --- | --- |
| `map`과 `filter` | `list(map(lambda log: log[0], filter(lambda log: log[1] >= 500, logs)))` |
| 컴프리헨션 | `[path for path, status in logs if status >= 500]` |

하지만 `map`과 `filter`를 쓰면 `lambda`를 두 번 적어야 하고, `log[0]`이 주소, `log[1]`이 상태 코드라는 것도 알고 있어야 코드를 읽을 수 있어요. 컴프리헨션에서는 `for`에서 붙인 이름 `path`와 `status`를 조건과 넣을 값에 쓰기 때문에, 튜플의 몇 번째 값인지 따져 보지 않아도 돼요.

### for 문을 컴프리헨션으로 바꾸기 (5, 8, 23쪽)

`append` 괄호 안에 있던 값을 맨 앞으로 옮기고, 그 뒤에 `for`와 `if`를 콜론 없이 이어 적어요. 대괄호를 쓰면 새 리스트가 만들어지기 때문에 빈 리스트와 `append`는 필요 없어요.

```
up = []                          up = [p + 500          ① 넣을 값
for p in prices:                       for p in prices  ② 하나씩 꺼내기
    if p >= 5000:                      if p >= 5000]    ③ 고르기 (필요할 때만)
        up.append(p + 500)
```

실행하는 순서는 적은 순서와 달라요. 먼저 `for`에서 `p`를 하나 꺼내고, `if` 조건에 맞으면 `p + 500`을 계산해 리스트에 넣어요. 그래서 처음 보는 컴프리헨션은 `for`부터 읽고, 앞으로 돌아와 어떤 값을 넣는지 확인하면 이해하기 쉬워요.

꺼낸 값으로 계산하려면 넣을 값에도 `for`에 적은 이름을 써야 해요. `[x + 10 for p in prices]`처럼 이름이 다르면 `NameError`가 나요. 하지만 앞에서 `x = 5`를 실행한 노트북이라면 오류 없이 `[15, 15, 15, 15]`가 나와요. 결과가 모두 같은 값이면 이름부터 확인하세요.

### 고르기와 바꾸기 (9~12, 20쪽)

`if`를 `for` 뒤에 적으면 조건에 맞는 값만 남아요. 반면 `for` 앞에 한 줄 `if else`를 적으면 빠지는 값이 없고, 조건에 따라 다른 값이 들어가요. 아래는 `prices = [4500, 5000, 6500, 3000]`으로 실행한 결과예요.

| 코드 | 결과 | 개수 | `else` |
| --- | --- | --- | --- |
| `[p for p in prices if p >= 5000]` | `[5000, 6500]` | 4개 → 2개 | 쓸 수 없어요 |
| `[p if p >= 5000 else 0 for p in prices]` | `[0, 5000, 6500, 0]` | 4개 → 4개 | 꼭 적어야 해요 |

뒤의 `if`에 `else`를 적거나 앞의 `if`에서 `else`를 빼면 `SyntaxError`가 나요.

고르면서 값도 바꾸려면 `[p * 9 // 10 for p in prices if p >= 5000]`처럼 앞에는 계산할 식을, 뒤에는 조건을 적어요. 이 코드는 5,000원 이상인 가격만 골라 10% 할인하고, 결과는 `[4500, 5850]`이에요.

### 딕셔너리와 집합 만들기 (15~16, 22쪽)

어떤 괄호를 쓰는지, 넣을 값을 어떻게 적는지에 따라 만들어지는 자료형이 달라져요.

| 문법 | 만들어지는 것 | 쓰는 예 |
| --- | --- | --- |
| `[값 for ...]` | 리스트 | 품절 상품 이름 모으기 |
| `{키: 값 for ...}` | 딕셔너리 | 모든 가격을 10% 올린 가격표 만들기 |
| `{값 for ...}` | 집합 | 한 번이라도 주문한 고객 모으기 |
| `(값 for ...)` | 제너레이터 | 이번 강의에서는 쓰지 않아요 |

소괄호를 쓰면 튜플이 아니라 제너레이터(generator)가 만들어져요. 제너레이터는 값을 미리 만들어 두지 않고 필요할 때 하나씩 계산하는 객체라서, `print`로 출력하면 값 대신 `<generator object ...>`가 나와요. 리스트가 필요하면 대괄호를 쓰세요.

### 실무 예제: API 응답에서 필요한 값만 꺼내기

API는 다른 프로그램에 데이터를 요청하고 받는 방법이에요. 상품 목록을 API로 받으면 보통 상품마다 딕셔너리가 하나씩 든 리스트가 와요. 딕셔너리에는 번호, 이름, 가격, 재고가 모두 있지만 화면에는 그중 일부만 필요할 때가 많아요.

```python
products = [
    {"id": 1, "name": "note", "price": 4500, "stock": 3},
    {"id": 2, "name": "pen", "price": 5000, "stock": 0},
    {"id": 3, "name": "stamp", "price": 6500, "stock": 2},
]
print([p["name"] for p in products if p["stock"] == 0])
print(["품절" if p["stock"] == 0 else "판매 중" for p in products])
print({p["name"]: p["price"] for p in products})
# ['pen']
# ['판매 중', '품절', '판매 중']
# {'note': 4500, 'pen': 5000, 'stamp': 6500}
```

첫 번째 `print`에서는 재고가 0인 상품의 이름만 모으고, 두 번째에서는 상품마다 화면에 표시할 문구를 정했어요. 세 번째에서 만든 딕셔너리는 4강의 가격표와 모양이 같아서, 상품 이름으로 가격을 찾을 때 써요.

### 장단점 (17~19쪽)

**장점**

- 어디에서 꺼내 어떤 조건으로 고르고 무엇을 넣는지가 한 줄에 다 있어요. 빈 리스트를 만든 줄과 `append`를 적은 줄을 오가며 읽지 않아도 돼요.
- 리스트를 변수에 저장하지 않고 `sum`, `max`, `sorted`에 바로 넘길 수 있어요. 장바구니 합계도 `sum([prices[name] for name in cart])` 한 줄로 구해요.

**단점**

- `break`로 중간에 멈추거나, 값을 확인하려고 `print` 줄을 추가할 수 없어요. 결과가 예상과 다르면 `for` 문으로 바꿔서 확인해야 해요.
- 조건이 늘어나면 한 줄이 길어져서, `if`를 여러 줄로 나눠 적은 `for` 문보다 읽기 어려워요.
- 합계만 필요할 때도 값을 모두 담은 리스트를 먼저 만들어요. 데이터가 많으면 그만큼 메모리를 써요.

### 선택 기준 (19쪽)

| 하려는 일 | 쓸 것 | 예 |
| --- | --- | --- |
| 값을 고르거나 바꿔서 새 리스트 하나를 만들어요 | 컴프리헨션 | 오류가 난 주소, 10% 올린 가격 |
| 이미 있는 함수를 모든 값에 그대로 적용해요 | 컴프리헨션이나 `map` | `[len(name) for name in names]`, `map(len, names)` |
| 출력하거나 저장만 하고 새 리스트는 필요 없어요 | `for` 문 | 주문을 한 줄씩 출력하기 |
| 중간에 멈추거나, 한 번 반복할 때 여러 일을 해요 | `for` 문 | 합계를 구하면서 재고 줄이기 |
| 조건이 세 개 이상이에요 | `for` 문이나 함수 | 금액, 회원 여부, 쿠폰에 따라 할인 정하기 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 덩어리 끝의 주석(`#` 뒤)은 실제로 실행해서 나온 출력이에요.

### 1. 세 방법 비교

```python
prices = [4500, 5000, 6500, 3000]
up = []
for p in prices:
    up.append(p + 500)
print(up)
print(list(map(lambda p: p + 500, prices)))
print([p + 500 for p in prices])
# [5000, 5500, 7000, 3500]
# [5000, 5500, 7000, 3500]
# [5000, 5500, 7000, 3500]
```

### 2. 고르기와 바꾸기

```python
print([p for p in prices if p >= 5000])
print([p * 9 // 10 for p in prices if p >= 5000])
print(["비쌈" if p >= 5000 else "보통" for p in prices])
print([p if p >= 5000 else 0 for p in prices])
# [5000, 6500]
# [4500, 5850]
# ['보통', '비쌈', '비쌈', '보통']
# [0, 5000, 6500, 0]
```

### 3. 튜플, 딕셔너리, 집합

```python
orders = [("kim", "pen", 2), ("lee", "stamp", 1), ("park", "note", 3), ("kim", "scissors", 1)]
print([product for buyer, product, qty in orders if qty >= 2])
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
print({name: p * 11 // 10 for name, p in prices.items()})
buyers = {o[0] for o in orders}
print(sorted(buyers))
# ['pen', 'note']
# {'note': 4950, 'pen': 5500, 'stamp': 7150}
# ['kim', 'lee', 'park']
```

집합에는 순서가 없어서 `sorted()`로 정렬한 뒤 출력했어요.

### 4. 함수와 함께 쓰기

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500, "scissors": 4000}
cart = ["note", "stamp", "pen", "pen"]
print(sum([prices[name] for name in cart]))
stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 5}
ok = [name for name in prices if stock[name] > 0]
print(sorted(ok, key=prices.get))
print(min(ok, key=prices.get))
# 21000
# ['scissors', 'note', 'stamp']
# scissors
```

### 5. 실습: 품절 목록과 새 가격표

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500, "scissors": 4000}
stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 0}
soldout = [name for name in stock if stock[name] == 0]
print("품절:", ", ".join(soldout))
new_prices = {name: prices[name] * 11 // 10 for name in prices if stock[name] > 0}
print(new_prices)
# 품절: pen, scissors
# {'note': 4950, 'stamp': 7150}
```

### 6. 실습: 성적표

```python
scores = [["kim", 92], ["lee", 78], ["park", 85], ["choi", 59]]
print([name for name, score in scores if score >= 80])
print(["합격" if score >= 60 else "재시험" for name, score in scores])
print(sum([score for name, score in scores]) / len(scores))
print(max(scores, key=lambda s: s[1])[0])
# ['kim', 'park']
# ['합격', '합격', '합격', '재시험']
# 78.5
# kim
```

모두 실행했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `[x + 10 for x in xs]` | 값을 하나씩 바꾼 새 리스트 |
| `[x for x in xs if x > 0]` | 조건에 맞는 값만 고른 새 리스트 |
| `[x if x > 0 else 0 for x in xs]` | 모든 값을 조건에 따라 바꾼 새 리스트 |
| `[n for n, s in pairs]` | 튜플에 든 값에 이름을 붙여 꺼내기 |
| `[n * n for n in range(1, 6)]` | `range`로 숫자를 만들며 계산 |
| `[c for c in "pen"]` | 문자열에서 글자를 하나씩 모으기 |
| `{k: v for k, v in d.items()}` | 딕셔너리 컴프리헨션 |
| `{x for x in xs}` | 집합 컴프리헨션 |
| `sum([...])` `max([...])` | 모은 값을 함수에 바로 넘기기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `SyntaxError: invalid syntax` | `for` 뒤의 `if`에 `else`를 적었어요. 값을 고르려면 `else`를 빼고, 바꾸려면 `if else`를 `for` 앞으로 옮겨요 |
| `SyntaxError: expected 'else' after 'if' expression` | `for` 앞의 `if`에 `else`가 없어요. 값을 고르려면 `if`를 `for` 뒤로 옮기고, 바꾸려면 `else`를 적어요 |
| `NameError: name 'x' is not defined` | 넣을 값에 쓴 이름과 `for`에 적은 이름이 달라요. `[p + 10 for p in prices]`처럼 같은 이름을 써요 |
| 오류는 없는데 `[15, 15, 15, 15]`처럼 같은 값만 나와요 | 넣을 값에 쓴 `x`가 `for`의 이름과 다른데, 전에 만든 `x`가 커널에 남아 있어요. 이름을 맞추고, 커널을 다시 시작해 위에서부터 실행해요 |
| 출력 뒤에 `[None, None]`이 같이 나와요 | 대괄호 안에 적은 `print`가 반환한 `None`이 리스트에 모였어요. 출력만 할 때는 `for`를 써요 |
| `<generator object <genexpr> at 0x...>`가 나와요 | 소괄호로 감쌌어요. 리스트가 필요하면 대괄호로 써요 |
| 결과의 개수가 원래 리스트보다 적어요 | `for` 뒤에 `if`를 적어서 조건에 맞는 값만 남았어요. 모든 값을 바꾸려면 `if else`를 `for` 앞에 적어요 |
| 한 줄이 너무 길어요 | 한 줄에 넣은 조건이나 계산이 많아요. `for` 문이나 `def`로 나눠 써요 |
| 집합 순서가 슬라이드와 달라요 | 집합에는 순서가 없어요. `sorted()`로 정렬한 뒤 출력해요 |

쓰는 순서가 헷갈리면 `for` 문을 먼저 쓴 다음 넣을 값, `for`, `if`를 차례로 대괄호 안에 옮겨 적어요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 세 부분이 대괄호로 옮겨 가는 그림, 값을 고르는 그림)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-comprehension-slides.html  배포용 HTML
python-comprehension-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/comp-demo > /tmp/comp-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-comprehension-slides.html
node ../tools/export.js slides python-comprehension-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. 22쪽의 `0x` 주소는 다시 실행하면 바뀌니, 출력을 다시 받으면 gen.py의 주소도 함께 고쳐요.

범위: `for`를 두 번 쓴 컴프리헨션은 19쪽에서 읽는 법만 다뤄요. 제너레이터는 22쪽에서 출력이 왜 다른지만 설명해요. `reduce`, `zip()`, `*args`, `:=`는 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 11강 · 정렬 (sorted, max, min)](../22-python-sorting) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 13강 · 클래스와 객체 →](../24-python-class)

<!-- /curriculum:nav -->
