# FastAPI 19강 · 배포 준비

> 혼자 쓸 때는 멀쩡하던 쇼핑몰 API에 고객 150명이 한꺼번에 오면 셋 중 하나가 답을 못 받아요. 연결 열 개를 돌려 쓰고 차례를 기다리게 해서 1,500번 모두 답하게 고쳐요. 이어서 요청마다 기록을 남기고, 데이터베이스가 꺼지면 스스로 알리고, 꺼질 때는 하던 요청을 마치게 해요. 오늘 끝나는 코드가 클라우드 과목의 출발점이에요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/209-fastapi-deploy-ready/fastapi-deploy-ready-slides.html) · [PDF 받기](https://axroadmap.com/decks/209-fastapi-deploy-ready/fastapi-deploy-ready-slides.pdf) | [FastAPI 18강 · 오래 걸리는 일 맡기기](../208-fastapi-job-queue) | [FastAPI 20강 · 느린 조회 찾아 고치기](../214-fastapi-slow-query) |

<!-- /curriculum:top -->

## 학습 목표

- 부하 시험으로 서버가 몇 명에서 막히는지 재고, 서버 기록에서 까닭을 찾아요.
- 연결 풀과 번호표(`asyncio.Semaphore`)로 고객이 몰려도 연결 수를 열 개로 지켜요.
- `scope="lifespan"`으로 서버가 켜질 때 한 번 만들어 같이 쓰고, 테스트도 거기에 맞춰요.
- 요청마다 번호와 시간을 남기고, 오류가 나면 고객에게는 번호만, 서버에는 과정을 남겨요.
- `/health`로 일할 수 있는 상태인지 알리고, 200과 503을 구분해요.
- 프록시 뒤, 꺼질 때, 여러 개로 켰을 때 무엇이 달라지는지 말해요.

## 시작하기 전에

- FastAPI 18강 끝의 `~/shop-api`에서 이어 해요. 테스트 46개가 통과하는 상태면 돼요. 15강에서 받은 `ask.py`와 `fee_server.py`도 써요. Mac은 새 창을 열 때마다 `ulimit -n 1024`를 먼저 쳐요. 한꺼번에 여는 연결 수를 늘리는 명령이에요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- 터미널을 세 개 써요. 하나는 쇼핑몰 서버, 하나는 배송비 서버, 하나는 요청을 보내는 곳이에요. Windows는 Git Bash에서 치고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요. 이 줄이 없으면 `/products/1`이 Windows 경로로 바뀌어요.
- 부하 시험은 내 컴퓨터에서 켠 서버에만 해요. 남의 서버에 하면 공격이에요.
- 이 교안의 화면은 코어 네 개짜리 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 숫자는 컴퓨터마다 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 고객 150명이 오자 500이 나가요 | 3~6 | 부하 시험, `fastapi run`, `too many clients`, 연결을 여는 시간 |
| 2 · 연결을 미리 열어 돌려 쓰기 | 7~12 | 연결 풀, 켜질 때 열기, 60명에서 멈추는 까닭, 번호표 |
| 3 · 켜질 때 한 번 만들어 같이 쓰기 | 13~17 | 요청 도구 하나와 자리 수, 테스트에서 풀 빼기 |
| 4 · 서버에 기록 남기기 | 18~22 | `logs.py`, 미들웨어 순서, 배송비 경고, 문의 번호 |
| 5 · 데이터베이스가 꺼진 날 | 23~26 | `/health`, 503을 보는 쪽, 다시 켜진 데이터베이스 |
| 6 · 배포한 곳에서 달라지는 것 | 27~33 | 프록시와 헤더, 하던 일 마치기, `--workers`와 연결 수 |
| 7 · 실제 상황 | 34~37 | 풀 오류 두 가지, 풀 크기, 점검표, 클라우드 과목 |
| 정리 | 38~39 | 막힐 때 보는 표, 달라진 것 |

## 핵심 개념

### 풀만 넣으면 왜 멈추나요? (9~11쪽)

연결 풀은 미리 열어 둔 연결을 모아 둔 통이에요. 요청은 하나를 꺼내 쓰고 되돌려요. 그런데 `def` 함수는 일꾼 스레드 40명이 나눠 맡고, 요청 하나가 일꾼을 두 번 불러요. 연결을 얻을 때 한 번, 상품을 읽을 때 한 번이에요. 고객이 몰리면 일꾼 40명이 모두 연결을 기다리고, 연결을 가진 열 명은 일꾼을 기다려요. 이렇게 서로 기다리며 멈춘 것을 교착 상태라고 해요.

그래서 연결을 얻기 전에 번호표를 받게 해요. `asyncio.Semaphore(10)`은 번호표 열 장이에요. `async def` 안에서 기다리니 일꾼을 붙들지 않아요.

### 서버가 켜질 때 한 번 만들기 (8쪽, 13~17쪽)

`Depends(open_pool, scope="lifespan")`은 `yield` 앞을 켜질 때, 뒤를 꺼질 때 한 번씩 돌려요. 배송비를 묻는 요청 도구도 이렇게 하나만 만들어요. 같이 쓰는 것에는 늘 개수가 있어요. `httpx2`의 처음 값은 연결 100개라, 고객 100명이 세 회사에 물으면 세 번에 나뉘어 3초가 걸려요. `Limits(max_connections=300)`으로 맞춰요.
psycopg의 풀은 한 번 닫으면 다시 열 수 없어요. 테스트는 켜고 끄기를 되풀이하니 `open_pool`을 아무 일도 안 하는 함수로 바꿔 끼워요.

### 기록에는 무엇을 남기나요? (18~22쪽)

시각, 요청 번호, 고객 주소, 무엇을 했는지, 걸린 시간을 남겨요. uvicorn이 원래 남기는 줄에는 시각과 걸린 시간과 번호가 없어서 한 줄을 더해요. 원래 줄은 그대로 둬요. 비밀번호, 토큰, 요청 본문은 적지 않아요.
미들웨어는 나중에 단 것이 바깥이에요. 기록을 `CORSMiddleware`보다 먼저 달아야 500 답에도 허락 표시가 붙어서 화면이 문의 번호를 읽어요.

### 켜져 있는 것과 일할 수 있는 것 (23~26쪽)

데이터베이스가 꺼져도 서버는 켜져 있어요. `/health`가 `SELECT 1`을 보내 보고 200이나 503으로 답하면, 클라우드가 몇 초마다 물어보고 고객을 보낼지 정해요. 풀의 `check`는 데이터베이스가 다시 켜졌을 때 끊긴 연결을 걸러요. 고객이 몰릴 때는 모르고 지나가고, 한 명씩 올 때는 처음 몇 명이 기다리다 실패해요.

### 배포한 곳에서 달라지는 것 (27~33쪽)

| 달라지는 것 | 할 일 |
| --- | --- |
| 앞에 프록시가 있어요 | `X-Forwarded-For`와 `X-Forwarded-Proto`를 읽어요. 믿을 주소만 `--forwarded-allow-ips`에 적어요 |
| 새 코드를 올릴 때마다 꺼져요 | SIGTERM을 받으면 하던 요청을 마치고 꺼져요. 요청 하나는 짧게 끝나야 해요 |
| 서버를 여러 개 켜요 | 연결 수는 서버 수 × 풀 크기예요. 함께 볼 값은 Redis나 데이터베이스에 둬요 |

## 실습

### 1. 고객 150명 보내 보기

부하 시험 파일을 받아요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/209-fastapi-deploy-ready/load.py
```

첫 번째 터미널에서 `uv run fastapi run`으로 서버를 켜요. `dev`와 달리 저장해도 다시 켜지지 않으니, 코드를 고칠 때마다 `Ctrl+C`로 끄고 다시 켜요. 공용 와이파이라면 뒤에 `--host 127.0.0.1`을 붙여요.

다른 터미널에서 50명과 150명을 보내요.

```bash
uv run load.py 50 1500 /products/1
uv run load.py 150 1500 /products/1
docker exec my-pg psql -U postgres -c 'SHOW max_connections'
```

150명이면 `500`과 `ReadError`가 섞이고, 서버 터미널에 `too many clients already`가 보여요. 모두 200이 나오면 고객을 300명으로 늘려요.

### 2. 연결 풀 넣기

```bash
uv add "psycopg[binary,pool]"
```

`db.py`를 이렇게 바꿔요.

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

`main.py`는 세 곳을 고쳐요. 첫 줄은 `from fastapi import Depends, FastAPI`, `import report` 아래에는 `from db import open_pool`, `app = FastAPI()`는 이렇게요.

```python
app = FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])
```

서버를 껐다 켜고 40명과 60명을 한 번씩 보내요.

```bash
uv run load.py 40 40 /products/1
uv run load.py 60 60 /products/1
```

60명은 5초를 기다린 뒤 `500`이 많이 나와요. 서버에는 `PoolTimeout`이 보여요.

### 3. 번호표 세우기

`db.py` 맨 위에 두 줄을 더해요. `import asyncio` 아래는 한 줄 비워요.

```python
import asyncio

