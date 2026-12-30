# FastAPI 17강 · Redis로 캐시와 요청 제한

> 상품은 하루에 한두 번 바뀌는데 고객이 상품 목록을 열 때마다 데이터베이스에 새로 접속해요. 답을 Redis에 60초만 담아 두면 100번이 1번이 돼요. 대신 가격을 고쳤는데 옛 가격이 다시 담기는 문제가 생겨요. 크게 만들어 놓고 고쳐요. 로그인은 1분에 다섯 번까지만 받고, 서버를 두 개 켜면 갈라지는 문의 대화방도 Redis로 다시 이어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/207-fastapi-redis/fastapi-redis-slides.html) · [PDF 받기](https://axroadmap.com/decks/207-fastapi-redis/fastapi-redis-slides.pdf) | [FastAPI 16강 · 실시간으로 주고받기](../206-fastapi-realtime) | [FastAPI 18강 · 오래 걸리는 일 맡기기](../208-fastapi-job-queue) |

<!-- /curriculum:top -->

## 학습 목표

- Redis를 컨테이너로 켜고 `redis-cli`로 값을 적고, 읽고, 수명을 정해요.
- 상품 목록을 60초 담아 두고, 데이터베이스 접속이 몇 번으로 줄었는지 세요.
- 저장이 끝난 다음에 캐시를 지우고, 너무 일찍 지우면 왜 옛 가격이 남는지 말해요.
- 같은 이름의 로그인을 1분에 다섯 번으로 막고, 이 방법이 못 막는 것도 말해요.
- Redis가 꺼졌을 때 기능마다 어떻게 할지 정해요.
- 서버 두 개에 나뉜 대화방을 pub/sub로 이어요.

## 시작하기 전에

- FastAPI 16강 끝의 `~/shop-api`에서 이어 해요. 테스트 36개가 통과하는 상태면 돼요.
- `my-pg` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg`를 쳐요.
- [13강](../191-fastapi-auth)에서 만든 `haneul`과 관리자 `boss`로 로그인해요. 비밀번호는 둘 다 `shop-pass-1`이에요.
- [8강](../136-fastapi-postgres)의 `with`와 `yield`, [15강](../205-fastapi-concurrency)의 `async`와 `await`를 써요.
- Windows는 Git Bash에서 쳐요. 이 교안의 화면은 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 같은 답을 매번 물어봐요 | 3~5 | 상품 목록 100번에 접속 100번, 담아 둘 만한 답, 파이썬 변수의 한계 |
| 2 · Redis와 인사하기 | 6~11 | 컨테이너, `set`과 `get`, 수명, `incr`, 파이썬에서 부르기, JSON |
| 3 · 상품을 60초 담아 두기 | 12~16 | 순서, `cache.py`, `read_products`, 접속 1번, 남겨 두면 안 되는 `Depends` |
| 4 · 고친 가격이 안 보여요 | 17~21 | 옛 가격, 너무 일찍 지우기, 의존성이 끝나는 순서, 남는 틈 |
| 5 · 로그인 횟수 세기 | 22~26 | 끝없는 시도, `count_up`, 429와 `Retry-After`, 못 막는 것 |
| 6 · Redis가 꺼졌을 때와 흔한 실수 | 27~31 | 500을 막는 `except`, 7초에서 8초 기다림, 옛 모양의 목록, 담으면 안 되는 것 |
| 7 · 서버가 두 개일 때 | 32~38 | 갈라진 대화방, pub/sub, `create_task`, 테스트, 남은 일 |
| 정리 | 39~40 | 막힐 때 보는 표, 오늘 쓴 명령 |

## 핵심 개념

### 캐시에는 무엇을 담나요? (4쪽, 31쪽)

모두에게 같은 답이고, 잠깐 옛 답이어도 되고, 자주 묻는 것이요. 상품 목록은 셋 다 맞아요. 내 주문 목록은 사람마다 달라서 담지 않아요. 이름 하나에 담으면 먼저 연 고객의 주문이 다른 고객에게 보여요. 주문을 받는 순간의 가격과 재고도 데이터베이스에서 읽어요.
진짜 값은 늘 데이터베이스에 있어요. Redis에는 사라져도 다시 만들 수 있는 것만 두고, 언제나 수명을 정해요.

### 왜 저장한 다음에 지우나요? (17~21쪽)

데이터베이스는 저장(commit)되지 않은 값을 다른 접속에 보여 주지 않아요. 저장하기 전에 캐시를 지우면, 그 사이에 온 고객이 옛 가격을 읽어서 다시 담아요.
FastAPI에서 `yield`가 있는 의존성은 나중에 시작한 것부터 끝나요. `clear_products`를 맨 앞에 적으면 가장 먼저 시작해서, 저장하는 `get_conn`보다 늦게 끝나요. 두 의존성의 순서를 바꾸면 문제가 되살아나요.
아주 좁은 틈은 남아요. 저장 직전에 옛 가격을 읽은 고객이 지운 다음에야 담는 경우예요. 그때도 60초 뒤에는 사라져요.

### 로그인 제한은 무엇을 못 막나요? (26쪽)

이름마다 세니, 이름을 바꿔 가며 한두 번씩 넣는 시도는 못 막아요. 이름을 아는 사람이 일부러 틀리면 진짜 주인도 1분 동안 못 들어와요. 완전히 막는 방법이 아니라 많이 느리게 만드는 방법이에요.

### Redis가 꺼지면 어떻게 하나요? (27~29쪽)

상품 목록은 데이터베이스에서 읽고, 로그인은 횟수 제한 없이 받아요. 문의 대화방은 말을 전할 길이 없어서 열리지 않아요.
`redis.Redis(host=…)`로 연결하면 실패했을 때 10번 더 시도하느라 상품 목록 하나에 7초에서 8초가 걸렸어요. 우리가 쓰는 `from_url`은 redis 8.2.1에서 다시 시도하지 않지만, 어느 판에서나 같도록 `retry=None`을 적어요.

### pub/sub와 create_task는 무엇인가요? (33~35쪽)

`subscribe`는 이름 하나를 듣는 일이고 `publish`는 그 이름으로 말하는 일이에요. 말은 그 순간 듣는 모두에게 가고 어디에도 남지 않아요. `asyncio.create_task`는 일을 시작만 해 두고 다음 줄로 가요. Redis를 듣는 일은 끝나지 않으니 이렇게 옆에서 돌리고, 고객이 나가면 `cancel()`로 멈춰요.

## 실습

### 1. 몇 번 접속하는지 세어 보기

연습용 파일 세 개를 받아요. 첫 번째 터미널에는 `uv run fastapi dev`로 서버를 켜 둬요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/207-fastapi-redis/{count.py,race.py,two_rooms.py}"
uv run count.py 100
```

`데이터베이스 접속 100번`이 나와요. 이 숫자를 줄여요.

### 2. Redis 켜고 말 걸기

```bash
docker run --name my-redis -p 6379:6379 -d redis:8
docker exec -it my-redis redis-cli
```

이 Redis에는 비밀번호가 없어요. 쇼핑몰 와이파이처럼 남과 함께 쓰는 곳이라면 `-p 127.0.0.1:6379:6379`로 켜요. 컴퓨터를 껐다 켰으면 `docker start my-redis`를 쳐요.

`127.0.0.1:6379>`가 보이면 한 줄씩 쳐요. 5초 뒤에 `(nil)`이 되는지 봐요.

```text
set note 4500 ex 5
ttl note
get note
incr visits
exit
```

`uv add redis`로 파이썬 패키지도 넣어요.

### 3. 상품을 60초 담아 두기

`settings.py`의 `fee_url` 아래에 한 줄을 더해요. `.env.example`에도 `REDIS_URL=redis://localhost:6379/0`을 적어 둬요. `.env`에는 안 적어도 돼요.

```python
    redis_url: str = "redis://localhost:6379/0"
```

`cache.py`를 만들어요.

```python
import json

import redis

from settings import settings

store = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def load(key):
    saved = store.get(key)
    return None if saved is None else json.loads(saved)


def save(key, value, seconds):
    store.set(key, json.dumps(value), ex=seconds)


def forget(key):
    store.delete(key)
```

`products.py`를 고쳐요. `from auth import get_admin` 아래에 `from cache import load, save`를 더하고, 그 아래 줄은 `from db import PRODUCT_COLS, connect, get_conn`으로 바꿔요. `read_products`는 이렇게 바꿔요.

```python
@router.get("")
def read_products(maxPrice: int | None = None) -> list[Product]:
    if maxPrice is not None:
        sql = f"SELECT {PRODUCT_COLS} FROM products WHERE price <= %s ORDER BY id"
        with connect() as conn:
            return conn.execute(sql, (maxPrice,)).fetchall()
    products = load("products")
    if products is None:
        with connect() as conn:
            products = conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()
        save("products", products, 60)
    return products
```

상품 목록을 한 번 열고 Redis를 들여다본 다음, 다시 세요.

```bash
curl localhost:8000/products
docker exec my-redis redis-cli ttl products
uv run count.py 100
```

앞의 `curl`이 담아 둔 목록이 아직 살아 있어서 `접속 0번`이에요. 60초가 지난 다음에 세면 1번이에요.

### 4. 너무 일찍 지워 보고 고치기

관리자 토큰이 필요해요. `BOSS=` 뒤에 응답의 `access_token` 글자를 붙여요. 토큰은 30분 동안 써요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl localhost:8000/products
curl -X PUT localhost:8000/products/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"name": "스프링노트", "price": 4900}'
curl localhost:8000/products
```

마지막 답이 아직 4,500원이에요. 먼저 틀린 자리에서 지워 봐요. import를 `from cache import forget, load, save`로 바꾸고, `replace_product`의 `product = conn.execute(sql, values).fetchone()` 아래에 `forget("products")`를 넣어요.

저장이 늦는 날을 흉내 내려고 `db.py` 맨 위에 `import time`을 적고, `get_conn`의 `yield conn` 아래에 `time.sleep(1)`을 `yield`와 같은 들여쓰기로 넣어요.

```bash
export TOKEN=$BOSS
uv run race.py 5
```

`옛 가격이 남은 횟수  5번`이에요. 이제 `replace_product`에서 `forget("products")`를 지우고, `router = …` 줄 아래에 이것을 넣어요.

```python
def clear_products():
    yield
    forget("products")


