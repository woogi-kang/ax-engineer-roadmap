# FastAPI 11강 · 파일 나누기와 설정

> 9강까지 쓴 `~/shop-api`의 `main.py` 126줄을 여섯 파일로 나누고, 코드에 적힌 데이터베이스 비밀번호를 `.env`로 옮겨요. 서버를 실행해 둔 채 한 파일씩 옮기고, 그때마다 같은 curl 세 줄을 보내 응답이 바뀌지 않았는지 확인해요. 마지막에는 화면 개발자가 볼 `/docs`에 설명과 본문 예시, 404 응답을 적어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/189-fastapi-structure/fastapi-structure-slides.html) · [PDF 받기](https://axroadmap.com/decks/189-fastapi-structure/fastapi-structure-slides.pdf) | [FastAPI 10강 · 재시도와 중복 방지](../178-retry-idempotency) | [FastAPI 12강 · API 테스트](../190-fastapi-testing) |

<!-- /curriculum:top -->

## 학습 목표

- 함수를 다른 파일로 그대로 옮겼을 때 `NameError`와 circular import 오류가 나는 이유를 설명해요.
- 모델, 데이터베이스 연결, 상품, 주문을 어느 파일에 둘지 정하고, 두 파일이 서로를 불러오지 않게 `import`해요.
- 경로 함수를 `APIRouter`로 옮겨 `app`에 연결하고, 옮길 때마다 같은 curl로 주소와 응답이 그대로인지 확인해요.
- `BaseSettings`로 `.env`를 읽고, `.env` 대신 `.env.example`을 Git에 올려요.
- `/docs`에 설명, 예시, 오류 응답을 적어서 화면 개발자가 코드를 열지 않고도 API를 쓰게 해요.

## 시작하기 전에

- [FastAPI 9강](../137-fastapi-frontend)을 마친 `~/shop-api`에서 이어서 해요. `main.py`에 `CORSMiddleware`와 `get_conn`이 있어야 해요. [8강](../136-fastapi-postgres)에서 쓴 `my-pg` 컨테이너와 `shop_demo` 데이터베이스도 필요해요. 10강의 `~/retry-lab`은 쓰지 않아요.
- 파일을 나누고 `import`하는 방법([파이썬 프로그래밍 17강](../28-python-modules)), 환경 변수와 `.env`([파이썬 프로그래밍 18강](../175-python-cli))를 알고 있어야 해요. 터미널은 두 개를 열어, 하나에서는 `uv run fastapi dev`로 서버를 실행하고 다른 하나에서는 curl로 요청을 보내요. Windows에서는 Git Bash를 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 파일을 나누는 이유 | 3~5 | `main.py`에 섞인 다섯 가지 기능, 함수를 그대로 옮겼을 때의 `NameError`, circular import 오류 |
| 2 · 나눌 구조와 확인 방법 | 6~7 | 여섯 파일과 `import` 방향, 파일을 옮길 때마다 보낼 curl 세 줄 |
| 3 · 모델과 연결 옮기기 | 8~10 | `models.py`, 파일을 저장하는 순서, `db.py` |
| 4 · 라우터로 함수 옮기기 | 11~17 | `APIRouter`와 `include_router`, `prefix`, 빈 문자열 경로, `products.py`, `orders.py`, `/docs`의 묶음 |
| 5 · 비밀번호를 .env로 옮기기 | 18~25 | 컴퓨터마다 다른 값, `uv add pydantic-settings`, `BaseSettings`, `.env`, 빠진 설정의 오류, 환경 변수의 우선순위, `.gitignore`와 `.env.example` |
| 6 · 자주 나는 오류 | 26~29 | 빠뜨린 `include_router`, 두 번 적은 `/products`, `.env`에 잘못 적은 이름, 다른 폴더에서 켠 서버 |
| 7 · 실제 상황 | 30~36 | 레포를 받은 팀원, 바뀐 화면 주소, Git 기록에 남은 비밀번호, 비밀번호 바꾸기, `/docs`에 적는 설명과 예시와 404 |
| 정리 | 37~38 | 오류 해결 표, 고칠 내용과 여는 파일 |

## 핵심 개념

### 실무 상황 (3, 18쪽)

주문 수량 한도를 10개에서 5개로 줄이려고 `main.py`를 열었어요. 한도는 42번째 줄의 모델에 있고, 함께 확인할 주문 함수는 115번째 줄에 있어요. 73줄 떨어진 두 코드 사이에는 이번 수정과 관계없는 상품 함수 다섯 개가 있었어요. 마침 다른 개발자도 같은 파일에서 상품 검색을 고치고 있어서, 두 사람의 수정이 Git에서 충돌하기 쉬웠어요.

커밋하기 전에 파일을 다시 읽다가 7번째 줄에 적힌 `password=cafe1234`도 발견했어요. 그대로 GitHub에 올렸다면 레포를 볼 수 있는 사람 모두에게 데이터베이스 비밀번호가 알려졌을 거예요.

### 배우는 내용 (6쪽)

`main.py`의 코드를 하는 일에 따라 다섯 파일로 옮겨요. `main.py`에는 앱을 만들고 다른 파일을 연결하는 코드만 남아요. 동작은 그대로 두고 코드의 구조만 바꾸는 작업을 리팩터링이라고 해요.

```mermaid
flowchart TB
    M["main.py"]:::hot --> N["products.py"] --> D["models.py"]
    M --> O["orders.py"] --> D
    N --> B["db.py"]
    O --> B
    B --> S["settings.py"] -.-> E[".env"]
    M --> S
```

실선 화살표는 `import` 방향이고, 점선 화살표는 `settings.py`가 읽는 파일을 가리켜요. 상품과 주문 파일은 둘 다 `models.py`와 `db.py`를 불러와요. 다른 파일에서 `main.py`로 돌아오는 화살표는 없어요.

### 필요한 이유 (3, 18, 23쪽)

| | 나누기 전 | 나눈 뒤 |
| --- | --- | --- |
| `main.py` | 126줄 | 23줄 |
| 주문 수량 한도를 고칠 때 | `main.py`의 42번째 줄과 115번째 줄 | `models.py`와 `orders.py` |
| 데이터베이스 비밀번호가 있는 곳 | 코드. Git에 함께 올라가요 | `.env`. Git에서 제외해요 |
| 데이터베이스 설정이 잘못됐을 때 | `DSN`이 틀려도 서버가 켜지고, 요청이 와야 500이 나요 | `DSN`이 빠지면 서버가 켜지지 않아요. 비밀번호가 틀렸다면 전처럼 요청이 와야 500이 나요 |

### 함수를 그대로 옮겼을 때의 오류 (4~5쪽)

상품 함수를 `products.py`로 옮기면 저장하자마자 `NameError: name 'app' is not defined`가 나요. 함수 위의 `@app.get`에 `app`이 필요한데, `app`은 `main.py`에 있기 때문이에요.

`products.py`에서 `app`을 불러와도 해결되지 않고 `ImportError`로 바뀌어요. 파이썬은 파일을 위에서부터 실행해요. `main.py`를 실행하다가 `import products`를 만나면 `products.py`로 넘어가고, `products.py`는 다시 `main.py`에서 `app`을 찾아요. 그런데 `main.py`는 아직 `import` 줄까지만 실행돼서 `app`이 없어요. 두 파일이 이렇게 서로를 불러오는 것을 circular import라고 해요.

### 한 파일씩 옮기고 확인하기 (7~10쪽)

`include_router`를 빠뜨리거나 `/products`를 두 번 적어도 서버는 오류 없이 켜져요. 요청을 보내 404를 받고 나서야 잘못을 알게 돼요. 여섯 파일을 한꺼번에 나눈 뒤 확인하면 어디에서 틀렸는지 찾기 어려워서, 한 파일을 옮길 때마다 같은 요청을 보내요.

상품 목록, 없는 9번 상품, 품절된 볼펜 주문을 요청하면 각각 200, 404, 400이 와요. 세 요청은 상품 함수와 주문 함수, 데이터베이스 연결을 모두 거치면서도 테이블을 바꾸지 않아서, 몇 번을 보내도 응답이 같아요. 그래서 파일을 옮긴 뒤의 응답이 옮기기 전과 글자까지 같은지 비교해요.

옮기는 순서는 `models.py`, `db.py`, `products.py`, `orders.py`, `settings.py`예요. 상품과 주문 파일에서 불러올 두 파일부터 만들고, 비밀번호를 옮기는 `settings.py`는 파일을 다 나눈 뒤에 만들어요. 단계마다 새 파일을 먼저 저장하고 `main.py`를 나중에 저장해요. `main.py`부터 저장하면 `ModuleNotFoundError`로 서버가 멈추지만, 빠진 파일을 저장하면 자동으로 다시 시작돼요.

### APIRouter로 경로 나누기 (11~16쪽)

`APIRouter`는 경로 함수를 모아 두는 객체예요. `app` 없이도 만들 수 있어서 `products.py`가 `main.py`를 불러오지 않아도 돼요. 쓰는 방법은 `app`과 같고, `main.py`에서 `app.include_router(products.router)`를 실행하면 모아 둔 경로가 `app`에 추가돼요.

`prefix="/products"`는 이 라우터의 모든 경로 앞에 붙어서, 함수 위에는 그 뒤에 올 부분만 적어요. 9강과 주소가 같으려면 상품 목록의 경로에 빈 문자열을 적어야 해요. `@router.get("")`은 `/products`, `@router.get("/{product_id}")`는 `/products/{product_id}`가 돼요. 빈 문자열 대신 `"/"`를 적으면 주소가 `/products/`로 바뀌고, `/products`로 보낸 요청에는 상품 대신 307이 와요. 브라우저는 307을 받으면 새 주소로 다시 요청하지만 curl은 그러지 않아요(13쪽).

### 설정을 코드 밖에 두기 (18~25, 31~33쪽)

경로 함수와 SQL은 어느 컴퓨터에서나 같지만, 데이터베이스 주소와 비밀번호는 컴퓨터마다 달라요. 그래서 이런 값은 `.env`에 적고, `pydantic-settings` 패키지의 `BaseSettings`로 읽어요. `BaseSettings`를 상속한 클래스에 필드 이름과 타입을 적으면 환경 변수, `.env`, 기본값 순서로 값을 찾아요. 어디에도 `dsn`이 없으면 빠진 필드 이름이 오류로 나오고 서버가 켜지지 않아요. 값이 있는지, 타입이 맞는지만 검사하니 비밀번호가 맞는지는 데이터베이스에 연결하는 첫 요청에서 알게 돼요.

`.env`로 옮기기 전에 커밋한 `main.py`에는 비밀번호가 그대로 남아 있어요. 레포를 받은 사람이 `git show`로 지난 커밋을 열면 보이니, GitHub에 올린 적이 있다면 데이터베이스의 비밀번호부터 바꿔요. 파이썬 코드는 그대로 두고 `.env`에 적은 비밀번호만 새 값으로 고치면 돼요.

### /docs에 설명과 오류 응답 적기 (34~36쪽)

FastAPI는 함수 이름과 타입을 읽어 `/docs`를 만들어요. 타입에 드러나지 않는 내용은 직접 적어요. 주소가 하는 일은 `summary`와 `description`에, 본문 예시는 `Field`의 `examples`에, 함수 안에서 `raise`로 보내는 404는 `responses`에 적어요. 세 가지 모두 문서에만 나오고 서버의 동작은 바꾸지 않아요. `examples`에 `젤펜세트`를 적어 둬도 `name`을 빼고 요청하면 422가 와요. 실제로 404를 보내는 것은 함수 안의 `raise HTTPException`이에요. `if product is None:`과 `raise`를 지우면 문서에는 404가 남아 있어도 실제로는 500이 와요. 함수를 고칠 때 `responses`도 함께 확인하세요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 기능별로 파일 나누기 | 상품과 주문을 서로 다른 파일에서 고쳐서 충돌이 줄어요 | 응답에 열 하나를 추가할 때도 `db.py`와 `models.py`를 모두 열어야 해요. 라우터 연결을 빠뜨리면 요청을 보내야 알게 돼요 |
| `BaseSettings`와 `.env` | 컴퓨터마다 다른 값을 코드 수정 없이 바꾸고, 빠진 값은 서버를 켤 때 알게 돼요 | 레포를 받은 사람마다 `.env`를 만들어야 해요. `.env`를 고친 뒤에는 서버를 직접 다시 켜야 해요 |
| `/docs`에 `responses` 적기 | 화면 개발자가 파이썬 코드를 열지 않고 오류 화면을 준비해요 | 함수와 따로 고쳐야 해서, 한쪽만 바꾸면 문서와 실제 응답이 달라져요 |

### 선택 기준 (18, 24, 38쪽)

- 경로 함수가 두세 개인 연습용 서버는 한 파일로도 충분해요. 두 사람이 함께 고치거나 관련된 코드를 찾느라 파일을 오르내리게 되면 기능별로 나눠요. 여섯 파일 정도면 한 폴더에 둬요. 라우터가 많아지면 FastAPI 공식 문서처럼 `app` 폴더 안에 `routers` 폴더를 따로 만드는 구조를 참고해요.
- 데이터베이스 주소, 비밀번호, 허용할 화면의 출처처럼 컴퓨터마다 다르거나 공개하면 안 되는 값은 설정으로 빼요. 주문 수량 한도처럼 어디서나 같아야 하는 규칙은 코드에 둬요. 내 컴퓨터에서는 `.env`를 쓰고, 배포한 서버에서는 환경 변수로 값을 넣어요.

## 실습

### 1. 기준 응답 받아 두기

서버를 실행하기 전에 상품과 주문을 처음 상태로 되돌려요. 8강에서 받은 `shop.sql`을 다시 실행하면 그동안 등록한 상품과 주문은 지워져요.

```bash
cd ~/shop-api
docker start my-pg
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
uv run fastapi dev
```

다른 터미널에서 요청 세 개를 보내고 응답을 적어 둬요.

```bash
curl localhost:8000/products
curl localhost:8000/products/9
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 2, "qty": 1}'
```

```
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},{"id":2,"name":"볼펜","price":5000,"soldOut":true},{"id":3,"name":"필통","price":5500,"soldOut":false},{"id":4,"name":"가위","price":4800,"soldOut":false}]
{"detail":"9번 상품은 없어요"}
{"detail":"볼펜 상품은 품절이에요"}
```

실습 6까지 서버를 종료하지 마세요. **새 파일을 먼저 저장하고 `main.py`를 나중에** 저장해요. 실습 하나를 마칠 때마다 위의 세 줄을 다시 보내서 응답이 같은지, 서버 로그에 `200`, `404`, `400`이 남는지 확인해요.

### 2. models.py

`models.py`를 만들고 맨 위에 아래 줄을 적어요. 그다음 `main.py`의 클래스 네 개(`ProductIn`, `Product`, `OrderIn`, `Order`)를 잘라서 그 아래에 붙여 넣고 저장해요.

```python
from pydantic import BaseModel, Field
```

`main.py`에서는 `app = FastAPI()` 위의 `import`를 아래처럼 바꿔요. `DSN`과 `PRODUCT_COLS`, `ORDER_COLS`는 아직 그대로 둬요.

```python
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from psycopg.rows import dict_row

from models import Product, ProductIn, Order, OrderIn
```

### 3. db.py 만들기

```python
import psycopg
from psycopg.rows import dict_row

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"

PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, product_id AS "productId", qty, status'


def get_conn():
    with psycopg.connect(DSN, row_factory=dict_row) as conn:
        yield conn
```

`main.py`에서 `DSN`, `PRODUCT_COLS`, `ORDER_COLS`, `get_conn`을 지우고 맨 위를 아래처럼 바꿔요.

```python
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from db import PRODUCT_COLS, ORDER_COLS, get_conn
from models import Product, ProductIn, Order, OrderIn
```

### 4. products.py

`products.py`를 만들고 맨 위에 아래 코드를 적어요. 그 아래에 `main.py`의 상품 함수 다섯 개를 잘라서 붙여 넣어요.

```python
import psycopg
from fastapi import APIRouter, Depends, HTTPException

from db import PRODUCT_COLS, get_conn
from models import Product, ProductIn

router = APIRouter(prefix="/products", tags=["상품"])
```

함수 위의 `@app` 다섯 줄을 표처럼 고쳐요. 함수 본문은 그대로 둬요.

| 고치기 전 | 고친 뒤 |
| --- | --- |
| `@app.get("/products")` | `@router.get("")` |
| `@app.get("/products/{product_id}")` | `@router.get("/{product_id}")` |
| `@app.post("/products", status_code=201)` | `@router.post("", status_code=201)` |
| `@app.put("/products/{product_id}")` | `@router.put("/{product_id}")` |
| `@app.delete("/products/{product_id}", status_code=204)` | `@router.delete("/{product_id}", status_code=204)` |

`main.py`에서는 상품 함수 다섯 개를 지우고 맨 위를 바꿔요.

```python
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import products
from db import PRODUCT_COLS, ORDER_COLS, get_conn
from models import Order, OrderIn
```

`app.add_middleware(…)` 바로 아래에 이 줄을 추가해요. 주문 함수가 아직 `main.py`에 있어도 세 요청의 응답은 그대로예요.

```python
app.include_router(products.router)
```

### 5. orders.py

`orders.py`를 만들고 맨 위에 아래 코드를 적은 다음, 주문 함수 두 개를 잘라서 붙여 넣어요.

```python
from fastapi import APIRouter, Depends, HTTPException

from db import PRODUCT_COLS, ORDER_COLS, get_conn
from models import Order, OrderIn

router = APIRouter(prefix="/orders", tags=["주문"])
```

| 고치기 전 | 고친 뒤 |
| --- | --- |
| `@app.get("/orders")` | `@router.get("")` |
| `@app.post("/orders", status_code=201)` | `@router.post("", status_code=201)` |

`main.py`에는 아래 코드만 남겨요.

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import products
import orders

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(orders.router)


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}
```

### 6. settings.py와 .env

`~/shop-api`에서 `uv add pydantic-settings`를 실행해요. `fastapi[standard]`를 설치할 때 이 패키지도 함께 설치돼서, 새로 설치했다는 `+` 줄은 나오지 않아요. 그래도 우리 코드에서 직접 `import`하는 패키지는 `pyproject.toml`에 적어 둬야, 나중에 `fastapi[standard]`에서 빠져도 계속 설치돼요.

VS Code에서 `.env`를 만들어요. `cafe1234`는 연습용 컨테이너의 비밀번호예요. 실제로 운영하는 데이터베이스에는 이 값을 쓰지 마세요.

```dotenv
DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"
ALLOW_ORIGIN=http://localhost:5173
```

`settings.py`를 만들어요.

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    dsn: str
    allow_origin: str = "http://localhost:5173"


settings = Settings()
```

