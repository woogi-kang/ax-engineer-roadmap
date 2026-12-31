# FastAPI 19강 · 배포 준비

> 고객 150명이 동시에 들어오면 요청 세 번 중 한 번이 실패하는 쇼핑몰 API를 인터넷에 올릴 수 있게 고쳐요. 데이터베이스 연결을 10개만 열어 재사용하고, 요청도 10개씩만 데이터베이스에 접근하게 해요. 요청마다 로그를 남기고, 데이터베이스가 꺼지면 `/health`가 503으로 응답하게 만들어요. 인터넷에 올리는 방법은 AWS와 GCP 과목에서 배우고, 이 강의에서 완성한 코드에도 쓸 수 있어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/209-fastapi-deploy-ready/fastapi-deploy-ready-slides.html) · [PDF 받기](https://axroadmap.com/decks/209-fastapi-deploy-ready/fastapi-deploy-ready-slides.pdf) | [FastAPI 18강 · 오래 걸리는 일 맡기기](../208-fastapi-job-queue) | [FastAPI 20강 · 느린 조회 찾아 고치기](../214-fastapi-slow-query) |

<!-- /curriculum:top -->

## 학습 목표

- 부하 테스트로 요청이 실패하기 시작하는 인원을 찾고, 서버 로그에서 원인을 확인해요.
- 연결 풀과 `asyncio.Semaphore`로 데이터베이스 연결을 10개로 유지해요.
- `scope="lifespan"`을 적어 연결 풀과 `AsyncClient`를 서버가 시작할 때 한 번만 만들고, 테스트도 여기에 맞춰 고쳐요.
- 요청마다 번호와 걸린 시간을 로그로 남기고, 오류가 나면 고객에게는 문의 번호만 보여 줘요.
- `/health`에 요청하면 데이터베이스를 쓸 수 있는지 200이나 503으로 알려 주게 해요.
- 요청이 프록시를 거쳐 올 때, 서버를 종료할 때, 서버를 여러 개 실행할 때 확인할 것을 설명해요.

## 시작하기 전에

- FastAPI 18강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행했을 때 테스트 46개가 통과하면 준비가 끝난 거예요. [15강](../205-fastapi-concurrency)에서 받은 `ask.py`와 `fee_server.py`도 써요.
- `my-pg`와 `my-redis` 컨테이너가 필요해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- 터미널 세 개를 `~/shop-api`에서 열어요. 1번은 쇼핑몰 서버(아래에서 말하는 "서버 터미널"), 2번은 요청 보내기, 3번은 배송비 서버에 써요. Mac에서는 새 창을 열 때마다 `ulimit -n 1024`를 먼저 실행해요. 동시에 열 수 있는 연결 수를 늘리는 명령이에요. Windows에서는 Git Bash를 쓰고, 새 창마다 `export MSYS_NO_PATHCONV=1`을 먼저 실행해요. 이 설정이 없으면 `/products/1`이 Windows 경로로 바뀌어요.
- 부하 테스트는 내 컴퓨터에서 실행한 서버에만 하세요. 다른 사람의 서버에 하면 서비스를 방해하는 공격이 돼요.
- 이 강의의 화면은 코어 네 개짜리 Linux에서 실행한 결과이고, Mac과 Windows에서는 실행해 보지 못했어요. 걸린 시간은 컴퓨터마다 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 150명이 동시에 요청하면 나는 오류 | 3~6 | 부하 테스트, `fastapi run`, `too many clients`, 연결을 여는 시간 |
| 2 · 연결 풀과 세마포어 넣기 | 7~12 | 연결 풀, 서버 시작과 함께 열기, 60명에서 멈추는 이유, 세마포어 |
| 3 · 서버가 시작할 때 한 번만 만들기 | 13~17 | `AsyncClient` 하나와 최대 연결 수, 테스트에서 풀 빼기 |
| 4 · 요청마다 로그 남기기 | 18~22 | `logs.py`, 미들웨어 순서, 배송비 경고, 문의 번호 |
| 5 · 데이터베이스 상태 확인하기 | 23~26 | `/health`, 503을 받는 쪽, 다시 켜진 데이터베이스 |
| 6 · 배포 환경에서 달라지는 것 | 27~33 | 프록시와 헤더, 처리 중인 요청 마치기, `--workers`와 연결 수 |
| 7 · 실제 상황 | 34~37 | 풀에서 나는 오류 두 가지, 풀 크기, 점검표, 클라우드 과목 |
| 정리 | 38~39 | 오류 해결 표, 고치기 전과 후 |

## 핵심 개념

### 실무 상황 (3, 5쪽)

할인 행사가 시작된 직후 상품 화면이 열리지 않는다는 문의가 몰렸어요. 고객 150명이 동시에 들어온 상황을 내 컴퓨터에서 재현해 보니 요청 1,500번 중 481번이 실패했어요. 50명으로 줄이면 1,500번이 모두 성공해서, 혼자 화면을 열어 보며 개발할 때는 발견하지 못한 문제예요.

서버 터미널에는 `too many clients already`가 남아 있었어요. 여기서 client는 데이터베이스에 연결한 프로그램을 말해요. PostgreSQL은 기본 설정에서 연결을 동시에 100개까지만 받아요. 그런데 우리 서버는 요청마다 연결을 새로 열어서, 150명이 동시에 요청하면 이 수를 넘어요.

### 배우는 내용 (6~8, 11쪽)

배포하기 전에 서버 코드에 필요한 것을 하나씩 추가해요. 먼저 연결을 미리 열어 두고 재사용하는 연결 풀(connection pool)과, 동시에 처리할 요청 수를 제한하는 세마포어(semaphore)로 위의 오류를 없애요. 그다음에는 문제가 생겼을 때 원인을 찾을 로그와, 서버가 요청을 처리할 수 있는 상태인지 알려 주는 `/health` 주소를 추가해요. 마지막으로 배포한 뒤에 만날 상황을 내 컴퓨터에서 실험해요. 요청이 프록시(요청을 먼저 받아 우리 서버로 넘기는 서버)를 거쳐 올 때, 요청을 처리하는 중에 서버를 종료할 때, 같은 서버를 여러 개 실행할 때 무엇이 달라지는지 봐요. 실제로 클라우드에 올리는 일은 클라우드 과목에서 해요.

### 필요한 이유 (6, 12, 15, 22, 32쪽)

| 바꾼 것 | 고치기 전 | 고친 뒤 |
| --- | --- | --- |
| 연결 풀과 세마포어(150명, 1,500번) | 481번 실패, 1초에 224번 처리 | 실패 없음, 1초에 330번 처리 |
| 서버 프로세스를 네 개로 늘리기(150명, 1,500번) | 1초에 330번 처리 | 1초에 910번 처리 |
| 배송비를 조회할 때 `AsyncClient` 하나를 함께 쓰고 최대 연결 수 늘리기(100명) | 가장 늦은 응답 1.7초 | 가장 늦은 응답 1.2초 |
| 예상하지 못한 오류 | `Internal Server Error`만 표시 | 문의 번호를 보여 주고 같은 번호로 로그 저장 |

연결을 열고 닫는 데는 6.8ms, 상품 한 건을 조회하는 데는 0.1ms가 걸렸어요. 연결을 재사용하면 연결 수가 100개를 넘지 않고, 매번 연결하느라 쓰던 시간도 없어져요. 고치기 전에 1초에 처리한 224번에는 실패한 요청도 들어 있어서 실제 차이는 표보다 더 커요.

### 연결 풀과 세마포어 함께 쓰기 (7~12쪽)

```mermaid
flowchart LR
    R["동시에 온<br/>요청 60개"] --> S["세마포어<br/>10개만 통과"]:::hot
    S --> P["연결 풀<br/>연결 10개"]
    P --> D[("PostgreSQL")]
```

연결 풀은 열어 둔 연결을 요청에 빌려주고, 요청이 끝나면 닫지 않고 돌려받아요. `max_size=10`이면 요청이 아무리 많아도 연결은 10개를 넘지 않아요. 그런데 풀만 넣고 60명이 동시에 요청하게 했더니 서버가 5초 동안 멈췄다가 40번이 `500`으로 실패했어요.

원인은 스레드였어요. FastAPI는 `def` 함수를 스레드 40개로 나눠 실행하고, 요청 하나가 `get_conn`에서 연결을 얻을 때와 상품을 조회할 때 스레드를 한 번씩 써요. 먼저 온 요청 10개가 연결을 받고 다음 스레드를 기다리는 동안, 뒤에 온 요청들이 스레드 40개를 모두 차지한 채 연결을 기다려요. 앞의 10개는 스레드가 없어서 조회를 끝내지 못하고, 연결도 반납하지 못해요. 서로 상대가 가진 것을 기다리느라 멈춘 상태를 교착 상태(deadlock)라고 해요.

`asyncio.Semaphore(10)`은 동시에 10개까지만 통과시켜요. 요청이 연결을 얻기 전에 세마포어를 거치게 하면, 통과한 10개만 스레드와 연결을 쓰고 나머지는 세마포어에서 기다려요. `async def` 안에서 `await`로 기다리기 때문에 이 요청들은 스레드를 차지하지 않아요.

### 서버와 함께 열고 닫기 (8, 13~17쪽)

풀은 요청마다 만들지 않고 서버가 시작할 때 한 번만 열어야 해요. `Depends(open_pool, scope="lifespan")`으로 적으면 `yield` 앞은 서버가 시작할 때, 뒤는 종료할 때 한 번씩 실행돼요. 택배사에 배송비를 요청하는 `AsyncClient`도 같은 방법으로 하나만 만들어요.

그런데 `AsyncClient` 하나를 함께 쓰면 동시에 열 수 있는 연결도 나눠 써야 하고, `httpx2`의 기본값은 100개예요. 고객 100명에게 배송비를 보여 주려면 택배사 세 곳에 모두 300번 요청해야 하는데, 100번씩 세 번에 나눠 보내느라 가장 늦은 응답이 1.7초에서 3.1초로 늘었어요. `Limits(max_connections=300)`으로 바꾸자 1.2초로 줄었어요.

테스트도 고쳐야 해요. psycopg의 풀은 한 번 닫으면 다시 열 수 없는데, 테스트를 실행하면 테스트마다 서버가 시작하고 종료돼요. 그래서 테스트에서는 `open_pool`을 아무 일도 하지 않는 함수로 바꿔요.

### 로그와 문의 번호 (18~22쪽)

uvicorn이 기본으로 남기는 로그에는 주소와 상태 코드는 있지만 시각과 걸린 시간이 없어요. 모든 요청이 거치는 미들웨어를 하나 만들어 시각, 요청 번호, 고객의 IP 주소, 요청한 주소와 결과, 걸린 시간을 한 줄로 남겨요. 예상하지 못한 오류가 나면 자세한 내용은 서버 로그에 적고, 고객에게는 같은 번호가 적힌 안내만 보내요. 고객이 번호를 알려 주면 로그에서 그 요청을 바로 찾을 수 있어요. 비밀번호, 토큰, 요청 본문은 로그에 남기지 마세요.

미들웨어는 나중에 추가한 것이 바깥쪽에서 실행돼요. 로그 미들웨어를 `CORSMiddleware`보다 먼저 추가해야 500 응답에도 CORS 헤더가 붙어요. 순서가 바뀌면 브라우저가 응답을 막아서 화면에 문의 번호를 보여 줄 수 없어요.

### 데이터베이스 상태 확인하기 (23~26쪽)

데이터베이스가 꺼져도 쇼핑몰 서버는 계속 실행되고, `/`에는 200으로 응답해요. 하지만 상품을 조회한 요청은 모두 500으로 실패해요. `/health`는 데이터베이스에 `SELECT 1`을 보내 보고, 성공하면 200, 실패하면 503으로 응답해요. 클라우드는 이 주소에 몇 초마다 요청해서 고객의 요청을 이 서버로 보낼지 정하거나 담당자에게 알려요. 다만 AWS의 ECS처럼 상태 확인에 실패한 서버를 새로 켜는 서비스에는 데이터베이스를 쓰지 않는 `/`를 적어요. `/health`를 적으면 데이터베이스가 멈춘 동안 멀쩡한 쇼핑몰 서버까지 계속 새로 켜요.

데이터베이스를 다시 시작하면 풀에 있던 연결은 모두 끊겨요. 풀에 `check`를 설정하면 빌려주기 전에 연결을 확인하고, 끊긴 연결은 새 연결로 바꿔요. 고객 20명이 200번 요청했을 때, `check`가 없으면 10번이 실패했고 있으면 모두 성공했어요. 다만 요청이 한 건씩 들어올 때는 `check`가 있어도 처음 두 건이 5초 뒤에 실패했고, 세 번째부터 정상으로 돌아왔어요.

### 배포 환경에서 달라지는 것 (27~33쪽)

| 달라지는 것 | 확인할 것 |
| --- | --- |
| 고객의 요청이 프록시를 거쳐서 와요 | 프록시가 붙인 `X-Forwarded-For`와 `X-Forwarded-Proto`에서 고객의 IP 주소와 https 여부를 읽어요. 믿을 프록시의 주소는 `--forwarded-allow-ips`에 적어요 |
| 새 코드를 배포할 때마다 서버가 종료돼요 | 서버는 SIGTERM을 받으면 처리 중인 요청을 마치고 종료해요. `docker stop`은 10초만 기다리니 요청 하나를 그 안에 끝내야 해요 |
| 같은 서버를 여러 개 실행해요 | 데이터베이스 연결은 서버 수 × 풀 크기만큼 늘어요. 서버끼리 함께 쓸 값은 Redis나 데이터베이스에 저장해요 |

### 장단점 (6, 9, 12, 33쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 요청마다 연결 열기 | 코드가 짧고, 요청이 적을 때는 문제가 없어요 | 동시 요청만큼 연결이 늘어서 100개를 넘으면 실패해요. 요청마다 연결하는 시간도 들어요 |
| 연결 풀만 쓰기 | 연결을 재사용하고, 정한 개수를 넘지 않아요 | 연결 10개를 빌려준 뒤 기다리는 요청이 스레드 40개를 모두 차지하면 교착 상태가 돼서 5초 동안 멈춰요 |
| 연결 풀과 세마포어 | 요청이 몰려도 멈추지 않고 차례로 처리해요 | 데이터베이스를 쓰는 경로마다 세마포어를 빠짐없이 적어야 해요. 세마포어에서 기다리는 시간에는 제한이 없어서, 데이터베이스가 꺼지면 60번째 요청은 30초 뒤에야 500을 받아요 |
| `--workers`로 여러 개 실행하기 | CPU 코어를 여러 개 써서 더 많이 처리해요 | 연결 수가 서버 수만큼 곱해지고, 파이썬 변수에 저장한 값이 서버마다 달라져요 |

### 선택 기준 (24, 31~32, 35쪽)

- 풀 크기는 데이터베이스가 받는 연결 수를 연결하는 프로그램 수로 나눈 값보다 작게 정해요. 연결 100개에서 관리자용 3개를 빼고, 서버 네 개와 작업자 하나로 나누면 19예요. 여유를 두고 10으로 시작한 뒤 부하 테스트로 확인해요.
- `--workers`는 CPU 코어 수까지만 늘려요. 쿠버네티스나 클라우드가 서버 수를 직접 늘려 주는 환경에서는 하나씩 실행하기도 해요.
- `/health`에서는 데이터베이스만 확인해요. 데이터베이스가 꺼지면 상품 조회도 주문도 할 수 없기 때문이에요. Redis나 택배사 서버는 꺼져도 주문을 받을 수 있으니 로그에 경고만 남겨요.
- 서버를 종료할 때 기다려 주는 시간 안에 끝나지 않는 일은 18강의 작업 큐에 넣어요.

## 실습

### 1. 150명으로 부하 테스트하기

2번 터미널에서 부하 테스트 파일을 받아요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/209-fastapi-deploy-ready/load.py
```

1번 터미널에서 `uv run fastapi run`으로 서버를 실행해요. `dev`와 달리 파일을 저장해도 다시 시작하지 않으니, 코드를 고칠 때마다 `Ctrl+C`로 종료하고 다시 실행해요. 공용 와이파이를 쓰고 있다면 뒤에 `--host 127.0.0.1`을 붙여요.

2번에서 50명과 150명으로 나눠 요청을 보내요.

```bash
uv run load.py 50 1500 /products/1
uv run load.py 150 1500 /products/1
docker exec my-pg psql -U postgres -c 'SHOW max_connections'
```

150명일 때는 결과에 `500`과 `ReadError`가 섞여 나오고, 서버 터미널에 `too many clients already`가 보여요. 모두 200이면 고객 수를 300으로 늘려서 다시 실행해요.

### 2. 연결 풀 넣기

`uv add "psycopg[binary,pool]"`을 실행해 연결 풀 패키지를 추가하고, `db.py`를 아래 코드로 바꿔요.

```python
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from settings import settings

PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, product_id AS "productId", qty, status'
USER_COLS = 'id, name, is_admin AS "isAdmin"'
SIZE = 10

pool = ConnectionPool(
    settings.dsn,
    max_size=SIZE,
    timeout=5,
    check=ConnectionPool.check_connection,
    kwargs={"row_factory": dict_row},
    open=False,
)


def open_pool():
    with pool:
        yield


def connect():
    return pool.connection()


def get_conn():
    with connect() as conn:
        yield conn
```

`main.py`는 세 군데를 고쳐요. 첫 줄을 `from fastapi import Depends, FastAPI`로 바꾸고, `import report` 아래에 `from db import open_pool`을 추가하고, `app = FastAPI()`를 `app = FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])`로 바꿔요.

서버를 다시 실행하고 40명과 60명이 한 번씩 요청하게 해요.

```bash
uv run load.py 40 40 /products/1
uv run load.py 60 60 /products/1
```

40명은 모두 성공하지만, 60명일 때는 5초를 기다린 뒤 `500`이 많이 나와요. 서버 터미널에는 `PoolTimeout`이 보여요.

### 3. 세마포어로 동시 요청 제한하기

`db.py` 맨 위에 `import asyncio`를 적고, 한 줄 비운 다음 `from fastapi import Depends`를 추가해요. `pool = ConnectionPool(…)`이 끝나는 줄 바로 아래에는 `turns = asyncio.Semaphore(SIZE)`를, `open_pool` 아래에는 `wait_turn` 함수를 추가해요. `get_conn`은 연결을 얻기 전에 `wait_turn`을 거치게 바꿔요.

```python
async def wait_turn():
    async with turns:
        yield

