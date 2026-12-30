# 파이썬 프로그래밍 19강 · pytest로 코드 확인하기

> 주문 금액에서 할인을 계산하는 함수 `pay`를 만들고, 할인 규칙을 테스트로 적어 pytest로 확인해요. 실패 화면을 읽고 틀린 금액을 찾은 다음, 할인이 달라지는 금액 앞뒤의 값을 테스트 함수 하나로 모두 확인해요. 마지막에는 동료가 18강의 `report.py`를 정리하다 잘못 고친 두 줄을 테스트로 찾아 고쳐요. `if`(6강), 함수와 `return`(8강), `import`(17강)를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/176-pytest/pytest-slides.html) · [PDF 받기](https://axroadmap.com/decks/176-pytest/pytest-slides.pdf) | [파이썬 프로그래밍 18강 · 파이썬 명령줄 도구](../175-python-cli) | [Docker와 데이터베이스 1강 · 컨테이너 실행하기](../29-docker-basics) |

<!-- /curriculum:top -->

## 학습 목표

- 할인 규칙을 `test_` 함수 안에 `assert`로 적고 `uv run pytest`로 실행해요.
- 실패 화면에서 실패한 테스트와 멈춘 줄을 찾고, 실제 값과 기대한 값을 비교해요.
- 할인 규칙을 보고 함수와 테스트 중 무엇을 고칠지 정해요.
- 조건이 바뀌는 금액을 고르고, `parametrize`를 써서 같은 테스트를 금액마다 따로 실행해요.
- 음수 금액처럼 오류가 나야 하는 경우를 `pytest.raises`로 확인해요.
- 동료가 고친 코드에서 잘못된 함수를 테스트로 찾고, 테스트가 통과했을 때만 커밋해요.

## 시작하기 전에

- 파이썬: `if`와 비교(6강), 함수와 `return`(8강), `from 파일 import 함수`([17강](../28-python-modules))
- 터미널: `uv init --no-package`, `uv add`, `uv run`([터미널과 Git 10강](../09-python-uv)), 커밋([터미널과 Git 2강](../02-git-basics))
- [18강](../175-python-cli)에서 만든 `shop-report` 폴더를 이어서 써요. 18강을 건너뛰었으면 실습 1단계에 있는 시작 파일을 받으면 돼요.

4파트에서는 오류를 일부러 내는 `raise`를 써요. 여기서는 뜻만 알면 되고, 오류가 났을 때 다르게 처리하는 방법은 [FastAPI 1강](../129-python-errors-files)에서 배워요. Windows에서는 Git Bash로 명령을 실행해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–3 | 표지, 오늘의 순서, 폴더 준비 |
| 1. 첫 테스트 작성하기 | 4–9 | 두 값만 넣어 봐서 놓친 버그, `assert`, `uv add --dev pytest`, 첫 테스트, 이름 규칙 |
| 2. 실패 화면 읽기 | 10–14 | 아래에서 위로 읽는 순서, `E` 줄의 두 값, 함수 고치기, 함수와 테스트 중 고칠 곳 정하기, 눌러 보기 |
| 3. 여러 값으로 실행하기 (parametrize) | 15–21 | 테스트가 통과했는데도 틀린 코드, 경계 값 고르기, `for`로 반복할 때 멈추는 곳, `parametrize`, 조건을 검사하는 순서, 테스트 하나만 실행하기 |
| 4. 오류가 나는지 확인하기 (pytest.raises) | 22–26 | `raise`, `pytest.raises`, `DID NOT RAISE`, `Exception`을 적으면 안 되는 이유 |
| 5. 잘못 고친 코드 찾기 | 27–31 | `report.py`에 테스트 추가하기, 동료가 고친 파일 확인하기, 통과했을 때만 커밋하기 |
| 정리 | 32–33 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 실무 상황 (15, 19쪽)

우리 문구는 10,000원 이상 주문하면 1,000원을 할인해 왔어요. 이번 달부터 50,000원 이상 주문에는 5,000원을 할인하기로 해서, 결제 금액을 계산하는 `pay` 함수에 조건을 추가했어요. 원래 있던 할인이 그대로인지 10,000원과 15,000원을 넣어 확인하고 배포했어요.

```python
def pay(total):
    if total >= 10000:
        return total - 1000
    if total >= 50000:
        return total - 5000
    return total
```

며칠 뒤 70,000원을 주문한 고객이 왜 1,000원만 할인됐냐고 문의했어요. 70,000원은 10,000원 이상이기도 해서, 첫 번째 `if`에서 1,000원만 할인하고 `return`한 거예요. 새로 추가한 할인은 그동안 어떤 주문에도 적용되지 않았어요. 배포하기 전에 50,000원 이상인 금액을 한 번도 넣어 보지 않아서, 65,000원을 내야 할 고객이 69,000원을 결제한 뒤에야 알게 됐어요.

### 배우는 내용

테스트는 함수에 넣을 값과 나와야 하는 결과를 적어 두고, 실제 결과와 같은지 확인하는 코드예요. pytest는 폴더에 있는 테스트를 찾아 실행하는 도구예요. 결과가 다르면 실제로 나온 값과 나와야 하는 값을 함께 보여 줘요.

먼저 `pay`의 할인 규칙을 테스트로 적고 실패 화면을 읽어요. 이어서 여러 금액을 한 번에 넣어 보고, 음수 금액에서 오류가 나는지도 확인해요. 마지막으로 18강의 `report.py`에 테스트를 추가하고, 동료가 고친 코드를 이 테스트로 검사해요.

### 필요한 이유 (12, 19, 28~29쪽)

값을 출력해서 눈으로 확인하면, 함수를 고칠 때마다 전에 봤던 금액까지 다시 출력해서 비교해야 해요. 테스트로 적어 두면 명령 한 번으로 모두 다시 확인하고, 출력만 봐서는 지나칠 버그도 찾아요. 아래 두 코드는 이번 강의에서 직접 고칠 코드예요.

| 바뀐 코드 | 출력해서 확인하면 | 테스트를 실행하면 |
| --- | --- | --- |
| 50,000원 할인을 추가한 `pay` | 10,000원과 15,000원은 맞게 나와서 버그를 모르고 지나가요 | 다섯 금액 가운데 50,000원과 70,000원이 실패해요 |
| 동료가 두 줄을 잘못 고친 `report.py` | 화요일 매출 세 줄이 전과 똑같이 나와요 | 테스트 아홉 개 가운데 두 개가 실패해요 |

### 테스트 작성하고 실행하기 (6~9쪽)

`assert` 뒤에는 맞아야 하는 조건을 적어요. 조건이 맞으면 다음 줄로 넘어가고, 틀리면 `AssertionError`로 멈춰요. pytest에서는 `assert`를 `test_`로 시작하는 함수 안에 적어요.

```python
def test_15000_gets_discount():
    assert pay(15000) == 14000
```

이 함수를 `test_price.py`에 적고, 맨 위에 `from price import pay`를 추가해요. `uv run pytest`를 실행하면 `1 passed`가 나와요. pytest는 이름이 `test_`로 시작하거나 `_test`로 끝나는 파일에서 `test`로 시작하는 함수를 찾아요. 함수 이름을 `check_15000_gets_discount`로 바꾸면 찾지 못해서 `no tests ran`이 나와요. 이때는 실패 표시가 없어서 통과했다고 생각하기 쉬워요. `passed` 앞의 숫자가 작성한 테스트 수와 같은지 확인하세요.

### 실패 화면 읽기 (10~13쪽)

실습 2단계에서 만드는 `pay`는 조건을 `total > 10000`으로 적어서 딱 10,000원인 주문을 할인하지 않아요. 이 금액을 테스트하면 실패 화면에 다음 두 줄이 나와요.

```
>       assert pay(10000) == 9000
E       assert 10000 == 9000
```

`>`는 멈춘 줄이고, `E` 줄은 실패한 이유예요. 이 강의에서는 항상 함수를 `==` 왼쪽에 적어요. 그래서 왼쪽 10000이 함수가 반환한 실제 값이고, 오른쪽 9000은 규칙대로라면 나와야 하는 값이에요. 오른쪽 값을 앞으로 기대한 값이라고 부를게요.

두 값 가운데 어느 쪽이 틀렸는지는 화면에 나오지 않으니 할인 규칙을 보고 정해요. 규칙이 "10,000원 이상"이니 여기서는 9,000원이 맞고, 함수의 `>`를 `>=`로 고쳐야 해요. 반대로 기대한 값을 잘못 적었다면 테스트를 고쳐요. 규칙을 확인하지 않고 기대한 값을 10000으로 바꾸면, 할인이 빠진 코드도 통과해요. AI에게 "테스트를 통과하게 고쳐 줘"라고 했을 때도 테스트 파일이 바뀌었는지 먼저 확인하세요.

### 여러 값으로 확인하기 (15~21쪽)

모든 금액을 넣어 볼 수는 없으니 조건이 바뀌는 금액과 바로 그 앞의 금액을 골라요. 이 두 값을 경계 값이라고 해요. 기준이 10,000원과 50,000원이면 9,999원과 10,000원, 49,999원과 50,000원을 넣어요. 기준에서 떨어진 금액도 확인하도록 70,000원을 하나 더 넣어요. `>=`를 `>`로 잘못 적으면 딱 그 금액에서만 결과가 달라져서, 4,500원이나 15,000원으로는 찾지 못해요. 기대한 값은 할인 규칙을 보고 직접 계산해서 적어요.

`@pytest.mark.parametrize`에 금액과 기대한 값을 적으면 같은 테스트 함수를 값마다 따로 실행해요. 테스트 함수 안에서 `for`로 반복하면 처음 틀린 금액에서 멈추기 때문에 결과가 달라요.

| 방법 | 다섯 금액을 넣은 결과 | 알 수 있는 것 |
| --- | --- | --- |
| `for` | `1 failed` | 50,000원이 틀렸지만, 70,000원은 어떤지 몰라요 |
| `parametrize` | `2 failed, 3 passed` | 50,000원과 70,000원이 모두 1,000원만 할인됐어요 |

50,000원만 틀렸다면 등호를 빠뜨렸는지 봤을 거예요. 그런데 70,000원도 1,000원만 할인됐으니, 5,000원을 할인하는 줄이 아예 실행되지 않은 거예요. 50,000원 조건을 먼저 검사하도록 두 `if`의 순서를 바꾸면 다섯 개가 모두 통과해요.

### 오류가 나는지 확인하기 (22~26쪽)

주문 금액에 -500이 들어오면 `pay`는 -500을 그대로 반환해요. 잘못된 금액으로 계산이 이어지지 않도록, 음수를 받으면 오류를 일부러 내는 `raise ValueError(...)`로 멈추게 해요. 그런데 테스트에서 `pay(-500)`을 그냥 호출하면 함수가 맞게 멈췄는데도 테스트는 실패해요. pytest는 테스트 안에서 오류가 나면 실패로 처리하기 때문이에요. `with pytest.raises(ValueError):` 안에 `pay(-500)`을 적으면 반대로 `ValueError`가 났을 때 통과해요.

나중에 누가 음수를 막는 코드를 지우면 이 테스트가 `DID NOT RAISE ValueError`로 실패해요. 괄호에는 나야 하는 오류의 이름을 정확히 적어요. 거의 모든 오류를 뜻하는 `Exception`을 적으면, `pay`를 `pya`로 잘못 적어서 `NameError`가 났을 때도 통과해요.

### 다른 사람이 고친 코드 확인하기 (27~31쪽)

`report.py`의 `sales_by_product`와 `at_least`는 값을 받아 값을 반환해요. 18강에서 파일을 열고 출력하는 코드를 `main()`에 따로 모아 뒀기 때문에, 주문 파일 없이도 이 두 함수를 테스트할 수 있어요. 출력만 하는 함수는 반환하는 값이 없어서 `assert`로 비교하기 어려워요.

코드가 맞게 동작할 때 테스트를 추가해 두면, 나중에 누가 고쳐서 결과가 달라졌을 때 테스트가 실패해요. 이때 커밋까지 막으려면 종료 코드를 써요. pytest는 모두 통과하면 종료 코드 0, 하나라도 실패하면 1로 끝나요. 그래서 `uv run pytest -q && git commit ...`처럼 적으면 실패했을 때는 커밋되지 않아요.

### 장단점

| 확인 방법 | 장점 | 단점 |
| --- | --- | --- |
| `print`로 출력하기 | 준비할 것이 없고 중간 값도 볼 수 있어요 | 맞는 금액을 기억했다가 고칠 때마다 다시 비교해야 해요 |
| `assert`를 적은 파일 | 설치할 것이 없고, 값을 눈으로 비교하지 않아도 틀린 줄에서 멈춰요 | 실제로 얼마가 나왔는지 알려 주지 않고, 그 아래 줄은 확인하지 못해요 |
| pytest | 틀린 값을 모두 보여 주고, 값 하나만 골라 다시 실행할 수도 있어요 | 프로젝트마다 설치해야 하고, 할인 규칙이 바뀌면 테스트에 적은 금액도 고쳐야 해요 |

pytest도 테스트에 적은 값만 확인하니, 모두 통과했더라도 넣어 보지 않은 금액은 틀릴 수 있어요.

### 선택 기준

| 상황 | 방법 | 예 |
| --- | --- | --- |
| 틀리면 고객이나 매출에 영향을 주는 계산 | 규칙마다 경계 값을 넣어 테스트해요 | 할인, 배송비, 포인트 |
| 고객 문의로 찾은 버그 | 문의받은 금액을 테스트로 적어 실패하는 것을 확인한 다음 함수를 고쳐요 | 70,000원 주문 |
| 여러 사람이 함께 고치는 코드 | 고치기 전에 테스트부터 추가해요 | `report.py` |
| 한 번 실행하고 지울 코드 | `print`로 확인해요 | 가격표를 한 번만 출력하는 코드 |

## 실습

### 1. 폴더 준비하기

18강을 했으면 `cd ~/shop-report`로 그 폴더에 들어가요. 18강을 건너뛰었으면 폴더를 새로 만들고, 시작 파일 [report.py](./examples/start/report.py), [mon.txt](./examples/start/mon.txt), [tue.txt](./examples/start/tue.txt)를 받아 그 폴더에 넣어요.

```bash
cd ~
uv init --no-package shop-report
cd shop-report
```

`uv run report.py tue.txt`를 실행해서 볼펜 15000, 스프링노트 4500, 필통 11000이 나오면 준비가 끝났어요. VS Code에서 `shop-report` 폴더를 열고, 명령은 이 폴더의 터미널에서 실행해요.

### 2. 출력해서 확인하기

할인 규칙은 "10,000원 이상 주문하면 1,000원을 할인해요"예요. 이 규칙대로 결제 금액을 계산하는 함수를 `price.py`에 적어요.

```python
def pay(total):
    if total > 10000:
        return total - 1000
    return total
```

함수에 금액을 넣고 결과를 출력하는 `try_price.py`도 만들어요.

```python
from price import pay

print(pay(4500))
print(pay(15000))
```

`uv run try_price.py`를 실행하면 4500과 14000이 나와요. 둘 다 규칙대로예요. 이번에는 딱 10,000원을 주문하면 얼마가 나와야 하는지 먼저 계산해 보고, 맨 아래에 `print(pay(10000))`을 추가해 다시 실행해요. 9000이 나와야 하는데 10000이 나와요. 이 버그는 5단계에서 고칠 테니 지금은 그대로 두세요.

### 3. assert로 바꾸기

`try_price.py`의 `print` 세 줄을 지우고 `assert pay(15000) == 14000`과 `assert pay(10000) == 9000`을 한 줄씩 적어요. 다시 실행하면 `AssertionError`로 멈춰요. 첫째 `assert`는 맞아서 아무것도 출력하지 않고 넘어갔고, 둘째에서 멈췄어요. 틀렸다는 것은 알 수 있지만, `pay(10000)`이 얼마를 반환했는지는 화면에 나오지 않아요.

### 4. 첫 테스트 실행하기

`uv add --dev pytest`를 실행해요. `--dev`는 개발할 때만 필요한 패키지로 추가하는 옵션이에요. `pyproject.toml`을 열면 `[dependency-groups]`의 `dev`에 pytest가 적혀 있어요. 이어서 `test_price.py`를 만들어요.

```python
from price import pay

def test_15000_gets_discount():
    assert pay(15000) == 14000
```

`uv run pytest`를 실행해요. `collected 1 item`은 테스트를 하나 찾았다는 뜻이고, `test_price.py` 뒤의 점은 그 테스트가 통과했다는 표시예요. 맨 아래에는 `1 passed`가 나와요.

함수 이름이 `test`로 시작하지 않으면 어떻게 되는지도 봐요. `test_15000_gets_discount`를 `check_15000_gets_discount`로 바꾸고 다시 실행하면, 실패 표시 없이 `no tests ran`만 나와요. 확인했으면 이름을 되돌려요.

### 5. 실패 화면 읽고 고치기

`test_price.py` 맨 아래에 테스트를 하나 추가해요.

```python
def test_10000_gets_discount():
    assert pay(10000) == 9000
```

`uv run pytest`를 실행하면 실패 화면이 길게 나오는데, 맨 아래부터 위로 읽으면 돼요. 마지막 줄의 `1 failed, 1 passed`에서 실패한 개수를, 그 위의 `FAILED test_price.py::test_10000_gets_discount`에서 실패한 테스트 이름을 확인해요. 더 위로 올라가 `>`가 붙은 줄에서 멈춘 곳을 찾고, 그 아래 `E` 줄에서 두 값을 비교해요. `where 10000 = pay(10000)`은 왼쪽의 10000이 `pay(10000)`에서 나왔다는 뜻이에요.

규칙대로면 9000이 맞으니 함수를 고쳐요. `price.py`의 `>`를 `>=`로 바꾸고 다시 실행하면 `2 passed`가 나와요. 전에 맞던 15,000원도 그대로 맞는다는 뜻이에요.

이번에는 테스트에 적은 값을 일부러 틀리게 바꿔 봐요. `== 14000`을 `== 13500`으로 바꾸고 실행하면 함수가 틀렸을 때와 같은 모양의 실패 화면이 나와요. 15,000원에서 1,000원을 할인하면 14,000원이니 이번에는 테스트가 틀렸어요. 확인했으면 14000으로 되돌려요.

### 6. 할인 규칙을 추가하고 여러 값으로 실행하기

"50,000원 이상 주문하면 5,000원을 할인해요"라는 규칙이 생겼어요. `price.py`의 마지막 `return total` 바로 위에 두 줄을 추가해요.

```python
    if total >= 50000:
        return total - 5000
```

`uv run pytest -q`를 실행하면 그대로 `2 passed`가 나와요. `-q`는 맨 위에 나오는 버전과 폴더 정보를 빼고 짧게 보여 주는 옵션이에요. 그런데 이 코드에는 틀린 곳이 있어요. 50,000원 이상인 금액을 넣은 테스트가 없어서 실패하지 않았을 뿐이에요.

`test_price.py`의 내용을 모두 지우고, `parametrize`로 금액 다섯 개를 넣는 테스트를 적어요.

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

`@`로 시작하는 줄은 바로 아래 함수에 적용돼요. pytest는 값을 한 줄씩 꺼내 주문 금액은 `total`에, 기대한 값은 `want`에 넣고 `test_pay`를 다섯 번 호출해요. `uv run pytest -q`를 실행하면 `2 failed, 3 passed`가 나와요. 50,000원에서는 `assert 49000 == 45000`, 70,000원에서는 `assert 69000 == 65000`으로 실패했어요. 실패한 테스트 하나만 다시 실행하려면 `FAILED` 줄의 이름을 큰따옴표로 감싸서 `uv run pytest "test_price.py::test_pay[50000-45000]"`처럼 적어요.

50,000을 먼저 검사하도록 두 `if`의 순서를 바꿔요. 고친 뒤에는 테스트 이름을 빼고 전부 실행해서 `5 passed`가 나오는지 확인해요.

### 7. 음수 금액에서 오류가 나는지 확인하기

지금은 `pay(-500)`이 -500을 반환해요. 잘못된 금액인데도 오류가 나지 않아서 다음 계산에 그대로 쓰여요. 음수가 들어오면 멈추도록 `pay` 함수의 맨 앞에 두 줄을 추가해요.

```python
    if total < 0:
        raise ValueError("금액은 0 이상이어야 해요")
```

`test_price.py` 맨 아래에 `test_minus_is_an_error` 함수를 추가하고, 안에는 `pay(-500)`만 적어요. `uv run pytest -q`를 실행하면 `1 failed, 5 passed`가 나와요. 함수는 규칙대로 멈췄지만, 테스트 안에서 오류가 나서 실패로 처리됐어요. `ValueError`가 나면 통과하도록 `pytest.raises`로 감싸요.

```python
def test_minus_is_an_error():
    with pytest.raises(ValueError):
        pay(-500)
```

다시 실행하면 `6 passed`가 나와요. 음수를 막는 코드가 없을 때 이 테스트가 실패하는지도 확인해요. `price.py`에서 방금 추가한 두 줄을 잠깐 지우고 실행하면 `Failed: DID NOT RAISE ValueError`가 나와요. 두 줄을 되돌리고 `6 passed`가 나오는지 다시 봐요.

### 8. report.py에 테스트 추가하기

지금 `report.py`는 맞게 동작해요. 누가 고치기 전에 `test_report.py`를 만들어 함수마다 규칙을 하나씩 테스트로 적어 둬요.

```python
from report import at_least, read_orders, sales_by_product

def test_same_product_is_added_up():
    orders = [("볼펜", 5000, 1), ("필통", 5500, 1), ("볼펜", 5000, 2)]
    assert sales_by_product(orders) == {"볼펜": 15000, "필통": 5500}

def test_same_amount_stays():
    assert at_least({"볼펜": 5000, "필통": 5500}, 5500) == {"필통": 5500}

def test_wrong_line_goes_to_bad():
    orders, bad = read_orders(["볼펜 5000 2\n", "필통 5500 두개\n"])
    assert orders == [("볼펜", 5000, 2)]
    assert bad == ["필통 5500 두개"]
```

`uv run pytest -q`를 실행해서 `9 passed`를 확인해요. `git add .`과 `git commit -m "test: 할인과 매출 계산 테스트 추가"`를 차례로 실행해 커밋해요.

### 9. 동료가 고친 파일에서 잘못된 곳 찾기

동료가 `report.py`에 주석을 추가하고 코드를 정리해서 보내 줬어요. [동료가 고친 report.py](./examples/teammate/report.py)를 받아서 내 `report.py`에 덮어써요. 파일을 열어 달라진 곳을 찾기 전에 명령부터 실행해요. `uv run report.py tue.txt`에서는 전과 똑같은 세 줄이 나오지만, `uv run pytest -q`에서는 `2 failed, 7 passed`가 나와요. 두 실패의 `E` 줄을 읽고 어느 함수가 틀렸는지 짐작한 다음 `report.py`를 열어요.

첫째 실패에는 `{'볼펜': 10000} != {'볼펜': 15000}`이 나와요. 함수 위 주석에는 "모두 더해요"라고 적혀 있는데, 5000과 10000을 더하지 않고 나중 금액만 남겼어요. 둘째 실패는 왼쪽이 빈 딕셔너리 `{}`예요. 주석에는 "기준 금액 이상"이라고 적혀 있는데, 기준과 똑같은 5500원이 빠졌어요. 한 줄 고칠 때마다 `uv run pytest -q`를 다시 실행해요.

<details>
<summary>고친 두 줄 보기</summary>

```python
        sales[product] = sales.get(product, 0) + price * qty    # sales_by_product
    return {product: won for product, won in sales.items() if won >= minimum}    # at_least
```

</details>

### 10. 통과했을 때만 커밋하기

`&&`는 앞 명령의 종료 코드가 0일 때만 뒤 명령을 실행해요.

```bash
git add report.py
uv run pytest -q && git commit -m "docs: report.py에 주석 추가"
```

`9 passed`가 나온 다음 커밋이 만들어져요. 실패했을 때 커밋되지 않는 것도 확인해요. `report.py`의 `>=`를 `>`로 바꾸고 같은 명령을 실행하면 `git log --oneline`에 새 커밋이 보이지 않아요. 확인했으면 `>=`로 되돌리고 `git add report.py`를 다시 실행해요. 그대로 두면 `>`로 바꾼 줄이 대기실(Staging Area)에 남아서 다음 커밋에 들어가요.

### 11. 테스트부터 써 보기

이번에는 함수보다 테스트를 먼저 쓰고, 처음부터 혼자 해 봐요. 규칙은 "배송비는 3,000원, 30,000원 이상 주문하면 무료"예요. 이 규칙대로 배송비를 반환하는 `delivery(total)` 함수를 `delivery.py`에 만들어요.

1. `test_delivery.py`를 먼저 만들어요. 경계 값 두 개를 `parametrize`로 넣어요.
2. 테스트를 실행해요. 아직 `delivery.py`가 없으니 `ModuleNotFoundError`가 나와요.
3. `delivery.py`를 만들고, `uv run pytest -q`에서 `11 passed`가 나올 때까지 고쳐요.

<details>
<summary>예시 답안</summary>

```python
# test_delivery.py
import pytest
from delivery import delivery

@pytest.mark.parametrize("total, want", [
    (29999, 3000),
    (30000, 0),
])
def test_delivery(total, want):
    assert delivery(total) == want

# delivery.py
def delivery(total):
    if total >= 30000:
        return 0
    return 3000
```

</details>

10단계까지 마친 파일은 [price.py](./examples/shop-report/price.py), [test_price.py](./examples/shop-report/test_price.py), [report.py](./examples/shop-report/report.py), [test_report.py](./examples/shop-report/test_report.py)예요.

AX 과정의 코드 랩에서도 같은 명령을 써요. 테스트가 미리 준비되어 있어서, 실패하는 테스트가 통과하도록 코드를 하나씩 채우면 돼요. 내가 채운 코드를 테스트하려면 명령 앞에 `AX_LAB_TARGET=starter`를 붙여요. 시작하는 방법은 [AX 실습 준비](https://axroadmap.com/ax/setup/)에 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv add --dev pytest` | 개발할 때만 쓰는 패키지로 추가해요 |
| `uv run pytest` | 이 폴더의 테스트를 모두 찾아 실행해요 |
| `uv run pytest -q` | 버전과 폴더 정보를 빼고 짧게 보여 줘요. `-v`를 적으면 테스트 이름이 모두 나와요 |
| `uv run pytest "파일::이름"` | 테스트 하나만 실행해요 |
| `uv run pytest && git commit -m "글"` | 모두 통과했을 때만 커밋해요. 고친 파일은 그 전에 `git add`로 추가해요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `error: Failed to spawn: pytest` | 이 프로젝트에 pytest가 없어요 | `uv add --dev pytest`를 실행해요 |
| `platform` 줄의 Python 버전이 프로젝트와 달라요 | 컴퓨터에 따로 설치된 pytest가 대신 실행됐어요 | `uv add --dev pytest`를 실행한 뒤 다시 테스트해요 |
| `no tests ran` | 파일이나 함수 이름이 `test`로 시작하지 않아요 | `test_price.py`, `def test_...`인지 확인해요 |
| 함수가 틀렸는데 테스트가 통과해요 | `assert`를 빠뜨리고 `pay(10000) == 9000`만 적었어요 | 앞에 `assert`를 추가해요 |
| `ERROR collecting`, `Interrupted: 1 error during collection` | 값을 비교하기 전에 테스트 파일을 불러오다 멈췄어요 | 맨 아래 `E` 줄을 보고 `import` 줄의 이름을 고쳐요 |
| `tests` 폴더로 옮겼더니 `No module named 'price'` | pytest가 `price.py`를 `tests` 폴더에서 찾는데, 그 폴더에는 없어요 | `uv run python -m pytest`로 실행하면 지금 폴더에서도 찾아요. 파이썬 3.15에서 함께 나오는 `Did you mean: 'trace'?`는 무시하세요 |
| `zsh: no matches found` | 대괄호가 있는 이름을 따옴표 없이 적었어요 | 이름을 큰따옴표로 감싸요 |
| `function uses no argument 'want'` | `parametrize`에 적은 이름과 함수의 매개변수 이름이 달라요 | 두 곳에 같은 이름을 적어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

단계별 코드는 `tools/stages.py`에 있고 슬라이드, 실습 셀, `examples/`가 모두 이 코드를 써요. `examples/start/`는 18강에서 완성한 파일, `examples/teammate/`는 두 줄을 잘못 고친 `report.py`, `examples/shop-report/`는 이 강의에서 완성한 파일이에요. `tools/demo.py`는 장면을 실제로 실행해서 `tools/out/`에 남기고, `--check`를 붙이면 그 결과가 지금도 같은지 확인해요. `tools/lab_values.js`는 14쪽 눌러 보기의 코드이고, 표의 숫자는 `gen.py`가 세 함수를 실행한 값이에요. 터미널 출력은 2026-12-23 macOS에서 uv 0.14.0, 파이썬 3.15.3, pytest 9.2.0으로 실행했어요. 파이썬 3.14.11로도 실행해 보니 버전을 적은 줄, 파일 경로, 커밋 번호, `No module named 'price'` 뒤의 `Did you mean`만 달랐어요. 걸린 시간은 실행할 때마다 달라서 `0.01s`로 맞췄어요. 슬라이드에서는 가운데 줄을 빼고 `...`으로 표시하거나, 점이 나오는 줄 오른쪽의 퍼센트를 뺀 곳이 있어요. 실제 터미널에서는 통과가 초록, 실패가 빨강으로 나와요. 영어 Windows Server 2025의 Git Bash에서 바꾸기 전 예제를 따라 해도 통과와 실패 개수가 같았어요. 한국어 Windows에서는 실행하지 않았어요.

2026-12-30에 예제를 온라인 문구 쇼핑몰로 바꾸면서 Linux의 uv 0.11.32, 파이썬 3.13.18, 컴퓨터에 설치돼 있던 pytest 9.1.1로 다시 실행했어요. 버전 줄, `pytest`가 없을 때의 오류 모양, `Did you mean`은 3.15.3과 9.2.0의 출력을 그대로 두었어요. `uv add --dev pytest`의 출력과 `pyproject.toml`은 다시 실행하지 않고 프로젝트 이름만 바꿨고, 커밋 번호 두 개는 바꾸기 전 값이에요. `demo.py`를 다시 실행하면 새 번호로 바뀌어요.

브라우저 실습 셀은 Pyodide에 들어 있는 pytest 9.0.2로 실행해요. 셀의 코드를 `test_price.py`로 저장하고 실제 pytest를 호출해요. `tools/practice.py`는 처음 코드, 맞는 답, 틀린 답을 설치된 pytest로 실행하고, 명령으로 실행한 출력과 같은지도 확인해요.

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
