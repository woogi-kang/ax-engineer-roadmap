# 파이썬 프로그래밍 4강 · 딕셔너리

> 리스트에서는 `orders[1][0]`처럼 위치 번호로 값을 꺼냈어요. 이번 강의에서는 이름으로 값을 찾는 딕셔너리를 배워요. 가격표에서 상품 가격을 조회하고, 설정값을 읽고, 서버 기록에 상태 코드가 몇 번씩 남았는지 세는 코드를 작성해요. 예제는 1~3강에서 쓰던 노트북에 이어서 실행하면 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/15-python-dict/python-dict-slides.html) · [PDF 받기](https://axroadmap.com/decks/15-python-dict/python-dict-slides.pdf) | [파이썬 프로그래밍 3강 · 2차원 리스트와 in 연산자](../14-python-2d-lists) | [파이썬 프로그래밍 5강 · 집합](../16-python-sets) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 키와 값으로 딕셔너리를 만들고, 키로 값을 조회해요.
- 키가 없을 때 `prices[name]`과 `get`의 결과가 어떻게 다른지 알고 골라 써요.
- 항목을 추가하고 수정하고 삭제해요.
- `items()`로 키와 값을 함께 꺼내고, 같은 값이 몇 번 나왔는지 세어요.
- 리스트, 튜플, 딕셔너리 가운데 데이터에 맞는 것을 고르고 이유를 설명해요.

## 시작하기 전에

1~3강에서 쓰던 `hello-uv`의 `basics.ipynb`와 그때 배운 내용을 그대로 써요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| f-string과 칸 수, 천 단위 콤마 맞추기 | 2강 · 1파트 |
| 리스트와 튜플, `pop` `sum` `max` `sorted` `list()`, `for`와 꺼내 담기, 우리 문구 주문 내역 | 2강 · 2파트 |
| `in`과 `not in`, 2차원 리스트 | 3강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb`에 이어서 적기 |
| 1. 만들고 꺼내기 | 4–9 | 번호 대신 키로 찾기(사물함 그림), 가격표를 딕셔너리로 옮기기, `{키: 값}`의 중괄호·콜론·쉼표와 `type` `len`, 빈 딕셔너리 `{}`, `prices["pen"]`으로 꺼내기와 `KeyError`, `get`과 기본값, `None`, get이 줄인 긴 코드(참고, 읽기만)와 값이 `None`일 때 |
| 2. 바꾸고 지우기 | 10–13 | 없는 키면 추가, 있는 키면 수정, 키는 겹치지 않기(`{"pen": 5000, "pen": 5500}`), 값은 겹쳐도 되기, `del`과 `pop`, 키를 확인하는 `in`과 `not in` |
| 3. 둘러보기 | 14–19 | `keys()` `values()` `items()`, `list()`로 바꿔 번호로 꺼내기와 `TypeError`, `for name in prices:`, `for name, price in prices.items():`, `values()`의 `sum` `max` `in`, `sorted(cart)`, get을 쓰는 곳(설정 기본값)과 쓰면 안 되는 곳(가격표에 없는 상품이 0원으로 계산돼요), get으로 개수 세기 |
| 4. 리스트와 섞기 | 20–22 | 값이 리스트인 딕셔너리, 딕셔너리 리스트 `orders[1]["product"]`, `for order in orders:` |
| 5. 실제로 써 보기 | 23–27 | 리스트·튜플·딕셔너리 비교 표, 자주 나는 오류 세 가지, 우리 문구 주문 내역 다시 출력하기, 가격표와 장바구니 딕셔너리, 주문 목록에서 상품별 판매 개수 세기 |
| 정리 | 28–29 | 막힐 때, 언제 무엇을 쓰는지 한 장 정리 |

## 핵심 개념

### 실무 상황

온라인 쇼핑몰에서 주문 금액을 계산한다고 해 볼게요. 주문서에는 상품 이름과 수량만 있고 가격은 가격표에 따로 있어서, 상품 이름으로 가격을 찾아야 해요. 지금까지 배운 리스트로 가격표를 만들면 다음과 같아요.

```python
prices = [4500, 5000, 6500]
print(prices[1])    # 5000
```

`prices[1]`만 봐서는 볼펜 가격인지 알 수 없으니 상품 순서를 따로 기억해야 해요. 게다가 가격표 맨 앞에 새 상품을 추가하면 번호가 하나씩 밀려서 `prices[1]`이 스프링노트 가격으로 바뀌어요. 이때 오류가 나지 않기 때문에 주문 금액이 잘못 계산돼도 알아채기 어려워요.

### 배우는 내용

딕셔너리는 키(key)와 값(value)을 짝지어 저장하는 자료형이에요. 아래 가격표에서는 상품 이름이 키, 가격이 값이에요. 대괄호 안에 상품 이름을 넣으면 가격이 나와요.

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
print(prices["pen"])    # 5000
```

값을 조회하고 바꾸는 문법과 모든 항목을 차례로 꺼내는 방법을 먼저 익혀요. 그다음 상태 코드별 횟수를 세고, 딕셔너리 여러 개를 리스트에 담아 써요.

### 필요한 이유

가격표를 딕셔너리로 바꾸면 순서를 기억할 필요가 없어요. `prices["pen"]`이라고 적혀 있으면 볼펜 가격이라는 걸 바로 알 수 있고, 새 상품을 추가해도 기존 상품을 조회하는 코드는 그대로예요. 가격표에 없는 이름을 적으면 `KeyError`가 나면서 프로그램이 멈추기 때문에 실수를 바로 찾을 수 있어요.

가격표 말고도 이름으로 값을 찾아야 하는 데이터는 많아요. 프로그램 설정에서는 항목 이름으로 설정값을, 연락처에서는 사람 이름으로 전화번호를 찾아요. 웹 서버가 보내는 회원 정보도 `name`, `email` 같은 키에 값이 들어 있어요.

### 값 조회하기

| 코드 | 결과 | 설명 |
| --- | --- | --- |
| `prices["note"]` | `4500` | note 키의 값 |
| `prices["scissors"]` | `KeyError: 'scissors'` | 없는 키라서 오류가 나요 |
| `prices.get("scissors")` | `None` | 키가 없으면 None(값 없음) |
| `prices.get("scissors", 0)` | `0` | 키가 없으면 직접 정한 기본값 |
| `len(prices)` | `3` | 저장된 항목 수 |

`get`은 키가 없어도 오류를 내지 않아서, 꼭 있어야 하는 값에 쓰면 문제를 놓치기 쉬워요. 가격을 `prices.get("scissors", 0)`으로 조회하면 가격표에서 빠진 상품이 0원으로 계산돼요. `prices["scissors"]`로 조회했다면 `KeyError`가 나서 가격이 빠졌다는 걸 바로 알았을 거예요. `get`은 없어도 되는 값에 알맞아요. 예를 들어 화면 언어를 정하지 않은 사용자에게 한국어를 보여 주려면 `settings.get("lang", "ko")`로 조회해요.

### 추가, 수정, 삭제하기

| 코드 | 하는 일 |
| --- | --- |
| `prices["scissors"] = 4000` | 없는 키이므로 새 항목을 추가해요 |
| `prices["pen"] = 5500` | 이미 있는 키이므로 값을 수정해요 |
| `del prices["scissors"]` | 키와 값을 함께 삭제해요 |
| `prices.pop("stamp")` | 항목을 삭제하고 값 `6500`을 돌려줘요 |
| `"pen" in prices` | 키가 있으면 `True`예요. 값은 검사하지 않아요 |
| `5500 in prices.values()` | 값 중에 5500이 있는지 확인해요 |

추가와 수정은 문법이 같아요. 그래서 키에 오타가 있으면 기존 값은 그대로 남고 새 항목이 하나 추가돼요. 값을 수정했는데 결과가 바뀌지 않으면 `print(prices)`로 키 이름부터 확인하세요.

### 모든 항목 꺼내기

`for`에 딕셔너리를 그대로 넣으면 키만 나와요. 값도 필요하면 `items()`를 써요.

```python
for name, price in prices.items():
    print(name, price)
```

값만 필요할 때는 `values()`를 써요. 모든 가격의 합계는 `sum(prices.values())`로 구해요. 항목은 추가한 순서대로 나와요. 파이썬 3.7부터 정해진 규칙이에요.

### 실무 예제

웹 서버는 요청을 처리한 결과를 상태 코드라는 숫자로 기록해요. 200은 성공, 404는 없는 주소, 500은 서버 오류예요. 이 숫자를 종류별로 세면 오류가 얼마나 났는지 알 수 있어요.

```python
codes = [200, 200, 404, 200, 500, 404]
count = {}
for code in codes:
    count[code] = count.get(code, 0) + 1
print(count)    # {200: 3, 404: 2, 500: 1}
```

처음 나온 상태 코드는 아직 `count`에 없으므로 `get`이 0을 돌려주고, 거기에 1을 더해 저장해요. 같은 상태 코드가 다시 나오면 저장된 횟수에 1을 더해요. 상품별 판매량이나 단어가 나온 횟수도 같은 방법으로 셀 수 있어요.

주문처럼 형식이 같은 데이터가 여러 건이면 딕셔너리를 리스트에 담아요. 아래 코드의 `orders[1]`은 두 번째 주문이고, 뒤에 붙은 `["product"]`는 그 주문의 상품 이름을 꺼내요.

```python
orders = [{"product": "note", "qty": 2}, {"product": "pen", "qty": 1}]
print(orders[1]["product"])    # pen
```

### 장단점

**장점**

- 키 이름이 코드에 드러나서 어떤 값을 조회하는지 알기 쉬워요.
- 항목을 추가하거나 삭제해도 다른 항목을 조회하는 코드는 고치지 않아도 돼요.
- 항목이 많아도 키로 바로 찾아요. 리스트에서 값을 찾으려면 앞에서부터 하나씩 비교해야 해요.

**단점**

- 키는 중복될 수 없어요. 같은 키에 다시 저장하면 경고 없이 이전 값을 덮어써요.
- 몇 번째 항목인지로는 조회할 수 없어요. 첫 번째 키가 필요하면 `list(prices)[0]`처럼 리스트로 바꿔야 해요.
- 리스트처럼 내용을 바꿀 수 있는 값은 키로 쓸 수 없어요. 글자와 숫자, 그리고 글자와 숫자만 담은 튜플은 쓸 수 있어요.

### 리스트, 튜플, 딕셔너리 고르기

| 데이터의 특징 | 자료형 | 예 |
| --- | --- | --- |
| 순서가 있는 여러 값 | 리스트 | 최근 본 상품, 하루 기온 |
| 함께 묶어 두고 바꾸지 않을 값 | 튜플 | 위도와 경도 |
| 이름으로 찾을 값 | 딕셔너리 | 가격표, 설정, 회원 한 명의 정보 |
| 형식이 같은 데이터 여러 건 | 딕셔너리를 담은 리스트 | 주문 목록, 회원 목록 |

## 실습

VS Code에서 `hello-uv` 폴더를 열고 `basics.ipynb`를 열어요. 오른쪽 위 커널이 `.venv`인지 확인한 뒤, 아래 코드를 셀 하나에 한 덩어리씩 적고 `Shift+Enter`로 실행해요. 주석(`#` 뒤)은 실제 출력이에요.

### 1. 만들고 꺼내기

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
print(prices)          # {'note': 4500, 'pen': 5000, 'stamp': 6500}
print(type(prices))    # <class 'dict'>
print(len(prices))     # 3
```

```python
print(prices["pen"])                 # 5000
price = prices["stamp"]
print(price * 2)                     # 13000
print(prices.get("scissors"))        # None
print(prices.get("scissors", 0))     # 0
print(prices.get("stampp", 5000))    # 5000
sale = {"stamp": None}
print(sale.get("stamp", 5000))       # None
```

### 2. 바꾸고 지우기

```python
prices["scissors"] = 4000
prices["pen"] = 5500
print(prices)         # {'note': 4500, 'pen': 5500, 'stamp': 6500, 'scissors': 4000}
print(len(prices))    # 4
```

```python
dup = {"pen": 5000, "pen": 5500}
print(dup)    # {'pen': 5500}
```

```python
del prices["scissors"]
price = prices.pop("stamp")
print(price)              # 6500
print(prices)             # {'note': 4500, 'pen': 5500}
print("pen" in prices)    # True
print(5500 in prices)     # False
```

### 3. 둘러보기

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
for name, price in prices.items():
    print(f"{name:<8}{price:>6,}원")
# note     4,500원
# pen      5,000원
# stamp    6,500원
keys = list(prices.keys())
print(keys[0])                 # note
pair = list(prices.items())[1]
print(pair)                    # ('pen', 5000)
print(pair[0], pair[1])        # pen 5000
print(sum(prices.values()))    # 16000
cart = {"stamp": 3, "note": 2}
print(sorted(cart))            # ['note', 'stamp']
```

get은 없어도 되는 값에 써요. 처음 나온 단어는 get이 0을 돌려줘서 1부터 세요.

```python
settings = {"name": "kim"}
print(settings.get("lang", "ko"))    # ko
words = "note pen note stamp note pen".split()
count = {}
for w in words:
    count[w] = count.get(w, 0) + 1
print(count)                         # {'note': 3, 'pen': 2, 'stamp': 1}
```

### 4. 리스트와 섞기

```python
orders = [{"product": "note", "price": 4500, "qty": 2},
          {"product": "pen", "price": 5000, "qty": 1},
          {"product": "stamp", "price": 6500, "qty": 3}]
print(orders[1]["product"])    # pen
for order in orders:
    print(order["product"], order["price"] * order["qty"])
# note 9000
# pen 5000
# stamp 19500
```

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
cart = {"note": 2, "stamp": 3}
total = 0
for name, qty in cart.items():
    price = prices[name]
    print(f"{name} {qty}개 {price * qty:,}원")
    total += price * qty
print(f"합계 {total:,}원")
# note 2개 9,000원
# stamp 3개 19,500원
# 합계 28,500원
```

### 5. 실제로 써 보기

주문이 여러 번 들어와도 get 한 줄로 상품별 수량을 모아요. 3파트의 개수 세기와 같은 방법인데, 1 대신 주문의 `qty`만큼 더해요.

```python
orders = [{"product": "note", "qty": 2},
          {"product": "pen", "qty": 1},
          {"product": "note", "qty": 1},
          {"product": "stamp", "qty": 2},
          {"product": "pen", "qty": 3}]
sold = {}
for order in orders:
    name = order["product"]
    sold[name] = sold.get(name, 0) + order["qty"]
print(sold)                  # {'note': 3, 'pen': 4, 'stamp': 2}
print(sold["pen"])           # 4
print(sum(sold.values()))    # 9
```

2강의 우리 문구 주문 내역을 딕셔너리 리스트로 다시 출력하는 코드는 슬라이드 25쪽에 있어요. 다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `{}` | 빈 딕셔너리 |
| `d[키]` | 값 꺼내기. 없으면 `KeyError` |
| `d.get(키, 기본값)` | 값 꺼내기. 키가 없을 때만 기본값(안 적으면 `None`). 키가 있고 값이 `None`이면 `None` |
| `d[k] = d.get(k, 0) + 1` | 개수 세기. 처음 나온 키는 1부터 |
| `d[키] = 값` | 없으면 추가, 있으면 수정 |
| `del d[키]` | 키와 값 지우기 |
| `d.pop(키)` | 지우면서 값 돌려받기 |
| `키 in d`, `키 not in d` | 키가 있는지 확인하기 |
| `len(d)` | 쌍의 개수 |
| `d.keys()` `d.values()` `d.items()` | 키만, 값만, (키, 값) 쌍 모으기 |
| `for k, v in d.items():` | 한 쌍씩 꺼내기 |
| `list(d.keys())[0]` | 리스트로 바꿔 번호로 꺼내기 |
| `d[k] = d.get(k, 0) + 수량` | 상품별로 수량 모으기 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `KeyError: 'scissors'` | 없는 키를 꺼냈어요. 먼저 철자를 확인하고, 가격표에서 빠졌으면 `prices["scissors"] = 4000`으로 넣어요. 없어도 되는 값만 `get`으로 꺼내요 |
| `KeyError: 0` | 딕셔너리를 번호로 꺼냈어요. 딕셔너리는 `prices["note"]`처럼 키로 꺼내요 |
| `KeyError: 'Pen'` | 키는 대문자와 소문자를 구분해요. 만들 때 적은 그대로 적어요 |
| `TypeError: list indices must be integers or slices, not str` | 리스트에 키를 넣었어요. `orders[0]["product"]`처럼 번호부터 적어요 |
| `ValueError: too many values to unpack (expected 2)` | `for name, price in prices:`로 적어서 키 하나를 둘로 쪼개려 했어요. `prices.items()`로 적어요 |
| 합계가 생각보다 적게 나와요 | `prices.get(name, 0)`이 가격표에 없는 상품을 0원으로 계산했어요. 가격은 `prices[name]`으로 꺼내요 |
| 넣은 값 하나가 사라졌어요 | 같은 키를 두 번 넣었어요. 키가 겹치면 마지막 값만 남아요 |
| `TypeError: 'dict_keys' object is not subscriptable` | `keys()`에 바로 번호를 붙였어요. `list(prices.keys())[0]`처럼 리스트로 바꾼 뒤 꺼내요 |
| `5500 in prices`가 `False`예요 | `in`은 키만 확인해요. 값은 `5500 in prices.values()`로 찾아요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 사물함 그림, 주문 내역)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-dict-slides.html  배포용 HTML
python-dict-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/dict-demo > /tmp/dict-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-dict-slides.html
node ../tools/export.js slides python-dict-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 그래서 2, 3, 4파트의 첫 셀에서 `prices`나 `scores`를 다시 만들어요. 5파트는 4파트 커널에 이어서 실행해서 셀 번호가 [4]부터 이어지고, 오류 장은 4파트의 `scores`와 `orders`를 써요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. 주문 내역 출력의 한글은 슬라이드에서 영어 두 칸 너비로 그렸어요.

2026-11-08에 Stageshow 원칙으로 장 구성을 다시 짰어요. 장마다 주인공(코드 셀이나 사물함 그림)을 하나 두고, 설명은 옆 카드 대신 코드 줄과 그림에 직접 달았어요. 값은 사물함에서 출력으로 날아가고, 강조는 `tools/highlight.py`의 스포트라이트, 커서 클릭, 펜 표시를 장마다 골라 썼어요. 타자 치기 애니메이션은 쓰지 않아요.

2026-11-09에 새 강조 기법(`tools/HIGHLIGHT.md`)을 더했어요. 표지는 크게 들어오는 제목과 빛 훑기, 목록은 시차, 코드는 줄 스포트라이트, 합계는 숫자 올라가기, 고친 코드는 바뀐 글자만 칠하기예요. 오류 장의 TypeError 한 줄은 흔들고, 주문 내역 결과 칸은 한 번 확대해요. 막힐 때 장은 클릭이 7번에서 2번, 개수 세기 장은 6번에서 4번으로 줄었어요.

범위는 가볍게 잡았어요. `setdefault`, `zip()`, 딕셔너리 컴프리헨션, JSON, 키에 리스트를 못 쓰는 이유는 다루지 않아요. `if`는 6강에서 배워서 get이 줄인 긴 코드만 "참고, 읽기만"으로 보여 줘요. 사물함 그림에서 키를 "이름"이라고도 불렀는데, Git 덱의 브랜치 "이름표"와 섞이지 않게 "이름표"라는 말은 쓰지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 3강 · 2차원 리스트와 in 연산자](../14-python-2d-lists) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 5강 · 집합 →](../16-python-sets)

<!-- /curriculum:nav -->
