# FastAPI 1강 · 예외 처리, 파일, 타입 힌트

> 주문을 받아 `orders.json`에 저장하는 작은 프로그램을 만들어요. 수량이 잘못 적힌 주문은 이유를 출력하고 건너뛰어요. 프로그램을 다시 실행하면 앞에서 받은 주문에 이어서 저장해요. 만드는 동안 `try`와 `except`, 파일 읽고 쓰기, `json` 모듈, 타입 힌트를 차례로 써요. FastAPI로 서버를 만들 때도 요청으로 받은 값을 검사하고 저장하면서 이 문법을 다시 써요. 실습에서는 `~/shop-orders` 프로젝트의 `main.py`를 고치고 `uv run main.py`로 실행해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/129-python-errors-files/python-errors-files-slides.html) · [PDF 받기](https://axroadmap.com/decks/129-python-errors-files/python-errors-files-slides.pdf) | [Firebase 4강 · 실시간 주문 현황 만들기](../120-firebase-realtime) | [FastAPI 2강 · HTTP와 REST 기초](../130-http-rest) |

<!-- /curriculum:top -->

## 학습 목표

- 오류 하나에 프로그램이 멈춰 뒤의 줄이 실행되지 않는 것을 확인하고, `try`와 `except`로 고쳐요.
- 오류 종류마다 `except`를 두고 `as e`로 설명을 꺼내요. 오류가 나도 실행할 줄은 `finally`에 적어요.
- 잘못된 값이 들어오면 `raise ValueError("설명")`으로 오류를 내요.
- `with open(...)`으로 파일을 열고, 여는 방법 `"w"`, `"a"`, `"r"`의 차이를 설명해요.
- `for line in f:`로 한 줄씩 읽고 `strip()`과 `split()`으로 값을 나눠요.
- `json.dump`와 `json.load`로 리스트와 딕셔너리를 파일에 저장하고 다시 읽어요.
- 함수에 `price: int`, `-> int`, `list[str]`, `str | None = None` 같은 타입 힌트를 적어요.

## 시작하기 전에

- 터미널과 Git 10강의 uv로 프로젝트를 만들어요. `uv init`에는 파이썬 프로그래밍 17강에서처럼 `--no-package`를 붙여요.
- 파이썬 프로그래밍에서 배운 리스트와 `split`(2강), 딕셔너리와 `get()`(4강), `if`(6강), `for`(2강, 7강), 함수와 기본값(8강, 9강), 클래스(13강), `import`(17강)를 다시 써요.
- 파이썬 프로그래밍 18강에서는 `with open`으로 파일을 읽었고, 19강에서는 `raise`로 오류를 냈어요. 그때 짧게 넘어간 내용을 자세히 다뤄요.
- 자바스크립트 7강의 JSON, 10강의 `try` `catch` `finally` `throw`와 비교하고, SQL 9강에서 데이터베이스에 연결할 때 쓴 `with`도 다시 나와요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 3 | `uv init --no-package shop-orders`로 연습 프로젝트 만들기 |
| 1 · 왜 필요한가 | 4~7 | 사라지는 주문, 오류 하나에 멈추는 프로그램, 넣을 값의 타입을 알 수 없는 함수 |
| 2 · try와 except | 8~14 | 가장 짧은 `try`, 실행 순서, 오류 종류, `as e`, `finally`, `raise`, 자바스크립트와 비교 |
| 3 · 파일 읽고 쓰기 | 15~20 | `open`과 `write`, `open`에 넣는 세 가지, `with`, `"w"`와 `"a"`, 한 줄씩 읽기, 없는 파일 |
| 4 · JSON 파일 | 21~25 | `str()`로 저장했을 때의 문제, `json.dump`, `json.load`, `dumps`와 `loads`, 읽고 추가해서 다시 저장하기 |
| 5 · 타입 힌트 | 26~30 | `: int`와 `-> int`, 타입 힌트를 사용하는 곳, `list[str]`과 `dict[str, int]`, `\| None`, 클래스 |
| 6 · 오류와 실제 상황 | 31~37 | `"w"`로 지워진 주문, 파일 오류 세 가지, 깨진 JSON, `except Exception`의 문제, `store.py`와 주문 접수, 상품별 수량 |
| 정리 | 38~39 | 오류 메시지별 원인과 고치는 방법, 한 장 요약 |

## 핵심 개념

### 실무 상황 (4~5쪽)

전화와 메일로 받은 주문을 정리하는 프로그램에 수량 `"2"`, `"두 개"`, `"1"`이 차례로 들어왔어요. 첫 주문은 접수됐지만 `"두 개"`에서 `ValueError`가 나면서 프로그램이 멈췄어요. `int()`가 `"두 개"`를 숫자로 바꾸지 못했기 때문이에요. 뒤에 있던 수량 `"1"`은 정상인데도 접수되지 않았어요.

프로그램을 다시 실행하니 먼저 접수한 주문까지 없어졌어요. 주문을 리스트에만 담아 둬서 프로그램이 끝날 때 함께 지워진 거예요. 주문을 하나 추가하는 코드를 두 번 실행해도 `오늘 주문: 1 건`이 두 번 나올 뿐, 2건으로 늘지 않아요.

### 배우는 내용 (6~7쪽)

실행하는 중에 나는 오류를 파이썬에서는 예외(exception)라고 하고, 예외가 났을 때 할 일을 정해 두는 것을 예외 처리라고 해요. 이번에는 예외 처리로 잘못된 주문만 건너뛰고, 정상으로 접수한 주문은 JSON 파일에 저장해요. JSON은 자바스크립트 7강에서 쓴 데이터 형식이에요.

함수에도 고칠 곳이 있어요. 가격과 수량을 곱하는 `total(price, qty)`에 파일에서 읽은 문자열 `"4500"`과 수량 2를 넣으면, 문자열을 두 번 이어 붙인 `45004500`이 나와요. 함수의 첫 줄에 `price: int`라고 적어 두면 숫자를 넣어야 한다는 것을 알 수 있어요. 받을 값과 반환할 값의 타입을 적는 이 문법을 타입 힌트라고 해요.

### 필요한 이유 (4~5, 8, 25~26쪽)

같은 값을 넣고 고치기 전과 후의 결과를 비교했어요.

| 확인한 내용 | 고치기 전 | 고친 뒤 |
| --- | --- | --- |
| 수량 `"2"`, `"두 개"`, `"1"` 처리하기 | 1건을 접수하고 멈춰요 | 2건을 접수하고 `"두 개"`는 안내만 출력해요 |
| 주문을 추가하는 프로그램을 두 번 실행한 뒤의 주문 수 | 1건 | 2건 |
| `total("4500", 2)`의 결과 | `45004500` | 타입 힌트를 적어도 `45004500` |

파이썬은 실행할 때 타입 힌트를 검사하지 않아서 표 마지막 줄의 결과는 고친 뒤에도 같아요. 대신 FastAPI가 요청으로 받은 값을 타입 힌트와 비교해요. 숫자가 필요한 자리에 `"두 개"`가 오면 함수를 실행하지 않고 오류로 응답해요.

### 오류가 나도 계속 실행하기 (8~14쪽)

오류가 날 수 있는 줄은 `try:` 아래에, 오류가 났을 때 실행할 줄은 `except 오류이름:` 아래에 들여 써요. `except`는 이름을 적어 둔 오류만 처리해요. `finally:` 아래에 적은 줄은 오류가 나도, 나지 않아도 실행돼요. 아래 표에는 `except ValueError:`와 `finally:`만 있는 함수에 주문 세 건을 넣었을 때 어떤 블록이 실행됐는지 적었어요. 가격표에는 볼펜만 있어요.

| 주문 | `try` | `except ValueError` | `finally` | 그다음 |
| --- | --- | --- | --- | --- |
| 볼펜, `"2"` | 끝까지 실행 | 건너뜀 | 실행 | 다음 주문으로 넘어가요 |
| 볼펜, `"두 개"` | 오류가 난 줄에서 중단 | 실행 | 실행 | 다음 주문으로 넘어가요 |
| 필통, `"1"` | `KeyError`로 중단 | 건너뜀 | 실행 | 프로그램이 멈춰요 |

필통 주문도 처리하려면 `except KeyError as e:`를 하나 더 적어요. `as e`를 붙이면 오류가 `e`에 담겨서, `print(e)`를 실행하면 설명이 나와요.

수량 0은 `int()`로 바꿀 때 오류가 나지 않지만 주문으로 받으면 안 되는 값이에요. 이런 값은 `if qty < 1:`로 확인하고 `raise ValueError("수량은 1개 이상이에요")`로 오류를 내요. 함수는 그 줄에서 끝나고, 함수를 호출한 곳의 `except`가 이 오류를 처리해요.

### 파일에 쓰고 읽기 (15~20쪽)

`with open("orders.txt", "a", encoding="utf-8") as f:`로 파일을 열면 블록 안에서 `f`로 파일을 다뤄요. 블록이 끝나면 파이썬이 파일을 닫아 주고, 안에서 오류가 나도 닫아요. 파일에 있던 내용이 남을지 지워질지는 두 번째에 적는 여는 방법에 따라 달라요.

| 여는 방법 | 하는 일 | `스프링노트 2`를 적는 코드를 두 번 실행한 결과 |
| --- | --- | --- |
| `"w"` | 파일을 비우고 새로 써요 | 한 줄 |
| `"a"` | 있던 내용 끝에 이어 써요 | 두 줄 |
| `"r"` 또는 생략 | 읽기만 해요 | `write`를 호출하면 오류가 나요 |

읽은 값은 `볼펜 1\n`처럼 줄바꿈까지 들어 있는 문자열이에요. `strip()`으로 `\n`을 없애고 `split()`으로 빈칸에서 나눈 다음, 수량은 `int()`로 바꿔야 계산에 쓸 수 있어요.

`encoding`에는 문자를 저장할 때 쓰는 규칙을 적어요. Python 3.15부터는 생략해도 UTF-8이지만, 3.14 이하의 한국어 Windows는 cp949로 읽고 써서 한글이 깨질 수 있어요. 어느 컴퓨터에서든 똑같이 읽고 쓰도록 `encoding="utf-8"`을 항상 적어요.

### JSON 파일로 저장하기 (21~25쪽)

딕셔너리를 `str()`로 바꿔 저장하면 다시 읽었을 때 문자열이라서 `"product"` 키로 값을 꺼낼 수 없어요. `json.dump(orders, f)`로 저장하고 `json.load(f)`로 읽으면 리스트와 딕셔너리로 돌아와요. 저장할 때 `ensure_ascii=False`를 넣으면 한글이 그대로 저장되고, `indent=2`를 넣으면 줄을 나눠 두 칸씩 들여 써요.

주문을 한 건 추가할 때는 `orders.json`을 읽어 리스트에 담고, `append`로 새 주문을 추가한 뒤, `"w"`로 열어 리스트 전체를 다시 저장해요. `"w"`는 파일을 비우지만 앞 주문이 이미 리스트에 들어 있어서 사라지지 않아요. 처음 실행할 때는 읽을 파일이 없으니 `FileNotFoundError`를 처리하고 빈 리스트로 시작해요.

### 타입 힌트 적기 (26~30쪽)

매개변수에는 이름 뒤에 콜론과 타입을, 반환값에는 괄호 뒤에 `->`와 타입을 적어요.

| 타입 힌트 | 뜻 |
| --- | --- |
| `def total(price: int, qty: int) -> int:` | 정수 두 개를 받아 정수를 반환해요 |
| `products: list[str]` | 문자열이 든 리스트예요 |
| `stock: dict[str, int]` | 키가 문자열, 값이 정수인 딕셔너리예요 |
| `def find_price(name: str) -> int \| None:` | 정수나 `None`을 반환해요 |
| `memo: str \| None = None` | 호출할 때 생략해도 되고, 생략하면 `None`이에요 |

타입 힌트는 주로 함수의 매개변수와 반환값에 적어요. 변수에는 `counts: dict[str, int] = {}`처럼 처음 값만 봐서는 무엇이 들어갈지 알 수 없을 때 적어요. VS Code에서 함수 이름 뒤에 괄호를 열면 타입 힌트가 말풍선으로 나와서 어떤 값을 넣을지 알 수 있어요. FastAPI에서는 클래스에 `product: str`처럼 속성과 타입을 적어 요청으로 받을 JSON의 형식을 정해요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `except ValueError`처럼 종류 적기 | 오타처럼 예상하지 못한 오류는 처리하지 않아서 메시지에 원인이 나와요 | 적지 않은 종류의 오류가 나면 프로그램이 멈춰요 |
| `except Exception`으로 처리하기 | 거의 모든 오류에서 프로그램이 멈추지 않아요 | `json.load`를 `json.laod`로 잘못 써도 "orders.json이 깨졌어요"라고 안내해서 원인을 잘못 짚게 돼요 |
| 텍스트 파일에 `"a"`로 이어 쓰기 | 앞 내용을 읽지 않고 한 줄만 추가해요 | 읽을 때 줄마다 나누고 타입을 바꾸는 코드가 필요해요 |
| JSON 파일 | 리스트와 딕셔너리를 바로 저장하고 읽어요 | 한 건을 추가할 때도 전체를 다시 써야 하고, 쉼표 하나만 잘못 남아도 파일 전체를 읽지 못해요 |

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 값을 보고 미리 확인할 수 있어요 | `if` | 수량이 1보다 작은지 |
| 실행해 봐야 알 수 있어요 | `try`와 `except` | 문자열이 숫자로 바뀌는지, 파일이 있는지 |
| 기록을 끝에 추가하기만 해요 | 텍스트 파일과 `"a"` | 프로그램 실행 기록 |
| 저장한 값을 다시 읽어 계산해요 | JSON 파일 | 혼자 쓰는 주문 정리 프로그램 |
| 여러 사람이 동시에 주문해요 | 데이터베이스 | FastAPI 8강에서 만들 주문 서버 |

## 실습

### 1. 연습 프로젝트 만들기

```bash
cd ~
uv init --no-package shop-orders
cd shop-orders
uv run main.py
```

```
Initialized project `shop-orders` at `/Users/haneul/shop-orders`
Using CPython 3.15.3
Creating virtual environment at: .venv
Hello from shop-orders!
```

uv 0.12부터 `uv init`은 `src` 폴더가 있는 패키지 구조를 만들어요. `--no-package`를 붙이면 `main.py` 하나로 시작해요. 2번부터는 `main.py`의 내용을 아래 코드로 바꿔 저장하고 `uv run main.py`로 실행해요.

### 2. 오류가 나도 다음 주문 받기

먼저 `try`와 `except` 없이 `print(int(q), "개 접수")`만 두고 실행해서 `두 개`에서 멈추는 것을 확인해요. 그다음 아래처럼 고쳐요.

```python
qtys = ["2", "두 개", "1"]
for q in qtys:
    try:
        print(int(q), "개 접수")
    except ValueError:
        print("숫자가 아니에요:", q)
print("오늘 주문 끝")
```

```
2 개 접수
숫자가 아니에요: 두 개
1 개 접수
오늘 주문 끝
```

### 3. 오류 종류마다 except 두기

11쪽의 코드를 실행해요. `ValueError`와 `KeyError`를 따로 처리하고, `as e`로 꺼낸 설명을 안내에 함께 출력해요.

```
볼펜 10000 원
수량 오류: invalid literal for int() with base 10: '두 개'
없는 상품: '필통'
```

### 4. 오류가 나도 finally는 실행하기

가격표 `prices`에 필통이 없어서 세 번째 주문에서 `KeyError`가 나요. `except ValueError`는 이 오류를 처리하지 않아요.

```python
prices = {"볼펜": 5000}


def take(name, q):
    try:
        print(prices[name] * int(q), "원")
    except ValueError:
        print("다시 적어 주세요:", q)
    finally:
        print("기록을 남겨요")


take("볼펜", "2")
take("볼펜", "두 개")
take("필통", "1")
```

```
10000 원
기록을 남겨요
다시 적어 주세요: 두 개
기록을 남겨요
기록을 남겨요
Traceback (most recent call last):
  ⋮ (File 줄은 생략했어요)
KeyError: '필통'
```

이번에는 `finally:` 줄을 지우고 `print("기록을 남겨요")`의 들여쓰기를 `try`와 맞춰요. 필통을 받을 때도 기록이 남을지 먼저 적어 보고 실행해요. 앞의 네 줄은 같지만, 필통에서는 `기록을 남겨요`가 나오지 않고 바로 `KeyError`로 멈춰요. 처리하지 않은 오류로 멈출 때도 실행해야 하는 줄은 `finally`에 적어요.

### 5. 파일에 이어 적고 한 줄씩 읽기

아래 코드를 `uv run main.py`로 두 번 실행하고 `cat orders.txt`로 내용을 확인해요. `스프링노트 2`가 두 줄 나와요.

```python
with open("orders.txt", "a", encoding="utf-8") as f:
    f.write("스프링노트 2\n")
print("한 줄 더했어요")
```

VS Code에서 `orders.txt`를 열어 `스프링노트 2`, `볼펜 1`, `필통 3` 세 줄로 바꿔 저장해요. 아래 코드로 한 줄씩 읽으면 `스프링노트: 2개`처럼 상품과 수량이 세 줄 나와요.

```python
with open("orders.txt", encoding="utf-8") as f:
    for line in f:
        product, qty = line.strip().split()
        print(f"{product}: {int(qty)}개")
```

### 6. 파일이 없을 때 빈 값으로 시작하기

5번에서 만든 `orders.txt`를 지우고 20쪽의 코드를 실행해요. 읽을 파일이 없어서 `FileNotFoundError`가 나지만, `except`에서 처리하고 빈 문자열로 시작해요. `orders.txt`를 지우지 않았다면 오류 없이 읽은 글자 수만 나와요. 8번에서는 같은 방법으로 JSON 파일을 읽어요.

### 7. JSON 파일에 쓰고 읽기

22쪽의 코드로 주문 두 건을 `orders.json`에 저장한 뒤 VS Code에서 파일을 열어 봐요. 이어서 23쪽의 코드로 파일을 읽으면 `<class 'list'>`, `볼펜 1 개`, `모두 3 개`가 나와요. 읽은 값은 저장할 때와 같은 리스트와 딕셔너리라서 번호와 키로 꺼낼 수 있어요.

### 8. 주문을 읽고 추가해서 다시 저장하기

7번에서 만든 `orders.json`을 지우고 세 번 실행해요. 실행할 때마다 앞 주문에 한 건이 추가돼서 `지금까지 1 건`, `지금까지 2 건`, `지금까지 3 건`이 나와요.

```python
import json

try:
    with open("orders.json", encoding="utf-8") as f:
        orders = json.load(f)
except FileNotFoundError:
    orders = []

orders.append({"product": "스프링노트", "qty": 2})

with open("orders.json", "w", encoding="utf-8") as f:
    json.dump(orders, f, ensure_ascii=False, indent=2)
print("지금까지", len(orders), "건")
```

### 9. 함수에 타입 힌트 적기

`qty`와 `memo`에는 타입과 기본값을 함께 적었어요. 상품만 넣으면 `볼펜 1개`, 세 값을 모두 넣으면 `볼펜 2개 (문 앞 배송)`이 나와요.

```python
def order_line(product: str, qty: int = 1, memo: str | None = None) -> str:
    line = f"{product} {qty}개"
    if memo:
        line = line + f" ({memo})"
    return line


print(order_line("볼펜"))
print(order_line("볼펜", 2, "문 앞 배송"))
```

### 10. 실제 상황: store.py와 주문 접수

8번에서 만든 `orders.json`을 지우고 시작해요. 파일을 읽고 쓰는 두 함수는 `store.py`에 적어요(35~37쪽).

```python
import json

FILE = "orders.json"


def load_orders() -> list[dict]:
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_orders(orders: list[dict]) -> None:
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)
```

`main.py`에서 두 함수를 import해서 써요. 저장한 뒤 `uv run main.py`를 두 번 실행해요.

```python
from store import load_orders, save_orders


def add_order(product: str, qty: int) -> int:
    if qty < 1:
        raise ValueError("수량은 1개 이상이에요")
    orders = load_orders()
    orders.append({"product": product, "qty": qty})
    save_orders(orders)
    return len(orders)


for product, qty in [("스프링노트", 2), ("볼펜", 0), ("필통", 1)]:
    try:
        count = add_order(product, qty)
        print(f"{product} 접수, 지금까지 {count}건")
    except ValueError as e:
        print(f"{product} 접수 안 함: {e}")
```

```
스프링노트 접수, 지금까지 1건
볼펜 접수 안 함: 수량은 1개 이상이에요
필통 접수, 지금까지 2건
```

위 출력은 첫 번째 실행 결과예요. 두 번째 실행에서는 파일에 저장된 2건에 이어서 3건과 4건이 나와요. `orders.json`을 지우지 않고 시작했다면 8번에서 저장한 3건 때문에 첫 실행이 4건부터 나와요.

37쪽의 코드로 `summary.py`를 만들고 `uv run summary.py`를 실행하면 상품별 수량을 더한 `{'스프링노트': 4, '필통': 2}`가 나와요. 그다음 `orders.json`의 마지막 `}` 뒤에 쉼표를 넣고 다시 실행해서, 몇째 줄이 깨졌는지 알려 주는 안내를 확인해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv init --no-package shop-orders` | `main.py` 하나로 시작하는 uv 프로젝트를 만들어요 |
| `try:` | 오류가 날 수 있는 줄을 이 아래에 들여 써요 |
| `except ValueError as e:` | `ValueError`를 처리하고, 오류를 `e`에 담아요 |
| `finally:` | 오류가 나도, 나지 않아도 실행할 줄을 적어요 |
| `raise ValueError("설명")` | 적은 설명으로 오류를 내요 |
| `with open("orders.txt", "a", encoding="utf-8") as f:` | 파일을 이어 쓰기로 열고, 블록이 끝나면 닫아요 |
| `f.write("볼펜 1\n")` | 파일에 문자열을 써요. 줄을 바꾸려면 `\n`을 직접 적어요 |
| `line.strip().split()` | 줄 끝의 `\n`을 없애고 빈칸에서 나눠요 |
| `json.dump(orders, f, ensure_ascii=False, indent=2)` | 리스트와 딕셔너리를 JSON 파일에 저장해요 |
| `json.load(f)` | JSON 파일을 리스트와 딕셔너리로 읽어요 |
| `def total(price: int, qty: int) -> int:` | 받을 값과 반환할 값의 타입을 적어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ValueError: invalid literal for int() with base 10: '두 개'` | 숫자로 바꿀 수 없는 문자열을 `int()`에 넣었어요 | `try`와 `except ValueError`로 처리해요 |
| `KeyError: '필통'` (except가 있는데도 멈춤) | `except ValueError`는 `KeyError`를 처리하지 않아요 | `except KeyError`를 추가해요 |
| `FileNotFoundError: [Errno 2] No such file or directory` | 파일이 없거나 이름이 틀렸어요 | 처음 실행하는 것이라면 `except FileNotFoundError`에서 빈 값으로 시작해요. 아니라면 파일 이름과 실행한 폴더를 확인해요 |
| `io.UnsupportedOperation: not writable` | 읽기용으로 연 파일에 썼어요 | `open`에 `"w"`나 `"a"`를 적어요 |
| `ValueError: I/O operation on closed file.` | `with` 블록 밖에서 `f.write`를 호출했어요 | `f.write`를 `with` 안으로 들여 써요 |
| `TypeError: write() argument must be str, not int` | `write`에 숫자를 그대로 넣었어요 | `f.write(f"{qty}\n")`처럼 문자열로 바꿔요 |
| `json.decoder.JSONDecodeError: Illegal trailing comma ...` | JSON 파일 끝에 쉼표가 남았어요 | 쉼표를 지워요. JSON 파일은 손으로 고치지 말고 `json.dump`로 저장해요 |
| `json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes` | 키나 문자열을 작은따옴표로 감쌌어요 | 큰따옴표로 바꿔요 |
| `TypeError: string indices must be integers, not 'str'` | `str()`로 저장한 파일을 읽으면 문자열이라 키로 꺼낼 수 없어요 | `json.dump`로 저장하고 `json.load`로 읽어요 |
| 파일 내용이 사라졌어요 (오류 없음) | 주문을 추가하려다 `"w"`로 열었어요 | `"a"`로 열거나, 먼저 읽고 추가한 뒤 다시 저장해요 |
| 파일은 정상인데 깨졌다고 안내해요 | `except Exception`이 오타로 난 오류까지 처리했어요 | `except json.JSONDecodeError`처럼 종류를 좁혀요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

슬라이드에 나오는 코드는 `tools/scenes.py`에 있어요. `tools/demo.sh`를 실행하면 코드마다 나온 출력이 `tools/out.json`에 저장돼요. `tools/gen.py`는 두 파일을 읽어 `slides/`의 장을 만들어요. 배포하는 파일은 `python-errors-files-slides.html`과 같은 이름의 PDF예요.

- 터미널 출력은 `tools/demo.sh`가 `HOME=/Users/haneul`에서 uv 0.14.0과 Python 3.15.3으로 실제로 실행한 결과예요. 코드마다 프로젝트를 새로 복사해서 실행하므로 앞 장에서 만든 파일이 남지 않아요.
- json 모듈 안쪽의 오류 줄(파이썬 설치 폴더의 `json/__init__.py` 등)은 직접 쓴 코드가 아니라서 슬라이드에서는 "json 모듈 안쪽 줄은 생략했어요" 한 줄로 바꿨어요.
- VS Code 말풍선(27쪽)은 실제 화면을 찍은 사진이 아니라 그림이에요. FastAPI의 `BaseModel`(30쪽)은 미리 보여 주는 코드라서 "참고, 읽기만"이라고 적었어요.
- 다루지 않은 것: `try`의 `else`, 오류 클래스 직접 만들기, 받은 오류 다시 내기, `pathlib`, `csv`, mypy 같은 타입 검사기, `Optional` `Union` `Any`, `TypedDict` `dataclass`, Pydantic 실습.

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)의 `check.js`, `boxcheck.js`, `build_player.js`, `export.js`예요. 이 폴더에서 `node ../tools/build_player.js slides python-errors-files-slides.html`처럼 실행해요. 직접 해 보기 문제는 `tools/practice.py`에 있고, `python3 tools/practice.py`를 실행하면 정답의 출력까지 `practice.json`에 저장돼요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Firebase 4강 · 실시간 주문 현황 만들기](../120-firebase-realtime) · [커리큘럼](../README.md) · [다음: FastAPI 2강 · HTTP와 REST 기초 →](../130-http-rest)

<!-- /curriculum:nav -->