`db.py`와 `main.py`에 적었던 값을 `settings`에서 읽도록 바꿔요. 두 파일 모두 다른 `import` 아래에 `from settings import settings`를 추가하고, `db.py`의 `DSN = …` 줄은 지워요. 저장한 다음 세 요청을 다시 보내 실습 1의 응답과 같은지 확인해요.

| 파일 | 고치기 전 | 고친 뒤 |
| --- | --- | --- |
| `db.py` | `psycopg.connect(DSN, row_factory=dict_row)` | `psycopg.connect(settings.dsn, row_factory=dict_row)` |
| `main.py` | `allow_origins=["http://localhost:5173"],` | `allow_origins=[settings.allow_origin],` |

### 7. .gitignore와 .env.example

`uv init`이 만든 `.gitignore`에는 `.env`가 없어요. `.gitignore`를 열어 맨 아래에 `.env` 한 줄을 추가하고, `.env.example`을 만들어요.

```dotenv
DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=여기에_비밀번호"
ALLOW_ORIGIN=http://localhost:5173
```

`git status --short`의 결과에 `.env.example`이 있고 `.env`가 없으면 돼요. `.env`를 이미 커밋했다면 `git rm --cached .env`로 Git에서 빼고, 데이터베이스의 비밀번호도 바꿔요.

