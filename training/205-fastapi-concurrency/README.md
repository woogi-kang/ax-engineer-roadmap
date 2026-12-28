# FastAPI 15강 · 동시 처리와 병렬 처리

> 1초 걸리는 배달비를 손님 셋이 함께 물었더니 셋째 손님이 3초를 기다려요. 왜 줄을 서는지 재 보고, 기다리는 일과 계산하는 일을 나눠서 고쳐요. 배달 회사 세 곳에는 `asyncio.gather`로 한꺼번에 묻고, 느린 회사는 2초에서 끊어요. 오래 걸리는 매출 계산은 프로세스 네 개에 나눠요. `async`와 `await`를 처음 보는 사람도 따라올 수 있게 한 단어씩 붙여요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/205-fastapi-concurrency/fastapi-concurrency-slides.html) · [PDF 받기](https://axroadmap.com/decks/205-fastapi-concurrency/fastapi-concurrency-slides.pdf) | [FastAPI 14강 · 표 변경 기록과 ORM](../204-fastapi-orm) | [로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요](../180-why-local-llm) |

<!-- /curriculum:top -->

## 학습 목표

- 여러 손님이 동시에 보낸 요청의 시간을 재고, 어디에서 줄을 서는지 찾아요.
- 기다리는 일(동시 처리)과 계산하는 일(병렬 처리)을 나눠요.
- `def`와 `async def` 중 무엇을 쓸지, 안에서 부르는 도구를 보고 골라요.
- `httpx2`로 다른 회사의 API에 묻고, `asyncio.gather`로 세 곳에 한꺼번에 물어요.
- 제한 시간을 정하고, 한 곳이 늦거나 꺼져도 답한 곳만 보여 줘요.
- 오래 걸리는 계산을 `ProcessPoolExecutor`로 나누고, 나누지 말아야 할 때도 말해요.

## 시작하기 전에

- [FastAPI 13강](../191-fastapi-auth) 끝의 `~/cafe-api`에서 이어 해요. 14강에서 만든 폴더가 아니에요. 테스트 23개가 통과하는 상태면 돼요.
- `my-pg` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg`를 쳐요.
- `await`를 [자바스크립트 12강](../78-js-async)에서 봤다면 더 쉬워요. 안 봤어도 괜찮아요.
- 터미널을 세 개 써요. 하나는 카페 서버, 하나는 배달 요금 서버, 하나는 요청을 보내는 곳이에요. Windows는 Git Bash에서 치고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요. 이 줄이 없으면 Git Bash가 `/delivery-fees` 앞에 `C:/Program Files/Git`을 붙여서 `ask.py`가 멈춰요.
- 이 교안의 화면은 코어 네 개짜리 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 시간은 컴퓨터마다 조금씩 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 셋째 손님은 3초를 기다려요 | 3~5 | 1초 쉬는 `async def`, 줄 서는 그림, `async`를 지우면 1초 |
| 2 · 기다리기와 계산하기 | 6~8 | 동시와 병렬, 두 함수가 도는 자리, 한 번에 40명까지 |
| 3 · 다른 회사에 배달비 물어보기 | 9~12 | 배달 요금 서버, `httpx2`, `async`와 `await`, 차례로 물으면 3초 |
| 4 · 세 회사에 한꺼번에 묻기 | 13~19 | `asyncio.gather`, 결과 순서, 느린 회사와 제한 시간, 빈 목록 |
| 5 · 계산은 프로세스로 나누기 | 20~25 | 계산이 막는 서버, 스레드와 프로세스, GIL, 나누지 말아야 할 때 |
| 6 · 자주 나는 오류 | 26~29 | 빠진 `await`, 빠진 `async`, 조용히 느려지는 코드, `BrokenProcessPool` |
| 7 · 실제 상황 | 30~34 | 고르는 순서, 손님 50명, 가짜 배달 회사로 테스트하기, 남은 일 |
| 정리 | 35~36 | 막힐 때 보는 표, 무엇에 무엇을 쓰는지 |

## 핵심 개념

### 동시 처리와 병렬 처리는 어떻게 다른가요? (6쪽)

동시 처리는 한 사람이 커피 기계 세 대를 켜 두고 기다리는 일이에요. 기다리는 시간이 겹쳐요. 병렬 처리는 세 사람이 같은 순간에 반죽하는 일이에요. 손이 셋이라 빨라져요. 다른 회사의 답이나 데이터베이스를 기다리는 일은 앞쪽, 매출을 더하는 계산은 뒤쪽이에요.

### def와 async def는 어디에서 도나요? (7~8쪽)

`async def`는 이벤트 루프라는 한 줄에서 돌아요. 지금 도는 함수가 `await`로 비켜 줘야 다음 요청이 돌아요. `time.sleep`이나 `httpx2.get`은 비켜 주지 않아서 모두가 기다려요.

`def`는 FastAPI가 따로 둔 스레드 40개가 나눠 맡아요. 스레드 하나가 기다려도 다른 손님은 받아요. 41번째 손님부터는 자리가 날 때까지 기다려요. 지금까지 만든 메뉴와 주문 함수는 `await` 없는 psycopg를 쓰니 `def` 그대로 둬요.

### 무엇을 골라야 하나요? (30쪽)

| 안에서 하는 일 | 이렇게 써요 |
| --- | --- |
| `await`를 붙일 수 있는 도구로 기다리기 | `async def` |
| `await` 없이 기다리는 도구 쓰기(psycopg) | `def` |
| 몇 초씩 걸리는 계산 | `def` 안에서 프로세스에 나누기 |
| 잘 모르겠어요 | `def` |

### gather는 무엇을 해 주나요? (13~19쪽)

괄호 안에 적은 일을 모두 시작하고, 다 끝나면 적은 순서대로 답을 목록으로 줘요. 걸리는 시간은 합이 아니라 가장 느린 한 곳이에요. 하나라도 오류를 내면 그 오류를 그대로 던져서, 한 회사가 늦으면 세 곳이 모두 사라져요. 그래서 묻는 함수 안에서 오류를 잡아 `None`으로 바꾸고, 제한 시간을 2초로 정해요.

배달비처럼 없어도 되는 값에만 이렇게 해요. 결제처럼 빠지면 안 되는 요청은 실패했다고 알려야 해요.

### 스레드로는 왜 계산이 안 빨라지나요? (22~25쪽)

파이썬 하나 안에서는 한 번에 한 스레드만 계산해요. GIL이라는 규칙이에요. 프로세스는 파이썬을 따로 켜는 거라 코어 수만큼 같은 순간에 계산해요. 대신 켜고 값을 주고받는 시간이 들어요. `compare.py`에서는 0.1초쯤, 서버 안에서는 `fastapi` 명령을 다시 읽느라 0.6초쯤이에요. 그래서 1초 안에 끝나는 계산은 나누면 오히려 느려질 수 있어요. 합계나 개수처럼 SQL로 되는 계산은 데이터베이스에 맡겨요.

프로세스에 넘기는 함수는 파일 맨 바깥에 적은 함수여야 해요. 새 파이썬이 그 파일을 읽어서 같은 이름을 찾아요. 그래서 계산 함수를 다른 것을 불러오지 않는 `sales.py`에 따로 둬요.

## 실습

### 1. 셋이 함께 물어보기

연습용 파일 세 개를 받아요. `ask.py`는 손님 여러 명을 흉내 내고, `fee_server.py`는 배달 회사 세 곳을 흉내 내요. `compare.py`는 5단계에서 써요.

```bash
cd ~/cafe-api
curl -O https://axroadmap.com/decks/205-fastapi-concurrency/ask.py
curl -O https://axroadmap.com/decks/205-fastapi-concurrency/fee_server.py
curl -O https://axroadmap.com/decks/205-fastapi-concurrency/compare.py
```

`delivery.py`를 새로 만들어요. 배달 회사에 묻는 시간을 우선 1초 쉬기로 흉내 내요.

```python
import time

from fastapi import APIRouter

router = APIRouter(prefix="/delivery-fees", tags=["배달"])


@router.get("")
async def read_fees():
    time.sleep(1)
    return [{"company": "빠른배달", "fee": 3500}]
```

`main.py`에는 `import auth` 아래에 `import delivery`를, `app.include_router(orders.router)` 아래에 `app.include_router(delivery.router)`를 더해요.

첫 번째 터미널에서 `uv run fastapi dev`로 서버를 켜고, 다른 터미널에서 요청을 보내요.

```bash
cd ~/cafe-api
uv run ask.py 1 /delivery-fees
uv run ask.py 3 /delivery-fees /menus
```

혼자면 1초인데 셋이면 1초, 2초, 3초예요. 0.1초 뒤에 연 메뉴판도 3초 가까이 기다려요.

이제 `delivery.py`에서 `async` 한 단어를 지우고 저장해요. 같은 명령을 다시 치면 셋 다 1초이고 메뉴판은 바로 열려요. 40명과 50명도 견줘 봐요. 50명이면 늦은 손님이 2초예요.

```bash
uv run ask.py 40 /delivery-fees
uv run ask.py 50 /delivery-fees
```

### 2. 배달 회사에 물어보기

세 번째 터미널에서 배달 요금 서버를 켜 둬요.

```bash
cd ~/cafe-api
uv run fee_server.py
```

두 번째 터미널에서 요청을 보내는 패키지를 적어 넣어요. `httpx2`는 `httpx`를 이어받은 패키지이고 `requests`와 쓰는 법이 비슷해요. FastAPI와 함께 이미 들어와 있지만, 우리 코드가 직접 쓰니 `pyproject.toml`에 남겨요.

```bash
uv add httpx2
```

`settings.py`의 `allow_origin` 아래에 주소 한 줄을 더해요. `.env.example`에도 `FEE_URL=http://127.0.0.1:9000`을 적어 둬요. `.env`에는 안 적어도 이 값이 쓰여요.

```python
    fee_url: str = "http://127.0.0.1:9000"
```

`delivery.py`를 이렇게 바꿔요. 세 회사에 차례로 물어요.

```python
import httpx2
from fastapi import APIRouter

from settings import settings

router = APIRouter(prefix="/delivery-fees", tags=["배달"])


@router.get("")
async def read_fees():
    fees = []
    async with httpx2.AsyncClient(base_url=settings.fee_url) as client:
        for path in ["/quick", "/town", "/dawn"]:
            res = await client.get(path)
            fees.append(res.json())
    return fees
```

`uv run ask.py 3 /delivery-fees /menus`를 쳐요. 메뉴판은 바로 열리는데 배달비는 셋 다 3초예요. 손님끼리는 안 막지만, 한 손님은 세 회사를 차례로 기다려요.

### 3. 한꺼번에 묻기

`delivery.py`를 다시 바꿔요. 한 회사에 묻는 일을 `ask`로 떼어 내고 `gather`로 묶어요.

```python
import asyncio

import httpx2
from fastapi import APIRouter

from settings import settings

router = APIRouter(prefix="/delivery-fees", tags=["배달"])


async def ask(client, path):
    res = await client.get(path)
    return res.json()


@router.get("")
async def read_fees():
    async with httpx2.AsyncClient(base_url=settings.fee_url) as client:
        return await asyncio.gather(
            ask(client, "/quick"),
            ask(client, "/town"),
            ask(client, "/dawn"),
        )
```

`uv run ask.py 1 /delivery-fees`를 치면 1초예요.

이번에는 세 번째 터미널에서 `Ctrl+C`로 끄고 새벽배달만 느리게 켜요.

```bash
uv run fee_server.py 10
```

같은 요청을 보내면 5초 뒤에 `500`이에요. 서버 터미널 맨 아래에 `httpx2.ReadTimeout`이 보여요.

### 4. 답한 회사만 보여 주기

`models.py` 맨 아래에 응답 모델을 더해요.

```python
class Fee(BaseModel):
    company: str
    fee: int
```

`delivery.py`를 끝 코드로 바꿔요. 요청 도구를 `get_client`로 떼어 두면 테스트에서 가짜로 바꿀 수 있어요.

```python
import asyncio

import httpx2
from fastapi import APIRouter, Depends

from models import Fee
from settings import settings

router = APIRouter(prefix="/delivery-fees", tags=["배달"])


async def get_client():
    async with httpx2.AsyncClient(base_url=settings.fee_url, timeout=2) as client:
        yield client


async def ask(client, path):
    try:
        res = await client.get(path)
        res.raise_for_status()
    except httpx2.HTTPError:
        return None
    return res.json()


@router.get("")
async def read_fees(client=Depends(get_client)) -> list[Fee]:
    answers = await asyncio.gather(
        ask(client, "/quick"),
        ask(client, "/town"),
        ask(client, "/dawn"),
    )
    return [answer for answer in answers if answer is not None]
```

`curl localhost:8000/delivery-fees`를 치면 2초 뒤에 두 곳이 나와요. 배달 요금 서버를 끄고 다시 보내면 `[]`예요. 확인했으면 `uv run fee_server.py`로 다시 켜 둬요.

### 5. 매출 계산 나누기

`sales.py`를 만들어요. 지점마다 주문 2천만 개를 더하는 연습용 계산이에요.

```python
PRICES = [4500, 5000, 5500, 4800]
ORDER_COUNTS = [20_000_000, 20_000_000, 20_000_000, 20_000_000]


def total_sales(count: int) -> int:
    total = 0
    for number in range(count):
        total += PRICES[number % 4]
    return total
```

세 가지 방법의 시간을 재요. 두 번째 줄은 지점마다 1,000개만 더해요.

```bash
uv run compare.py
uv run compare.py 1000
```

첫 줄에서는 프로세스가, 둘째 줄에서는 차례로가 가장 빨라요. 이제 `report.py`를 만들어요.

```python
from concurrent.futures import ProcessPoolExecutor

from fastapi import APIRouter, Depends

from auth import get_admin
from sales import ORDER_COUNTS, total_sales

router = APIRouter(prefix="/reports", tags=["매출"])


@router.get("/sales", dependencies=[Depends(get_admin)])
def read_sales() -> list[int]:
    with ProcessPoolExecutor(max_workers=4) as pool:
        return list(pool.map(total_sales, ORDER_COUNTS))
```

`main.py`에는 `import orders` 아래에 `import report`를, `app.include_router(delivery.router)` 아래에 `app.include_router(report.router)`를 더해요.

사장님만 보는 주소라 13강에서 만든 `boss`로 로그인해요. `BOSS=` 뒤에는 응답의 `access_token` 글자를 붙여요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=cafe-pass-1"
BOSS=복사한_토큰
TOKEN=$BOSS uv run ask.py 1 /reports/sales /menus
```

매출은 2초 안팎이고 메뉴판은 바로 열려요. 마지막 두 줄을 `return list(map(total_sales, ORDER_COUNTS))` 한 줄로 바꾸면 3초가 넘어요. 거기에 `def` 앞의 `async`까지 붙이면 메뉴판도 함께 멈춰요. 재 봤으면 되돌려요.

### 6. 가짜 배달 회사로 테스트하기

```bash
curl -O https://axroadmap.com/decks/205-fastapi-concurrency/test_delivery.py
curl -O https://axroadmap.com/decks/205-fastapi-concurrency/test_report.py
uv run pytest
```

`29 passed`가 나오면 끝이에요. 배달 요금 서버가 꺼져 있어도 통과해요. `test_delivery.py`를 열어 세 곳이 모두 답할 때, 한 곳이 늦을 때, 고장 났을 때, 모두 꺼졌을 때를 어떻게 흉내 냈는지 읽어 봐요.

### 변형: 가장 싼 곳 하나만

`ask` 함수에서 `try`와 `except`를 지우면 테스트 몇 개가 실패할지 먼저 적고 `uv run pytest`를 돌려요. 3개가 실패해요. 되돌려요.
더 해 보려면 가장 싼 한 곳만 알려 주는 `GET /delivery-fees/cheapest`를 만들어요. 한 곳이 늦어도 답하고, 모두 꺼졌으면 503을 보내요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run ask.py 3 /delivery-fees /menus` | 손님 셋이 함께 묻고, 0.1초 뒤에 메뉴판도 열어 보기 |
| `uv run fee_server.py 10` | 새벽배달만 10초 걸리는 배달 요금 서버 켜기 |
| `res = await client.get(path)` | 답이 올 때까지 자리를 비켜 주고 기다리기 |
| `await asyncio.gather(ask(…), ask(…))` | 여러 일을 한꺼번에 시작하고 답을 순서대로 모으기 |
| `httpx2.AsyncClient(timeout=2)` | 2초 동안 답이 없으면 포기하기 |
| `res.raise_for_status()` | 404나 500 답을 오류로 바꾸기 |
| `pool.map(total_sales, ORDER_COUNTS)` | 프로세스에 계산을 나눠 주고 순서대로 받기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| 혼자면 빠른데 여럿이면 줄을 서요 | `async def` 안에서 `await` 없이 기다려요 | `def`로 바꾸거나 `await` 되는 도구 쓰기 |
| `'coroutine' object has no attribute 'json'` | `await`를 빼먹었어요 | `res = await client.get(path)` |
| `SyntaxError: 'async with' outside async function` | `def` 앞에 `async`가 없어요 | `async def`로 고치기 |
| `InvalidURL: URL can't contain control characters`와 `Program Files/Git` | Git Bash가 `/delivery-fees`를 Windows 경로로 바꿨어요 | `export MSYS_NO_PATHCONV=1` |
| `httpx2.ConnectError` | 배달 요금 서버가 꺼져 있어요 | 세 번째 터미널에서 `uv run fee_server.py` |
| 배달비가 `[]`예요 | 세 곳이 모두 꺼졌거나 `FEE_URL`이 달라요 | `curl http://127.0.0.1:9000/quick`부터 확인 |
| 매출이 `401`이에요 | 토큰이 비었거나 30분이 지났어요 | `boss`로 다시 로그인하고 `BOSS=`에 넣기 |
| `BrokenProcessPool` | 직접 실행한 파일이 맨 바깥에서 프로세스를 켜요 | `if __name__ == "__main__":` 안에서 켜기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/cafe-api-steps/s205`에 있어요. `demo.py`는 같은 폴더의 `s191`에서 시작해요.

```bash
docker run --name fastapi-lab-205 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55495:5432 -d postgres:18
docker exec fastapi-lab-205 createdb -U postgres shop_demo
docker exec fastapi-lab-205 createdb -U postgres shop_test
API_PORT=8055 PG_PORT=55495 FEE_PORT=9055 PG_CONTAINER=fastapi-lab-205 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-concurrency-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, httpx2 2.18.1, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 실제 포트는 API 8055, 배달 요금 9055, PostgreSQL 55495예요. 화면에는 8000, 9000과 `/Users/haneul`로 바꿔 적었어요.
- 시간을 재는 명령은 세 번 돌려 가운데 값을 썼어요. 세 번의 값은 `tools/out/res.json`의 `facts.runs`에 모두 있어요. 다른 프로그램이 도는 컴퓨터에서는 5파트의 숫자가 커져요.
- 12쪽, 14쪽, 18쪽의 막대는 배달 요금 서버가 요청을 받은 시각과 답한 시각을 적어 그렸어요. 23쪽의 칸 수는 설명용이에요.
- Windows와 Mac의 프로세스 시작 방식(spawn)은 Linux에서 같은 방식으로 바꿔 `fastapi dev`와 저장 뒤 다시 켜기까지 돌려 봤어요. Windows와 Mac에서 직접 돌리지는 못했어요.
- 근거: [FastAPI의 Concurrency and async / await](https://fastapi.tiangolo.com/async/), 파이썬 3.15의 [asyncio](https://docs.python.org/3/library/asyncio-task.html), [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html), [multiprocessing](https://docs.python.org/3/library/multiprocessing.html), [httpx2](https://pypi.org/project/httpx2/)를 2026년 12월 28일에 확인했어요. 파이썬 문서는 공식 저장소의 v3.15.3 원문으로 읽었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 14강 · 표 변경 기록과 ORM](../204-fastapi-orm) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요 →](../180-why-local-llm)

<!-- /curriculum:nav -->
