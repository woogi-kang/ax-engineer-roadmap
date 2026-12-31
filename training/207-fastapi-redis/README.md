# FastAPI 17강 · Redis로 캐시와 요청 제한

> 상품 목록을 Redis에 60초 동안 저장해서 데이터베이스 접속 100번을 1번으로 줄여요. 가격을 바꾼 뒤 옛 가격이 캐시에 다시 저장되는 문제를 일부러 만들어 보고, 커밋한 다음에 캐시를 지우도록 고쳐요. 로그인 시도는 1분에 다섯 번으로 제한하고, 서버 두 개에 나뉜 문의 대화방도 Redis로 연결해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/207-fastapi-redis/fastapi-redis-slides.html) · [PDF 받기](https://axroadmap.com/decks/207-fastapi-redis/fastapi-redis-slides.pdf) | [FastAPI 16강 · 실시간으로 주고받기](../206-fastapi-realtime) | [FastAPI 18강 · 오래 걸리는 일 맡기기](../208-fastapi-job-queue) |

<!-- /curriculum:top -->

## 학습 목표

- Redis를 컨테이너로 실행하고, `redis-cli`로 값을 저장하고 읽고 만료 시간을 정해요.
- 상품 목록을 60초 동안 저장하고, 데이터베이스 접속이 몇 번으로 줄었는지 세어 확인해요.
- 커밋한 다음에 캐시를 지우고, 커밋하기 전에 지우면 옛 가격이 남는 이유를 설명해요.
- 같은 아이디의 로그인 시도를 1분에 다섯 번으로 제한하고, 이 제한으로 막지 못하는 시도를 구분해요.
- Redis가 꺼졌을 때 기능마다 어떻게 응답할지 정해요.
- 서버 두 개에 나뉜 대화방을 pub/sub로 연결해요.

## 시작하기 전에

- FastAPI 16강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행해 테스트 36개가 통과하는지 확인하세요.
- `my-pg` 컨테이너가 실행 중이어야 해요. 꺼져 있으면 `docker start my-pg`로 켜요.
- [13강](../191-fastapi-auth)에서 만든 고객 `haneul`과 관리자 `boss`로 로그인해요. 비밀번호는 둘 다 `shop-pass-1`이에요.
- [8강](../136-fastapi-postgres)의 `with`와 `yield`, [15강](../205-fastapi-concurrency)의 `async`와 `await`를 다시 써요.
- Windows에서는 Git Bash를 써요. 화면은 Linux에서 실행한 결과이고, Mac과 Windows에서는 실행해 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 캐시가 필요한 이유 | 3~5 | 조회 100번에 접속 100번, 캐시에 알맞은 데이터, 파이썬 변수에 저장할 때의 문제 |
| 2 · Redis 명령어 익히기 | 6~11 | 컨테이너, `set`과 `get`, 만료 시간, `incr`, 파이썬에서 호출하기, JSON |
| 3 · 상품 목록 60초 저장하기 | 12~16 | cache-aside, `cache.py`, `read_products`, 접속 1번, 지워야 하는 `Depends` |
| 4 · 가격을 바꾼 뒤 캐시 지우기 | 17~21 | 옛 가격, 커밋 전에 지울 때의 문제, 의존성이 끝나는 순서, 60초 만료 |
| 5 · 로그인 시도 제한하기 | 22~26 | 제한 없는 로그인, `count_up`, 429와 `Retry-After`, 막지 못하는 시도 |
| 6 · Redis 장애와 자주 하는 실수 | 27~31 | 500을 막는 `except`, 7초에서 8초 걸린 응답, 옛 모델의 목록, 저장하면 안 되는 데이터 |
| 7 · 서버 두 개를 실행할 때 | 32~38 | 나뉜 대화방, pub/sub, `create_task`, 테스트, 남은 일 |
| 정리 | 39~40 | 오류 해결 표, Redis를 쓴 기능 네 가지 |

## 핵심 개념

### 실무 상황 (3쪽, 22쪽)

관리자가 상품을 고치는 일은 하루에 한두 번인데 고객은 온종일 상품 목록을 조회해요. 조회 요청을 100번 보내 보니 응답은 모두 같은데 데이터베이스에도 100번 접속했어요. PostgreSQL은 기본 설정에서 동시에 100개까지만 접속을 받아요. 할인 행사로 조회가 몰리면 주문을 저장할 접속까지 모자랄 수 있어요.

로그인 API에는 횟수 제한이 없어요. 틀린 비밀번호를 10번 보내도 401이 10번 돌아올 뿐이라, 프로그램으로 비밀번호를 밤새 넣어 보는 사람을 막지 못해요.

### 배우는 내용 (6쪽, 12쪽)

캐시는 자주 읽는 데이터를 잠깐 저장해 둔 사본이에요. 이 강의에서는 키와 값을 메모리에 저장하는 서버인 Redis를 캐시로 써요. 상품 목록 요청이 오면 Redis를 먼저 조회하고, 없을 때만 데이터베이스에서 읽어요. 이 방식을 cache-aside라고 해요.

```mermaid
flowchart TB
    A["GET /products"] --> B["Redis에서<br/>products 조회"]:::hot
    B -->|"있으면"| C["저장한 목록으로<br/>바로 응답"]
    B -->|"없으면"| D[("PostgreSQL에서<br/>SELECT")]
    D --> E["Redis에 60초 동안<br/>저장하고 응답"]
```

원본은 PostgreSQL에 두고 Redis에는 사라져도 다시 만들 수 있는 값만 저장해요. 로그인 횟수는 값을 1씩 늘리는 `incr` 명령으로 세요. 대화방 메시지는 같은 채널을 구독하는 서버 모두에게 보내는 pub/sub 기능으로 전달해요.

### 필요한 이유 (5쪽, 15~16쪽)

| 상품 목록 100번 조회 | 걸린 시간 | 데이터베이스 접속 |
| --- | --- | --- |
| 캐시 없음 | 1.23초 | 100번 |
| Redis에 60초 저장 | 0.29초 | 1번 |
| Redis에 저장하고 `Depends(get_conn)`을 남겨 둠 | 1.17초 | 100번 |

상품이 네 개뿐이라 요청 하나의 차이는 100분의 1초쯤이에요. 시간보다 접속 횟수가 줄어든 효과가 커요. 조회가 열 배로 늘어도 접속은 60초에 한 번쯤이에요. 마지막 줄에서 접속이 줄지 않은 것은 `Depends`로 적은 의존성이 경로 함수보다 먼저 실행되기 때문이에요. 목록이 캐시에 있어도 데이터베이스에 먼저 접속해요.

파이썬 변수에 저장하면 서버마다 응답이 달라져요. 8000번 서버에서 가격을 4,900원으로 바꾸고 변수를 비웠는데, 8001번 서버는 자기 변수에 남은 4,500원을 응답했어요. Redis는 API 서버와 따로 실행되는 서버라서, API 서버가 몇 개든 같은 값을 읽어요.

### 캐시에 저장할 데이터 고르기 (4쪽, 30~31쪽)

누가 조회해도 응답이 같고, 조금 전 값이어도 괜찮고, 자주 조회하는 데이터를 캐시에 저장해요. 상품 목록은 세 조건에 모두 맞아요. 내 주문 목록은 회원마다 달라서 `orders`라는 키 하나에 저장하면 먼저 조회한 고객의 주문이 다른 고객에게 보여요. 주문을 받을 때의 가격과 재고는 옛 값을 쓰면 금액이 틀리므로 데이터베이스에서 읽어요.

캐시에 저장하는 값에는 항상 만료 시간을 정해요. 캐시를 지우는 코드가 빠져도 그 시간이 지나면 옛 값이 없어져요. 모델에 필드를 추가해 배포할 때는 키도 `products:2`처럼 바꿔요. 캐시에 남은 옛 목록에는 새 필드가 없어서, 키를 그대로 두면 만료될 때까지 500이 나요.

### 커밋한 다음에 캐시 지우기 (17~21쪽)

가격을 바꾸면 캐시의 옛 목록을 지워야 해요. 그런데 데이터베이스는 커밋하지 않은 값을 다른 접속에 보여 주지 않아요. `UPDATE` 바로 다음 줄에서 캐시를 지우면, 커밋하기 전에 들어온 조회가 옛 가격을 읽어 캐시에 다시 저장해요. 커밋을 1초 늦추고 가격을 다섯 번 바꾸니 다섯 번 모두 옛 가격이 남았어요.

`yield`가 있는 의존성은 나중에 시작한 것부터 끝나요. 캐시를 지우는 `clear_products`를 맨 앞에 적으면 가장 먼저 시작해서, 커밋하는 `get_conn`보다 나중에 끝나요. 캐시를 지우는 위치를 옮기고 같은 실험을 다시 하니 옛 가격이 한 번도 남지 않았어요. 다만 커밋 직전에 옛 가격을 읽은 요청이, 캐시가 지워진 다음에 그 값을 저장하면 옛 가격이 남을 수 있어요. 드문 경우이고, 이때도 60초가 지나면 만료돼요.

### 로그인 시도 제한하기 (22~26쪽)

`login:haneul`처럼 아이디마다 키를 만들어 시도할 때마다 1씩 늘려요. 만료 시간은 첫 시도에서 60초로 정해요. 횟수가 다섯 번을 넘으면 비밀번호를 확인하지 않고 429(Too Many Requests)를 보내고, 로그인에 성공하면 키를 지워요. 한 아이디에 비밀번호를 계속 넣는 시도는 많아야 하루에 7,200번으로 줄어요. 하지만 아이디를 바꿔 가며 한두 번씩 넣는 시도는 막지 못해요. 다른 사람의 아이디로 일부러 여러 번 틀리면 그 아이디의 주인까지 1분 동안 로그인하지 못하는 문제도 있어요.

### Redis가 꺼졌을 때 응답하기 (27~29쪽)

상품 목록은 데이터베이스에서 읽어 응답하고, 로그인은 횟수를 셀 수 없으니 제한 없이 받아요. 문의 대화방은 메시지를 전달할 다른 방법이 없어서 연결을 끊어요. `redis.Redis(host=…)`로 연결하면 실패했을 때 10번 다시 시도하는 것이 기본값이라, 상품 목록을 한 번 조회하는 데 7초에서 8초가 걸렸어요. 우리가 쓰는 `from_url`은 redis 8.2.1에서 다시 시도하지 않지만, 버전이 바뀌어도 똑같이 동작하도록 `retry=None`을 적어요.

### 서버 두 개의 대화방 연결하기 (32~36쪽)

16강의 `rooms`는 파이썬 딕셔너리라서 서버마다 따로 있어요. 고객이 8000번, 관리자(고객센터 상담원)가 8001번 서버에 접속하면 같은 대화방인데도 메시지가 전달되지 않아요. 그래서 서버마다 대화방 이름의 채널을 구독(`subscribe`)하고, 고객의 메시지를 받은 서버가 그 채널로 발행(`publish`)해요. 구독 중인 모든 서버가 메시지를 받아 자기에게 연결된 소켓으로 보내요. 발행한 메시지는 저장되지 않아서 나중에 구독하면 받지 못해요.

채널에 메시지가 오기를 기다리는 `pass_on` 함수는 스스로 끝나지 않아요. `await`로 호출하면 다음 줄로 넘어가지 못해 고객의 메시지를 받을 수 없으므로 `asyncio.create_task`로 시작해요. `create_task`는 작업을 이벤트 루프에 등록만 하고, 끝나기를 기다리지 않고 다음 줄을 실행해요. 고객이 연결을 끊으면 `cancel()`로 작업을 취소해요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 캐시 없이 조회 | 항상 지금 값을 응답해요 | 조회 수만큼 데이터베이스 접속이 늘어요 |
| 파이썬 변수에 저장 | 서버를 더 실행하지 않아도 돼요 | 서버마다 값이 달라지고, 다시 시작하면 사라져요 |
| Redis에 저장 | 여러 서버가 같은 값을 읽고, 만료된 값은 Redis가 지워요 | Redis를 따로 운영해야 하고, 옛 값을 지우는 코드와 Redis가 꺼졌을 때의 처리가 필요해요 |

### 선택 기준

- 상품 목록, 공지, 고객센터 운영 시간처럼 모두에게 같고 자주 조회하는 데이터는 Redis에 저장해요. 로그인 횟수처럼 여러 서버가 함께 세는 값도 Redis에 둬요.
- 내 주문 목록, 주문 금액, 재고처럼 사람마다 다르거나 늦으면 안 되는 데이터는 데이터베이스에서 읽어요.
- 조회가 적고 데이터베이스에서 이미 빨리 읽는다면 캐시를 넣지 않아요. 옛 값이 나올 수 있는 곳만 늘어요.

## 실습

### 1. 데이터베이스 접속 횟수 세기

첫 번째 터미널에서 `uv run fastapi dev`로 서버를 실행해요. 두 번째 터미널에서 실습 파일 세 개를 받고 `count.py`를 실행하면 `데이터베이스 접속 100번`이 나와요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/207-fastapi-redis/{count.py,race.py,two_rooms.py}"
uv run count.py 100
```

### 2. Redis 실행하고 명령 보내기

`uv add redis`로 파이썬 패키지를 설치하고, Redis 컨테이너를 실행해 `redis-cli`로 접속해요. 컴퓨터를 다시 켠 뒤에는 `docker start my-redis`로 실행해요.

```bash
docker run --name my-redis -p 6379:6379 -d redis:8
docker exec -it my-redis redis-cli
```

이 Redis에는 비밀번호가 없어요. 회사나 학교 와이파이처럼 여러 사람이 쓰는 네트워크에서는 `-p 127.0.0.1:6379:6379`로 실행하세요. `redis-cli`에 접속해 `127.0.0.1:6379>`가 보이면 아래 명령을 한 줄씩 입력해요. `set`을 실행하고 5초가 지난 뒤 `get`을 입력하면 `(nil)`이 나와요. 슬라이드 10~11쪽의 `try_redis.py`와 `try_list.py`는 파이썬에서 같은 명령을 호출해 보는 연습 파일이에요. 쇼핑몰 코드에서는 쓰지 않으니 만들지 않아도 돼요.

```text
set note 4500 ex 5
ttl note
get note
incr visits
exit
```

### 3. 상품 목록 60초 저장하기

`settings.py`의 `fee_url` 아래에 `redis_url: str = "redis://localhost:6379/0"`을 추가해요. `.env.example`에도 `REDIS_URL=redis://localhost:6379/0`을 적어요. `.env`에는 적지 않아도 이 기본값을 써요. 이어서 `cache.py`를 새로 만들어요.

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

`products.py`에서 `from auth import get_admin` 아래에 `from cache import load, save`를 추가하고, 그다음 줄은 `from db import PRODUCT_COLS, connect, get_conn`으로 바꿔요. `read_products`는 아래 코드로 바꿔요.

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

상품 목록을 한 번 조회해 캐시의 남은 시간을 확인하고, 접속 횟수를 다시 세요.

```bash
curl localhost:8000/products
docker exec my-redis redis-cli ttl products
uv run count.py 100
```

앞의 `curl` 요청에서 저장한 목록이 남아 있어서 `접속 0번`이 나와요. 60초가 지난 다음에 실행하면 `접속 1번`이 나와요.

### 4. 커밋 전에 지워 보고 고치기

관리자로 로그인하고, 응답에서 `access_token` 값을 복사해 `BOSS=` 뒤에 붙여 넣어요. 토큰은 30분 뒤에 만료돼요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl localhost:8000/products
curl -X PUT localhost:8000/products/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"name": "스프링노트", "price": 4900}'
curl localhost:8000/products
```

가격을 바꿨는데 마지막 응답은 아직 4,500원이에요. 먼저 커밋하기 전에 캐시를 지우는 틀린 코드를 만들어 봐요. import를 `from cache import forget, load, save`로 바꾸고, `replace_product`의 `product = conn.execute(sql, values).fetchone()` 아래에 `forget("products")`를 추가해요.

문제가 잘 나타나도록 커밋을 1초 늦춰요. `db.py` 맨 위에 `import time`을 적고, `get_conn`의 `yield conn` 아래에 `time.sleep(1)`을 `yield`와 같은 들여쓰기로 추가해요. `export TOKEN=$BOSS`를 실행한 다음 `uv run race.py 5`를 실행하면 `옛 가격이 남은 횟수  5번`이 나와요. 이제 `replace_product`에서 `forget("products")`를 지우고, `router = …` 줄 아래에 다음 코드를 추가해요.

```python
def clear_products():
    yield
    forget("products")