from fastapi import Depends
```

`pool = ConnectionPool(…)`이 끝난 바로 아래에 `turns = asyncio.Semaphore(SIZE)`를 적고, `open_pool` 아래에 함수를 더해요.

```python
async def wait_turn():
    async with turns:
        yield
```

`get_conn`은 번호표를 먼저 받아요.

```python
def get_conn(turn=Depends(wait_turn, scope="function")):
    with connect() as conn:
        yield conn
```

17강의 상품 목록은 `get_conn` 없이 연결하니 `products.py`에서 두 줄을 고쳐요. `from db import` 줄 끝에 `, wait_turn`을 붙이고, `read_products` 위의 데코레이터를 바꿔요.

```python
@router.get("", dependencies=[Depends(wait_turn, scope="function")])
```

서버를 다시 켜고 `uv run load.py 60 60 /products/1`과 `uv run load.py 150 1500 /products/1`을 쳐요. 모두 200이에요.

18강의 `worker.py`도 풀을 써요. FastAPI 앱이 아니라서 직접 열어요. `import jobs` 아래에 `from db import pool`을 더하고, 맨 아래의 `while`을 `with pool:` 안에 넣어요.

```python
    try:
        with pool:
            while True:
                work_once()
```

### 4. 요청 도구 같이 쓰기

`delivery.py`의 `read_fees` 첫 줄에 `scope`를 적어요.

```python
async def read_fees(client=Depends(get_client, scope="lifespan")) -> list[Fee]:
```

세 번째 터미널에서 `uv run fee_server.py`를 켜고, 쇼핑몰 서버도 다시 켠 다음 재요.

```bash
uv run ask.py 100 /delivery-fees
```

가장 늦은 답이 3초예요. `get_client`를 이렇게 바꾸고 서버를 다시 켜서 재면 1초대예요.

```python
async def get_client():
    limits = httpx2.Limits(max_connections=300)
    async with httpx2.AsyncClient(
        base_url=settings.fee_url, timeout=2, limits=limits
    ) as client:
        yield client
