# FastAPI 13강 · 로그인과 권한

> 12강까지 만든 쇼핑몰 API는 주소만 알면 누구나 상품을 지워요. 가입과 로그인을 붙여서 상품은 관리자만 고치고, 주문은 로그인한 고객이 자기 것만 보게 해요. 비밀번호는 Argon2 해시로 저장하고, 로그인하면 30분짜리 토큰(JWT)을 줘요. 로그인을 붙이면 12강 테스트 14개 중 11개가 실패하는데, 그 목록으로 고칠 곳을 찾아요. 여기서 만드는 로그인은 연습용이라 이대로 운영에 쓰면 안 돼요. 더 필요한 것은 8파트에서 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/191-fastapi-auth/fastapi-auth-slides.html) · [PDF 받기](https://axroadmap.com/decks/191-fastapi-auth/fastapi-auth-slides.pdf) | [FastAPI 12강 · API 테스트](../190-fastapi-testing) | [FastAPI 14강 · 표 변경 기록과 ORM](../204-fastapi-orm) |

<!-- /curriculum:top -->

## 학습 목표

- 로그인(누구예요?)과 권한(해도 돼요?)을 나누고, 401과 403을 골라 써요.
- 비밀번호를 Argon2 해시로 저장하고, `==` 대신 `verify`로 비교하는 까닭을 설명해요.
- `POST /token`에서 30분짜리 JWT를 만들고, 토큰의 내용은 누구나 읽지만 고치면 들킨다는 것을 확인해요.
- `get_token`, `get_user`, `get_admin`을 `Depends`로 이어서 경로 함수 앞에 세워요.
- 주문의 주인을 본문이 아니라 토큰에서 정하고, `WHERE user_id = %s`로 자기 주문만 돌려줘요.
- 깨진 테스트를 고치고, 막혀야 하는 요청도 테스트로 적어요. 이 구현을 운영에 그대로 쓰면 안 되는 까닭과 더 필요한 것을 말해요.

## 시작하기 전에

- [FastAPI 12강](../190-fastapi-testing) 끝의 `~/shop-api`에서 이어 해요. `conftest.py`, `test_products.py`, `test_orders.py`와 `shop_test` 데이터베이스가 있어야 해요.
- `Depends`와 `UniqueViolation` 같은 데이터베이스 오류 잡기는 [8강](../136-fastapi-postgres), `.env`와 `Settings`는 [11강](../189-fastapi-structure)에서 배웠어요.
- `my-pg` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg`를 쳐요. Windows는 Git Bash에서 쳐요. `openssl`은 Git Bash에 들어 있어요. 이 교안의 화면은 Mac에서 실행한 결과이고, Windows에서는 직접 돌려 보지 못했어요.
- 새 `shop.sql`을 넣으면 앞에서 만든 상품과 주문이 지워져요. 남기고 싶은 내용이 있으면 먼저 옮겨 적어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 누구나 상품을 지워요 | 3~5 | 로그인 없이 된 DELETE와 PUT, 401과 403, 로그인 한 번의 흐름 |
| 2 · 비밀번호를 해시로 저장하기 | 6~11 | `users` 표와 `user_id`, 그대로 저장한 비밀번호, Argon2 해시, 가입 함수 |
| 3 · 로그인하면 토큰 주기 | 12~17 | `SECRET_KEY`, 30분짜리 JWT, 로그인 함수, 틀렸을 때 같은 답, 폼과 JSON |
| 4 · 토큰으로 고객 찾기 | 18~21 | `get_user`, 이어지는 의존성, 고친 토큰과 지난 토큰, `/docs`의 Authorize |
| 5 · 관리자만, 내 주문만 | 22~25 | `get_admin`, 관리자 정하기, `WHERE user_id`, 본문의 `userId` 버리기 |
| 6 · 깨진 테스트 고치기 | 26~29 | 14개 중 11개 실패, `customer`와 `admin`, 막혀야 할 요청 테스트, 빠뜨린 권한 찾기 |
| 7 · 자주 나는 오류 | 30~32 | `SECRET_KEY` 없음, `Bearer` 빼먹기, `shop_test`에 안 넣은 표 |
| 8 · 운영에 쓰기 전에 | 33~35 | 100번 틀린 로그인, 새어 나간 토큰, 더 필요한 것 |
| 정리 | 36~37 | 막힐 때 보는 표, 12강과 바뀐 곳 |

## 핵심 개념

### 401과 403은 어떻게 다른가요? (3~5쪽)

401은 누구인지 모른다는 답이에요. 토큰이 없거나, 틀리거나, 기한이 지났을 때 보내요. 다시 로그인하면 풀려요. 403은 누구인지 알지만 허락되지 않은 일이라는 답이에요. 고객이 다시 로그인해도 상품은 못 지워요.

`GET /products`는 누구나, `/products`의 POST, PUT, DELETE는 관리자만, `/orders`는 로그인한 고객만 보내도록 정해요.

### 비밀번호를 왜 그대로 저장하지 않나요? (6~11쪽)

표를 볼 수 있는 동료나 새어 나간 백업 파일을 주운 사람이 모든 비밀번호를 읽게 돼요. 해시는 되돌리는 함수가 없는 값이에요. `password_hash.hash()`는 무작위 소금을 섞어서 같은 비밀번호로도 매번 다른 해시를 만들어요. 그래서 `==`로는 비교하지 못하고, 저장한 해시에서 소금을 꺼내 다시 계산하는 `verify()`를 써요. sha256은 빨라서 흔한 비밀번호를 잔뜩 넣어 보기 쉬워요. Argon2는 한 번에 메모리 64MiB를 쓰고 3번 반복해서 맞혀 보는 일을 느리게 해요.

### JWT에는 무엇이 들어 있나요? (12~17쪽)

점 두 개로 나뉜 세 칸이에요. 머리(서명 방식), 내용(`sub` 고객 번호와 `exp` 끝나는 시각), 서명이에요. 앞의 두 칸은 암호가 아니어서 비밀 키 없이도 읽혀요. 비밀번호나 전화번호는 넣지 않아요. 서명은 비밀 키로 계산한 값이라, 내용을 고치면 서명이 맞지 않아 401이 돼요. `SECRET_KEY`를 아는 사람은 누구의 토큰이든 만들 수 있으니 `.env`에만 두고 Git에 올리지 않아요.
로그인이 실패하면 이름이 없을 때도, 비밀번호가 틀렸을 때도 같은 401과 같은 문구를 보내요. 답이 다르면 누가 가입했는지 알아낼 수 있어요. 이름이 없을 때도 `DUMMY_HASH`와 한 번 비교해서 걸리는 시간도 비슷하게 맞춰요.

### 의존성은 어떤 순서로 도나요? (18~21쪽)

1. `get_token`이 `Authorization: Bearer …` 헤더에서 토큰 글자를 꺼내요. 없으면 401이에요.
2. `get_user`가 서명과 기한을 확인하고, 토큰에 적힌 번호로 `users` 표에서 고객을 읽어요. 틀리면 401이에요.
3. `get_admin`이 `isAdmin`을 봐요. 고객이면 403이고, 통과하면 경로 함수가 돌아요.

관리자인지는 토큰에 넣지 않고 요청마다 표에서 읽어요. 그래서 `is_admin`을 바꾸면 같은 토큰으로 보낸 다음 요청부터 달라져요(23쪽).

### 로그인만 붙이면 남의 주문이 안 보이나요? (24~25쪽)

아니에요. `WHERE user_id = %s`를 빼면 로그인한 고객 누구나 모든 주문을 봐요. 주문을 만들 때도 본문에 적힌 `userId`는 믿지 않고, 토큰에서 찾은 `user["id"]`를 넣어요. 9강의 my-shop 화면은 아직 토큰을 보내지 않아서 주문 버튼이 401을 받아요. 화면에 로그인을 붙이는 일은 이번 강의에서 다루지 않아요.

### 이대로 운영에 써도 되나요? (33~35쪽)

안 돼요. 원리를 보려고 만든 연습용이라 아래가 빠져 있어요.

| 없는 것 | 지금은 | 더 필요한 것 |
| --- | --- | --- |
| 시도 제한 | 100번 틀린 다음에도 로그인을 받아요 | 이름과 IP마다 횟수를 세고 429 |
| HTTPS | http면 비밀번호와 토큰이 보여요 | 배포할 때 HTTPS만 열기 |
| 토큰 끊기 | 로그아웃해도 30분 동안 통해요 | 서버의 로그인 목록이나 끊은 토큰 목록 |
| 비밀번호 규칙 | 연습하기 편하게 8자부터 받아요 | 2단계 인증이 없으면 15자부터, 새어 나간 비밀번호 거르기 |
| 가입한 이름 숨기기 | 가입 주소가 이미 있는 이름을 알려 줘요 | 이메일로 확인하고 같은 답 보내기 |
| 비밀번호 재설정 | 잊으면 들어올 길이 없어요 | 이메일 확인과 한 번만 쓰는 링크 |

실제 서비스의 로그인은 Supabase Auth나 Firebase Auth 같은 곳에 맡기는 편이 나아요. 맡겨도 누구의 주문인지 확인하는 일은 우리 코드에 남아요.

## 실습

### 1. 아무나 상품을 지워 보기

`cd ~/shop-api` 뒤 `uv run fastapi dev`로 서버를 켜고, 다른 터미널에서 `curl -i -X DELETE localhost:8000/products/4`를 쳐요. `204 No Content`가 오고 가위가 지워져요. 확인했으면 서버를 `Ctrl+C`로 꺼요.

### 2. 새 표와 패키지 넣기

받은 `shop.sql`은 12강의 파일을 덮어써요. 두 데이터베이스에 모두 넣어요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/191-fastapi-auth/shop.sql
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
docker exec -i my-pg psql -U postgres -d shop_test < shop.sql
uv add "pwdlib[argon2]" pyjwt
```

### 3. 비밀 키 만들기

`openssl rand -hex 32`를 쳐서 나온 64글자를 `.env`에 `SECRET_KEY=나온_값`처럼 한 줄로 더해요. 덱에 나온 키는 이미 공개된 값이니 쓰지 말고, 직접 만든 값을 넣어요.

`.env`는 11강에서 `.gitignore`에 넣었어요. `.env.example`에는 `SECRET_KEY=여기에_openssl_rand_-hex_32로_만든_값`처럼 이름만 적어요.

`settings.py`는 맨 위에 `from pydantic import Field`를, `dsn` 아래에 이 줄을 더해요.

```python
    secret_key: str = Field(min_length=32)
```

`min_length`는 글자 수만 봐요. 짧은 말을 되풀이해 32자를 채우지 말고 명령으로 만든 값을 써요.

### 4. 모델과 auth.py 쓰기

`db.py`의 `ORDER_COLS` 아래에 `USER_COLS = 'id, name, is_admin AS "isAdmin"'` 한 줄을 더해요.

`models.py` 맨 아래에 모델 세 개를 더해요. 나가는 `User`에는 비밀번호 칸이 없어요. 긴 값도 해시하느라 서버가 일을 하니 128자로 상한을 둬요.

```python
class UserIn(BaseModel):
    name: str = Field(min_length=1)
    password: str = Field(min_length=8, max_length=128)


class User(BaseModel):
    id: int
    name: str
    isAdmin: bool


class Token(BaseModel):
    access_token: str
    token_type: str
```

`auth.py`를 새로 만들고 아래 세 칸을 차례로 이어 적어요. 칸 사이는 두 줄을 비워요. 첫 칸은 준비와 토큰을 만드는 함수예요.

```python
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from psycopg.errors import UniqueViolation
from pwdlib import PasswordHash

from db import USER_COLS, get_conn
from models import Token, User, UserIn
from settings import settings

router = APIRouter(tags=["로그인"])
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("없는 고객에게도 같은 시간을 써요")
get_token = OAuth2PasswordBearer(tokenUrl="token")
LOGIN_AGAIN = HTTPException(
    status_code=401,
    detail="다시 로그인해 주세요",
    headers={"WWW-Authenticate": "Bearer"},
)


def make_token(user_id: int) -> str:
    end = datetime.now(timezone.utc) + timedelta(minutes=30)
    payload = {"sub": str(user_id), "exp": end}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")
```

고객을 찾는 함수와 관리자인지 보는 함수예요. `algorithms`를 직접 적어서, 토큰이 적어 온 방식은 믿지 않아요. `require`는 `exp`나 `sub`가 없는 토큰을 401로 막아요.

```python
def get_user(token=Depends(get_token), conn=Depends(get_conn)):
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=["HS256"], options={"require": ["exp", "sub"]}
        )
    except jwt.InvalidTokenError:
        raise LOGIN_AGAIN
    sql = f"SELECT {USER_COLS} FROM users WHERE id = %s"
    user = conn.execute(sql, (payload["sub"],)).fetchone()
    if user is None:
        raise LOGIN_AGAIN
    return user


def get_admin(user=Depends(get_user)):
    if not user["isAdmin"]:
        raise HTTPException(status_code=403, detail="관리자만 할 수 있어요")
    return user
```

가입, 로그인, 내 정보예요. 이름이 겹치면 데이터베이스의 UNIQUE가 오류를 내고, 그것을 400으로 바꿔요.

```python
@router.post("/users", status_code=201)
def create_user(body: UserIn, conn=Depends(get_conn)) -> User:
    sql = f"""
    INSERT INTO users (name, password_hash) VALUES (%s, %s)
    RETURNING {USER_COLS}
    """
    try:
        return conn.execute(sql, (body.name, password_hash.hash(body.password))).fetchone()
    except UniqueViolation:
        raise HTTPException(status_code=400, detail="이미 있는 이름이에요")


@router.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), conn=Depends(get_conn)) -> Token:
    sql = "SELECT id, password_hash FROM users WHERE name = %s"
    row = conn.execute(sql, (form.username,)).fetchone()
    saved = DUMMY_HASH if row is None else row["password_hash"]
    ok = password_hash.verify(form.password, saved)
    if row is None or not ok:
        raise HTTPException(
            status_code=401,
            detail="이름이나 비밀번호가 달라요",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": make_token(row["id"]), "token_type": "bearer"}


@router.get("/users/me")
def read_me(user=Depends(get_user)) -> User:
    return user
```

`main.py`에는 `import products` 위에 `import auth`를, `app.include_router(products.router)` 위에 `app.include_router(auth.router)`를 더해요.

### 5. 가입하고 로그인하기

`uv run fastapi dev`로 서버를 다시 켜고, 다른 터미널에서 한 줄씩 쳐요. `TOKEN=` 뒤에는 바로 앞 응답의 `access_token` 글자를 따옴표 없이 붙여요. 터미널을 새로 열면 다시 넣어야 해요.

```bash
curl -X POST localhost:8000/users -H "Content-Type: application/json" -d '{"name": "haneul", "password": "shop-pass-1"}'
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
curl localhost:8000/users/me -H "Authorization: Bearer $TOKEN"
```

`{"id":1,"name":"haneul","isAdmin":false}`가 나오면 돼요. `localhost:8000/docs`의 Authorize 버튼으로도 로그인해 봐요.

### 6. 상품과 주문에 권한 붙이기

`products.py`는 `from db` 위에 `from auth import get_admin`을 더하고, 데코레이터 세 줄을 바꿔요. 함수 안은 그대로예요.

```python
@router.post("", status_code=201, dependencies=[Depends(get_admin)])
@router.put("/{product_id}", dependencies=[Depends(get_admin)])
@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_admin)])
```

`orders.py`는 `from db` 위에 `from auth import get_user`를 더하고, 목록 함수를 이렇게 바꿔요.

```python
@router.get("")
def read_orders(user=Depends(get_user), conn=Depends(get_conn)) -> list[Order]:
    if user["isAdmin"]:
        return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s ORDER BY id"
    return conn.execute(sql, (user["id"],)).fetchall()
```

`create_order`는 시작 줄과 INSERT 부분만 바꿔요. 가운데 상품을 확인하는 여섯 줄은 그대로 둬요.

```python
@router.post("", status_code=201)
def create_order(
    order: OrderIn, user=Depends(get_user), conn=Depends(get_conn)
) -> Order:
    # 상품을 확인하는 여섯 줄은 그대로
    sql = f"""
    INSERT INTO orders (product_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.productId, user["id"], order.qty)).fetchone()
```

`boss`로 가입하고 로그인해요. 토큰은 `BOSS=`에 넣고, 상품을 지워 봐요.

```bash
curl -X POST localhost:8000/users -H "Content-Type: application/json" -d '{"name": "boss", "password": "shop-pass-1"}'
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl -i -X DELETE localhost:8000/products/4 -H "Authorization: Bearer $BOSS"
```

아직 403이에요. 표에서 관리자로 바꾸고, 위의 `curl` DELETE를 같은 토큰으로 다시 보내면 204예요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo -c "UPDATE users SET is_admin = true WHERE name = 'boss'"
```

### 7. 깨진 테스트 고치기

`uv run pytest`를 치면 `11 failed, 3 passed`예요. 실패한 11개가 모두 `assert 401`로 시작하는지 봐요. `conftest.py` 맨 아래에 준비를 더해요.

```python
def login(client, name):
    client.post("/users", json={"name": name, "password": "shop-pass-1"})
    res = client.post("/token", data={"username": name, "password": "shop-pass-1"})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def customer(client):
    return login(client, "하늘")


@pytest.fixture
def admin(client, conn):
    headers = login(client, "관리자")
    conn.execute("UPDATE users SET is_admin = true WHERE name = %s", ("관리자",))
    return headers
```

고치는 방법은 모두 같아요. 테스트의 괄호에 이름을 더하고, 요청에 `headers`를 붙여요. 기대하는 상태 코드는 그대로 둬요.

```python
def test_create_product(client, admin):
    res = client.post("/products", json={"name": "지우개", "price": 5200}, headers=admin)
```

| 파일 | 고칠 테스트 | 붙일 것 |
| --- | --- | --- |
| `test_products.py` | `test_create_product`, `test_bad_price_is_422` | POST에 `headers=admin` |
| `test_orders.py` | `test_create_order`, `test_sold_out_is_400`, `test_qty_limits` | POST와 `/orders`의 GET에 `headers=customer` |
| `test_orders.py` | `test_ordered_product_cannot_be_deleted` | POST에 `headers=customer`, DELETE에 `headers=admin`(괄호에 둘 다) |

`uv run pytest`가 `14 passed`가 되면, 막혀야 하는 요청을 적은 테스트 9개를 받아서 읽어 보고 돌려요.

```bash
curl -O https://axroadmap.com/decks/191-fastapi-auth/test_auth.py
uv run pytest
```

`23 passed`가 나오면 끝이에요.

### 변형: 권한 하나 빠뜨려 보기

`products.py`의 `@router.delete` 줄에서 `, dependencies=[Depends(get_admin)]`을 지워요. 23개 중 어느 테스트가 실패할지 먼저 적고 `uv run pytest`를 돌려요. `test_customer_cannot_change_products`가 `assert 204 == 403`으로 실패해요. 확인한 뒤 되돌려요.
더 해 보려면 주문 하나를 보는 `GET /orders/{order_id}`를 만들어요. 남의 주문 번호면 404를 보내고 테스트도 적어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv add "pwdlib[argon2]" pyjwt` | 비밀번호 해시와 토큰 패키지 넣기 |
| `openssl rand -hex 32` | 토큰에 서명할 비밀 키 만들기 |
| `password_hash.verify(password, saved)` | 받은 비밀번호가 저장한 해시와 맞는지 보기 |
| `jwt.encode(payload, key, algorithm="HS256")` | 서명한 토큰 만들기 |
| `jwt.decode(token, key, algorithms=["HS256"])` | 서명과 기한을 확인하고 내용 꺼내기 |
| `user=Depends(get_user)` | 로그인한 고객을 함수 안에서 쓰기 |
| `dependencies=[Depends(get_admin)]` | 관리자만 지나쇼핑몰 하기 |
| `curl localhost:8000/orders -H "Authorization: Bearer $TOKEN"` | 토큰을 붙여 요청하기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `401` `Not authenticated` | 토큰이 없거나 `Bearer`를 빼먹었어요 | `-H "Authorization: Bearer $TOKEN"`, 변수가 비었는지 `echo $TOKEN` |
| `401` `다시 로그인해 주세요` | 30분이 지났거나 `SECRET_KEY`를 바꿨어요 | `POST /token`으로 새 토큰 받기 |
| 로그인이 `422`, `username`이 없다고 나와요 | JSON으로 보냈어요 | `-d "username=…" -d "password=…"` |
| `ValidationError … secret_key` | `.env`에 키가 없거나 32자보다 짧아요 | `openssl rand -hex 32` 값을 넣고 서버 다시 켜기 |
| `relation "users" does not exist` | 새 `shop.sql`을 그 데이터베이스에 안 넣었어요 | `shop_demo`와 `shop_test`에 모두 넣기 |
| `null value in column "user_id"` | `orders.py`가 아직 12강 코드예요 | 6단계의 두 함수로 바꾸기 |

`ValidationError` 화면의 `input_value`에는 `.env`의 비밀번호나 키가 보이기도 해요. 질문 글이나 AI 대화에 붙여 넣기 전에 지워요.

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s191`에 있어요. 같은 폴더의 `make_repo.sh`로 `SHOP_REPO` 저장소를 먼저 만들어요.

```bash
docker run --name fastapi-lab-191 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55482:5432 -d postgres:18
SHOP_REPO=/저장소/경로 API_PORT=8043 PG_PORT=55482 PG_CONTAINER=fastapi-lab-191 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/verify.py && node ../tools/build_player.js slides fastapi-auth-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, pwdlib 0.4.2, PyJWT 2.15.1, pytest 9.2.0, PostgreSQL 18.6, curl 8.7.1. 2026년 12월 23일에 실행했어요. 실제 포트는 API 8043, PostgreSQL 55482예요. 화면에는 수강생 환경대로 8000, 5432, `my-pg`, `/Users/haneul`로 바꿔 적었어요.
- `demo.py`는 `shop_demo`와 `shop_test`를 지우고 다시 만들어요. 수업에 쓰는 컨테이너에는 돌리지 않아요. 화면의 키와 토큰은 촬영할 때 만들고 버린 값이에요. 기한이 지난 토큰은 같은 키로 지난 `exp`를 넣어 만들었어요.
- 8쪽의 그대로 저장한 비밀번호는 `auth.py` 한 줄을 바꿔 돌린 장면이에요. 34쪽의 시간표는 설명용 그림이에요.
- 보안 기준은 [FastAPI 공식 문서](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/), OWASP의 [Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [JSON Web Token](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html) Cheat Sheet를 2026년 12월 23일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 12강 · API 테스트](../190-fastapi-testing) · [커리큘럼](../README.md) · [다음: FastAPI 14강 · 표 변경 기록과 ORM →](../204-fastapi-orm)

<!-- /curriculum:nav -->