change = [Depends(clear_products, scope="function"), Depends(get_admin)]
```

`@router.post`, `@router.put`, `@router.delete`의 `dependencies=[Depends(get_admin)]`를 모두 `dependencies=change`로 바꿔요. `uv run race.py 5`를 다시 실행하면 0번이에요. `change`의 두 항목을 서로 바꾸면 다시 5번이 나와요. 확인한 뒤에는 `change`의 순서를 되돌리고, `db.py`에서 `import time`과 `time.sleep(1)`을 지워요.

### 5. 로그인 시도 제한하기

`cache.py` 맨 아래에 횟수를 세는 함수를 추가해요.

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

`auth.py`의 `from db import` 줄 위에 `from cache import count_up, forget`을 추가해요. 아래 코드는 `login` 함수의 맨 앞에 넣고, 마지막 `return` 바로 위에는 `forget(tries)`를 같은 들여쓰기로 적어요.

```python
    tries = f"login:{form.username}"
    if count_up(tries, 60) > 5:
        raise HTTPException(
            status_code=429,
            detail="잠시 뒤에 다시 로그인해 주세요",
            headers={"Retry-After": "60"},
        )
```

틀린 비밀번호를 일곱 번 보내면 `401`이 다섯 번, `429`가 두 번 나와요. 이어서 맞는 비밀번호를 보내도 `429`예요. 1분 뒤에는 로그인돼요.

```bash
for n in $(seq 7); do curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8000/token -d "username=haneul" -d "password=wrong"; done
curl -i -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
```

### 6. Redis가 꺼져도 응답하기

`docker stop my-redis`로 Redis를 종료하고 `curl -i localhost:8000/products`를 실행하면 `500`이 나와요. 로그인은 `count_up`에 `except`가 있어서 횟수를 세는 줄은 지나가지만, `forget`에서 오류가 나 `500`이에요. `cache.py`에서 `store`를 만드는 줄의 `decode_responses=True` 뒤에 `, socket_timeout=1, retry=None`을 추가하고, `load`는 아래 코드로 바꿔요.

```python
def load(key):
    try:
        saved = store.get(key)
    except redis.RedisError:
        return None
    return None if saved is None else json.loads(saved)