```

### 5. 기록 남기기

`logs.py`를 만들어요.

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

`main.py`의 `from db import open_pool` 아래에 `from logs import write_log`를 더해요. `app.add_middleware(` 바로 위에는 이 줄을 더하고 한 줄 비워요. 아래에 달면 500 답에 CORS 허락 표시가 안 붙어요.

```python
app.middleware("http")(write_log)
```

`delivery.py`에서는 `from models import Fee` 위에 `from logs import log`를 더하고, `except` 줄을 고쳐 한 줄을 남겨요.

```python
    except httpx2.HTTPError as error:
        log.warning("배송비를 못 받았어요 %s %r", path, error)
        return None
```

17강의 `cache.py`에도 남겨요. `from settings` 줄 위에 같은 `import`를 더하고, 네 곳의 `except redis.RedisError`에 `as error`를 붙인 뒤 바로 아래에 `log.warning("Redis에서 오류가 났어요 %s", error)`를 적어요. `pass`는 지워요.
배송비 서버를 `Ctrl+C`로 끄고, 쇼핑몰 서버를 다시 켠 뒤 요청을 보내요.

```bash
curl -i localhost:8000/products/1
curl localhost:8000/delivery-fees
```

첫 답에는 `x-request-id`가 있고, 서버 터미널에는 같은 번호가 있어요. 둘째 답은 `[]`이고 서버에 WARNING 세 줄이 남아요.

### 6. 데이터베이스가 꺼진 날

`health.py`를 만들어요.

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

`main.py`의 `import delivery` 아래에 `import health`, 마지막 `include_router` 아래에 `app.include_router(health.router)`를 더하고 서버를 다시 켜요.

데이터베이스를 껐다 켜면서 봐요.

```bash
curl -i localhost:8000/health
docker stop my-pg
curl -i localhost:8000/health
curl localhost:8000/products/1
docker start my-pg
```

200이 503으로 바뀌고, 상품은 문의 번호가 적힌 500이에요. 서버 터미널에서 그 번호를 찾아봐요. 다시 켜고 10초쯤 뒤에 `/health`를 부르면 200이에요.

### 7. 테스트 고치기

`uv run pytest`를 먼저 돌려 봐요. 46개 가운데 둘만 통과해요. 테스트마다 서버를 켜고 끄는데, 풀은 한 번 닫히면 다시 열 수 없어서예요. 고친 파일 세 개를 받아요.

```bash
curl -O "https://axroadmap.com/decks/209-fastapi-deploy-ready/{conftest.py,test_delivery.py,test_health.py}"
uv run pytest
```

`48 passed`면 돼요.

### 8. 끄기와 여러 개로 켜기

세 번째 터미널에서 `uv run fee_server.py 10`을 켜요. 다른 터미널에서 `curl localhost:8000/delivery-fees`를 보내고, 바로 쇼핑몰 서버에서 `Ctrl+C`를 눌러요. 2초 안에 눌러야 해요. 서버는 `Shutting down`을 적고도 답을 보낸 다음 꺼져요.

이번에는 `uv run fastapi run --workers 4`로 네 개를 켜고 같은 부하 시험을 해요.

```bash
uv run load.py 150 1500 /products/1
docker exec my-pg psql -U postgres -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'shop_demo'"
```

연결이 40개까지 늘어요. 서버 네 개에 풀 열 개씩이에요.

### 변형: 느린 요청만 눈에 띄게

`logs.py`의 마지막 `log.info`를 고쳐서 1초보다 오래 걸린 요청은 `WARNING`으로 남겨요. `uv run fee_server.py 10`을 켜고 배송비를 물으면 확인할 수 있어요. 상품은 그대로 `INFO`여야 해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run fastapi run` | 고객이 쓸 서버 켜기. 저장해도 다시 켜지지 않아요 |
| `uv run load.py 150 1500 /products/1` | 고객 150명이 모두 1,500번 요청하기 |
| `uv add "psycopg[binary,pool]"` | psycopg에 연결 풀 더하기 |
| `Depends(open_pool, scope="lifespan")` | 켜질 때 한 번 준비하고 꺼질 때 치우기 |
| `asyncio.Semaphore(10)` | 한꺼번에 열 명만 들여보내기 |
| `app.dependency_overrides[open_pool] = lambda: None` | 테스트에서는 진짜 풀을 열지 않기 |
| `uv run fastapi run --workers 4` | 같은 서버를 네 개 켜기 |
| `uv run fastapi run --forwarded-allow-ips 10.0.0.9` | 이 주소의 프록시가 붙인 헤더만 믿기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `too many clients already` | 요청마다 연결을 새로 열거나 서버 수 × 풀 크기가 100을 넘어요 | 풀 쓰기, 풀 크기 줄이기 |
| `couldn't get a connection after 5.00 sec` | 번호표를 빼먹었거나 데이터베이스가 꺼졌어요 | `/health`가 503이면 `docker start my-pg` |
| `PoolClosed: pool has already been opened/closed` | 닫힌 풀을 다시 열었어요 | `scope="lifespan"` 적기. 테스트라면 `conftest.py`에서 `open_pool` 바꾸기 |
| `the pool 'pool-1' is not open yet` | 아무도 풀을 열지 않았어요 | `main.py`의 `dependencies`, `worker.py`의 `with pool:` |
| 고쳤는데 그대로예요 | `fastapi run`은 저장해도 다시 켜지지 않아요 | `Ctrl+C`로 끄고 다시 켜기 |
| `Address already in use` | 앞에서 켠 서버가 아직 있어요 | 그 터미널에서 `Ctrl+C` |
| `InvalidURL`과 `Program Files/Git` | Git Bash가 `/products/1`을 Windows 경로로 바꿨어요 | `export MSYS_NO_PATHCONV=1` |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s209`에 있어요. `demo.py`는 같은 폴더의 `s208`에서 시작해요. 데이터베이스를 껐다 켜니 꼭 따로 만든 컨테이너를 써요.

```bash
docker run --name fastapi-lab-209 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55499:5432 -d postgres:18
docker run --name fastapi-redis-209 -p 127.0.0.1:56399:6379 -d redis:8
for db in shop_demo shop_test; do docker exec fastapi-lab-209 createdb -U postgres $db; done
API_PORT=8059 PG_PORT=55499 REDIS_PORT=56399 FEE_PORT=9059 PG_CONTAINER=fastapi-lab-209 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-deploy-ready-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, uvicorn 0.58.0, psycopg 3.3.10, psycopg-pool 3.3.4, httpx2 2.18.1, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 8000, 5432, 6379, 9000과 `/Users/haneul`로 바꿔 적었어요.
- 부하 시험의 숫자는 컴퓨터와 그때 도는 다른 프로그램에 따라 크게 달라요. 수업에서는 숫자보다 500이 없어졌는지, 앞뒤가 몇 배인지를 봐요. 세 번 돌려 가운데 값을 썼고, 전체 값은 `tools/out/res.json`의 `facts.runs`에 있어요. `DEMO=load,workers`를 앞에 붙이면 그 부분만 다시 재요. 14쪽의 막대는 자리 수로 계산한 설명 그림이에요. 오른쪽 숫자는 잰 값이에요.
- Ctrl+C, SIGTERM, SIGKILL을 모두 보내 봤어요. Windows에는 뒤의 두 신호가 없어서 Ctrl+C로만 확인해요. 데이터베이스를 다시 켠 직후 고객이 한 명씩 오면 끊긴 연결을 차례로 만나요. 재 보니 처음 두 명은 5초 뒤 500을 받고 세 번째부터 돌아왔어요. `/health`는 503이 세 번 나온 뒤 200이었어요.
- 근거: 설치된 FastAPI, uvicorn, psycopg-pool, httpx2의 코드와 실행 결과, 공식 저장소에 있는 [docker stop 설명서](https://github.com/docker/cli/blob/master/docs/reference/commandline/container_stop.md)와 [psycopg의 연결 풀 문서](https://github.com/psycopg/psycopg/blob/master/docs/advanced/pool.rst)를 2026년 12월 28일에 봤어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 18강 · 오래 걸리는 일 맡기기](../208-fastapi-job-queue) · [커리큘럼](../README.md) · [다음: FastAPI 20강 · 느린 조회 찾아 고치기 →](../214-fastapi-slow-query)

<!-- /curriculum:nav -->
