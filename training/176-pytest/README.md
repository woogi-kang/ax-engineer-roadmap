# 파이썬 프로그래밍 19강 · pytest로 코드 확인하기

> 산 금액을 넣으면 낼 돈을 돌려주는 함수 하나를 만들어요. 두 번 찍어 봤을 때는 맞았는데, 딱 10,000원을 산 손님만 할인을 못 받아요. 이런 자리를 눈 대신 pytest가 확인하게 해요. 테스트를 쓰고, 빨간 실패 화면을 읽고, 값만 바꿔 여러 번 돌려요. 마지막에는 18강의 `report.py`에서 동료가 망가뜨린 두 줄을 테스트로 찾아 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/176-pytest/pytest-slides.html) · [PDF 받기](https://axroadmap.com/decks/176-pytest/pytest-slides.pdf) | [파이썬 프로그래밍 18강 · 파이썬 명령줄 도구](../175-python-cli) | [Docker와 데이터베이스 1강 · 컨테이너 실행하기](../29-docker-basics) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- 맞아야 하는 것을 `assert`로 적은 `test_` 함수를 만들고 `uv run pytest`로 돌려요.
- 실패 화면에서 어느 테스트가 어느 줄에서 멈췄는지, 나온 값과 적은 값이 무엇인지 찾아요.
- 함수가 틀렸는지 테스트가 틀렸는지 약속을 보고 정해요.
- 경계 값을 골라 `parametrize`로 한 번에 여러 번 돌려요.
- 오류가 나야 맞는 경우를 `pytest.raises`로 확인해요.
- 다른 사람이 고친 코드에서 고장 난 함수를 테스트로 찾아요.

## 시작하기 전에

- 파이썬: `if`와 비교(6강), 함수와 `return`(8강), `from 파일 import 함수`([17강](../28-python-modules))
- 터미널: `uv init --no-package`, `uv add`, `uv run`([터미널과 Git 10강](../09-python-uv)), 커밋([터미널과 Git 2강](../02-git-basics))
- [18강](../175-python-cli)의 `cafe-report` 폴더에서 이어 해요. 18강을 건너뛰었어도 실습 1단계의 시작 파일로 할 수 있어요.

오류를 일부러 내는 `raise`는 여기서 한 줄로 뜻만 보고 써요. 난 오류를 받아 다르게 처리하는 방법은 [FastAPI 1강](../129-python-errors-files)에서 배워요. Windows는 Git Bash에서 명령을 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, 폴더 준비 |
| 1. 눈 대신 테스트로 | 4–9 | 두 번 찍어 본 함수의 빈틈, `assert`, `uv add --dev pytest`, 첫 테스트, 이름 규칙 |
| 2. 실패 화면 읽기 | 10–14 | 아래에서 위로 읽는 순서, `E` 줄의 두 값, 고치기, 함수와 테스트 중 누가 틀렸나, 눌러 보기 |
| 3. 값만 바꿔 여러 번 (parametrize) | 15–21 | 초록인데 틀린 코드, 경계 값 고르기, `for`가 멈추는 자리, `parametrize`, 조건의 순서, 하나만 돌리기 |
| 4. 오류가 나야 맞을 때 (pytest.raises) | 22–26 | `raise`, `pytest.raises`, `DID NOT RAISE`, 너무 넓은 오류 이름 |
| 5. 고장 난 코드 찾기 | 27–31 | `report.py`에 테스트 붙이기, 동료가 고친 파일, 통과했을 때만 커밋 |
| 정리 | 32–33 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 찍어 보면 되는데 왜 테스트를 쓰나요?

찍어 보는 확인은 그때 한 번뿐이에요. 다음 날 함수를 고치면 어제 본 값을 다시 다 찍고 다시 눈으로 견줘야 해요. 테스트는 맞아야 하는 값을 코드로 적어 둔 거예요. 명령 한 줄이면 전에 적은 약속까지 모두 다시 확인해요. 대신 적어 두지 않은 값은 확인하지 않아요. 초록 화면은 "적어 둔 값은 맞다"는 뜻이지 "틀린 곳이 없다"는 뜻이 아니에요.

### 어떤 값을 넣어야 하나요?

조건이 바뀌는 자리에서 골라요. "10,000원 이상"이라면 9,999와 10,000이에요. `>=`를 `>`로 잘못 적으면 딱 10,000에서만 결과가 달라져서, 4,500이나 15,000으로는 못 찾아요. 여기에 구간 한가운데 값을 하나 더해요. 기대하는 값은 약속을 보고 손으로 계산해요. 함수를 돌려 나온 값을 베끼면 틀린 값도 맞다고 적게 돼요.

### 실패하면 무엇을 고치나요?

pytest는 두 값이 다르다는 것만 알려 줘요. 약속을 읽고, 나온 값이 틀렸으면 함수를, 적은 값이 틀렸으면 테스트를 고쳐요. 통과시키려고 적은 값을 나온 값으로 바꾸면 테스트가 틀린 답을 지키게 돼요. AI에게 "테스트를 통과하게 고쳐 줘"라고 시켰을 때도 테스트 파일이 바뀌었는지 먼저 봐요.

### 테스트에 쓰기 좋은 함수는 어떤 함수인가요?

값을 받아서 값을 돌려주는 함수예요. 18강에서 파일을 열고 화면에 찍는 일을 `main()`에 모으고 계산은 따로 뒀어요. 그래서 `sales_by_menu`는 파일 없이 값만 넣어 확인할 수 있어요. 화면에 찍기만 하는 함수는 돌려주는 값이 없어서 `assert`로 견줄 것이 없어요.

## 실습

### 1. 폴더 준비하기

18강을 했으면 `cd ~/cafe-report`로 그 폴더에 들어가요. 18강을 건너뛰었으면 폴더를 새로 만들고, 시작 파일 [report.py](./examples/start/report.py), [mon.txt](./examples/start/mon.txt), [tue.txt](./examples/start/tue.txt)를 받아 이 폴더에 넣어요.

```bash
cd ~
uv init --no-package cafe-report
cd cafe-report
```

`uv run report.py tue.txt`를 쳐서 라떼 15000, 아메리카노 4500, 모카 11000이 나오면 준비가 끝났어요. VS Code에서 `cafe-report` 폴더를 열고, 명령은 이 폴더의 터미널에서 쳐요.

### 2. 눈으로 확인해 보기

가게의 약속은 "10,000원 이상 사면 1,000원을 깎아요"예요. `price.py`를 만들어요.

```python
def pay(total):
    if total > 10000:
        return total - 1000
    return total
```

값을 넣어 볼 `try_price.py`도 만들어요.

```python
from price import pay

print(pay(4500))
print(pay(15000))
```

`uv run try_price.py`를 치면 4500과 14000이 나와요. 둘 다 약속대로예요. 이번에는 딱 10,000원을 산 손님을 생각해 봐요. 얼마가 나와야 하는지 먼저 적고, 맨 아래에 `print(pay(10000))`을 더해 다시 쳐요. 9000이어야 하는데 10000이 나와요. 아직 고치지 말고 그대로 둬요.

### 3. assert로 바꾸기

`try_price.py`의 `print` 세 줄을 지우고 이렇게 적어요.

```python
from price import pay

assert pay(15000) == 14000
assert pay(10000) == 9000
```

다시 치면 `AssertionError`로 멈춰요. 첫째 `assert`는 맞아서 아무 말 없이 지나갔고, 둘째에서 멈췄어요. 틀렸다는 것은 알았는데 얼마가 나왔는지는 안 적혀 있어요.

### 4. 첫 테스트 돌리기

```bash
uv add --dev pytest
```

`--dev`는 만드는 사람만 쓰는 도구라는 뜻이에요. `pyproject.toml`을 열면 `[dependency-groups]`의 `dev`에 적혀 있어요. `test_price.py`를 만들어요.

```python
from price import pay


def test_15000_gets_discount():
    assert pay(15000) == 14000
```

```bash
uv run pytest
```

`collected 1 item`은 테스트 하나를 찾았다는 뜻이고, `test_price.py` 뒤의 점 하나는 통과 하나예요. 맨 아래에 `1 passed`가 나와요.

이름이 틀리면 어떻게 되는지도 봐요. `test_15000_gets_discount`를 `check_15000_gets_discount`로 바꾸고 다시 쳐요. 오류는 없고 `no tests ran`이 나와요. pytest는 `test_`로 시작하는 파일에서 `test`로 시작하는 함수만 찾아요. 확인했으면 이름을 되돌려요.

### 5. 실패 화면 읽고 고치기

`test_price.py` 맨 아래에 테스트를 하나 더해요.

```python
def test_10000_gets_discount():
    assert pay(10000) == 9000
```

`uv run pytest`를 치면 빨간 글이 길게 나와요. 맨 아래부터 위로 네 군데만 찾아요.

1. 마지막 줄 `1 failed, 1 passed`에서 개수를 봐요.
2. `FAILED test_price.py::test_10000_gets_discount`에서 어느 테스트인지 봐요.
3. `>`가 붙은 줄이 멈춘 줄이에요.
4. `E` 줄에서 두 값을 견줘요.

```
>       assert pay(10000) == 9000
E       assert 10000 == 9000
E        +  where 10000 = pay(10000)
```

왼쪽 10000은 함수가 돌려준 값, 오른쪽 9000은 내가 적은 값이에요. 약속대로면 9000이 맞으니 함수를 고쳐요. `price.py`의 `>`를 `>=`로 바꾸고 다시 치면 `2 passed`예요. 15,000원도 여전히 맞는다는 것까지 함께 확인했어요.

이번에는 테스트를 틀리게 해 봐요. `== 14000`을 `== 13500`으로 바꾸고 돌리면 똑같이 생긴 실패 화면이 나와요. 약속은 1,000원 할인이니 이번에는 테스트가 틀렸어요. 되돌려요.

### 6. 새 약속을 더하고 여러 값으로 돌리기

약속이 하나 늘었어요. "50,000원 이상 사면 5,000원을 깎아요." `price.py`의 마지막 `return total` 바로 위에 두 줄을 더해요.

```python
    if total >= 50000:
        return total - 5000
```

`uv run pytest -q`를 치면 그대로 `2 passed`예요. `-q`는 머리말을 빼고 짧게 보여 주는 옵션이에요. 그런데 이 코드에는 틀린 곳이 있어요. 두 테스트 모두 50,000원을 넣어 본 적이 없어서 말해 주지 않을 뿐이에요.

경계마다 하나 아래와 딱 그 값, 그리고 한가운데 하나를 골라요. 테스트 함수를 값마다 복사하는 대신 `parametrize`로 표를 붙여요. `test_price.py`를 모두 지우고 이렇게 적어요.

```python
import pytest

from price import pay


@pytest.mark.parametrize("total, want", [
    (9999, 9999),
    (10000, 9000),
    (49999, 48999),
    (50000, 45000),
    (70000, 65000),
])
def test_pay(total, want):
    assert pay(total) == want
```

`@`로 시작하는 줄은 바로 아래 함수에 붙어요. pytest가 표에서 한 줄씩 꺼내 `total`과 `want`에 넣고 함수를 따로따로 불러요. `uv run pytest -q`를 치면 끝이 이렇게 나와요.

```
FAILED test_price.py::test_pay[50000-45000] - assert 49000 == 45000
FAILED test_price.py::test_pay[70000-65000] - assert 69000 == 65000
2 failed, 3 passed in 0.01s
```

50,000원만 틀렸다면 등호를 의심했을 거예요. 70,000원도 틀렸고, 둘 다 1,000원만 깎였어요. 50,000원 이상이 모두 첫 번째 `if`에 걸려 돌아간 거예요. 50,000은 10,000 이상이기도 하니까요. 실패한 것 하나만 다시 돌려 보고 싶으면 `FAILED` 줄의 이름을 큰따옴표로 감싸 적어요.

```bash
uv run pytest "test_price.py::test_pay[50000-45000]"
```

두 `if`의 순서를 바꿔서 50,000을 먼저 물어요. 고친 뒤에는 이름을 빼고 전부 돌려서 `5 passed`를 확인해요.

`for`로 돌리면 안 되는지 궁금하면, 테스트 함수 안에서 `for`로 다섯 값을 돌며 `assert`해 봐요. 처음 틀린 50,000에서 테스트가 끝나서 70,000은 확인하지 못해요.

### 7. 오류가 나야 맞는 경우

`pay(-500)`은 -500을 돌려줘요. 손님에게 돈을 내주는 셈인데 오류가 아니라서 아무도 몰라요. `pay` 함수의 첫 줄로 두 줄을 더해요. `raise`는 오류를 일부러 내는 문장이에요.

```python
    if total < 0:
        raise ValueError("금액은 0 이상이어야 해요")
```

`test_price.py` 맨 아래에 테스트를 더해요.

```python
def test_minus_is_an_error():
    pay(-500)
```

`uv run pytest -q`를 치면 `1 failed, 5 passed`예요. 함수는 약속대로 멈췄는데 테스트 안에서 오류가 나서 실패로 끝났어요. 오류가 나면 통과하게 감싸요.

```python
def test_minus_is_an_error():
    with pytest.raises(ValueError):
        pay(-500)
```

이제 `6 passed`예요. 정말로 지켜보고 있는지도 확인해요. `price.py`에서 방금 더한 두 줄을 잠깐 지우고 돌리면 `Failed: DID NOT RAISE ValueError`가 나와요. 기다린 오류가 안 났다는 뜻이에요. 두 줄을 되돌리고 `6 passed`를 다시 봐요.

### 8. 잘 도는 report.py에 테스트 붙이기

지금 `report.py`는 잘 돌아요. 잘 돌 때 테스트를 붙여 두면 나중에 누가 고쳤을 때 전과 같은지 알 수 있어요. `test_report.py`를 만들어요.

```python
from report import at_least, read_orders, sales_by_menu


def test_same_menu_is_added_up():
    orders = [("라떼", 5000, 1), ("모카", 5500, 1), ("라떼", 5000, 2)]
    assert sales_by_menu(orders) == {"라떼": 15000, "모카": 5500}


def test_same_amount_stays():
    assert at_least({"라떼": 5000, "모카": 5500}, 5500) == {"모카": 5500}


def test_wrong_line_goes_to_bad():
    orders, bad = read_orders(["라떼 5000 2\n", "모카 5500 두잔\n"])
    assert orders == [("라떼", 5000, 2)]
    assert bad == ["모카 5500 두잔"]
```

```bash
uv run pytest -q
git add .
git commit -m "test: 할인과 매출 계산 테스트 추가"
```

`9 passed`를 보고 커밋해요.

### 9. 동료가 고친 파일에서 고장 난 곳 찾기

동료가 `report.py`에 주석을 달고 코드를 정리해서 보내 줬어요. [동료가 고친 report.py](./examples/teammate/report.py)를 받아서 내 `report.py`에 덮어써요. 어디가 달라졌는지 찾아보지 말고 명령부터 쳐요.

```bash
uv run report.py tue.txt
uv run pytest -q
```

첫째 명령은 어제와 똑같이 세 줄이 나와요. 둘째는 `2 failed, 7 passed`예요. 실패마다 `E` 줄을 읽고, 어느 함수의 어느 줄인지 짐작한 다음 `report.py`를 열어요.

```
E         {'라떼': 10000} != {'라떼': 15000}
```

5000과 10000을 더하지 않고 나중 것만 남았어요. 함수 위 주석에는 "모두 더해요"라고 적혀 있어요. 둘째 실패는 왼쪽이 빈 딕셔너리 `{}`예요. 기준과 똑같은 5500원이 빠졌어요. 주석에는 "이상"이라고 적혀 있어요. 한 줄 고칠 때마다 `uv run pytest -q`를 다시 돌려요.

<details>
<summary>고친 두 줄 보기</summary>

```python
        sales[menu] = sales.get(menu, 0) + price * qty
```

```python
    return {menu: won for menu, won in sales.items() if won >= minimum}
```

</details>

### 10. 통과했을 때만 커밋하기

`&&`는 앞 명령이 잘 끝났을 때만 뒤 명령을 실행해요. pytest는 모두 통과하면 종료 코드 0, 하나라도 실패하면 1을 남겨요.

```bash
git add report.py
uv run pytest -q && git commit -m "docs: report.py에 주석 추가"
```

`9 passed`가 나온 다음 커밋이 만들어져요. 실패할 때 정말 멈추는지 궁금하면 `report.py`의 `>=`를 `>`로 바꾸고 같은 명령을 쳐요. `git log --oneline`에 새 커밋이 생기지 않아요. 확인했으면 `>=`로 되돌리고 `git add report.py`를 다시 쳐요. 틀린 줄이 대기실에 남아 있어서예요.

### 11. 테스트부터 써 보기

이번에는 순서를 바꿔 혼자 해요. 약속은 "배달비는 3,000원이고, 30,000원 이상 사면 받지 않아요"예요. 함수 이름은 `delivery(total)`이고 `delivery.py`에 둬요.

1. `test_delivery.py`를 먼저 만들어요. 경계 값 두 개를 `parametrize`로 넣어요.
2. 돌려 봐요. 아직 `delivery.py`가 없으니 `ModuleNotFoundError`가 나와요.
3. `delivery.py`를 만들어 `uv run pytest -q`가 `11 passed`가 되게 해요.

<details>
<summary>예시 답안</summary>

`test_delivery.py`

```python
import pytest

from delivery import delivery


@pytest.mark.parametrize("total, want", [
    (29999, 3000),
    (30000, 0),
])
def test_delivery(total, want):
    assert delivery(total) == want
```

`delivery.py`

```python
def delivery(total):
    if total >= 30000:
        return 0
    return 3000
```

</details>

1~10번까지 마친 모양은 [price.py](./examples/cafe-report/price.py), [test_price.py](./examples/cafe-report/test_price.py), [report.py](./examples/cafe-report/report.py), [test_report.py](./examples/cafe-report/test_report.py)예요.

AX 과정의 코드 랩도 같은 명령으로 확인해요. 테스트가 먼저 준비되어 있고, 명령 앞에 `AX_LAB_TARGET=starter`를 붙이면 내가 채우는 코드를 테스트해요. 처음에 빨간 것을 하나씩 초록으로 바꾸면 돼요. 시작하는 방법은 [AX 실습 준비](https://axroadmap.com/ax/setup/)에 있어요.

## 명령어 요약

| 쓰는 말 | 하는 일 |
| --- | --- |
| `uv add --dev pytest` | 만드는 사람만 쓰는 도구로 넣어요 |
| `uv run pytest` | 이 폴더의 테스트를 모두 찾아 돌려요 |
| `uv run pytest -q` | 머리말을 빼고 짧게 보여 줘요. `-v`는 테스트 이름을 모두 보여 줘요 |
| `uv run pytest "파일::이름"` | 테스트 하나만 돌려요 |
| `uv run pytest && git commit -m "글"` | 모두 통과했을 때만 커밋해요. 고친 파일은 먼저 `git add`로 담아요 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `error: Failed to spawn: pytest` | 이 프로젝트에 pytest가 없어요 | `uv add --dev pytest`를 쳐요 |
| `platform` 줄의 Python 버전이 프로젝트와 달라요 | 컴퓨터에 따로 깔린 pytest가 대신 돌았어요 | `uv add --dev pytest`를 치고 다시 돌려요 |
| `no tests ran` | 파일이나 함수 이름이 `test`로 시작하지 않아요 | `test_price.py`, `def test_...`인지 봐요 |
| 틀린 함수인데 통과해요 | `assert`를 빼먹고 `pay(10000) == 9000`만 적었어요 | 앞에 `assert`를 붙여요 |
| `ERROR collecting`, `Interrupted: 1 error during collection` | 값이 틀린 것이 아니라 테스트 파일을 불러오다 멈췄어요 | 맨 아래 `E` 줄을 보고 `import` 줄의 이름을 고쳐요 |
| `tests` 폴더로 옮겼더니 `No module named 'price'` | pytest가 `tests` 폴더에서 `price.py`를 찾아요 | `uv run python -m pytest`로 돌려요. 이러면 지금 폴더에서도 찾아요. 파이썬 3.15가 붙이는 `Did you mean: 'trace'?`는 따르지 않아요 |
| `zsh: no matches found` | 대괄호가 있는 이름을 따옴표 없이 적었어요 | 이름을 큰따옴표로 감싸요 |
| `function uses no argument 'want'` | 표의 이름과 함수 괄호 안의 이름이 달라요 | 두 곳에 같은 이름을 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

단계마다의 코드는 `tools/stages.py`에 있고, 슬라이드와 실습 칸과 `examples/`가 모두 그 코드를 써요. `examples/start/`는 18강 끝 모양, `examples/teammate/`는 두 줄이 망가진 `report.py`, `examples/cafe-report/`는 이 강의의 끝 모양이에요. `tools/demo.py`는 장면을 실제로 실행해서 `tools/out/`에 남기고, `--check`를 붙이면 그 결과가 지금도 같은지 봐요. `tools/lab_values.js`는 14쪽 눌러 보기이고, 표의 숫자는 `gen.py`가 세 함수를 돌려 넣어요. 터미널 출력은 2026-12-23 macOS에서 uv 0.14.0, 파이썬 3.15.3, pytest 9.2.0으로 실행했어요. 파이썬 3.14.11로도 돌려 보니 버전을 적은 줄, 파일 경로, 커밋 번호, `No module named 'price'` 뒤의 `Did you mean`만 달랐어요. 걸린 시간은 돌릴 때마다 달라서 `0.01s`로 맞췄어요. 슬라이드에는 `...`으로 표시한 가운데 줄과 점 줄 오른쪽의 퍼센트를 빼고 실은 곳이 있어요. 실제 터미널에서는 통과가 초록, 실패가 빨강으로 나와요. 영어 Windows Server 2025의 Git Bash에서 따라 해도 통과와 실패 개수가 같았어요. 한국어 Windows에서는 돌려 보지 못했어요.

브라우저 실습 칸은 Pyodide에 들어 있는 pytest 9.0.2로 돌아요. 칸의 코드를 `test_price.py`로 저장하고 진짜 pytest를 불러요. `tools/practice.py`는 처음 코드, 맞는 답, 틀린 답을 pytest 9.2.0으로 돌리고, 명령으로 돌린 출력과 같은지도 봐요.

```bash
python3 tools/demo.py /tmp/pytest-demo --check
python3 tools/gen.py slides && node ../tools/build_player.js slides pytest-slides.html
uv run --no-project --with pytest python tools/practice.py
```

확인한 문서(2026-12-23): [pytest 시작하기](https://docs.pytest.org/en/stable/getting-started.html), [테스트를 찾는 이름](https://docs.pytest.org/en/stable/explanation/goodpractices.html), [assert와 raises](https://docs.pytest.org/en/stable/how-to/assert.html), [parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html), [종료 코드](https://docs.pytest.org/en/stable/reference/exit-codes.html), [uv의 개발용 의존성](https://docs.astral.sh/uv/concepts/projects/dependencies/)

</details>

---

<!-- curriculum:nav -->

[← 이전: 파이썬 프로그래밍 18강 · 파이썬 명령줄 도구](../175-python-cli) · [커리큘럼](../README.md) · [다음: Docker와 데이터베이스 1강 · 컨테이너 실행하기 →](../29-docker-basics)

<!-- /curriculum:nav -->
