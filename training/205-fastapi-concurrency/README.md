# FastAPI 15강 · 동시 처리와 병렬 처리

> 배송비를 조회하는 데 1초가 걸리는 화면을 세 사람이 동시에 열었더니 세 번째 사람은 3초를 기다렸어요. 응답 시간을 재서 요청이 밀리는 원인을 찾고, 응답을 기다리는 작업과 계산하는 작업을 구분해서 고쳐요. 택배사 세 곳에 동시에 요청을 보내고, 2초 안에 응답하지 않는 곳은 빼고, 오래 걸리는 계산은 프로세스 네 개로 나눠요. `async`와 `await`를 처음 보는 사람도 따라올 수 있게 하나씩 설명해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/205-fastapi-concurrency/fastapi-concurrency-slides.html) · [PDF 받기](https://axroadmap.com/decks/205-fastapi-concurrency/fastapi-concurrency-slides.pdf) | [FastAPI 14강 · 표 변경 기록과 ORM](../204-fastapi-orm) | [FastAPI 16강 · 실시간으로 주고받기](../206-fastapi-realtime) |

<!-- /curriculum:top -->

## 학습 목표

- 동시에 들어온 요청의 응답 시간을 재고, 어디에서 요청이 밀리는지 찾아요.
- 응답을 기다리는 작업에는 동시 처리를, 계산하는 작업에는 병렬 처리를 적용해요.
- 함수 안에서 쓰는 라이브러리를 보고 `def`와 `async def` 중에서 골라요.
- `asyncio.gather`로 다른 서버 세 곳에 동시에 요청하고, 한 곳이 늦어도 응답한 곳의 결과를 보여 줘요.
- 오래 걸리는 계산을 프로세스로 나누고, 나누면 오히려 느려지는 경우를 설명해요.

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

### 실무 상황 (3~5쪽)

쇼핑몰 주문 화면에 택배사의 배송비를 표시한다고 해 볼게요. 택배사 서버에 요청을 보내고 응답을 받는 데 1초가 걸려요. 혼자 테스트할 때는 1초 만에 나오던 화면이, 세 사람이 동시에 열자 세 번째 사람에게는 3초가 지나서야 나왔어요. 세 사람보다 0.1초 늦게 상품 목록을 연 사람도 2.9초를 기다렸어요. 상품 목록은 배송비를 조회하지 않는데도 함께 느려졌어요.

3초 동안 서버가 한 일은 택배사의 응답을 기다린 것뿐이에요. 기다리는 동안 다른 요청을 처리하지 못해서 뒤에 들어온 요청이 차례로 밀렸어요.

### 배우는 내용 (6쪽)

이 문제를 푸는 방법으로 동시 처리(concurrency)와 병렬 처리(parallelism)를 배워요. 동시 처리는 한 작업의 응답을 기다리는 동안 다른 작업을 시작하는 방식이에요. 병렬 처리는 CPU 코어를 여러 개 써서 같은 순간에 여러 계산을 하는 방식이에요. 아래 표에 나오는 프로세스는 실행 중인 프로그램이고, 스레드는 한 프로세스 안에서 코드를 실행하는 단위예요.

| | 동시 처리 | 병렬 처리 |
| --- | --- | --- |
| 줄어드는 시간 | 응답을 기다리는 시간 | 계산하는 시간 |
| 알맞은 작업 | 다른 서버에 요청, 데이터베이스 조회, 파일 읽기 | 사진 크기 줄이기, 압축, 큰 계산 |
| 사용하는 도구 | `async`와 `await`, 스레드 | 프로세스 |

### 필요한 이유

작업에 맞지 않는 방법을 쓰면 빨라지지 않거나 오히려 느려져요. 아래는 코어가 네 개인 Linux에서 잰 결과예요.

| 바꾼 내용 | 변경 전 | 변경 후 |
| --- | --- | --- |
| 응답을 기다리는 함수에서 `async` 삭제 | 세 번째 요청 3.0초 | 1.0초 |
| 택배사 세 곳에 차례로 보내던 요청을 동시에 보내기 | 3.0초 | 1.0초 |
| 긴 계산을 스레드 네 개로 나누기 | 3.3초 | 3.5초 |
| 긴 계산을 프로세스 네 개로 나누기 | 3.3초 | 1.0초 |
| 금방 끝나는 계산을 프로세스로 나누기 | 0.001초 미만 | 0.07초 |

똑같이 네 개로 나눴어도 스레드로 나눈 계산은 빨라지지 않았어요. 금방 끝나는 계산은 프로세스로 나눈 뒤 더 오래 걸렸고요.

### def와 async def의 실행 방식 (7~8쪽)

```mermaid
flowchart TB
    R["동시에 들어온 요청"] --> A["async def<br/>이벤트 루프 하나"]:::hot
    R --> D["def<br/>스레드 40개"]
    A --> A2["await로 기다리는 동안<br/>다음 요청을 처리해요"]
    D --> D2["하나가 기다려도<br/>나머지가 처리해요"]
```

`async def` 함수는 모두 이벤트 루프 하나에서 실행돼요. 이벤트 루프는 작업을 한 번에 하나씩 실행하다가, 함수가 `await`로 응답을 기다리기 시작하면 다른 요청을 처리해요. 반면 `time.sleep`이나 `httpx2.get`은 `await` 없이 기다리기 때문에, 끝날 때까지 이벤트 루프가 다른 일을 못 해요. 이렇게 다른 실행을 막는 것을 블로킹이라고 해요.

앞에서 본 배송비 조회도 `async def` 안에서 블로킹 함수를 호출해서 요청이 밀렸어요. `async`를 지우자 세 번째 요청도 1.0초 만에 끝났어요. `async`를 붙이는 것만으로는 빨라지지 않고, 안에서 `await`를 지원하는 함수를 써야 효과가 있어요.

요청을 받는 함수를 `def`로 만들면 FastAPI가 스레드를 40개까지 써서 나눠 실행해요. 스레드 하나가 응답을 기다려도 나머지 스레드가 다른 요청을 처리해요. 40개를 모두 쓰고 있으면 41번째 요청부터는 빈 스레드가 생길 때까지 기다려요.

### 여러 서버에 동시에 요청하기 (13~19쪽)

`await`를 세 번 이어서 쓰면 첫 번째 응답이 온 다음에 두 번째 요청을 보내요. `asyncio.gather`를 쓰면 요청 세 개를 함께 시작하고, 모두 끝났을 때 적은 순서대로 결과를 받아요.

```python
answers = await asyncio.gather(
    ask(client, "/quick"),
    ask(client, "/town"),
    ask(client, "/dawn"),
)
```

전체 시간은 가장 늦게 응답한 곳에 맞춰져요. 그래서 한 곳만 느려도 결과를 늦게 받고, 한 곳에서 오류가 나면 나머지 두 곳의 결과도 받지 못해요. 이를 막으려면 `ask` 함수에서 제한 시간을 2초로 정하고, 시간을 넘기거나 오류가 나면 `None`을 돌려주게 해요. 그러면 응답한 택배사의 배송비만 화면에 표시할 수 있어요.

배송비는 한 곳이 빠져도 나머지를 보여 주면 되니 이렇게 처리해도 괜찮아요. 결제처럼 빠지면 안 되는 요청이 실패했을 때는 사용자에게 실패를 알려야 해요.

### 계산을 프로세스로 나누기 (20~25쪽)

파이썬은 프로그램 하나 안에서 한 번에 스레드 하나만 계산해요. 이 규칙을 GIL이라고 해요. 스레드를 네 개로 늘려도 번갈아 실행되기 때문에 전체 계산 시간은 줄지 않아요. 프로세스를 여러 개 만들면 파이썬이 각각 따로 실행되어 코어 수만큼 동시에 계산해요.

프로세스를 만들고 데이터를 주고받는 데에도 시간이 들어요. 짧은 파이썬 파일을 따로 실행했을 때는 0.1초쯤, 서버 안에서 실행했을 때는 0.6초쯤 걸렸어요. 또 프로세스에 넘길 함수는 다른 함수 안이 아니라 파일의 가장 바깥쪽에 정의해야 해요. 새로 실행된 파이썬이 그 파일을 읽어 같은 이름의 함수를 찾기 때문이에요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `async def`와 `await` | 스레드를 차지하지 않고 많은 응답을 동시에 기다려요 | `await`를 지원하는 라이브러리가 필요해요. 블로킹 코드가 한 줄만 있어도 모든 요청이 멈춰요 |
| `def`와 스레드 | `await`를 지원하지 않는 라이브러리도 쓸 수 있어요 | 동시에 40개까지만 실행돼요. 계산은 빨라지지 않아요 |
| 프로세스 | 코어 수만큼 동시에 계산해요 | 프로세스를 만드는 시간이 들어요. 요청마다 만들면 서버에 부담이 커요 |

### 선택 기준 (30쪽)

아래 순서로 확인하다가 처음 해당하는 방법을 쓰세요.

1. 함수 안에서 쓰는 라이브러리가 `await`를 지원하면 `async def`를 써요. 예: `httpx2.AsyncClient`로 다른 서버에 요청하기
2. `await` 없이 응답을 기다리는 라이브러리라면 `def`를 써요. 예: psycopg로 데이터베이스 조회하기
3. 몇 초씩 걸리는 계산을 가끔 실행한다면 `def` 안에서 프로세스로 나눠요. 예: 관리자가 가끔 여는 보고서 만들기
4. 어느 쪽인지 모르겠으면 `def`를 써요. 함수가 느려도 다른 요청까지 멈추지는 않아요.

합계나 개수처럼 SQL로 구할 수 있는 값은 데이터베이스에서 계산하세요. 긴 계산을 자주 실행해야 한다면 18강에서 배울 작업 큐로 넘겨요.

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

[← 이전: FastAPI 14강 · 표 변경 기록과 ORM](../204-fastapi-orm) · [커리큘럼](../README.md) · [다음: FastAPI 16강 · 실시간으로 주고받기 →](../206-fastapi-realtime)

<!-- /curriculum:nav -->