### 8. /docs 다듬기

`localhost:8000/docs`에서 `GET /products/{product_id}`를 펼치면 제목은 `Read Product`이고 응답은 200과 422뿐이에요. 9번 상품을 요청하면 404가 오지만 문서에는 나와 있지 않아요. 먼저 `models.py`에서 `ProductIn`의 두 줄을 바꾸고, 맨 아래에 클래스 하나를 추가해요.

```python
    name: str = Field(examples=["젤펜세트"])
    price: int = Field(gt=0, examples=[5500])
```

```python
class ErrorBody(BaseModel):
    detail: str = Field(examples=["9번 상품은 없어요"])
```

`products.py`에서는 `from models` 줄에 `ErrorBody`를 추가하고(`from models import ErrorBody, Product, ProductIn`), `@router.get("/{product_id}")` 한 줄을 아래처럼 바꿔요.

```python
@router.get(
    "/{product_id}",
    summary="상품 하나 보기",
    description="목록에서 받은 id를 주소에 넣어요. 품절인 상품도 보여 줘요.",
    responses={404: {"model": ErrorBody, "description": "그 번호의 상품이 없어요"}},
)
```

`/docs`를 새로고침하면 제목과 설명, 404가 나오고 `POST /products`의 예시는 `젤펜세트`와 `5500`으로 바뀌어요. 세 요청의 응답은 실습 1과 같아요. `POST /products`에서 Execute까지 누르면 상품이 하나 추가되니 응답을 비교하기 전에는 누르지 마세요. 추가한 코드는 지우지 않아도 돼요. 다음 강의 화면에는 이 코드가 없어서 줄 번호만 조금 달라요.