change = [Depends(clear_products, scope="function"), Depends(get_admin)]
```

`@router.post`, `@router.put`, `@router.delete`의 `dependencies=[Depends(get_admin)]`를 모두 `dependencies=change`로 바꿔요. `uv run race.py 5`를 다시 돌리면 0번이에요. `change`의 두 항목을 바꿔 적으면 다시 5번이 되는 것도 봐요.

확인했으면 `change`의 순서를 되돌리고, `db.py`에서 `import time`과 `time.sleep(1)`을 지워요.

### 5. 로그인 횟수 막기

`cache.py` 맨 아래에 더해요.

```python
def count_up(key, seconds):
    try:
        with store.pipeline() as pipe:
            pipe.incr(key)
            pipe.expire(key, seconds, nx=True)
            return pipe.execute()[0]
    except redis.RedisError:
        return 0
```

`auth.py`의 `from db import` 줄 위에 `from cache import count_up, forget`을 더해요. `login` 함수의 첫 줄에 이것을 넣고, 마지막 `return` 바로 위에 `    forget(tries)`를 적어요.

```python
    tries = f"login:{form.username}"
    if count_up(tries, 60) > 5:
        raise HTTPException(
            status_code=429,
            detail="잠시 뒤에 다시 로그인해 주세요",
            headers={"Retry-After": "60"},
        )
