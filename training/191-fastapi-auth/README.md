# FastAPI 13강 · 로그인과 권한

> 쇼핑몰 API에 가입과 로그인을 추가해서, 상품은 관리자만 바꾸고 고객은 자기 주문만 조회하게 해요. 비밀번호는 Argon2 해시로 저장하고, 로그인한 사용자에게는 30분 동안 쓸 수 있는 토큰(JWT)을 발급해요. 권한 확인을 추가하면 12강의 테스트 14개 중 11개가 실패하는데, 실패한 목록을 보고 고칠 곳을 찾아요. 여기서 만드는 로그인은 연습용이에요. 운영하기 전에 더 필요한 기능은 8파트에 정리했어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/191-fastapi-auth/fastapi-auth-slides.html) · [PDF 받기](https://axroadmap.com/decks/191-fastapi-auth/fastapi-auth-slides.pdf) | [FastAPI 12강 · API 테스트](../190-fastapi-testing) | [FastAPI 14강 · 테이블 변경 기록과 ORM](../204-fastapi-orm) |

<!-- /curriculum:top -->

## 학습 목표

- 로그인과 권한이 각각 무엇을 확인하는지 구분하고, 상황에 맞게 401과 403을 보내요.
- 비밀번호를 Argon2 해시로 저장하고, `==` 대신 `verify`로 비교하는 이유를 설명해요.
- `POST /token`에서 30분짜리 JWT를 발급하고, 내용을 고친 토큰이 401을 받는 이유를 서명으로 설명해요.
- `get_token`, `get_user`, `get_admin`을 `Depends`로 연결해서 경로 함수보다 먼저 실행되게 해요.
- 토큰에서 찾은 사용자 번호로 주문을 저장하고, `WHERE user_id = %s`로 자기 주문만 조회해요.
- 실패한 테스트를 고치고, 거절해야 하는 요청을 확인하는 테스트를 추가해요. 이 코드를 운영하기 전에 더 만들어야 할 기능도 설명해요.

## 시작하기 전에

- [FastAPI 12강](../190-fastapi-testing)에서 완성한 `~/shop-api`를 이어서 써요. `conftest.py`, `test_products.py`, `test_orders.py`와 `shop_test` 데이터베이스가 있어야 해요.
- `Depends`와 데이터베이스 오류를 `except`로 잡는 방법은 [8강](../136-fastapi-postgres), `.env`와 `Settings`는 [11강](../189-fastapi-structure)에서 배웠어요.
- `my-pg` 컨테이너가 꺼져 있으면 `docker start my-pg`로 켜요. Windows에서는 Git Bash를 쓰세요. `openssl`도 Git Bash에 들어 있어요. `uv run pytest` 화면은 Linux에서, 나머지는 Mac에서 실행한 결과예요. Windows에서는 확인하지 못했어요.
- 실습 2번에서 새 `shop.sql`을 실행하면 앞에서 만든 상품과 주문이 지워져요. 필요한 데이터가 있으면 먼저 옮겨 두세요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 로그인이 필요한 이유 | 3~5 | 로그인하지 않고 보낸 DELETE와 PUT, 401과 403, 로그인하고 토큰을 쓰는 순서 |
| 2 · 비밀번호를 해시로 저장하기 | 6~11 | `users` 테이블과 `user_id`, 그대로 저장한 비밀번호, Argon2 해시, 가입 함수 |
| 3 · 로그인하고 토큰 발급하기 | 12~17 | `SECRET_KEY`, 30분짜리 JWT, 로그인 함수, 실패했을 때의 응답, 폼과 JSON |
| 4 · 토큰으로 사용자 찾기 | 18~21 | `get_user`, 의존성의 실행 순서, 고친 토큰과 만료된 토큰, `/docs`의 Authorize |
| 5 · 관리자와 고객의 권한 나누기 | 22~25 | `get_admin`, 관리자 지정하기, `WHERE user_id`, 본문에 적은 `userId` |
| 6 · 실패한 테스트 고치기 | 26~29 | 14개 중 11개 실패, `customer`와 `admin`, 거절해야 하는 요청의 테스트, 빠뜨린 권한 찾기 |
| 7 · 자주 나는 오류 | 30~32 | `SECRET_KEY` 없음, `Bearer` 빠뜨리기, `shop_test`에 없는 테이블 |
| 8 · 운영하기 전에 필요한 것 | 33~35 | 비밀번호 100번 시도, 유출된 토큰, 이 코드에 없는 기능 |
| 정리 | 36~37 | 오류와 해결 방법, 12강과의 비교 |

## 핵심 개념

### 실무 상황 (3쪽)

4,500원인 스프링노트가 100원으로 나온다는 문의가 들어왔어요. 서버 로그에는 `"PUT /products/1 HTTP/1.1" 200`만 남아 있어서 누가 바꿨는지 알 수 없었어요. 관리자 가운데 이 상품을 수정한 사람은 없었어요.

12강까지 만든 API에서는 주소만 알면 누구나 이런 요청을 보낼 수 있어요. 로그인하지 않고 `DELETE /products/4`를 보내면 204가 오고 가위가 삭제돼요. `GET /orders`를 보내면 다른 고객의 주문까지 나와요. 그런데도 테스트 14개는 모두 통과해요. 관리자만 상품을 바꿀 수 있다는 규칙을 코드에도, 테스트에도 적지 않았기 때문이에요.

### 배우는 내용 (4~5쪽)

요청을 보낸 사람이 누구인지 로그인으로 확인하고(인증), 그 사람이 해도 되는 일인지 권한을 확인해요(인가). 비밀번호는 로그인할 때 한 번만 보내고, 그 뒤로는 서버가 발급한 토큰을 요청마다 헤더에 넣어요. 토큰은 누구의 요청인지 증명하는 문자열이에요. 가입한 고객과 관리자는 모두 `users` 테이블에 저장하고, 둘을 합쳐 사용자라고 부를게요.

```mermaid
sequenceDiagram
    participant C as curl
    participant F as FastAPI
    participant D as users 테이블
    C->>F: POST /token<br/>이름과 비밀번호
    F->>D: 이름으로 해시 찾기
    F-->>C: 토큰 (30분)
    C->>F: GET /orders<br/>토큰
    F->>D: 토큰의 번호로<br/>사용자 찾기
    F-->>C: 내 주문만
```

### 필요한 이유 (4, 22~25쪽)

| 요청 | 12강 | 13강 |
| --- | --- | --- |
| 토큰 없이 `DELETE /products/4` | 204, 가위 삭제 | 401 |
| 고객의 토큰으로 `DELETE /products/4` | 토큰을 확인하지 않음 | 403 |
| 관리자의 토큰으로 `DELETE /products/4` | 토큰을 확인하지 않음 | 204 |
| `GET /orders` | 누구에게나 모든 주문 | 고객은 자기 주문만, 관리자는 모든 주문 |

401은 누구인지 확인하지 못했다는 뜻이라 로그인하면 해결돼요. 403은 누구인지 알지만 권한이 없다는 뜻이라, 고객이 다시 로그인해도 상품을 삭제할 수 없어요. 상품을 조회하는 GET은 지금처럼 누구나 보낼 수 있게 둬요.

### 비밀번호를 해시로 저장하기 (6~11쪽)

비밀번호를 그대로 저장하면 데이터베이스에 접속하는 동료나 유출된 백업 파일을 얻은 사람이 바로 읽을 수 있어요. 그래서 비밀번호 대신 해시를 저장해요. 해시는 원래 값으로 되돌릴 수 없게 계산한 값이에요. `password_hash.hash()`를 호출할 때마다 솔트(salt)라는 무작위 값이 섞여서, `shop-pass-1`로 두 번 만든 해시도 서로 달라요. `==`로는 비교할 수 없으니, 저장한 해시에서 솔트를 꺼내 다시 계산하는 `verify()`를 써요. 파일이 바뀌었는지 확인할 때 쓰는 sha256은 계산이 빨라서, 해시가 유출되면 흔한 비밀번호를 짧은 시간에 많이 대입해 볼 수 있어요. Argon2는 한 번 계산할 때마다 메모리 64MiB를 쓰고 3번 반복하기 때문에 대입하는 속도가 느려져요.

### 토큰 발급하기 (12~17쪽)

JWT(JSON Web Token)는 점 두 개로 나뉜 헤더(header), 내용(payload), 서명(signature)으로 이루어져요. 내용에는 사용자 번호 `sub`와 만료 시각 `exp`를 넣어요. 내용은 암호화하지 않아서 비밀 키가 없는 사람도 읽을 수 있으니, 비밀번호나 전화번호는 넣지 마세요. 서명은 `SECRET_KEY`로 계산해요. 누군가 `sub`를 1에서 2로 고치면 서명이 맞지 않아 401을 받아요. 반대로 키가 유출되면 누구의 토큰이든 만들 수 있으니 `.env`에만 적고 Git에 올리지 않아요.

로그인에 실패하면 이름이 없을 때도, 비밀번호가 틀렸을 때도 똑같이 401과 "이름이나 비밀번호가 달라요"를 보내요. 응답이 다르면 누가 가입했는지 알아낼 수 있기 때문이에요. 응답 시간도 비슷하게 맞춰요. 없는 이름일 때 해시 계산을 건너뛰면 있는 이름은 38ms, 없는 이름은 11ms가 걸려서, 시간만 재도 가입한 이름인지 알 수 있어요. 그래서 비교용 해시 `DUMMY_HASH`를 미리 만들어 두고 없는 이름일 때 이 값과 비교해요. 고친 뒤에는 41ms와 40ms로 비슷해졌어요.

### 경로 함수보다 먼저 확인하기 (18~23쪽)

확인하는 코드는 함수 세 개로 나눠 `auth.py`에 적고 `Depends`로 연결해요. `DELETE /products/4`를 보내면 아래 순서로 실행되고, 중간에 401이나 403을 보내면 경로 함수는 실행되지 않아요.

1. `get_token`에서 `Authorization: Bearer …` 헤더의 토큰을 꺼내요. 없으면 401을 보내요.
2. `get_user`에서 서명과 만료 시각을 확인하고, 토큰의 번호로 `users` 테이블을 조회해요. 토큰이 잘못됐거나 사용자가 없으면 401을 보내요.
3. `get_admin`에서 `isAdmin`을 확인해요. 고객이면 403을 보내고, 관리자면 경로 함수를 실행해요.

관리자인지는 토큰에 넣지 않고 요청마다 테이블에서 읽어요. 그래서 `is_admin`을 바꾸면 이미 발급한 토큰으로 보낸 다음 요청부터 적용돼요.

### 자기 주문만 조회하기 (24~25쪽)

로그인했는지만 확인하고 `WHERE user_id = %s`를 빠뜨리면 로그인한 고객 누구나 모든 주문을 봐요. 주문을 저장할 때도 본문의 `userId`는 쓰지 않고, 토큰에서 찾은 `user["id"]`를 넣어요. 9강의 my-shop 화면은 토큰을 보내지 않아서 이제 주문 버튼을 누르면 401을 받아요. 화면에 로그인을 추가하는 방법은 이 강의에서 다루지 않아요.

### 장단점 (10, 23, 34쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| JWT로 로그인 유지 | 로그인 목록을 저장하지 않고 서명과 만료 시각만 확인해요 | 로그아웃해도 토큰이 만료될 때까지 최대 30분 동안 유효해요 |
| 요청마다 `users` 조회 | 권한 변경과 탈퇴가 다음 요청부터 적용돼요 | 로그인이 필요한 요청마다 SELECT를 한 번 더 실행해요 |
| Argon2 해시 | 해시가 유출돼도 비밀번호를 대입하는 속도가 느려요 | 로그인할 때마다 서버가 메모리 64MiB와 계산 시간을 써요 |

### 선택 기준 (33~35쪽)

사용자가 있는 서비스라면 Supabase Auth나 Firebase Auth 같은 인증 서비스를 쓰는 편이 안전해요. 직접 만든 이 코드는 원리를 익히거나 내 컴퓨터에서 연습할 때 쓰고, 운영하려면 아래 기능을 더 만들어야 해요. 인증 서비스를 쓰더라도 누구의 주문인지 확인하는 코드는 직접 작성해요.

| 없는 기능 | 지금 상태 | 운영에 필요한 것 |
| --- | --- | --- |
| 로그인 시도 제한 | 100번 틀린 다음에도 로그인돼요 | 이름과 IP마다 횟수를 세고 429 보내기 |
| HTTPS | http에서는 비밀번호와 토큰이 노출돼요 | 배포할 때 HTTPS만 허용하기 |
| 토큰 무효화 | 로그아웃해도 30분 동안 유효해요 | 로그인 목록이나 무효로 만든 토큰 목록 저장 |
| 비밀번호 규칙 | 연습하기 편하게 8자부터 받아요 | 2단계 인증이 없으면 15자 이상, 유출된 비밀번호 거절 |
| 가입한 이름 숨기기 | 가입할 때 이미 있는 이름이라고 알려요 | 이메일로 확인하고 늘 같은 응답 보내기 |
| 비밀번호 재설정 | 잊어버리면 로그인할 방법이 없어요 | 이메일로 한 번만 쓰는 링크 보내기 |

## 실습

### 1. 로그인하지 않고 상품 삭제하기

`~/shop-api`에서 `uv run fastapi dev`로 서버를 실행하고, 다른 터미널에서 `curl -i -X DELETE localhost:8000/products/4`를 보내요. `204 No Content`가 오고 가위가 삭제돼요. 확인했으면 `Ctrl+C`로 서버를 종료해요.

### 2. 테이블과 패키지 준비하기

새 `shop.sql`을 받으면 12강의 파일을 덮어써요. 이 파일은 서버가 쓰는 `shop_demo`와 테스트가 쓰는 `shop_test`에서 모두 실행해요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/191-fastapi-auth/shop.sql
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
docker exec -i my-pg psql -U postgres -d shop_test < shop.sql
uv add "pwdlib[argon2]" pyjwt
```

### 3. 비밀 키 만들기

`openssl rand -hex 32`를 실행하고, 출력된 64글자를 `.env`에 `SECRET_KEY=출력된_값`처럼 한 줄로 추가해요. 슬라이드에 나온 키는 공개된 값이니 쓰지 마세요. `.env`는 11강에서 `.gitignore`에 적어 두었어요. `.env.example`에는 `SECRET_KEY=여기에_openssl_rand_-hex_32로_만든_값`처럼 이름만 적어요. `settings.py`에는 맨 위에 `from pydantic import Field`를, `dsn` 아래에 `secret_key: str = Field(min_length=32)`를 추가해요. `min_length`는 글자 수만 확인하므로 짧은 단어를 반복한 값도 통과해요. 반드시 명령으로 만든 값을 넣으세요.

### 4. 모델과 auth.py 작성하기

`db.py`의 `ORDER_COLS` 아래에 `USER_COLS = 'id, name, is_admin AS "isAdmin"'`을 추가해요. `models.py` 맨 아래에는 모델 세 개를 추가해요. 응답에 쓰는 `User`에는 비밀번호 필드가 없어요. 아주 긴 값을 해시하느라 서버가 자원을 쓰지 않도록 비밀번호는 128자까지만 받아요.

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

`auth.py`를 새로 만들고 아래 코드 두 개를 이어서 적어요. 두 코드 사이는 두 줄을 비워요. 첫 번째 코드에는 토큰을 만드는 함수와 요청을 확인하는 함수가 있어요. 토큰의 헤더는 보내는 사람이 고칠 수 있으니, 헤더에 적힌 서명 방식을 따르지 않고 `algorithms`에 직접 적어요. `require`를 지정하면 `exp`나 `sub`가 없는 토큰도 401을 받아요.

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

두 번째 코드에서는 가입, 로그인, 내 정보 요청을 처리해요. 같은 이름으로 또 가입하면 데이터베이스의 UNIQUE 규칙 때문에 오류가 나는데, 이 오류를 `except`로 잡아 400을 보내요.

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

`main.py`에는 `import products` 위에 `import auth`를, `app.include_router(products.router)` 위에 `app.include_router(auth.router)`를 추가해요.

### 5. 가입하고 로그인하기

`uv run fastapi dev`로 서버를 다시 실행하고, 다른 터미널에서 한 줄씩 실행해요. `TOKEN=` 뒤에는 바로 앞 응답의 `access_token` 값을 따옴표 없이 붙여 넣어요. 터미널을 새로 열면 `TOKEN`을 다시 저장해야 해요.

```bash
curl -X POST localhost:8000/users -H "Content-Type: application/json" -d '{"name": "haneul", "password": "shop-pass-1"}'
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
curl localhost:8000/users/me -H "Authorization: Bearer $TOKEN"
```

마지막 명령에서 `{"id":1,"name":"haneul","isAdmin":false}`가 나오면 성공이에요. `localhost:8000/docs`의 Authorize 버튼으로도 로그인해 보세요. 9쪽의 `try_hash.py`와 14쪽의 `try_token.py`는 실습에 필요하지 않은 확인용 파일이에요. 실행해 보려면 화면의 코드를 직접 적고, `try_token.py`의 `token`에는 방금 받은 토큰을 넣어요. 확인한 뒤에는 두 파일을 지워요.

### 6. 상품과 주문에 권한 추가하기

`products.py`에서는 `from db` 위에 `from auth import get_admin`을 추가하고 데코레이터 세 줄을 바꿔요. 함수 안의 코드는 바꾸지 않아요.

```python
@router.post("", status_code=201, dependencies=[Depends(get_admin)])
@router.put("/{product_id}", dependencies=[Depends(get_admin)])
@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_admin)])
```

`orders.py`에서는 `from db` 위에 `from auth import get_user`를 추가하고 두 함수를 고쳐요. `create_order`에서는 매개변수와 INSERT 부분만 바꿔요.

```python
@router.get("")
def read_orders(user=Depends(get_user), conn=Depends(get_conn)) -> list[Order]:
    if user["isAdmin"]:
        return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s ORDER BY id"
    return conn.execute(sql, (user["id"],)).fetchall()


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

