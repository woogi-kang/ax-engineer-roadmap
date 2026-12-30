# 파이썬 프로그래밍 10강 · 람다와 map, filter

> 외부 판매처 두 곳에 보낼 가격을 만들면서 같은 `for` 코드를 두 번 적었어요. 이번 강의에서는 리스트의 모든 값을 바꾸는 `map`과 조건에 맞는 값만 남기는 `filter`를 배워요. 두 함수에 넘길 짧은 함수는 `lambda`로 만들어요. 상품 가격을 한꺼번에 올리고, 재고가 남은 상품을 고르고, 주문 기록에서 필요한 값만 꺼내요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/21-python-lambda/python-lambda-slides.html) · [PDF 받기](https://axroadmap.com/decks/21-python-lambda/python-lambda-slides.pdf) | [파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위](../20-python-scope) | [파이썬 프로그래밍 11강 · 정렬 (sorted, max, min)](../22-python-sorting) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 함수를 변수에 담고, 괄호 없이 이름만 적어 다른 함수에 넘겨요.
- `lambda x: x + 10`처럼 한 줄 함수를 만들고, `def`와 다른 점을 설명해요.
- `list(map(함수, 리스트))`로 모든 값에 함수를 적용한 새 리스트를 만들어요. `str`, `len`처럼 이미 있는 함수도 넘겨요.
- `list(filter(함수, 리스트))`로 조건에 맞는 값만 남겨요. 딕셔너리를 넘기면 키가 하나씩 들어가는 것을 이용해 재고가 남은 상품을 골라요.
- `map` 결과를 번호로 꺼낼 수 없고 한 번 꺼내면 비는 이유를 알고, `list()`로 바꿔 저장해요.
- `lambda`가 길어지면 `def`로 만들어 넘겨요.

## 시작하기 전에

1~9강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 리스트, 튜플, `for`, `append`, `join`, f-string | 2강 |
| 딕셔너리 | 4강 |
| `if`, 한 줄 `값1 if 조건 else 값2` | 6강 |
| `def`, 매개변수, `return` | 8, 9강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 왜 필요한가 | 4–6 | 가격을 바꿀 때마다 다시 적는 `for` 세 줄, `map`과 `filter` 그림, 가장 짧은 `map` |
| 2. 함수를 값처럼, lambda | 7–11 | 함수를 변수에 담기, 다른 함수에 넘기기, `def`와 `lambda` 비교, 바로 넘기기, 매개변수 여러 개와 한 줄 if else |
| 3. map | 12–15 | `for` 세 줄을 `map` 한 줄로, 값을 하나씩 넣는 그림, `<map object>`, `str` `int` `len` 넘기기 |
| 4. filter | 16–19 | `for`와 `if`로 고르던 값을 `filter` 한 줄로, `True`만 남는 그림, 딕셔너리 키 고르기, 고른 다음 `map`으로 바꾸기 |
| 5. 오류와 함정 | 20–24 | 번호와 `len`을 못 쓰는 `map` 결과, 한 번 꺼내면 비는 `map` 결과, 넘길 함수에 붙인 괄호, `lambda` 안의 `return`, 긴 `lambda` |
| 6. 실습 | 25–27 | 10% 올린 가격표, 품절이 아니고 5000원 미만인 상품, 튜플 주문 기록 |
| 정리 | 28–29 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4쪽)

우리 문구의 상품을 외부 판매처 두 곳에도 등록하게 됐어요. 한 곳에는 택배비를 포함해 500원 올린 가격을, 다른 곳에는 입점 할인으로 500원 내린 가격을 보내요. 가격을 올리는 `for` 코드를 복사해서 내리는 코드로 고쳤는데, 리스트 이름 하나를 바꾸지 않았어요.

```python
prices = [4500, 5000, 6500]
up = []
for p in prices:
    up.append(p + 500)
down = []
for p in prices:
    up.append(p - 500)    # down으로 고쳐야 해요
print(up)      # [5000, 5500, 7000, 4000, 4500, 6000]
print(down)    # []
```