```

`save`와 `forget`의 코드도 `try:` 안에 넣고, `except redis.RedisError:` 아래에는 `pass`만 적어요. 상품 목록을 다시 조회하면 `200`이 나와요. 확인한 뒤 `docker start my-redis`로 다시 실행해요.

### 7. 서버 두 개의 대화방 연결하기

세 번째 터미널을 열고 `~/shop-api`에서 `uv run fastapi dev --port 8001`로 서버를 하나 더 실행해요. 두 번째 터미널에서는 고객 토큰을 받고 `two_rooms.py`를 실행해요. 고객이 보낸 메시지가 관리자에게는 전달되지 않아요.

```bash
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
CUSTOMER=복사한_토큰
uv run two_rooms.py $CUSTOMER $BOSS
```

`chat.py`의 import에 네 줄을 추가하고 `rooms = {}`를 지워요. `json`은 `asyncio` 아래에, `redis` 두 줄은 `fastapi.responses` 아래에, `settings`는 `db` 아래에 적어요. `find_user`는 그대로 두고, `send_all`은 지운 뒤 같은 자리에 `pass_on`을 적어요.

```python
import json
from redis.asyncio import Redis
from redis.exceptions import RedisError
from settings import settings


async def pass_on(channel, socket):
    try:
        async for message in channel.listen():
            if message["type"] == "message":
                await socket.send_text(message["data"])
    except RedisError:
        await socket.close(1011, "잠시 뒤에 다시 들어와 주세요")