```

틀린 비밀번호를 일곱 번 보내요. `401`이 다섯 번, `429`가 두 번이에요.

```bash
for n in $(seq 7); do curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8000/token -d "username=haneul" -d "password=wrong"; done
docker exec my-redis redis-cli get login:haneul
curl -i -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
```

맞는 비밀번호도 `429`예요. 1분 뒤에는 들어가져요.

### 6. Redis가 꺼져도 답하기

`docker stop my-redis`로 끄고 `curl -i localhost:8000/products`를 쳐요. 상품 목록이 `500`이에요. 로그인도 횟수를 세는 줄은 지나가는데 `forget`에서 멈춰 `500`이에요. `cache.py`의 `store`와 `load`를 바꿔요.

```python
store = redis.Redis.from_url(
    settings.redis_url, decode_responses=True, socket_timeout=1, retry=None
)


def load(key):
    try:
        saved = store.get(key)
    except redis.RedisError:
        return None
    return None if saved is None else json.loads(saved)
```

`save`와 `forget`의 한 줄도 `try:` 안에 넣고, `except redis.RedisError:` 아래에는 `pass`만 적어요.

상품 목록을 다시 열면 `200`이에요. 확인했으면 `docker start my-redis`로 켜요.

### 7. 두 서버의 대화방 잇기

세 번째 터미널에서 서버를 하나 더 켜요.

```bash
cd ~/shop-api
uv run fastapi dev --port 8001
```

두 번째 터미널에서 고객 토큰도 받아 돌려요. 관리자는 아무 말도 듣지 못해요.

```bash
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
CUSTOMER=복사한_토큰
uv run two_rooms.py $CUSTOMER $BOSS
```

`chat.py`를 고쳐요. 맨 위부터 `router`까지를 아래처럼 바꾸고 `rooms`를 지워요. `find_user`는 그대로 두고, `send_all` 자리에 `pass_on`을 적어요.

```python
import asyncio
import json

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError

from auth import get_user
from db import connect
from settings import settings

router = APIRouter(prefix="/chat", tags=["문의"])


async def pass_on(channel, socket):
    try:
        async for message in channel.listen():
            if message["type"] == "message":
                await socket.send_text(message["data"])
    except RedisError:
        await socket.close(1011, "잠시 뒤에 다시 들어와 주세요")
```

`talk` 함수의 안쪽은 이렇게 바꿔요.

```python
    await socket.accept()
    try:
        user = await asyncio.to_thread(find_user, await socket.receive_text())
    except HTTPException as error:
        await socket.close(1008, error.detail)
        return
    except WebSocketDisconnect:
        return
    if not user["isAdmin"] and user["id"] != customer_id:
        await socket.close(1008, "내 대화방이 아니에요")
        return
    room = f"chat:{customer_id}"
    async with Redis.from_url(settings.redis_url, decode_responses=True) as store:
        async with store.pubsub() as channel:
            await channel.subscribe(room)
            hearing = asyncio.create_task(pass_on(channel, socket))
            try:
                while True:
                    text = await socket.receive_text()
                    message = {"name": user["name"], "text": text}
                    await store.publish(room, json.dumps(message, ensure_ascii=False))
            except WebSocketDisconnect:
                pass
            finally:
                hearing.cancel()
