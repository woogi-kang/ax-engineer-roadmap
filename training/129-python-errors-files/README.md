# FastAPI 1강 · 예외 처리, 파일, 타입 힌트

> FastAPI 챕터로 가기 전에 파이썬에서 아직 배우지 않은 세 가지를 채워요. 오류가 나도 프로그램이 멈추지 않게 하는 `try`와 `except`, 프로그램을 꺼도 주문이 남도록 파일과 JSON 파일에 쓰고 읽기, 함수가 무엇을 받고 돌려주는지 적어 두는 타입 힌트예요. 터미널과 Git 10강의 uv로 `~/shop-orders` 프로젝트를 만들고 `main.py`를 고쳐 가며 `uv run main.py`로 실행해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/129-python-errors-files/python-errors-files-slides.html) · [PDF 받기](https://axroadmap.com/decks/129-python-errors-files/python-errors-files-slides.pdf) | [Firebase 4강 · 실시간 주문 현황 만들기](../120-firebase-realtime) | [FastAPI 2강 · HTTP와 REST 기초](../130-http-rest) |

<!-- /curriculum:top -->

## 학습 목표

- 처리하지 않은 오류 하나가 뒤의 줄까지 모두 멈춘다는 것을 실제 화면으로 말할 수 있어요.
- `try:`와 `except 오류이름:`으로 오류가 나도 다음 줄로 이어 쇼핑몰 만들 수 있어요.
- `except`를 여러 개 두고, `as e`로 오류 설명을 꺼내 볼 수 있어요.
- `finally:`가 성공해도 실패해도 마지막에 실행된다는 것을 알아요.
- `raise ValueError("설명")`으로 잘못된 값을 직접 막을 수 있어요.
- `with open(이름, 방법, encoding="utf-8") as f:`로 파일을 열고, `"w"` `"a"` `"r"`의 차이를 말할 수 있어요.
- `read()`와 `for line in f:`로 파일을 읽고 `strip()`과 `split()`으로 한 줄을 나눌 수 있어요.
- `json.dump`와 `json.load`로 리스트와 딕셔너리를 JSON 파일에 그대로 저장하고 불러올 수 있어요.
- 함수에 `price: int`, `-> int`, `list[str]`, `str | None = None` 같은 타입 힌트를 적을 수 있어요.

## 시작하기 전에

- 터미널과 Git 10강의 uv(`uv init`, `uv run`)를 써요. 처음 보는 옵션 `--no-package`는 1장에서 설명해요.
- 파이썬 프로그래밍 2강의 리스트와 `split`, 파이썬 프로그래밍 4강의 딕셔너리와 `get()`, 파이썬 프로그래밍 6강의 `if`, 파이썬 프로그래밍 2강·7강의 `for`, 파이썬 프로그래밍 8강·9강의 함수와 기본값, 파이썬 프로그래밍 13강의 클래스, 파이썬 프로그래밍 17강의 `import`와 모듈 나누기, SQL 9강의 `with`를 이어서 써요.
- 자바스크립트 10강에서 배운 `try` `catch` `finally` `throw`, 자바스크립트 7강의 JSON과 비교해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 3 | `uv init --no-package shop-orders`로 연습 프로젝트 만들기 |
| 1 · 왜 필요한가 | 4~7 | 사라지는 주문, 오류 하나에 멈추는 프로그램, 무엇을 넣을지 모르는 함수 |
| 2 · try와 except | 8~14 | 가장 짧은 try, 실행 흐름, 오류 종류, `as e`, `finally`, `raise`, 자바스크립트 10강과 비교 |
| 3 · 파일 읽고 쓰기 | 15~20 | `open`과 `write`, 세 칸, `with`, `"w"`와 `"a"`, 한 줄씩 읽기, 없는 파일 |
| 4 · JSON 파일 | 21~25 | `str()`로 적으면 생기는 일, `json.dump`, `json.load`, `dumps`와 `loads`, 읽고 다시 쓰기 |
| 5 · 타입 힌트 | 26~30 | `: int`와 `-> int`, 누가 읽나, `list[str]`과 `dict[str, int]`, `| None`, 클래스 |
| 6 · 오류와 실제 상황 | 31~37 | `"w"` 사고, 파일 오류 세 가지, 깨진 JSON, `except Exception` 함정, store.py와 주문 접수, 상품별 잔 수 |
| 정리 | 38~39 | 이렇게 나오면 여기를 봐요, 한 장 요약 |

## 핵심 개념

- 오류 메시지는 맨 아래 줄부터 읽어요. 콜론 앞이 오류 종류(`ValueError`), 뒤가 설명이에요. 그 위의 `File ... line 숫자`가 내 코드의 줄이에요.
- 파일은 `with`로 열어요. 상자가 끝나면 파일이 저절로 닫혀요. `"w"`는 열 때 비우고 새로 적기, `"a"`는 끝에 이어 적기, 빼면 읽기예요.
- `encoding="utf-8"`은 늘 적어요. Python 3.15부터 기본값이 UTF-8이 됐지만 3.14 이하의 Windows는 cp949로 읽고 써서 한글이 깨질 수 있어요.
- JSON 파일은 `json.dump(값, f, ensure_ascii=False, indent=2)`로 쓰고 `json.load(f)`로 읽어요. 리스트와 딕셔너리 모양이 그대로 돌아와요.
- 타입 힌트는 사람, VS Code, FastAPI가 읽어요. 파이썬은 실행할 때 검사하지 않아서 틀린 값이 와도 그대로 실행돼요.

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

uv 0.12부터 `uv init`은 `src` 폴더가 있는 패키지 구조를 만들어요. `--no-package`를 붙이면 `main.py` 하나로 시작해요. 아래 실습은 `main.py`를 바꿔 저장하고 `uv run main.py`를 치는 순서예요.

### 2. 오류가 나도 다음 주문 받기

```python
qtys = ["2", "두 개", "1"]
for q in qtys:
    try:
        print(int(q), "잔 접수")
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

### 3. except 여러 개와 as e

```python
product = {"스프링노트": 4500, "볼펜": 5000}
orders = [("볼펜", "2"), ("볼펜", "두 개"), ("필통", "1")]
for name, q in orders:
    try:
        print(name, product[name] * int(q), "원")
    except ValueError as e:
        print("수량 오류:", e)
    except KeyError as e:
        print("없는 상품:", e)
```

```
볼펜 10000 원
수량 오류: invalid literal for int() with base 10: '두 개'
없는 상품: '필통'
```

### 4. finally

필통은 상품에 없어서 `KeyError`가 나요. 이 코드에는 `KeyError`를 받는 `except`가 없어요.

```python
product = {"볼펜": 5000}


def take(name, q):
    try:
        print(product[name] * int(q), "원")
    except ValueError:
        print("다시 적어 주세요:", q)
    finally:
        print("진동벨을 드려요")


take("볼펜", "2")
take("볼펜", "두 개")
take("필통", "1")
```

```
10000 원
진동벨을 드려요
다시 적어 주세요: 두 개
진동벨을 드려요
진동벨을 드려요
Traceback (most recent call last):
  ⋮ (File 줄은 줄였어요)
KeyError: '필통'
```

이번에는 `finally:` 줄을 지우고 `print("진동벨을 드려요")`를 `try`와 같은 칸에 맞춰 적어요. 필통을 받을 때도 안내가 나올까요? 예상을 적고 실행해요. 앞의 네 줄은 같고, 필통의 안내는 나오지 않은 채 `KeyError`로 멈춰요. 받지 않은 오류로 멈출 때도 할 일은 `finally`에 둬야 해요.

### 5. 파일에 이어 적고 한 줄씩 읽기

`main.py`를 아래처럼 바꾸고 두 번 실행한 뒤 `cat`으로 확인해요.

```python
with open("orders.txt", "a", encoding="utf-8") as f:
    f.write("스프링노트 2\n")
print("한 줄 더했어요")
```

```bash
uv run main.py
uv run main.py
cat orders.txt
```

```
한 줄 더했어요
한 줄 더했어요
스프링노트 2
스프링노트 2
```

`orders.txt`에 `스프링노트 2`, `볼펜 1`, `필통 3` 세 줄을 적어 두고 한 줄씩 읽어요.

```python
with open("orders.txt", encoding="utf-8") as f:
    for line in f:
        product, qty = line.strip().split()
        print(f"{product}: {int(qty)}개")
```

```
스프링노트: 2개
볼펜: 1개
필통: 3개
```

### 6. 없는 파일은 빈 값에서 시작하기

처음 실행할 때는 읽을 파일이 아직 없어요. `except FileNotFoundError:`로 받아서 빈 값으로 시작하면 멈추지 않아요. `orders.txt`로 해 보는 코드는 20쪽에 있어요. 앞에서 만든 `orders.txt`가 폴더에 남아 있으니 먼저 지우고 실행해요. 지우지 않으면 오류 없이 글자 수만 나와요. 아래 8번이 같은 모양이에요.

### 7. JSON 파일에 쓰고 읽기

```python
import json

orders = [{"product": "스프링노트", "qty": 2}, {"product": "볼펜", "qty": 1}]
with open("orders.json", "w", encoding="utf-8") as f:
    json.dump(orders, f, ensure_ascii=False, indent=2)

with open("orders.json", encoding="utf-8") as f:
    back = json.load(f)
print(type(back))
print(back[1]["product"], back[1]["qty"], "잔")
print("모두", sum([o["qty"] for o in back]), "잔")
```

```
<class 'list'>
볼펜 1 개
모두 3 개
```

### 8. 읽고, 더하고, 다시 쓰기

`orders.json`을 지우고 세 번 실행해요.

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

```
지금까지 1 건
지금까지 2 건
지금까지 3 건
```

### 9. 타입 힌트

```python
PRODUCT: dict[str, int] = {"스프링노트": 4500, "볼펜": 5000}


def find_price(name: str) -> int | None:
    return PRODUCT.get(name)


def order_line(product: str, qty: int = 1, memo: str | None = None) -> str:
    line = f"{product} {qty}개"
    if memo:
        line = line + f" ({memo})"
    return line


print(find_price("볼펜"), find_price("필통"))
print(order_line("볼펜"))
print(order_line("볼펜", 2, "얼음 적게"))
```

```
5000 None
볼펜 1개
볼펜 2개 (얼음 적게)
```

### 10. 실제 상황: store.py와 주문 접수

8번에서 쓴 `orders.json`을 지우고 시작해요. 파일을 읽고 쓰는 일은 `store.py`에 모아요(35~37쪽).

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

`main.py`에서 두 함수를 불러 써요. 저장한 뒤 `uv run main.py`를 두 번 실행해요.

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

두 번째 실행은 3건부터 이어서 세요. `orders.json`을 지우지 않고 처음 실행했다면 몇 건부터 나왔을까요? 8번에서 적은 3건이 파일에 남아 있어서 4건부터예요.

`summary.py`는 상품마다 몇 개인지 세요. `uv run summary.py`로 실행해요.

```python
import json

from store import load_orders


def count_by_product(orders: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for o in orders:
        counts[o["product"]] = counts.get(o["product"], 0) + o["qty"]
    return counts


try:
    print(count_by_product(load_orders()))
except json.JSONDecodeError as e:
    print("orders.json이 깨졌어요:", e)
```

```
{'스프링노트': 4, '필통': 2}
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv init --no-package shop-orders` | `main.py` 하나로 시작하는 uv 프로젝트를 만들어요 |
| `try:` | 오류가 날 수 있는 줄을 감싸요 |
| `except ValueError as e:` | 그 종류의 오류를 받고 설명을 `e`에 담아요 |
| `finally:` | 성공해도 실패해도 마지막에 실행해요 |
| `raise ValueError("설명")` | 내가 정한 오류를 일으켜요 |
| `with open("orders.txt", "a", encoding="utf-8") as f:` | 파일을 열고 상자가 끝나면 닫아요 |
| `f.write("글자\n")` | 파일에 글자를 적어요 |
| `line.strip().split()` | 줄 끝의 `\n`을 떼고 빈칸으로 나눠요 |
| `json.dump(orders, f, ensure_ascii=False, indent=2)` | 리스트와 딕셔너리를 JSON 파일에 적어요 |
| `json.load(f)` | JSON 파일을 리스트와 딕셔너리로 읽어요 |
| `def total(price: int, qty: int) -> int:` | 받을 값과 돌려줄 값의 타입을 적어요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ValueError: invalid literal for int() with base 10: '두 개'` | 숫자가 아닌 글자를 `int()`에 넣었어요 | `try`와 `except ValueError`로 받아요 |
| `KeyError: '필통'` (except가 있는데도 멈춤) | `except ValueError`는 `KeyError`를 받지 않아요 | 받을 종류를 맞게 적거나 `except`를 하나 더 둬요 |
| `FileNotFoundError: [Errno 2] No such file or directory` | 파일이 없거나 이름이 틀렸어요 | 처음 실행이면 `except FileNotFoundError`로 빈 값에서 시작해요 |
| `io.UnsupportedOperation: not writable` | 읽기용으로 연 파일에 썼어요 | `"w"`나 `"a"`를 넣어 열어요 |
| `ValueError: I/O operation on closed file.` | `with` 상자 밖에서 썼어요 | `f.write`를 `with` 안으로 들여 써요 |
| `TypeError: write() argument must be str, not int` | 숫자를 그대로 썼어요 | `f.write(f"{qty}\n")`처럼 글자로 바꿔요 |
| `json.decoder.JSONDecodeError: Illegal trailing comma ...` | JSON 파일 끝에 쉼표가 남았어요 | 쉼표를 지우고, JSON 파일은 `json.dump`로만 써요 |
| `json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes` | 작은따옴표로 적었어요 | JSON은 큰따옴표만 받아요 |
| `TypeError: string indices must be integers, not 'str'` | `str()`로 적은 파일을 읽어 글자에서 키로 꺼냈어요 | `json.dump`와 `json.load`로 바꿔요 |
| 파일 내용이 사라졌어요 (오류 없음) | 더하려고 `"w"`로 열었어요 | `"a"`로 열거나 읽고 더한 뒤 다시 써요 |
| 엉뚱한 안내만 찍혀요 | `except Exception`이 오타 오류까지 받았어요 | `except json.JSONDecodeError`처럼 종류를 좁혀요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`tools/scenes.py`에 장마다 쓰는 코드가 있어요. `tools/demo.sh`가 그 코드를 실제로 실행해 `tools/out.json`에 적고, `tools/gen.py`가 둘을 읽어 `slides/`의 장을 만들어요. 배포하는 파일은 `python-errors-files-slides.html`과 같은 이름의 PDF예요.

- 터미널 출력은 `tools/demo.sh`가 `HOME=/Users/haneul`에서 uv 0.14.0과 Python 3.15.3으로 실제로 실행한 값이에요. 실행할 때마다 프로젝트를 새로 복사해서 앞 장의 파일이 남지 않아요.
- json 모듈 안쪽의 오류 줄(파이썬 설치 폴더의 `json/__init__.py` 등)은 우리 코드가 아니라서 슬라이드에서 "json 모듈 안쪽 줄은 줄였어요" 한 줄로 줄였어요.
- VS Code 말풍선(27쪽)은 그림이에요. FastAPI의 `BaseModel`(30쪽)은 "참고, 읽기만"으로 미리 보여 주는 칸이에요.
- 다루지 않은 것: `try`의 `else`, 내 오류 클래스 만들기, 다시 던지기, `pathlib`, `csv`, mypy 같은 타입 검사기, `Optional` `Union` `Any`, `TypedDict` `dataclass`, Pydantic 실습.

검사, HTML, PDF를 만드는 공용 도구는 맨 위 [tools/](../tools)의 `check.js`, `boxcheck.js`, `build_player.js`, `export.js`예요. 이 폴더에서 `node ../tools/build_player.js slides python-errors-files-slides.html`처럼 쳐요. 실습 칸은 `python3 tools/practice.py`가 맞는 답을 실행해 `practice.json`에 적어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: Firebase 4강 · 실시간 주문 현황 만들기](../120-firebase-realtime) · [커리큘럼](../README.md) · [다음: FastAPI 2강 · HTTP와 REST 기초 →](../130-http-rest)

<!-- /curriculum:nav -->