def get_conn(turn=Depends(wait_turn, scope="function")):
    with connect() as conn:
        yield conn
```

17강에서 고친 상품 목록은 `get_conn`을 쓰지 않고 연결하니 `products.py`에서 두 줄을 따로 고쳐요. `from db import` 줄 끝에 `, wait_turn`을 추가하고, `read_products` 위의 데코레이터를 `@router.get("", dependencies=[Depends(wait_turn, scope="function")])`로 바꿔요.

서버를 다시 실행하고 `uv run load.py 60 60 /products/1`과 `uv run load.py 150 1500 /products/1`을 실행해요. 이번에는 모두 200이에요.

18강의 `worker.py`도 `db.py`의 풀을 써요. FastAPI 앱이 아니라서 풀을 직접 열어야 해요. `import jobs` 아래에 `from db import pool`을 추가하고, 맨 아래의 `while`을 `with pool:` 안에 넣어요.

```python
    try:
        with pool:
            while True:
                work_once()
```

### 4. AsyncClient 하나를 함께 쓰기

`delivery.py`에서 `read_fees`의 `Depends(get_client)`를 `Depends(get_client, scope="lifespan")`로 바꿔요. 3번 터미널에서 `uv run fee_server.py`를 실행하고, 쇼핑몰 서버도 다시 실행한 다음 2번에서 `uv run ask.py 100 /delivery-fees`로 시간을 재요. 가장 늦은 응답이 3초쯤 걸려요. `get_client`를 아래 코드로 바꾸고 서버를 다시 실행해서 재면 1초대로 줄어요.

```python
async def get_client():
    limits = httpx2.Limits(max_connections=300)
    async with httpx2.AsyncClient(
        base_url=settings.fee_url, timeout=2, limits=limits
    ) as client:
        yield client