상품은 세 개인데 첫 번째 판매처에는 가격 여섯 개가 전달되고, 두 번째 판매처에는 빈 목록이 전달돼요.

### 배우는 내용 (5~6쪽)

`map`은 리스트의 모든 값에 함수를 적용하고, `filter`는 조건에 맞는 값만 남겨요. 둘 다 값마다 실행할 함수를 인자로 받아요. 여기에 넘길 짧은 함수는 `lambda`로 이름 없이 만들어요.

```python
prices = [4500, 5000, 6500]
print(list(map(lambda p: p + 500, prices)))         # [5000, 5500, 7000]
print(list(filter(lambda p: p >= 5000, prices)))    # [5000, 6500]
```

`lambda p: p + 500`은 `p`를 받아 500을 더한 값을 반환하는 함수예요. 먼저 함수를 다른 함수에 넘기는 방법을 익히고, `map`과 `filter`로 가격, 재고, 주문 기록에서 필요한 값을 만들어요.

### 필요한 이유 (4, 12쪽)

`for`로 새 리스트를 만들 때는 빈 리스트를 만들고, 값을 하나씩 꺼내고, 계산한 값을 추가하는 코드를 매번 적어야 해요. `map`을 쓰면 계산만 적으면 돼요.

| 보낼 가격 | `for`를 쓰면 | `map`을 쓰면 |
| --- | --- | --- |
| 500원 올린 가격 | `up = []`<br>`for p in prices:`<br>`up.append(p + 500)` | `up = list(map(lambda p: p + 500, prices))` |
| 500원 내린 가격 | `down = []`<br>`for p in prices:`<br>`down.append(p - 500)` | `down = list(map(lambda p: p - 500, prices))` |

새 리스트의 이름을 `=` 왼쪽에 한 번만 적기 때문에, 내린 가격이 `up`에 추가되는 실수도 생기지 않아요.

### 함수를 변수에 담고 넘기기 (7~8, 22쪽)

함수도 숫자나 리스트처럼 변수에 담을 수 있는 값이에요. `add10(5)`는 함수를 실행한 결과인 15이고, 괄호가 없는 `add10`은 함수 자체예요.

```python
def add10(x):
    return x + 10

def apply(f, x):
    return f(x)

plus = add10
print(plus(5))            # 15
print(apply(add10, 5))    # 15
```

`plus`에는 `add10` 함수가 그대로 들어가서 `plus(5)`로 호출할 수 있어요. `apply`는 받은 함수를 안에서 호출하는 함수예요. `f`에 `add10`이 들어가면 `add10(5)`를 실행해요. `map`과 `filter`도 같은 방식으로 함수를 받아요.

`map(add10(), xs)`처럼 괄호를 붙이면 `map`보다 `add10`이 먼저 실행돼요. 이때는 `x`에 넣을 값이 없어서 `TypeError`가 나요.

### lambda로 짧은 함수 만들기 (9~11, 23쪽)

| | `def` | `lambda` |
| --- | --- | --- |
| 10을 더하는 함수 | `def add10(x):`<br>`return x + 10` | `lambda x: x + 10` |
| 이름 | 있어요 | 없어요 |
| 본문 | 여러 줄을 적을 수 있어요 | 값 하나만 적고 `return`은 쓰지 않아요 |
| 쓰는 때 | 여러 번 호출할 때 | 다른 함수에 바로 넘길 때 |

콜론 앞에는 매개변수를, 뒤에는 반환할 값을 적어요. 매개변수가 여러 개면 `lambda price, qty: price * qty`처럼 쉼표로 나눠요.

콜론 뒤에 `return`이나 `if` 문을 적으면 `SyntaxError`가 나요. 조건에 따라 다른 값을 반환하려면 6강에서 배운 한 줄 `if else`를 써요. `lambda p: "비쌈" if p >= 5000 else "보통"`에 6500을 넣으면 `비쌈`, 4500을 넣으면 `보통`이 나와요.