### 변형: 설정 이름을 틀리게 적기

`.env`의 `DSN`을 `DB_DSN`으로 바꿔 저장하고, 서버가 바로 멈출지 예상해 보세요. `fastapi dev`는 파이썬 파일의 변경만 감지하기 때문에 실행 중인 서버는 멈추지 않아요. `Ctrl+C`로 종료하고 다시 실행하면 `2 validation errors for Settings`가 나와요. `dsn`에는 `Field required`, `db_dsn`에는 `Extra inputs are not permitted`가 적혀 있어요. 오류의 `input_value`에는 `.env`에 적은 비밀번호까지 나오니, 이 화면을 질문 글에 올릴 때는 비밀번호를 지우세요. 확인이 끝나면 이름을 `DSN`으로 되돌리고 서버를 다시 실행해요.

## 명령어 요약

| 명령이나 코드 | 하는 일 |
| --- | --- |
| `router = APIRouter(prefix="/products", tags=["상품"])` | 경로를 모을 라우터를 만들어요 |
| `app.include_router(products.router)` | 라우터의 경로를 `app`에 추가해요 |
| `uv add pydantic-settings` | 설정을 읽는 패키지를 `pyproject.toml`에 추가해요 |
| `Field(gt=0, examples=[5500])` | `/docs`에 나올 본문 예시를 정해요 |
| `responses={404: {"model": ErrorBody}}` | `raise`로 보내는 404를 `/docs`에 적어요 |
| `ALLOW_ORIGIN=http://localhost:3000 uv run fastapi dev` | 이번에 실행하는 서버에만 다른 값을 넣어요(Mac, Git Bash) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `NameError: name 'app' is not defined` | 옮긴 함수에 `@app`이 남아 있어요 | `@router`로 바꿔요 |
| `ImportError: cannot import name 'PRODUCT_COLS' from 'main'` (뒤에 `consider renaming` 또는 `circular import`) | `products.py`가 `main.py`를 불러와요 | `main` 대신 `db`와 `models`에서 불러오고 `APIRouter`를 써요 |
| `ModuleNotFoundError: No module named 'models'` | `main.py`를 먼저 저장했거나 파일 이름이 달라요 | `models.py`를 저장하면 서버가 다시 시작돼요 |
| 주문이 422이고 `"loc":["query","order"]`가 보여요 | `OrderIn`을 `import`하지 않았어요. 서버는 켜져요 | `from models import`에 `OrderIn`을 추가해요 |
| 404 `{"detail":"Not Found"}` | `include_router`를 빠뜨렸거나 `/products`를 두 번 적었어요 | `/docs`에서 실제 주소를 확인하고 고쳐요 |
| `307 Temporary Redirect` 또는 `405 Method Not Allowed` | 경로에 `""` 대신 `"/"`를 적었어요 | `@router.get("")`으로 고쳐요 |
| `ValidationError`와 `dsn` 아래 `Field required` | `.env`가 없거나 다른 폴더에서 서버를 켰어요 | `~/shop-api`에서 실행하고, `ls -a`로 `.env`가 있는지 확인해요 |
| `Extra inputs are not permitted` | `.env`에 `settings.py`에 없는 이름이 있어요 | 필드 이름과 똑같이 고치거나 `settings.py`에 필드를 추가해요 |
| `.env`를 고쳤는데 값이 그대로예요 | 서버를 켤 때 한 번만 읽어요 | `Ctrl+C`로 종료하고 다시 실행해요. 그래도 같으면 같은 이름의 환경 변수가 있는지 확인해요 |