```

### 5. 로그 남기기

`logs.py`를 새로 만들어요.

```python
import logging
import time
import uuid

from fastapi.responses import JSONResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx2").setLevel(logging.WARNING)
log = logging.getLogger("shop")


async def write_log(request, call_next):
    number = uuid.uuid4().hex[:8]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("%s 처리하지 못했어요", number)
        body = {"detail": f"잠시 뒤에 다시 해 주세요. 문의 번호 {number}"}
        response = JSONResponse(body, status_code=500)
    ms = (time.perf_counter() - start) * 1000
    log.info(
        "%s %s %s %s %s %.0fms",
        number, request.client.host, request.method, request.url.path, response.status_code, ms,
    )
    response.headers["X-Request-ID"] = number
    return response
```

`main.py`의 `from db import open_pool` 아래에 `from logs import write_log`를 추가해요. `app.add_middleware(` 바로 위에는 `app.middleware("http")(write_log)`를 추가하고 한 줄 비워요. `add_middleware`보다 아래에 적으면 500 응답에 CORS 헤더가 붙지 않아요.

`delivery.py`에서는 `from models import Fee` 위에 `from logs import log`를 추가해요. `except` 줄 끝을 `httpx2.HTTPError as error:`로 고치고, 그 아래에 `log.warning("배송비를 못 받았어요 %s %r", path, error)`를 추가해요.

17강의 `cache.py`에도 경고를 남겨요. `from settings` 줄 위에 같은 `import`를 추가해요. 네 군데의 `except redis.RedisError`에는 `as error`를 붙이고, 바로 아래에 `log.warning("Redis에서 오류가 났어요 %s", error)`를 적어요. `pass`는 지워요.

3번의 배송비 서버를 `Ctrl+C`로 종료하고 쇼핑몰 서버를 다시 실행해요. `curl -i localhost:8000/products/1`을 실행하면 응답의 `x-request-id`와 같은 번호가 서버 터미널에도 있어요. `curl localhost:8000/delivery-fees`의 응답은 `[]`이고, 서버에는 WARNING이 세 줄 남아요.

### 6. 데이터베이스를 종료하고 /health 확인하기

`health.py`를 새로 만들어요.

```python
from fastapi import APIRouter, HTTPException
from psycopg import Error
from psycopg_pool import PoolTimeout

from db import pool

router = APIRouter(tags=["상태"])


@router.get("/health")
def check_health():
    try:
        with pool.connection(timeout=2) as conn:
            conn.execute("SELECT 1")
    except (Error, PoolTimeout):
        raise HTTPException(status_code=503, detail="데이터베이스에 닿지 않아요")
    return {"status": "ok"}
```

`main.py`의 `import delivery` 아래에 `import health`를, 마지막 `include_router` 아래에 `app.include_router(health.router)`를 추가하고 서버를 다시 실행해요. 데이터베이스를 종료했다가 다시 실행하면서 응답을 비교해요.

```bash
curl -i localhost:8000/health
docker stop my-pg
curl -i localhost:8000/health
curl localhost:8000/products/1
docker start my-pg
```

`/health`는 200에서 503으로 바뀌고, 상품은 문의 번호가 적힌 500으로 응답해요. 서버 터미널에서 그 번호를 찾아보세요. 데이터베이스를 다시 실행하고 10초쯤 지난 뒤 `/health`에 요청하면 200이 와요.

### 7. 테스트 고치기

`uv run pytest`를 실행하면 46개 중 2개만 통과해요. 테스트마다 서버를 시작하고 종료하는데, 한 번 닫힌 풀은 다시 열 수 없기 때문이에요. 고친 파일 세 개를 받아서 다시 실행해요.

```bash
curl -O "https://axroadmap.com/decks/209-fastapi-deploy-ready/{conftest.py,test_delivery.py,test_health.py}"
uv run pytest
```

`48 passed`가 나오면 돼요.

### 8. 서버 종료하기와 네 개로 실행하기

3번 터미널에서 `uv run fee_server.py 10`을 실행해요. 2번에서 `curl localhost:8000/delivery-fees`를 보내고, 2초 안에 1번에서 `Ctrl+C`를 눌러요. 서버는 `Shutting down`을 출력한 뒤에도 처리 중이던 요청에 응답하고 종료해요.

이번에는 1번에서 `uv run fastapi run --workers 4`로 서버 프로세스 네 개를 실행하고 같은 부하 테스트를 해요.

```bash
uv run load.py 150 1500 /products/1
docker exec my-pg psql -U postgres -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_demo'"
```

서버마다 연결을 10개씩 열어서 모두 40개까지 늘어요.

### 변형: 느린 요청만 경고로 남기기

`logs.py`의 마지막 `log.info`를 고쳐서 1초보다 오래 걸린 요청은 `WARNING`으로 남겨 보세요. `uv run fee_server.py 10`을 실행하고 배송비를 조회하면 확인할 수 있어요. 상품 조회는 그대로 `INFO`여야 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi run` | 배포용으로 서버 실행하기. 파일을 저장해도 다시 시작하지 않아요 |
| `uv run load.py 150 1500 /products/1` | 고객 150명이 모두 합쳐 1,500번 요청하기 |
| `uv add "psycopg[binary,pool]"` | psycopg에 연결 풀 추가하기 |
| `Depends(open_pool, scope="lifespan")` | 서버가 시작할 때 열고 종료할 때 닫기 |
| `asyncio.Semaphore(10)` | 동시에 10개까지만 통과시키기 |
| `app.dependency_overrides[open_pool] = lambda: None` | 테스트에서 실제 풀을 열지 않기 |
| `uv run fastapi run --workers 4` | 서버 프로세스 네 개 실행하기 |
| `uv run fastapi run --forwarded-allow-ips 10.0.0.9` | 10.0.0.9에 있는 프록시가 붙인 헤더만 믿기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `too many clients already` | 요청마다 연결을 새로 열거나, 서버 수 × 풀 크기가 100을 넘어요 | 연결 풀을 쓰거나 풀 크기를 줄여요 |
| `couldn't get a connection after 5.00 sec` | 세마포어를 거치지 않는 경로가 있거나 데이터베이스가 꺼졌어요 | `/health`가 503이면 `docker start my-pg`를 실행하고, 200이면 `wait_turn`이 빠진 곳을 찾아요 |
| `PoolClosed: pool has already been opened/closed` | 닫힌 풀을 다시 열었어요 | `scope="lifespan"`이 있는지 확인해요. 테스트라면 `conftest.py`에서 `open_pool`을 바꿔요 |
| `the pool 'pool-1' is not open yet` | 풀을 여는 코드가 실행되지 않았어요 | `main.py`의 `dependencies`나 `worker.py`의 `with pool:`을 확인해요 |
| 코드를 고쳤는데 결과가 그대로예요 | `fastapi run`은 파일을 저장해도 다시 시작하지 않아요 | `Ctrl+C`로 종료하고 다시 실행해요 |
| `InvalidURL`과 `Program Files/Git` | Git Bash가 `/products/1`을 Windows 경로로 바꿨어요 | `export MSYS_NO_PATHCONV=1`을 실행해요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s209`에 있어요. `demo.py`는 같은 폴더의 `s208`에서 시작해요. `demo.py`가 데이터베이스를 종료했다가 다시 실행하니 수업에 쓰는 컨테이너 말고 새 컨테이너로 실행하세요.

```bash
docker run --name fastapi-lab-209 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55499:5432 -d postgres:18
docker run --name fastapi-redis-209 -p 127.0.0.1:56399:6379 -d redis:8
for db in shop_demo shop_test; do docker exec fastapi-lab-209 createdb -U postgres $db; done
API_PORT=8059 PG_PORT=55499 REDIS_PORT=56399 FEE_PORT=9059 PG_CONTAINER=fastapi-lab-209 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-deploy-ready-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, uvicorn 0.58.0, psycopg 3.3.10, psycopg-pool 3.3.4, httpx2 2.18.1, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 포트를 8000, 5432, 6379, 9000으로, 경로를 `/Users/haneul`로 바꿔 적었어요.
- 부하 테스트 결과는 컴퓨터 성능과 그때 실행 중인 다른 프로그램에 따라 크게 달라져요. 수업에서는 숫자 자체보다 500이 없어졌는지, 고치기 전보다 몇 배 빨라졌는지를 봐요. 세 번 재서 가운데 값을 썼고, 세 번의 값은 `tools/out/res.json`의 `facts.runs`에 있어요. `DEMO=load,workers`를 앞에 붙이면 그 부분만 다시 재요. 14쪽의 막대는 최대 연결 수로 계산해 그린 그림이고, 오른쪽 숫자는 잰 값이에요.
- Linux에서 Ctrl+C, SIGTERM, SIGKILL을 모두 보내 봤어요. Windows에는 SIGTERM과 SIGKILL이 없어서 Ctrl+C로만 확인해요. 데이터베이스를 다시 실행한 직후 요청이 한 건씩 들어오면 끊긴 연결을 차례로 만나요. 처음 두 건은 5초 뒤에 500을 받았고 세 번째부터 정상이었어요. `/health`는 503이 세 번 나온 뒤 200이었어요.
- 근거: 설치된 FastAPI, uvicorn, psycopg-pool, httpx2의 코드와 실행 결과, 공식 저장소에 있는 [docker stop 설명서](https://github.com/docker/cli/blob/master/docs/reference/commandline/container_stop.md)와 [psycopg의 연결 풀 문서](https://github.com/psycopg/psycopg/blob/master/docs/advanced/pool.rst)를 2026년 12월 28일에 확인했어요. ECS가 상태 확인에 실패한 작업을 새것으로 바꾸는 것은 [ECS 서비스 문서](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)와 AWS의 [Implementing health checks](https://builder.aws.com/content/3Ev53O39izHCtWLzp4XU6t8PC1O/implementing-health-checks)에서 2026년 12월 31일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 18강 · 오래 걸리는 일 맡기기](../208-fastapi-job-queue) · [커리큘럼](../README.md) · [다음: FastAPI 20강 · 느린 조회 찾아 고치기 →](../214-fastapi-slow-query)

<!-- /curriculum:nav -->