### map으로 모든 값 바꾸기 (12~15쪽)

`map(함수, 리스트)`는 리스트의 값을 하나씩 함수에 넣고, 함수가 반환한 값을 순서대로 모아요. 결과의 개수와 순서는 원래 리스트와 같고, 원래 리스트는 바뀌지 않아요. `str`이나 `len`처럼 이미 있는 함수는 `lambda` 없이 이름만 넘겨요.

| 코드 | 결과 | 쓰는 예 |
| --- | --- | --- |
| `list(map(lambda p: p + 500, [4500, 5000, 6500]))` | `[5000, 5500, 7000]` | 모든 가격 올리기 |
| `", ".join(map(str, [4500, 5000, 6500]))` | `'4500, 5000, 6500'` | 숫자 여러 개를 한 줄로 잇기 |
| `list(map(int, ["3", "1", "2"]))` | `[3, 1, 2]` | 글자로 받은 수량을 숫자로 바꾸기 |
| `list(map(len, ["note", "pen", "scissors"]))` | `[4, 3, 8]` | 상품 이름의 글자 수 세기 |

### filter로 값 골라내기 (16~19, 26쪽)

`filter(함수, 리스트)`는 함수가 `True`를 반환한 원래 값만 남겨요. 같은 가격을 넣었을 때 `map`과 결과가 어떻게 다른지 비교하면 다음과 같아요.

| 넣은 값 | `map(lambda p: p + 500, prices)` | `filter(lambda p: p >= 5000, prices)` |
| --- | --- | --- |
| 4500 | 5000 | `False`라서 빠져요 |
| 5000 | 5500 | 5000 |
| 6500 | 7000 | 6500 |

딕셔너리를 넘기면 키가 하나씩 함수에 들어가요. 아래 코드는 재고가 남은 상품의 이름만 골라요.

```python
stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 0}
print(list(filter(lambda name: stock[name] > 0, stock)))    # ['note', 'stamp']
```

고른 값을 바꾸려면 `filter` 결과를 `map`에 넘겨요. 예를 들어 5,000원 이상인 상품만 10% 할인하는 코드는 `list(map(lambda p: p * 9 // 10, filter(lambda p: p >= 5000, prices)))`이고, 결과는 `[4500, 5850]`이에요.

### 결과를 리스트로 저장하기 (14, 20~21쪽)

`map`과 `filter`의 결과는 리스트가 아니에요. 값을 미리 계산해 두지 않고 꺼낼 때 하나씩 계산해요. 그대로 출력하면 `<map object at 0x...>`가 나오고, 번호로 꺼내거나 `len`을 쓰면 `TypeError`가 나요. 한 번 꺼낸 값은 다시 꺼낼 수 없어요.

```python
m = map(lambda p: p + 500, [4500, 5000])
print(list(m))    # [5000, 5500]
print(list(m))    # []
```

첫 번째 `list(m)`에서 값을 모두 꺼내서 두 번째에는 남은 값이 없어요. 여러 번 쓸 결과는 `ups = list(m)`으로 저장하고 `ups`를 쓰세요. `for`나 `sum`에 넘겨 한 번만 쓸 때는 `list()`로 바꾸지 않아도 돼요.

### 실무 예제

외부 판매처에는 정해진 양식대로 보내야 할 때도 있어요. 상품 이름 앞에 쇼핑몰 이름을 넣고, 가격은 `4,500원`처럼 콤마와 단위가 있는 글자로 바꿔 볼게요.

```python
names = ["note", "pen", "stamp"]
prices = [4500, 5000, 6500]
print(list(map(lambda n: f"[우리 문구] {n}", names)))
print(list(map(lambda p: f"{p:,}원", prices)))
# ['[우리 문구] note', '[우리 문구] pen', '[우리 문구] stamp']
# ['4,500원', '5,000원', '6,500원']
```