```

`talk` 함수의 본문은 모두 아래 코드로 바꿔요.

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

`two_rooms.py`를 다시 실행하면 고객과 관리자가 모두 메시지를 받아요.

### 8. 테스트하기

`conftest.py`를 새 파일로 덮어쓰고 `test_cache.py`를 받아 실행하면 `41 passed`가 나와요. 테스트는 Redis의 1번 데이터베이스를 써서 앱이 쓰는 0번에는 영향을 주지 않아요.

```bash
curl -O "https://axroadmap.com/decks/207-fastapi-redis/{conftest.py,test_cache.py}"
uv run pytest
```

### 변형: 캐시를 지우지 않고 테스트하기, 배송비 저장하기

`clear_products`에서 `forget("products")`를 지우면 어떤 테스트가 실패할지 먼저 적고 `uv run pytest`를 실행해요. `test_change_clears_cache` 하나가 실패해요. 확인한 뒤 되돌려요. 더 해 보려면 `GET /delivery-fees`의 응답을 30초 동안 저장해요. 택배사 세 곳이 모두 응답했을 때만 저장하고, `async def` 안이므로 `await asyncio.to_thread(load, "fees")`처럼 호출해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker exec -it my-redis redis-cli` | Redis에 명령을 직접 보내는 프로그램 실행하기 |
| `set products … ex 60` | 값을 저장하고 60초 뒤에 만료시키기 |
| `ttl products` | 남은 시간 확인하기. -2는 없는 키, -1은 만료 시간이 없는 키 |
| `incr login:haneul` | 값을 1 늘리고 늘어난 값 받기 |
| `subscribe chat:1` / `publish chat:1 hello` | 채널 구독하기 / 채널에 메시지 보내기 |
| `uv run fastapi dev --port 8001` | 두 번째 서버 실행하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `redis.exceptions.ConnectionError`, `The container name "/my-redis" is already in use` | Redis가 꺼져 있거나, `docker run`을 다시 실행했는데 같은 이름의 컨테이너가 이미 있어요 | `docker start my-redis`로 실행해요 |
| `redis_url`과 `Extra inputs are not permitted` | `.env`에만 적고 `settings.py`에는 추가하지 않았어요 | `settings.py`부터 고쳐요 |
| 바꾼 가격이 안 보여요 | 캐시를 지우지 않았거나 커밋하기 전에 지웠어요 | `clear_products`를 `change`의 맨 앞에 적어요 |
| 캐시를 써도 접속이 100번이에요 | `Depends(get_conn)`이 남아 있어요 | 함수 안에서 `with connect() as conn:`으로 접속해요 |
| `DataError: Invalid input of type: 'list'` | 리스트를 그대로 저장했어요 | `json.dumps(products)`로 바꿔 저장해요 |
| `race.py`의 `HTTP Error 401`, `two_rooms.py`의 `1008` | 토큰이 비어 있거나 30분이 지났어요 | 다시 로그인해 `BOSS`와 `CUSTOMER`를 받고 `export TOKEN=$BOSS`를 실행해요 |
| 로그인과 주문이 1초씩 느려졌어요 | `db.py`에 `time.sleep(1)`이 남아 있어요 | 그 줄과 `import time`을 지워요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s207`에 있어요. `demo.py`는 같은 폴더의 `s206`에서 시작해요. Redis를 비우고 껐다 켜므로 실습용과 다른 컨테이너를 써요.

```bash
docker run --name fastapi-lab-207 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55497:5432 -d postgres:18
docker run --name fastapi-redis-207 -p 127.0.0.1:56397:6379 -d redis:8
for db in shop_demo shop_test; do docker exec fastapi-lab-207 createdb -U postgres $db; done
API_PORT=8057 API2_PORT=8157 PG_PORT=55497 REDIS_PORT=56397 PG_CONTAINER=fastapi-lab-207 REDIS_CONTAINER=fastapi-redis-207 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-redis-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, redis(파이썬) 8.2.1, Redis 8.12.2, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 8000, 8001, 5432, 6379와 `my-pg`, `my-redis`로 바꿔 적었어요. 시간은 세 번 재서 가운데 값을 썼어요. 29쪽의 다시 시도하는 시간은 매번 달라서 다섯 번 잰 값을 모두 그렸어요. 전체 값은 `tools/out/res.json`의 `facts`에 있어요. 18쪽과 21쪽은 `db.py`에서 커밋을 1초 늦추고 실행했어요. 늦추지 않으면 600번에 0번이거나 1번이었어요. 4쪽과 34쪽의 그림은 설명용이에요. 근거: [FastAPI의 yield 의존성](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), Redis의 [EXPIRE](https://redis.io/docs/latest/commands/expire/)와 [Pub/Sub](https://redis.io/docs/latest/develop/pubsub/), 파이썬의 [create_task](https://docs.python.org/3/library/asyncio-task.html)를 공식 GitHub 저장소의 원문으로 2026년 12월 28일에 확인했어요. 서로 의존하지 않는 두 의존성이 끝나는 순서는 문서에 따로 적혀 있지 않아서 `print`로 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 16강 · 실시간으로 주고받기](../206-fastapi-realtime) · [커리큘럼](../README.md) · [다음: FastAPI 18강 · 오래 걸리는 일 맡기기 →](../208-fastapi-job-queue)

<!-- /curriculum:nav -->