## 강사용

<details>
<summary>만드는 파일과 실행 환경</summary>

- 다시 만들 때는 `python3 tools/demo.py`, `tools/polish.py`, `tools/gen.py slides`, `tools/practice.py`, `tools/verify.py`, `tools/replay.py` 순서로 실행해요. 화면 검사, 플레이어, PDF는 [강의 제작 절차](../COURSE-WORKFLOW.md)의 2절 명령으로 만들어요. `demo.py`는 파일을 하나씩 나누며 서버, psql, git을 실행해 `out/res.json`에, `polish.py`는 34~36쪽의 코드를 실행해 `out/polish.json`에 저장해요. `/docs` 사진 두 장은 `docs.cjs`가 Chromium으로 찍고, `swagger.cjs`는 Swagger UI의 글자를 읽어요. `gen.py`는 `base.py`, `slides1.py`, `slides2.py`를 읽어 슬라이드를 만들고, `practice.py`는 실행 결과로 `practice.json`을 만들어요. `verify.py`는 구성 표, README 코드, 슬라이드 파일을 대조하고, `replay.py`는 이 README의 코드만으로 9강 완성 코드를 11강 완성 코드까지 바꿔 봐요.
- 버전: FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, pydantic-settings 2.16.4, Starlette 1.11.2, Uvicorn 0.58.0, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1. 2026-12-23에 macOS에서 실행했어요. Windows Git Bash에서는 실행해 보지 못했어요.
- 시작 코드는 131강 `tools/shop-api-steps`의 `s137`, 완성 코드는 `s189`예요. 중간 코드는 `demo.py`가 두 코드에서 잘라 만들고, 파일을 옮길 때마다 세 요청의 응답과 `/openapi.json`의 주소가 처음과 같은지 확인해요.
- 실제 포트는 8041과 55480, 컨테이너는 `fastapi-lab-189`였고 슬라이드에는 8000, 5432, `my-pg`로 적었어요. `API_PORT`, `PG_PORT`, `PG_CONTAINER`, `UV`, `SHOP_REPO`로 바꿔요. `/docs`를 찍으려면 `NODE_PATH`에 playwright가 있어야 하고, `SKIP_DOCS=1`이면 건너뛰어요. `demo.py`는 `products`와 `orders` 테이블을 지우고 다시 만들어요. 33쪽 장면에서는 `postgres`의 비밀번호를 잠시 바꿨다가 `cafe1234`로 되돌려요. 수업용 데이터가 있는 데이터베이스에서는 실행하지 마세요.
- 34~36쪽은 2026-12-30에 Linux에서 실행했어요(PostgreSQL 18.7, 나머지 버전은 같아요). 공식 문서의 Path Operation Configuration, Declare Request Example Data, Additional Responses in OpenAPI를 확인했어요. `/docs`는 브라우저로 찍지 않고, 실제 `openapi.json`을 Swagger UI 5.36.0에 넣어 나온 글자로 다시 그렸어요. `polish.py`에는 npm의 `swagger-ui-dist@5`와 `jsdom`이 `NODE_PATH`에 있어야 해요. 실습 8의 코드는 `s189`에 넣지 않았어요. 넣은 채로 12강과 13강, 15~19강의 테스트를 실행해 모두 통과하는지 확인했어요. 14강은 복사본의 `products.py`를 통째로 바꾸니 영향이 없어요.
- 실행 결과가 아닌 설명 그림은 3쪽 줄 그림, 5쪽 순서, 6쪽 여섯 파일, 18쪽 표예요. 30쪽은 한 컴퓨터에서 레포를 따로 복제해 얻었어요. 노트에는 이름만 적은 것: 공식 문서의 `app/routers` 폴더, `lru_cache`로 설정을 한 번만 만드는 방법, psql의 `\password`, docstring으로 적는 긴 설명.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 10강 · 재시도와 중복 방지](../178-retry-idempotency) · [커리큘럼](../README.md) · [다음: FastAPI 12강 · API 테스트 →](../190-fastapi-testing)

<!-- /curriculum:nav -->
