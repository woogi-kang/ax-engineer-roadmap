# 파이썬 프로그래밍 5강 · 집합

> 주문 기록이나 고객 명단에는 같은 값이 여러 번 들어 있을 때가 많아요. 이번 강의에서는 같은 값을 하나만 저장하는 집합을 배워서, 하루 주문에서 팔린 상품 종류를 뽑고 두 수강생 명단에서 겹치는 사람을 찾아요. 4강에서 만든 가격표에 없는 주문도 골라내요. 예제는 1~4강에서 쓰던 노트북에 이어서 실행하면 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/16-python-sets/python-sets-slides.html) · [PDF 받기](https://axroadmap.com/decks/16-python-sets/python-sets-slides.pdf) | [파이썬 프로그래밍 4강 · 딕셔너리](../15-python-dict) | [파이썬 프로그래밍 6강 · 조건문 (if)](../17-python-if) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 중괄호와 `set()`으로 집합을 만들고, 리스트에서 중복을 없애요.
- 빈 집합을 `set()`으로 만들고, `{}`에 `add`를 썼을 때 나는 오류를 고쳐요.
- `add`, `update`, `remove`, `discard`, `pop`, `clear`로 값을 넣고 빼요.
- `in`과 `not in`으로 값이 들어 있는지 확인해요.
- 집합에는 순서와 번호가 없으니, 순서가 필요하면 `sorted()`로 정렬한 리스트를 만들어요.
- 합집합 `|`, 교집합 `&`, 차집합 `-`로 두 목록을 비교하고, 그 결과를 벤 다이어그램으로 설명해요.
- 리스트, 튜플, 딕셔너리, 집합 가운데 데이터에 맞는 것을 고르고 이유를 설명해요.

## 시작하기 전에

1~4강에서 쓰던 `hello-uv`의 `basics.ipynb`에 이어서 적어요. 아래 내용은 이번 강의에서 다시 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널을 `.venv`로 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| f-string으로 칸 수 맞추기, 천 단위 콤마 넣기 | 2강 · 1파트 |
| 리스트와 튜플, `sorted` `count` `list()`, `for` | 2강 · 2파트 |
| `in`과 `not in` | 3강 |
| 딕셔너리, `KeyError`, `sorted(cart)` | 4강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb`에 이어서 적기 |
| 1. 집합이 뭔가요 | 4–12 | `len`으로는 알 수 없는 상품 종류, 리스트·튜플·딕셔너리·집합 비교, `set(nums)`로 중복 없애기, `{3, 1, 2, 3}`과 `type` `len`, 커널을 켤 때마다 달라지는 `print` 순서와 `sorted()`, `set(orders)`로 상품 종류 뽑기, 같은 일을 `for`와 `add`로 풀어 쓰기(참고: 리스트와 `if`로 쓰는 방법), 빈 집합 `set()`과 `{}`에 `add`하면 나는 `AttributeError`, 넣을 수 있는 값과 `unhashable type: 'list'` |
| 2. 바꾸고 확인하기 | 13–20 | `add`, `remove`와 `discard`(참고: `discard`를 `if`로 풀어 쓰기), `update`, `pop`과 `clear`, `in`과 `not in`, 번호로 꺼내면 나는 `TypeError`와 `sorted(products)[0]`, 집합에는 없는 `sort()`와 `sorted(nums, reverse=True)`, `sorted(set(orders))`, `for name in products:`와 `for name in sorted(products):` |
| 3. 집합 연산 | 21–26 | 벤 다이어그램, 합집합 `a \| b`, 교집합 `a & b`, 차집합 `a - b`와 `b - a`, `union` `intersection` `difference`, 연산해도 바뀌지 않는 `a`와 `b`, 세 기호를 `for`로 풀어 쓰기 |
| 4. 비교와 오류 | 27–29 | 데이터에 맞는 자료형 고르기, `set("banana")`에 글자가 들어가는 이유, 오류의 마지막 줄 읽기 |
| 5. 실습 | 30–33 | 하루 주문에서 팔린 상품 종류와 개수, 두 반을 모두 듣는 사람과 한쪽만 듣는 사람, 가격표에 없는 주문 찾기, 팔 수 있는 주문만 계산하기 |
| 정리 | 34 | 한 장 요약 |

## 핵심 개념

### 실무 상황

지난주에 주문한 고객에게 할인 쿠폰 메일을 보내려고, 주문 기록에서 고객 아이디를 모았어요. 두 번 주문한 고객은 아이디도 두 번 들어 있어요.

```python
buyers = ["kim", "lee", "kim", "park", "lee"]
print(len(buyers))    # 5
```

주문은 5건이지만 고객은 세 명이에요. 이 리스트대로 메일을 보내면 kim과 lee는 같은 쿠폰을 두 번 받아요. 메일 수신을 거부한 고객도 빼야 하는데, 그 명단은 따로 저장돼 있어요. 고객이 수천 명이면 두 명단을 눈으로 대조하기 어려우니, 중복을 없애고 명단을 비교하는 일을 코드로 해야 해요.

### 배우는 내용

집합(set)은 같은 값을 하나만 저장하는 자료형이에요. 리스트를 `set()`에 넣으면 중복이 없어지고, 한 집합에서 다른 집합을 `-`로 빼면 앞 집합에만 있는 값이 남아요. lee가 수신을 거부했다면 메일을 보낼 고객은 다음과 같이 구해요.

```python
blocked = {"lee"}
print(sorted(set(buyers) - blocked))    # ['kim', 'park']
```

먼저 집합을 만들고 값을 넣고 빼는 방법을 익혀요. 그다음 합집합, 교집합, 차집합으로 두 집합을 비교하고, 고객 주문 가운데 가격표에 없는 상품을 찾아요.

### 필요한 이유

집합 없이 같은 일을 하려면 고객을 한 명씩 꺼내면서, 새 리스트에 이미 넣은 고객인지와 수신을 거부한 고객인지를 매번 확인해야 해요. 앞의 확인을 빠뜨리면 kim이 같은 메일을 두 번 받고, 뒤의 확인을 빠뜨리면 수신을 거부한 lee에게 메일이 가요. 집합으로는 `set(buyers) - blocked` 한 줄이면 되고, 나중에 코드를 읽는 사람도 주문한 고객에서 수신 거부 고객을 뺐다는 걸 바로 알 수 있어요.

중복을 없애거나 두 목록을 비교하는 일은 다른 업무에도 많아요. 하루 접속자 수를 셀 때는 여러 번 접속한 사람을 한 번만 세야 하고, 상품을 등록할 때는 새로 받은 상품 번호 가운데 이미 등록된 번호를 찾아야 해요.

### 집합 만들기

| 코드 | 만들어지는 값 |
| --- | --- |
| `{"pen", "note"}` | 값이 두 개인 집합 |
| `set(["pen", "note", "pen"])` | 리스트에서 중복을 없앤 집합. pen과 note만 남아요 |
| `set()` | 빈 집합 |
| `{}` | 빈 딕셔너리 |
| `set("banana")` | 글자 b, a, n이 든 집합 |

딕셔너리도 중괄호로 만들기 때문에 `{}`라고만 적으면 빈 딕셔너리가 돼요. 여기에 값을 넣으려고 `add`를 쓰면 `AttributeError`가 나니, 빈 집합은 `set()`으로 만들어요. 문자열을 `set()`에 바로 넣으면 글자가 하나씩 들어가요. 단어 하나를 넣을 때는 `{"banana"}`라고 적어요.

집합에는 숫자, 문자열, 그리고 숫자와 문자열만 담은 튜플을 넣을 수 있어요. 리스트처럼 만든 뒤에 내용을 바꿀 수 있는 값을 넣으면 `TypeError`가 나요. 4강에서 배운 딕셔너리 키의 규칙과 같아요.

### 추가, 삭제, 확인하기

`products = {"pen", "note", "stamp"}`일 때 한 줄씩 따로 실행한 결과예요.

| 코드 | 하는 일 |
| --- | --- |
| `products.add("scissors")` | 값을 하나 추가해요. 이미 있는 값이면 바뀌지 않아요 |
| `products.update(["tape", "note"])` | 리스트의 값을 모두 추가해요. note는 이미 있어서 tape만 늘어요 |
| `products.remove("pen")` | 값을 빼요. 없는 값이면 `KeyError`가 나요 |
| `products.discard("tape")` | 값이 있으면 빼고, 없으면 그냥 넘어가요 |
| `products.pop()` | 값을 하나 빼고, 뺀 값이 결과로 나와요. 어떤 값이 빠질지는 정해져 있지 않아요 |
| `products.clear()` | 값을 모두 지워요 |
| `"pen" in products` | 값이 들어 있으면 `True`예요 |

반드시 들어 있어야 하는 값은 `remove`로 빼요. 값이 없으면 `KeyError`가 나면서 그 줄에서 멈추니, 어디가 잘못됐는지 바로 찾을 수 있어요. 이미 빠져 있어도 괜찮은 값은 `discard`로 빼요. 4강에서 `prices[name]`과 `prices.get(name)`을 골라 쓴 기준과 같아요.

### 순서대로 보기

집합에는 순서가 없어요. 문자열을 담은 집합을 `print`하면 적은 순서와 다르게 나올 수 있고, 커널을 다시 켜면 또 달라지기도 해요. 내 화면이 슬라이드와 달라도 들어 있는 값이 같으면 맞게 실행한 거예요.

```python
products = {"pen", "note", "stamp"}
print(sorted(products))       # ['note', 'pen', 'stamp']
print(sorted(products)[0])    # note
```

값에 번호도 없어서 `products[0]`은 `TypeError`가 나요. 순서나 번호가 필요하면 `sorted()`로 정렬한 리스트를 만들어요. 리스트에 쓰던 `sort()`는 집합에 없어요. `sorted()`를 쓰면 원래 집합은 바뀌지 않고, 정렬한 결과가 새 리스트로 나와요.

### 두 집합 비교하기

`a = {1, 2, 3, 4}`, `b = {3, 4, 5, 6}`일 때의 결과예요.

| 기호 | 메서드 | 결과 | 뜻 |
| --- | --- | --- | --- |
| `a \| b` | `a.union(b)` | `{1, 2, 3, 4, 5, 6}` | 합집합. 한쪽에라도 있는 값 |
| `a & b` | `a.intersection(b)` | `{3, 4}` | 교집합. 양쪽에 모두 있는 값 |
| `a - b` | `a.difference(b)` | `{1, 2}` | 차집합. `a`에만 있는 값 |
| `b - a` | `b.difference(a)` | `{5, 6}` | 차집합. `b`에만 있는 값 |

차집합은 앞뒤를 바꾸면 결과가 달라져요. 세 연산 모두 결과를 새 집합으로 만들고 `a`와 `b`는 바꾸지 않으니, 결과를 다시 쓰려면 `c = a | b`처럼 변수에 저장해요. 기호는 양쪽이 모두 집합일 때만 쓸 수 있어요. 한쪽이 리스트라면 `set()`으로 먼저 바꿔요.

### 실무 예제

고객이 메일로 보낸 주문서에서 가격표에 없는 상품을 찾는 코드예요. 딕셔너리를 `set()`에 넣으면 키만 남기 때문에, 가격표의 상품 이름과 주문을 바로 비교할 수 있어요.

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
orders = ["note", "scissors", "stamp", "tape", "note"]
print(sorted(set(orders) - set(prices)))    # ['scissors', 'tape']
print(sorted(set(orders) & set(prices)))    # ['note', 'stamp']
```

차집합으로 나온 scissors와 tape는 판매하지 않는 상품이라서 고객에게 알려야 해요. 금액은 교집합으로 나온 note와 stamp만 계산해요. 둘 다 가격표에 있으니 `prices[name]`으로 가격을 조회해도 `KeyError`가 나지 않아요.

note는 두 개 주문됐지만 집합에는 하나만 있어요. 개수는 원래 리스트에서 `orders.count("note")`로 세어야 해요.

### 장단점

**장점**

- 이미 있는 값을 다시 넣어도 하나만 남아서, 넣기 전에 중복인지 확인하지 않아도 돼요.
- 두 목록에서 겹치는 값이나 한쪽에만 있는 값을 기호 하나로 구해요.
- 값이 많아도 `in`으로 빨리 찾아요. 리스트는 앞에서부터 하나씩 비교해야 해요.

**단점**

- 값을 넣은 순서가 남지 않고, 번호로 꺼낼 수도 없어요.
- 같은 값이 몇 번 나왔는지 알 수 없어요. 횟수가 필요하면 원래 리스트를 남겨 둬야 해요.
- 리스트나 딕셔너리는 집합에 넣을 수 없어요.

### 리스트, 튜플, 딕셔너리, 집합 고르기

| 자료형 | 모양 | 순서 | 중복 | 쓰는 경우 | 예 |
| --- | --- | --- | --- | --- | --- |
| 리스트 | `[1, 2]` | 있어요 | 돼요 | 순서대로 저장하거나 같은 값이 여러 번 나올 때 | 하루 주문 |
| 튜플 | `(1, 2)` | 있어요 | 돼요 | 함께 묶어 두고 바꾸지 않을 때 | 상품, 가격, 수량 한 줄 |
| 딕셔너리 | `{"a": 1}` | 넣은 순서 | 키는 안 돼요 | 이름으로 값을 찾을 때 | 가격표 |
| 집합 | `{1, 2}` | 없어요 | 안 돼요 | 중복을 없애거나 두 목록을 비교할 때 | 쿠폰을 받을 고객, 팔린 상품 종류 |

주문처럼 순서나 횟수가 필요한 데이터를 집합에 저장하면 그 정보가 사라져요. 주문은 리스트에 그대로 두고, 상품 종류를 세거나 다른 목록과 비교할 때만 `set(orders)`로 바꿔 써요.

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 본 뒤, 아래 코드를 한 묶음씩 셀에 적고 `Shift+Enter`로 실행해요. `#` 뒤에 적은 글은 실제로 실행한 출력이에요. 집합을 그대로 `print`한 줄은 값의 순서가 다르게 나올 수 있어요.

### 1. 집합이 뭔가요

```python
nums = [3, 1, 3, 2, 1]
print(set(nums))         # {1, 2, 3}
nums = {3, 1, 2, 3}
print(type(nums))        # <class 'set'>
print(len(nums))         # 3
```

```python
orders = ["pen", "note", "pen", "stamp", "note"]
kinds = set(orders)
print(kinds)                       # {'pen', 'stamp', 'note'} (순서는 다를 수 있어요)
print(len(orders), len(kinds))     # 5 3
print(sorted(kinds))               # ['note', 'pen', 'stamp']
```

```python
b = set()
print(type(b))           # <class 'set'>
print(type({}))          # <class 'dict'>
```

`for`로 주문을 하나씩 꺼내 빈 집합에 `add`해도 `set(orders)`와 결과가 같아요.

```python
kinds = set()
for o in orders:
    kinds.add(o)
print(sorted(kinds))               # ['note', 'pen', 'stamp']
```

### 2. 바꾸고 확인하기

```python
products = {"pen", "note", "stamp"}
products.add("scissors")
products.add("note")
print(len(products))           # 4
products.remove("pen")
products.discard("tape")
print(sorted(products))        # ['note', 'scissors', 'stamp']
products.update(["tape", "scissors", "note"])
print(len(products))           # 4
print("stamp" in products)     # True
print("pen" not in products)   # True
```

집합에는 `sort()`가 없어서 `products.sort()`를 실행하면 `AttributeError`가 나요. 정렬할 때는 `sorted()`로 새 리스트를 만들어요.

```python
nums = {30, 10, 20}
print(sorted(nums))                  # [10, 20, 30]
print(sorted(nums, reverse=True))    # [30, 20, 10]
print(type(sorted(nums)))            # <class 'list'>
orders = ["tape", "stamp", "tape",
          "note", "stamp"]
print(sorted(set(orders)))           # ['note', 'stamp', 'tape']
```

```python
for name in sorted(products):
    print(name)
# note
# scissors
# stamp
# tape
```

### 3. 집합 연산

```python
a = {1, 2, 3, 4}
b = {3, 4, 5, 6}
print(a | b)     # {1, 2, 3, 4, 5, 6}
print(a & b)     # {3, 4}
print(a - b)     # {1, 2}
print(b - a)     # {5, 6}
```

`a | b`를 `for`로 풀어 쓴 코드예요. `a & b`와 `a - b`까지 풀어 쓰려면 아직 배우지 않은 `if`가 필요하니, 슬라이드 26쪽의 코드를 읽기만 해요.

```python
c = set(a)
for x in b:
    c.add(x)
print(c)         # {1, 2, 3, 4, 5, 6}
```

### 4. 비교와 오류

`set()`에 문자열을 바로 넣은 결과와 리스트로 감싸서 넣은 결과를 비교해요.

```python
print(set("banana"))     # {'b', 'a', 'n'} (순서는 다를 수 있어요)
print(set(["banana"]))   # {'banana'}
print({"banana"})        # {'banana'}
```

### 5. 실습

```python
orders = ["note", "pen", "note", "stamp",
          "note", "pen", "scissors"]
kinds = set(orders)
print(f"주문 {len(orders)}개, 상품 {len(kinds)}가지")
for name in sorted(kinds):
    print(name, orders.count(name))
# 주문 7개, 상품 4가지
# note 3
# pen 2
# scissors 1
# stamp 1
```

```python
python_class = {"kim", "lee", "park", "choi"}
data_class = {"park", "choi", "jung", "kang"}
print(sorted(python_class & data_class))     # ['choi', 'park']
print(sorted(python_class - data_class))     # ['kim', 'lee']
print(f"모두 {len(python_class | data_class)}명")   # 모두 6명
```

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
orders = ["note", "scissors", "stamp", "tape", "note"]
print(sorted(set(orders) - set(prices)))     # ['scissors', 'tape']
total = 0
for name in sorted(set(orders) & set(prices)):
    qty = orders.count(name)
    print(f"{name:<8}{qty}개 {prices[name] * qty:>7,}원")
    total += prices[name] * qty
print(f"합계 {total:,}원")
# note    2개   9,000원
# stamp   1개   6,500원
# 합계 15,500원
```

다 실행했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `{1, 2, 3}` | 집합 만들기 |
| `set(리스트)` | 리스트의 중복을 없앤 집합 |
| `set()` | 빈 집합. `{}`는 빈 딕셔너리 |
| `s.add(값)` | 하나 추가하기 |
| `s.update(리스트)` | 리스트의 값을 모두 추가하기 |
| `s.remove(값)` | 빼기. 없으면 `KeyError` |
| `s.discard(값)` | 빼기. 없으면 그냥 넘어가요 |
| `s.pop()` `s.clear()` | 아무거나 하나 빼기, 모두 지우기 |
| `값 in s`, `값 not in s` | 들어 있는지 확인 |
| `len(s)` | 값의 개수 |
| `sorted(s)` | 숫자는 작은 수부터, 문자열은 abc 순서로 정렬한 리스트 |
| `sorted(s, reverse=True)` | 큰 것부터 정렬한 리스트 |
| `sorted(set(리스트))` | 중복을 없애고 정렬한 리스트 |
| `a \| b` `a & b` `a - b` | 합집합, 교집합, 차집합 |
| `a.union(b)` `a.intersection(b)` `a.difference(b)` | 위 세 연산을 메서드로 쓰기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `AttributeError: 'dict' object has no attribute 'add'` | 빈 집합을 만들려고 `{}`를 적었는데 빈 딕셔너리가 됐어요. `set()`으로 만들어요 |
| `TypeError: 'set' object is not subscriptable` | 번호가 없는 집합에서 `products[0]`처럼 꺼냈어요. `sorted(products)[0]`처럼 리스트로 바꾼 뒤 꺼내요 |
| `AttributeError: 'set' object has no attribute 'sort'` | 리스트에만 있는 `sort()`를 집합에 썼어요. `sorted(products)`로 정렬한 리스트를 만들어요 |
| `KeyError: 'tape'` | 없는 값을 `remove`로 뺐어요. 들어 있는지 모르는 값은 `discard`로 빼요 |
| `TypeError: cannot use 'list' as a set element (unhashable type: 'list')` | 집합에 리스트를 넣었어요. 튜플로 바꿔서 넣어요. 리스트를 딕셔너리 키로 쓰면 `set element` 대신 `dict key`라고 나오고, 파이썬 3.13까지는 `unhashable type: 'list'`만 나와요 |
| `TypeError: unsupported operand type(s) for -: 'set' and 'list'` | `-`, `&`, `\|`의 한쪽이 집합이 아니에요. `set(orders) - set(prices)`처럼 양쪽을 `set()`으로 바꿔요 |
| `{'b', 'a', 'n'}`처럼 글자만 나와요 | `set()`에 문자열을 넣었어요. 단어 하나는 `{"banana"}`로 적어요 |
| `print`한 순서가 슬라이드와 달라요 | 집합에는 순서가 없으니 고치지 않아도 돼요. 언제나 같은 순서로 보려면 `sorted()`를 써요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 주머니 그림, 벤 다이어그램)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-sets-slides.html  배포용 HTML
python-sets-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

슬라이드 HTML은 직접 고치지 말고, 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/sets-demo > /tmp/sets-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-sets-slides.html
node ../tools/export.js slides python-sets-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요.

문자열을 담은 집합은 커널을 켤 때마다 출력 순서가 달라질 수 있어요. 다시 만들어도 같은 출력이 나오도록 `run_nb.py`가 커널마다 `PYTHONHASHSEED`를 고정해요(파트 실행은 30, 8쪽의 다시 실행 예시는 13). 30으로 실행하면 abc 순서와도, 적은 순서와도 다르게 나와서 골랐어요. 수강생이 화면의 순서가 다르다고 질문하면 8쪽을 보여 주세요. 16쪽 `pop()`의 결과도 커널을 다시 켜면 달라질 수 있어요.

10쪽, 14쪽 아래 블록, 26쪽에는 짧은 코드와 그것을 풀어 쓴 코드가 함께 있어요. `for`와 `add`만으로 쓴 코드는 셀로 실행하고, `if`가 필요한 코드는 점선으로 두른 "참고" 블록에 넣어 읽기만 하게 했어요. 참고 코드도 `run_nb.py`의 마지막 실행에서 실제로 돌린 결과예요.

처음 정한 여섯 묶음에 for, `pop` `clear` `update`, `union` 같은 메서드, 문자열을 넣을 때 주의할 점, 넣을 수 있는 값, 자료형 고르기를 추가했어요. 대칭차집합 `^`, `issubset`, frozenset은 다루지 않아요. `if`는 아직 배우지 않아서 실습도 `&`로 먼저 걸러서 풀었어요. 세 연산은 결과가 작은 수부터 출력되는 숫자 집합으로 먼저 보여 주고, 5파트에서 상품과 사람 이름으로 넘어가요.

덱 흐름은 CLAUDE.md의 챕터 설계 틀(왜 필요한가, 큰 그림, 가장 작은 예제, 하나씩, 비교, 오류, 실제 예제, 정리)을 따라요. 장 배치는 `tools/DESIGN.md` 규칙대로 장마다 가장 중요한 것(노트북 셀, 주머니, 벤 다이어그램) 하나를 크게 두고, 설명은 카드 대신 코드 줄 옆 라벨로 적었어요. 강조는 `tools/HIGHLIGHT.md` 상황별 표에서 장마다 골랐어요. 값이 주머니로 들어가는 장은 날아오기, 오류는 펜 밑줄과 동그라미, 표는 스포트라이트예요. 표지는 제목이 크게 들어와 자리 잡고(SLAM), 3쪽은 커서와 키 표시, 10쪽은 실행 막대, 14쪽은 KeyError 흔들기, 17쪽은 펄스, 18쪽은 코드 모핑, 19쪽은 확대, 21쪽은 라벨 여운, 26쪽은 줄 스포트라이트, 29쪽은 줄마다 시차, 33쪽은 합계 숫자 올라가기예요. 글자가 입력되는 것처럼 보이는 효과는 쓰지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 4강 · 딕셔너리](../15-python-dict) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 6강 · 조건문 (if) →](../17-python-if)

<!-- /curriculum:nav -->