`boss`로 가입하고 로그인해서 토큰을 `BOSS`에 저장한 뒤, 관리자로 지정하기 전과 후에 같은 DELETE를 보내요. 첫 번째는 403, `UPDATE` 다음에 보낸 두 번째는 204예요.

```bash
curl -X POST localhost:8000/users -H "Content-Type: application/json" -d '{"name": "boss", "password": "shop-pass-1"}'
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl -i -X DELETE localhost:8000/products/4 -H "Authorization: Bearer $BOSS"
docker exec -it my-pg psql -U postgres -d shop_demo -c "UPDATE users SET is_admin = true WHERE name = 'boss'"
curl -i -X DELETE localhost:8000/products/4 -H "Authorization: Bearer $BOSS"
```

### 7. 실패한 테스트 고치기

`uv run pytest`를 실행하면 `11 failed, 3 passed`가 나와요. 실패한 11개에 모두 `assert 401`이 있는지 확인하고, `conftest.py` 맨 아래에 아래 코드를 추가해요.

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

테스트의 매개변수에 fixture 이름을 추가하고 요청에 `headers`를 넣어요. 예를 들어 `test_create_product`는 `def test_create_product(client, admin):`으로 고치고, POST의 `json=…` 뒤에 `headers=admin`을 추가해요. 기대하는 상태 코드는 바꾸지 않아요.