다른 판매처가 가격에 `KRW`를 적어 달라고 하면 두 번째 `lambda`를 `f"{p:,} KRW"`로 바꿔서 넘겨요. `prices`에는 숫자가 그대로 있어서 합계도 계속 계산할 수 있어요.

### 장단점

**장점**

- `map`은 값을 바꾸고 `filter`는 값을 골라요. 함수 이름만 읽어도 개수가 그대로인지, 줄어들 수 있는지 알 수 있어요.
- 값마다 실행할 함수만 바꿔 넘기면 돼요. 가격에 단위를 넣는 함수와 500원 올리는 함수를 같은 `prices`에 각각 적용할 수 있어요.

**단점**

- 계산 중간의 값을 확인하기 어려워요. `for`에서는 `print`를 한 줄 추가하면 되지만, `lambda`에는 여러 줄을 적을 수 없어서 `def`로 바꿔야 해요.
- `filter`를 `map` 안에 넣으면 먼저 적힌 `map`보다 안쪽의 `filter`를 먼저 읽어야 해요.
- 오류가 난 함수의 이름이 `<lambda>`로만 나와요. `lambda`가 여러 개면 줄 번호를 보고 찾아야 해요.

### 선택 기준 (24쪽)

| 하려는 일 | 방법 | 예 |
| --- | --- | --- |
| 모든 값에 같은 계산을 해요 | `map`과 `lambda` | 가격을 500원씩 올리기 |
| 조건에 맞는 값만 남겨요 | `filter`와 `lambda` | 재고가 남은 상품 고르기 |
| `str`, `int`, `len`만으로 할 수 있어요 | `map`에 함수 이름만 넘기기 | 글자로 받은 수량을 숫자로 바꾸기 |
| 조건이 여러 단계이거나 같은 함수를 여러 곳에서 써요 | `def`로 만들어 넘기기 | 가격을 비쌈, 보통, 쌈으로 나누기 |
| 값마다 여러 줄을 실행해요 | `for` | 재고를 확인해서 줄이고 안내 출력하기 |

값을 고르면서 바꾸는 코드는 12강에서 배울 리스트 컴프리헨션으로 더 짧게 쓸 수 있어요.

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요. `0x`로 시작하는 숫자는 실행할 때마다 달라요.

### 1. 함수를 변수에 담고 넘기기

```python
def add10(x):
    return x + 10

plus = add10
print(plus(5))
print(add10)
# 15
# <function add10 at 0x7fdb817ce4b0>
```

```python
def double(x):
    return x * 2

def apply(f, x):
    return f(x)

print(apply(add10, 5))
print(apply(double, 5))
print(apply(lambda x: x * 3, 5))
# 15
# 10
# 15
```

### 2. lambda

```python
price_of = lambda price, qty: price * qty
print(price_of(4500, 2))
label = lambda p: "비쌈" if p >= 5000 else "보통"
print(label(6500), label(4500))
# 9000
# 비쌈 보통
```

### 3. map

```python
prices = [4500, 5000, 6500]
print(list(map(lambda p: p + 500, prices)))
print(prices)
m = map(lambda p: p + 500, prices)
print(m)
print(list(map(str, prices)))
print(", ".join(map(str, prices)))
# [5000, 5500, 7000]
# [4500, 5000, 6500]
# <map object at 0x7fe9b3214840>
# ['4500', '5000', '6500']
# 4500, 5000, 6500
```

### 4. filter

```python
prices = [4500, 5000, 6500, 3000]
print(list(filter(lambda p: p >= 5000, prices)))
stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 0}
print(list(filter(lambda name: stock[name] > 0, stock)))
print(list(map(lambda p: p * 9 // 10, filter(lambda p: p >= 5000, prices))))
# [5000, 6500]
# ['note', 'stamp']
# [4500, 5850]
```

### 5. map 결과는 한 번 꺼내면 비어요

```python
m = map(lambda p: p + 500, [4500, 5000])
print(list(m))
print(list(m))
# [5000, 5500]
# []
```