```

같은 `two_rooms.py` 명령을 다시 돌리면 이번에는 둘 다 들어요.

### 8. 테스트하기

`conftest.py`는 새 파일로 덮어써요.

```bash
curl -O "https://axroadmap.com/decks/207-fastapi-redis/{conftest.py,test_cache.py}"
uv run pytest
```

`41 passed`가 나와요. 테스트는 Redis의 1번 칸을 써서 앱이 쓰는 0번 칸을 건드리지 않아요.

### 변형: 배송비 30초 담아 두기
`clear_products`에서 `forget("products")`를 지우면 어떤 테스트가 실패할지 먼저 적고 `uv run pytest`를 돌려요. `test_change_clears_cache` 하나가 실패해요. 되돌려요.
더 해 보려면 `GET /delivery-fees`를 30초 담아요. 세 곳이 모두 답했을 때만 담고, `async def` 안이니 `await asyncio.to_thread(load, "fees")`처럼 불러요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker exec -it my-redis redis-cli` | Redis에 직접 말 걸기 |
| `set products … ex 60` | 60초 뒤에 지워지게 적기 |
| `ttl products` | 남은 수명 보기. -2는 없음, -1은 수명 없음 |
| `incr login:haneul` | 1 늘리고 늘어난 값 받기 |
| `subscribe chat:1` / `publish chat:1 hello` | 이름 하나를 듣기, 그 이름으로 말하기 |
| `uv run race.py 5` | 가격을 5번 바꾸며 옛 가격이 남는지 세기 |
| `uv run fastapi dev --port 8001` | 두 번째 서버 켜기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `redis.exceptions.ConnectionError`, `The container name "/my-redis" is already in use` | Redis가 꺼져 있거나, 이미 만든 컨테이너가 있어요 | `docker start my-redis` |
| `redis_url`과 `Extra inputs are not permitted` | `.env`에 적었는데 `settings.py`에 칸이 없어요 | `settings.py`부터 고치기 |
| 바꾼 가격이 안 보여요 | 안 지웠거나 저장보다 먼저 지웠어요 | `clear_products`를 맨 앞에 적기 |
| 담았는데 접속이 100번이에요 | `Depends(get_conn)`이 남아 있어요 | 함수 안에서 `with connect() as conn:` |
| `DataError: Invalid input of type: 'list'` | 목록을 그대로 넣었어요 | `json.dumps(products)` |
| `race.py`가 `HTTP Error 401`, `two_rooms.py`가 `1008`이에요 | 토큰이 비었거나 30분이 지났어요 | 다시 로그인해 `BOSS`와 `CUSTOMER`를 받고 `export TOKEN=$BOSS` |
| 로그인과 주문이 1초씩 느려졌어요 | `db.py`에 `time.sleep(1)`이 남아 있어요 | 확인한 뒤 지우기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s207`에 있어요. `demo.py`는 같은 폴더의 `s206`에서 시작해요. Redis를 비우고 껐다 켜니 연습용 컨테이너를 따로 써요.

```bash
docker run --name fastapi-lab-207 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55497:5432 -d postgres:18
docker run --name fastapi-redis-207 -p 127.0.0.1:56397:6379 -d redis:8
for db in shop_demo shop_test; do docker exec fastapi-lab-207 createdb -U postgres $db; done
API_PORT=8057 API2_PORT=8157 PG_PORT=55497 REDIS_PORT=56397 PG_CONTAINER=fastapi-lab-207 REDIS_CONTAINER=fastapi-redis-207 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-redis-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, redis(파이썬) 8.2.1, Redis 8.12.2, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 8000, 8001, 5432, 6379와 `my-pg`, `my-redis`로 바꿔 적었어요. 시간은 세 번 재서 가운데 값을 썼어요. 29쪽의 다시 시도하는 시간은 쉬는 시간이 매번 달라서 다섯 번 재고 모두 그렸어요. 전체 값은 `tools/out/res.json`의 `facts`에 있어요. 18쪽과 21쪽은 `db.py`에서 저장을 1초 늦추고 돌렸어요. 늦추지 않으면 600번에 0번이거나 1번이었어요. 4쪽과 34쪽의 그림은 설명용이에요. 근거: [FastAPI의 yield 의존성](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), Redis의 [EXPIRE](https://redis.io/docs/latest/commands/expire/)와 [Pub/Sub](https://redis.io/docs/latest/develop/pubsub/), 파이썬의 [create_task](https://docs.python.org/3/library/asyncio-task.html)를 공식 GitHub 저장소의 원문으로 2026년 12월 28일에 확인했어요. 서로 기대지 않는 두 의존성이 끝나는 순서는 문서에 따로 적혀 있지 않아서 직접 찍어 봤어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 16강 · 실시간으로 주고받기](../206-fastapi-realtime) · [커리큘럼](../README.md) · [다음: FastAPI 18강 · 오래 걸리는 일 맡기기 →](../208-fastapi-job-queue)

<!-- /curriculum:nav -->