| 파일 | 고칠 테스트 | 추가할 것 |
| --- | --- | --- |
| `test_products.py` | `test_create_product`, `test_bad_price_is_422` | POST에 `headers=admin` |
| `test_orders.py` | `test_create_order`, `test_sold_out_is_400`, `test_qty_limits` | POST와 `/orders`의 GET에 `headers=customer` |
| `test_orders.py` | `test_ordered_product_cannot_be_deleted` | POST에 `headers=customer`, DELETE에 `headers=admin`(매개변수에 둘 다) |

`uv run pytest`에서 `14 passed`가 나오면, `curl -O https://axroadmap.com/decks/191-fastapi-auth/test_auth.py`로 거절해야 하는 요청을 확인하는 테스트 9개를 받아요. 코드를 읽어 보고 `uv run pytest`를 다시 실행해서 `23 passed`를 확인해요.

### 변형: 권한 하나 빠뜨려 보기

`products.py`의 `@router.delete`에서 `, dependencies=[Depends(get_admin)]`을 지워요. 23개 중 어느 테스트가 실패할지 먼저 적고 `uv run pytest`를 실행해요. `test_customer_cannot_change_products`가 `assert 204 == 403`으로 실패하면 지운 코드를 되돌려요. 더 해 보려면 주문 하나를 조회하는 `GET /orders/{order_id}`를 만들어요. 다른 고객의 주문 번호에는 404를 보내고, 테스트도 추가해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv add "pwdlib[argon2]" pyjwt` | 비밀번호 해시와 토큰 패키지 설치하기 |
| `openssl rand -hex 32` | 토큰에 서명할 비밀 키 만들기 |
| `password_hash.verify(password, saved)` | 입력한 비밀번호를 저장된 해시와 비교하기 |
| `jwt.encode(payload, key, algorithm="HS256")` | 서명한 토큰 만들기 |
| `jwt.decode(token, key, algorithms=["HS256"])` | 서명과 만료 시각을 확인하고 내용 꺼내기 |
| `user=Depends(get_user)` | 로그인한 사용자를 함수 안에서 쓰기 |
| `dependencies=[Depends(get_admin)]` | 관리자의 요청만 허용하기 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `401` `Not authenticated` | 토큰이 없거나 `Bearer`를 빠뜨렸어요 | `-H "Authorization: Bearer $TOKEN"`으로 보내고, `echo $TOKEN`으로 변수가 비어 있지 않은지 확인해요 |
| `401` `다시 로그인해 주세요` | 30분이 지났거나 `SECRET_KEY`를 바꿨어요 | `POST /token`으로 토큰을 새로 받아요 |
| 로그인할 때 `422`, `username`에 `Field required` | 본문을 JSON으로 보냈어요 | `-d "username=…" -d "password=…"`로 보내요 |
| `ValidationError … secret_key` | `.env`에 키가 없거나 32자보다 짧아요 | `openssl rand -hex 32`로 만든 값을 넣고 서버를 다시 실행해요 |
| `relation "users" does not exist` | 새 `shop.sql`을 그 데이터베이스에서 실행하지 않았어요 | `shop_demo`와 `shop_test`에서 모두 실행해요 |
| `null value in column "user_id"` | `orders.py`가 아직 12강 코드예요 | 실습 6번처럼 두 함수를 고쳐요 |

`ValidationError`의 `input_value`에는 `.env`에 적은 비밀번호나 키가 나오기도 해요. 질문 글이나 AI 대화에 붙여 넣기 전에 지우세요.

<details>
<summary>강사용: 자료 다시 만들기</summary>

```bash
docker run --name fastapi-lab-191 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55482:5432 -d postgres:18
SHOP_REPO=/저장소/경로 API_PORT=8043 PG_PORT=55482 PG_CONTAINER=fastapi-lab-191 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/verify.py && node ../tools/build_player.js slides fastapi-auth-slides.html
```

- 완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s191`에 있어요. 같은 폴더의 `make_repo.sh`로 `SHOP_REPO` 저장소를 먼저 만들어요.
- 기준 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, pwdlib 0.4.2, PyJWT 2.15.1, pytest 9.2.0, PostgreSQL 18.6, curl 8.7.1. 2026년 12월 23일에 Mac에서 실행했고, 26쪽, 27쪽, 28쪽, 29쪽, 32쪽의 `uv run pytest` 화면만 12월 30일에 Linux에서 다시 실행했어요. 실제 포트는 API 8043, PostgreSQL 55482이고, 화면에는 8000, 5432, `my-pg`, `/Users/haneul`로 바꿔 적었어요.
- `demo.py`는 `shop_demo`와 `shop_test`의 테이블을 지우고 다시 만들어요. 수업에 쓰는 컨테이너에서는 실행하지 마세요. 화면의 키와 토큰은 촬영할 때 만들고 버린 값이에요. 만료된 토큰은 같은 키로 지난 `exp`를 넣어 만들었어요.
- 8쪽의 그대로 저장한 비밀번호는 `auth.py` 한 줄을 바꿔 실행한 결과예요. 5쪽, 19쪽, 34쪽은 설명용 그림이에요.
- 보안 기준은 [FastAPI 공식 문서](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/), OWASP의 [Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [JSON Web Token](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html) Cheat Sheet를 2026년 12월 23일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 12강 · API 테스트](../190-fastapi-testing) · [커리큘럼](../README.md) · [다음: FastAPI 14강 · 테이블 변경 기록과 ORM →](../204-fastapi-orm)

<!-- /curriculum:nav -->