```python
m = map(lambda p: p + 500, [4500, 5000])
ups = list(m)
print(ups)
print(ups)
# [5000, 5500]
# [5000, 5500]
```

### 6. 주문 기록에서 필요한 값만 꺼내기

```python
orders = [("kim", "pen", 2), ("lee", "stamp", 1), ("park", "note", 3), ("kim", "scissors", 1)]
many = list(filter(lambda o: o[2] >= 2, orders))
print(many)
print(list(map(lambda o: o[0], many)))
print(sum(map(lambda o: o[2], orders)))
# [('kim', 'pen', 2), ('park', 'note', 3)]
# ['kim', 'park']
# 7
```

모두 실행했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `plus = add10` | 괄호 없이 함수를 변수에 담기 |
| `apply(add10, 5)` | 함수를 다른 함수의 인자로 넘기기 |
| `lambda x: x + 10` | 이름 없는 한 줄 함수. 값 하나를 반환해요 |
| `lambda p, q: p * q` | 매개변수 여러 개 |
| `list(map(f, xs))` | 값마다 `f`를 적용한 새 리스트 |
| `map(str, xs)` `map(len, xs)` | 이미 있는 함수는 이름만 넘기기 |
| `list(filter(f, xs))` | `f`가 `True`인 값만 남긴 새 리스트 |
| `filter(f, d)` | 딕셔너리는 키가 하나씩 들어가요 |
| `", ".join(map(str, xs))` | 숫자 리스트를 글자로 바꿔 한 줄로 잇기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `<map object at 0x...>`가 나와요 | `map` 결과를 그대로 출력했어요. `list(map(...))`로 감싸요 |
| `TypeError: 'map' object is not subscriptable` | `map` 결과를 번호로 꺼냈어요. `list()`로 바꿔 저장해요 |
| `TypeError: object of type 'map' has no len()` | `map` 결과에 `len`을 썼어요. `list()`로 바꿔 저장해요 |
| 두 번째 `list(m)`이 `[]`예요 | `map` 결과는 한 번 꺼내면 비어요. `ups = list(m)`처럼 리스트로 저장해서 써요 |
| `TypeError: add10() missing 1 required positional argument: 'x'` | 넘길 함수에 괄호를 붙였어요. `map(add10, xs)`처럼 이름만 적어요 |
| `TypeError: 'function' object is not iterable` | 순서가 바뀌었어요. `map(함수, 리스트)`처럼 함수를 앞에 적어요 |
| `SyntaxError: invalid syntax` | `lambda` 안에 `return`을 적었어요. `lambda x: x + 10`처럼 값만 적어요 |
| `lambda`가 길어서 읽기 어려워요 | 한 줄 `if else`를 겹쳐 적었어요. `def`로 만들고 이름만 넘겨요 |

`SyntaxError` 메시지 끝의 괄호에는 셀마다 다른 파일 이름과 줄 번호가 나와요. 슬라이드에는 그 부분을 빼고 옮겼어요.

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, map과 filter 그림, 값 블록)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-lambda-slides.html  배포용 HTML
python-lambda-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/lambda-demo > /tmp/lambda-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-lambda-slides.html
node ../tools/export.js slides python-lambda-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv(Python 3.14.6)를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. `0x` 주소는 다시 실행하면 바뀌니, 출력을 다시 받으면 gen.py의 주소도 같이 바꿔요. "실무 상황"과 "실무 예제"의 코드는 슬라이드에 없고 `run_nb.py`의 7번에서 실행해요.

범위: `lambda`, `map`, `filter`까지만 다뤄요. `reduce`, `zip()`, `*args`, `**kwargs`, `sorted`의 `key`(11강), 리스트 컴프리헨션(12강)은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 9강 · 기본값 매개변수와 변수 범위](../20-python-scope) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 11강 · 정렬 (sorted, max, min) →](../22-python-sorting)

<!-- /curriculum:nav -->
