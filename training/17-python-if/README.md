# 파이썬 프로그래밍 6강 · 조건문 (if)

> 쇼핑몰에서는 주문 금액과 회원 여부에 따라 할인율과 배송비가 달라져요. 이번 강의에서는 조건에 따라 실행할 줄을 고르는 `if`를 배워요. 1강의 비교와 `and`, `or`, `not`, 3강의 `in`으로 조건을 적고, 2강의 `for` 안에 `if`를 넣어 조건에 맞는 값만 모아요. 4강과 5강에서 참고로 읽기만 했던 코드도 직접 적어요. 예제는 1~5강에서 쓰던 노트북에 이어서 실행하면 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/17-python-if/python-if-slides.html) · [PDF 받기](https://axroadmap.com/decks/17-python-if/python-if-slides.pdf) | [파이썬 프로그래밍 5강 · 집합](../16-python-sets) | [파이썬 프로그래밍 7강 · 반복문 (while, break)](../18-python-while) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- `if 조건:`과 4칸 들여쓰기로 조건이 True일 때만 실행할 줄을 정해요.
- 조건이 False일 때 실행할 줄은 `else`에 적고, 셋 이상 가운데 하나를 고를 때는 `elif`를 써요.
- `elif`는 처음 True인 곳만 실행하므로, 범위가 겹치는 조건은 좁은 쪽부터 적어요.
- `and`, `or`, `not`, `not in`, `9 <= hour < 18`로 조건을 합쳐요.
- `if`에 `0`, `""`, `[]`, `{}`, `set()`, `None`을 넣으면 False로 보는 것을 `bool()`로 확인해요.
- `for` 안에 `if`를 넣어 조건에 맞는 값을 모으고 개수를 세요.
- 한 줄 `값1 if 조건 else 값2`, 4강의 `get`, 5강의 `discard`를 원래 `if` 코드로 풀어 써요.
- `==` 자리에 쓴 `=`, 빠뜨린 콜론과 들여쓰기, `or` 뒤에 빠진 비교, 문자열과 숫자를 비교해서 나는 오류를 고쳐요.

## 시작하기 전에

1~5강에서 쓰던 `hello-uv` 폴더의 `basics.ipynb`에 이어서 적어요. 아래는 이번 강의에서 다시 쓰는 내용과 배운 곳이에요.

| 할 일 | 슬라이드 |
| --- | :---: |
| VS Code에 Python, Jupyter 확장 설치, `uv add --dev ipykernel`, 커널로 `.venv` 고르기 | 터미널과 Git 10강 · 25–27쪽 |
| 비교 `==` `>=`, `and` `or` `not`, `int()` | 1강 · 2, 4파트 |
| 리스트, `for`, f-string과 칸 맞추기 | 2강 |
| `in`과 `not in` | 3강 |
| 딕셔너리 `prices`, `get`, `items()` | 4강 |
| 집합, `discard` | 5강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, `basics.ipynb` 다시 열기 |
| 1. 참과 거짓으로 실행할 줄 고르기 | 4–7 | 가격표에 없는 주문에서 나는 `KeyError`, 실행 순서를 그린 흐름 그림, 가장 짧은 `if`와 콜론, 들여쓰기, True나 False가 나오는 조건 |
| 2. if, else, elif | 8–13 | False면 건너뛰기, 들여쓰기로 정하는 `if`의 범위, `else`, `elif`와 할인율, 조건 순서를 바꾸면 달라지는 결과, `if` 여러 개와 `elif` 비교 |
| 3. 조건 합치기 | 14–20 | 1강의 놀이기구 조건을 `and`로 적기, if 안의 if를 `and`로 줄이기, `or`, `not`과 `not in`, 범위 `9 <= hour < 18`, 비어 있으면 False(`bool()`), `if orders:`와 `if len(orders) > 0:` |
| 4. for와 함께, 줄여 쓰기 | 21–26 | for 안에 if를 넣어 필요한 값만 담기, 조건에 맞는 값 세기와 `count`, `items()`에서 찾기, 한 줄 `if else`, 4강의 `get`과 5강의 `discard`, 중복 없애기를 `if`로 풀어 쓰기 |
| 5. 자주 나는 오류 | 27–30 | `=`와 `==`(`SyntaxError`), 콜론과 들여쓰기(`IndentationError`), 비교를 빠뜨린 `or "pen"`, `"4500" >= 4000`(`TypeError`) |
| 6. 실습 | 31–34 | 장바구니 금액별 할인, 점수로 등급 매기기, 가격표에 없는 주문 빼고 계산하기, 상황에 맞는 `if` 형태 고르기 |
| 정리 | 35–36 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황

온라인 쇼핑몰 "우리 문구"는 주문 금액이 2만 원 이상이면 10%, 1만 원 이상이면 5%를 할인해요. 회원이거나 5만 원 이상 주문한 고객에게는 배송비도 받지 않아요. 말로는 간단한 규칙이지만, 1~5강에서 배운 문법만으로는 코드로 옮길 수 없어요. 셀에 적은 줄은 모두 실행되기 때문에, 10%를 할인하는 줄을 적으면 3,000원짜리 주문까지 할인돼요.

규칙을 코드로 옮겨도 조건의 순서가 잘못되면 금액이 틀려요. 1만 원 조건을 먼저 확인하게 적으면 25,000원 주문에도 5%만 적용돼서, 2,500원을 할인받아야 할 고객이 1,250원만 할인받아요.

### 배우는 내용

조건문은 조건이 True인지 False인지에 따라 실행할 줄을 고르는 문법이고, 파이썬에서는 `if`로 시작해요.

```python
total = 25000
rate = 0
if total >= 20000:
    rate = 10
print(f"할인 {total * rate // 100:,}원")    # 할인 2,500원
```

`total >= 20000`이 True라서 들여쓴 줄을 실행했고, 할인율 `rate`가 10이 됐어요. `total`이 3000이면 들여쓴 줄을 건너뛰어서 `할인 0원`이 나와요.

이어서 조건이 맞지 않을 때 실행할 줄을 `else`와 `elif`로 정하고, `and`와 `or`로 조건 여러 개를 합쳐요. 마지막 실습에서는 `for` 안에 `if`를 넣어 주문을 하나씩 확인하면서 가격표에 있는 상품만 계산해요.

### 필요한 이유

가격표에 없는 상품이 주문 목록에 하나라도 섞여 있으면 `prices[name]`에서 `KeyError`가 나고, 그 뒤의 주문은 계산하지 못해요. 4강에서 배운 `prices.get(name, 0)`을 쓰면 멈추지는 않지만, 없는 상품을 0원으로 더하기 때문에 무엇이 빠졌는지 알 수 없어요.

`if name in prices:`로 먼저 확인하면 가격표에 있는 상품만 금액을 더하고, 없는 상품은 이름을 따로 모아 고객에게 알릴 수 있어요. 실습에서는 주문 5개 가운데 가격표에 있는 3개를 더해 15,500원을 구하고, 나머지 두 상품의 이름을 출력해요.

### if와 else 쓰기

`if` 뒤에 조건을 적고 콜론(`:`)으로 끝낸 다음, 조건이 True일 때 실행할 줄을 4칸 들여써요. VS Code에서는 콜론 뒤에서 `Enter`를 누르면 4칸이 자동으로 들어가요.

```python
price = 4500
money = 3000
if money >= price:
    print("주문할 수 있어요")
else:
    print(f"{price - money}원 더 필요해요")    # 1500원 더 필요해요
print("다음 고객")                            # 다음 고객
```

3000은 4500보다 작아서 조건이 False이고, `else` 안의 줄을 실행했어요. 마지막 `print`는 들여쓰지 않아서 조건과 상관없이 실행돼요. 조건이 False일 때 할 일이 없으면 `else`는 적지 않아도 돼요.

파이썬은 들여쓰기로 `if`의 범위를 정해서, 들여쓰기가 틀리면 결과도 달라져요. `if` 안에 넣어야 할 `print("상품을 보냈어요")`를 들여쓰지 않으면, 돈이 모자란 주문에도 상품을 보냈다고 나와요.

### elif로 할인율 고르기

셋 이상 가운데 하나를 고를 때는 `elif`를 추가해요. 위에서부터 조건을 확인하다가 처음 True인 곳만 실행하고, 나머지는 확인하지 않아요.

```python
total = 12000
if total >= 20000:
    print("10% 할인")
elif total >= 10000:
    print("5% 할인")
else:
    print("할인 없음")
# 5% 할인
```

두 조건의 순서를 바꾸면 같은 금액에서도 결과가 달라져요.

| `total` | `>= 20000`을 먼저 확인 | `>= 10000`을 먼저 확인 |
| --- | --- | --- |
| 25000 | 10% 할인 | 5% 할인 |
| 12000 | 5% 할인 | 5% 할인 |
| 3000 | 할인 없음 | 할인 없음 |

25000은 10000 이상이기도 해서, 1만 원 조건이 위에 있으면 거기서 끝나요. 그래서 범위가 겹치는 조건은 좁은 쪽(금액이 큰 쪽)부터 적어요.

`elif` 자리에 `if`를 쓰면 두 조건을 따로 확인하기 때문에, `total`이 25000일 때 `10% 할인`과 `5% 할인`이 모두 출력돼요. 회원 쿠폰과 생일 쿠폰처럼 함께 쓸 수 있는 혜택이라면 `if`를 여러 번 써서 하나씩 확인해요.

### 조건 합치기

| 조건 | 뜻 |
| --- | --- |
| `a and b` | 둘 다 True일 때 True |
| `a or b` | 하나라도 True면 True |
| `not a` | `a`가 False일 때 True |
| `name not in prices` | 가격표에 없을 때 True |
| `9 <= hour < 18` | 9 이상이고 18 미만. `hour >= 9 and hour < 18`과 같아요 |

회원이거나 주문 금액이 5만 원 이상이면 배송비를 받지 않는 규칙은 `or`로 적어요.

```python
is_member = False
total = 60000
if is_member or total >= 50000:
    print("배송비가 무료예요")    # 배송비가 무료예요
```

`or` 양쪽에는 비교를 각각 적어야 해요. `order == "note" or "pen"`은 `order`가 무엇이든 늘 True로 봐요. `or` 뒤에 `"pen"`만 적으면 `order`와 비교하지 않고, 비어 있지 않은 문자열이라서 True로 보기 때문이에요. note와 pen만 할인하려고 이 조건을 쓰면 stamp까지 할인돼요. `order == "note" or order == "pen"`이나 `order in ["note", "pen"]`으로 고쳐요.

### 비어 있는지 확인하기

`if` 뒤에는 비교식 없이 값만 적어도 돼요. `0`, `""`, `[]`, `{}`, `set()`, `None`은 False로 보고, 값이 들어 있는 문자열과 리스트는 True로 봐요. 그래서 `if orders:`는 주문이 하나라도 있는지 확인하는 코드이고, `if len(orders) > 0:`과 결과가 같아요.

숫자 `0`은 False지만, 문자열 `"0"`은 글자가 하나 들어 있어서 True로 봐요. 헷갈리는 값은 `bool("0")`처럼 `bool()`에 넣어 확인해요.

### 실무 예제

`for` 안에 `if`를 넣으면 목록에서 조건에 맞는 것만 골라 처리해요. 아래 코드는 추천 목록에 넣을 5,000원 이하 상품을 골라요.

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
cheap = []
for name, price in prices.items():
    if price <= 5000:
        cheap.append(name)
print(cheap)    # ['note', 'pen']
```

`if`는 `for` 안에 있어서 4칸, `append`는 `if` 안에 있어서 8칸 들여써요. 목록 대신 개수가 필요하면 `n = 0`에서 시작해 `if` 안에서 `n += 1`을 실행해요.

### 짧은 코드를 if로 풀어 쓰기

4강의 `get`과 5강의 `discard`는 `if`로 풀어 쓸 수 있어요. 풀어 쓴 코드를 알아 두면 결과가 예상과 다를 때 어느 조건부터 확인할지 알 수 있어요.

| 짧은 코드 | `if`로 풀어 쓴 코드가 하는 일 |
| --- | --- |
| `msg = "5% 할인" if total >= 10000 else "할인 없음"` | 조건이 True면 앞의 값, False면 뒤의 값을 `msg`에 저장해요 |
| `prices.get("stampp", 5000)` | `"stampp" in prices`가 True면 그 가격, False면 5000을 써요 |
| `products.discard("tape")` | `"tape" in products`가 True일 때만 `remove`를 실행해요 |
| `orders.count("note")` | `for`로 하나씩 꺼내 `"note"`와 같으면 1을 더해요 |

### 장단점

**장점**

- `get`이나 한 줄 `if else`는 값 하나만 고르지만, `if`는 조건마다 여러 줄을 실행할 수 있어요.
- 가격을 꺼내기 전에 가격표에 있는지 확인하면, 없는 상품이 섞여 있어도 나머지 주문을 계산해요.
- `elif`를 쓰면 할인이 두 번 적용되지 않아요. 맞는 조건이 여러 개여도 하나만 실행하기 때문이에요.

**단점**

- 할인 구간이 늘 때마다 `elif`를 추가하고 순서도 다시 확인해야 해요.
- 순서나 들여쓰기가 틀려도 문법에 맞으면 그대로 실행돼요. 그래서 19,999원과 20,000원처럼 기준 바로 아래 금액과 기준 금액을 직접 넣어 확인해야 해요.
- `if` 안에 `if`를 계속 넣으면 어느 조건에 속한 줄인지 찾기 어려워요. 가장 안쪽에서만 할 일이 있으면 `and`로 합쳐요.

### 선택 기준

| 하려는 일 | 쓸 것 | 예 |
| --- | --- | --- |
| 조건이 맞을 때만 실행하기 | `if` | 없는 상품이 있으면 알려 주기 |
| 둘 중 하나는 꼭 실행하기 | `if`, `else` | 주문할 수 있음, 돈이 모자람 |
| 셋 이상 가운데 하나만 실행하기 | `if`, `elif`, `else` | 할인율, 등급 |
| 조건마다 따로 확인하기 | `if` 여러 번 | 함께 쓸 수 있는 쿠폰 |
| 변수에 둘 중 하나를 저장하기 | 한 줄 `if else` | 안내 문구 고르기 |

상품과 가격처럼 이름마다 값이 하나씩 정해져 있으면 `if` 대신 4강의 딕셔너리를 써요. `elif`로 적으면 상품이 100개일 때 조건도 100개가 필요하지만, 딕셔너리에 가격을 저장하면 `prices[name]`으로 바로 찾아요.

## 실습

VS Code에서 `hello-uv` 폴더를 연 다음 `basics.ipynb`를 열고, 오른쪽 위 커널이 `.venv`인지 확인해요. 아래 코드를 한 묶음씩 셀에 적고 `Shift+Enter`로 실행해요. `#` 뒤에 적은 글은 실제로 실행했을 때 나온 출력이에요.

### 1. if, else, elif

```python
price = 4500
money = 3000
if money >= price:
    print("주문할 수 있어요")
else:
    print(f"{price - money}원 더 필요해요")
# 1500원 더 필요해요
```

```python
total = 12000
if total >= 20000:
    print("10% 할인")
elif total >= 10000:
    print("5% 할인")
else:
    print("할인 없음")
# 5% 할인
```

`total`을 25000으로 바꿔 실행하면 `10% 할인`, 3000으로 바꾸면 `할인 없음`이 나와요. 아래처럼 10000 조건과 그 `print`를 함께 위로 옮기면 25000에서도 `5% 할인`이 나와요.

```python
total = 25000
if total >= 10000:
    print("5% 할인")
elif total >= 20000:
    print("10% 할인")
# 5% 할인
```

### 2. 조건 합치기

```python
height = 130
age = 9
if height >= 120 and age >= 7:
    print("탈 수 있어요")       # 탈 수 있어요
hour = 14
if 9 <= hour < 18:
    print("상담할 수 있어요")   # 상담할 수 있어요
print(bool(0), bool(4500))     # False True
print(bool([]), bool(["pen"])) # False True
```

### 3. for와 함께

```python
prices = {"note": 4500, "pen": 5000, "stamp": 6500}
price_list = [4500, 5000, 6500, 4000]
cheap = []
for p in price_list:
    if p <= 5000:
        cheap.append(p)
print(cheap)                   # [4500, 5000, 4000]
for name, price in prices.items():
    if price <= 5000:
        print(name, price)
# note 4500
# pen 5000
```

```python
if "stampp" in prices:
    price = prices["stampp"]
else:
    price = 5000
print(price)                        # 5000
print(prices.get("stampp", 5000))   # 5000
```

### 4. 실습: 가격표에 없는 주문 빼고 계산하기

```python
orders = ["note", "scissors", "stamp", "note", "tape"]
total = 0
skipped = []
for o in orders:
    if o in prices:
        print(f"{o:<8}{prices[o]:>6,}원")
        total += prices[o]
    else:
        skipped.append(o)
print(f"합계 {total:,}원")
if skipped:
    print("없는 상품:", skipped)
# note     4,500원
# stamp    6,500원
# note     4,500원
# 합계 15,500원
# 없는 상품: ['scissors', 'tape']
```

다 했으면 `Ctrl+S`(Mac `Cmd+S`)로 저장해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `if 조건:` | 조건이 True면 들여쓴 줄을 실행 |
| `else:` | 앞 조건이 모두 False일 때 들여쓴 줄을 실행 |
| `elif 조건:` | 앞 조건이 모두 False일 때 확인할 다음 조건 |
| `a and b`, `a or b`, `not a` | 둘 다 True, 하나라도 True, 뒤집기 |
| `x in d`, `x not in d` | 들어 있는지, 없는지 |
| `9 <= hour < 18` | 범위 안에 있는지 확인 |
| `bool(값)` | if에서 True로 볼지 False로 볼지 확인 |
| `값1 if 조건 else 값2` | 조건에 따라 두 값 중 하나를 고르는 한 줄 코드 |

## 문제 해결

| 증상 | 원인과 해결 |
| --- | --- |
| `SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?` | `if` 뒤에 `=` 하나를 썼어요. 같은지 비교할 때는 `==`를 써요 |
| `SyntaxError: expected ':'` | `if`, `elif`, `else` 줄 끝에 콜론이 없어요. 콜론이 있는데도 나오면 `else if 조건:`이나 `else 조건:`으로 적었는지 확인해요. 조건을 더 확인할 때는 `elif 조건:`으로 적어요 |
| `IndentationError: expected an indented block after 'if' statement on line 1` | `if` 다음 줄을 들여쓰지 않았어요. 4칸 들여써요 |
| `IndentationError: unexpected indent`, `IndentationError: unindent does not match any outer indentation level` | 같은 `if` 안에서 칸 수가 달라요. 4칸보다 더 들여쓰면 앞의 오류, 덜 들여쓰면 뒤의 오류가 나요. 모두 4칸으로 맞춰요 |
| `TypeError: '>=' not supported between instances of 'str' and 'int'` | 따옴표로 감싼 문자열과 숫자를 비교했어요. `int(price)`로 바꿔요 |
| 조건이 늘 True예요 | `order == "note" or "pen"`처럼 `or` 뒤에 비교를 빠뜨렸어요. `order == "note" or order == "pen"`이나 `order in ["note", "pen"]`으로 고쳐요 |
| 25000원인데 5% 할인이 나와요 | `elif` 순서가 바뀌었어요. 좁은 조건(큰 금액)을 위에 둬요 |
| 돈이 모자란데 `상품을 보냈어요`가 나와요 | 그 줄이 `if` 밖에 있어요. 4칸 들여써서 `if` 안에 넣어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분 (gen.py가 만들어요)
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장과 deck.json 생성 (노트북 셀, 실행한 줄 표시, 흐름 그림)
  demo.sh          hello-uv를 새로 만들고 노트북 셀을 실제로 실행해 출력 확인
  run_nb.py        셀을 프로젝트 커널로 실행 (demo.sh가 불러요)
python-if-slides.html  배포용 HTML
python-if-slides.pdf   슬라이드 PDF
```

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 실행해요.

슬라이드 HTML을 직접 고치지 말고 스크립트를 고친 뒤 다시 만들어요.

```bash
bash tools/demo.sh /tmp/if-demo > /tmp/if-demo.log 2>&1
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides python-if-slides.html
node ../tools/export.js slides python-if-slides.pdf
```

셀 출력은 `tools/demo.sh`가 hello-uv를 만들고 `tools/run_nb.py`로 그 커널에서 실제로 실행한 결과예요. 파트마다 새 커널에서 위에서부터 차례로 실행해서, 셀 번호가 파트마다 [1]부터 시작해요. 오류는 Traceback 위쪽 줄을 빼고 마지막 줄만 옮겼어요. 27쪽만 줄 번호를 읽는 법을 보여 주려고 `Cell In[1], line 2` 줄을 남겼어요. 11쪽 왼쪽 아래의 세 가지 결과와 13쪽 아래쪽 셀 [7]은 2파트 커널에서 같은 셀을 `total`만 바꿔 실행해서 얻었어요.

코드 위의 색 띠에서 초록은 실행한 줄, 회색은 건너뛴 줄이나 비교할 원래 코드, 빨강은 문제가 있는 줄, 파랑은 눈여겨볼 줄이에요. 클릭할 때마다 하나씩 나타나요.

`match`, `input()`, 바다코끼리 연산자 `:=`는 다루지 않아요. 27쪽의 오류 메시지에 `:=`가 나오지만 배우지 않은 기호라 넘어가도 된다고 적었어요. 4, 5강에서 참고로 읽기만 한 코드는 4파트(25, 26쪽)에서 직접 적는 셀로 바꿨어요. 26쪽 오른쪽 셀은 5강과 결과를 비교하기 쉽게 5강의 주문 목록을 다시 만들어 써요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 5강 · 집합](../16-python-sets) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 7강 · 반복문 (while, break) →](../18-python-while)

<!-- /curriculum:nav -->
