# FastAPI 11강 · 파일 나누기와 설정

> 9강까지 만든 `~/shop-api`는 모델, 데이터베이스 연결, 상품과 주문, 비밀번호가 `main.py` 한 파일에 있어요. 이번 강의는 서버를 켜 둔 채로 이 파일을 여섯 개로 나누고, 비밀번호를 `.env`로 옮겨요. 한 파일을 옮길 때마다 같은 curl 세 줄을 보내서 고객이 받는 답이 그대로인지 확인해요. 10강의 `~/retry-lab`은 쓰지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/189-fastapi-structure/fastapi-structure-slides.html) · [PDF 받기](https://axroadmap.com/decks/189-fastapi-structure/fastapi-structure-slides.pdf) | [FastAPI 10강 · 재시도와 중복 방지](../178-retry-idempotency) | [FastAPI 12강 · API 테스트](../190-fastapi-testing) |

<!-- /curriculum:top -->

## 학습 목표

- 함수를 그대로 옮기면 왜 `NameError`와 circular import로 막히는지 설명해요.
- 모델, 연결, 상품, 주문을 어느 파일에 둘지 정하고, 불러오는 방향이 한쪽으로만 쇼핑몰 해요.
- `APIRouter`로 경로 함수를 옮기고 `include_router`로 `app`에 붙여요.
- 옮길 때마다 같은 curl을 보내 주소와 답이 그대로인지 확인해요.
- `BaseSettings`로 `.env`를 읽고, 빠진 값이 있으면 서버가 켜질 때 알아요.
- `.env`는 Git에서 빼고 `.env.example`에 이름만 남겨요.
- `/docs`에 설명, 예시, 오류 응답을 적어 화면을 만드는 사람이 문서만 보고 쓰게 해요.

## 시작하기 전에

- [FastAPI 9강](../137-fastapi-frontend)을 마친 `~/shop-api`에서 이어서 해요. `main.py`에 `CORSMiddleware`와 `get_conn`이 있으면 돼요.
- `my-pg` 컨테이너와 `shop_demo` 데이터베이스([FastAPI 8강](../136-fastapi-postgres)), 파일을 나누고 `import`하기([파이썬 프로그래밍 17강](../28-python-modules)), 환경 변수와 `.env`([18강](../175-python-cli))를 배운 것으로 써요.
- 터미널은 둘을 써요. 서버(`uv run fastapi dev`)와 고객(curl)이에요. Windows는 Git Bash에서 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 파일을 나누나요 | 3~5 | 한 파일에 섞인 다섯 가지 일, 그대로 옮긴 함수의 `NameError`, 서로 기다리는 circular import |
| 2 · 큰 그림 | 6~7 | 여섯 파일과 불러오는 방향, 단계마다 보낼 curl 세 줄 |
| 3 · 모델과 연결 옮기기 | 8~10 | `models.py`, 저장하는 순서, `db.py` |
| 4 · 라우터로 함수 옮기기 | 11~17 | `APIRouter`와 `include_router`, `prefix`, 빈 글자 경로, `products.py`, `orders.py`, `/docs`의 묶음 |
| 5 · 비밀번호를 .env로 | 18~25 | 컴퓨터마다 다른 값, `uv add pydantic-settings`, `BaseSettings`, `.env`, 켤 때 나는 오류, 환경 변수가 먼저, `.gitignore`와 `.env.example` |
| 6 · 자주 나는 오류 | 26~29 | 빼먹은 `include_router`, 두 번 적은 `/products`, 틀린 이름, 다른 폴더 |
| 7 · 실제 상황 | 30~36 | 팀원이 받은 레포, 화면 주소 바꾸기, 기록에 남은 비밀번호, 비밀번호 바꾸기, `/docs`에 적는 설명과 예시와 404 |
| 정리 | 37~38 | 막힐 때 보는 표, 고칠 일과 여는 파일 |

## 핵심 개념

```mermaid
flowchart TB
    M["main.py"]:::hot --> N["products.py"] --> D["models.py"]
    M --> O["orders.py"] --> D
    N --> B["db.py"]
    O --> B
    B --> S["settings.py"] -.-> E[".env"]
    M --> S
```

화살표는 "불러와요(import)"예요. 상품과 주문 파일은 둘 다 `models.py`와 `db.py`를 불러와요. 거꾸로 돌아오는 화살표는 없어요.

### 함수를 그대로 옮기면 왜 막히나요? (3~5쪽)

상품 함수 위에는 `@app.get`이 있고, `app`은 `main.py`에 있어요. 함수만 `products.py`로 옮기면 `app`이 없어서 `NameError`예요. 그럼 `products.py`에서 `from main import app`을 하면 될 것 같은데, 이번에는 `ImportError`예요. 파이썬은 파일을 위에서부터 실행해요. `main.py`는 `import products`에서 멈춰 `products.py`를 읽으러 가고, `products.py`는 아직 만들지 않은 `app`을 `main.py`에서 찾아요. 두 파일이 서로 기다리는 이 모양이 circular import예요.

### APIRouter는 무엇을 바꾸나요? (11~16쪽)

`APIRouter`는 경로를 모아 두는 상자예요. `app`이 없어도 만들 수 있어서 `products.py`가 `main.py`를 몰라도 돼요. 붙이는 일은 `main.py`가 `app.include_router(products.router)`로 해요.

`prefix="/products"`는 상자에 담긴 모든 경로 앞에 붙어요. 함수 위에는 뒷부분만 적어요. `@router.get("/{product_id}")`의 실제 주소는 9강과 같은 `/products/{product_id}`이고, `@router.get("")`은 `/products`예요.

`""`가 어색하다고 `"/"`를 적으면 주소가 `/products/`로 바뀌고, `/products`에는 307이 와요(13쪽).

### 왜 한 단계마다 curl을 보내나요? (7~10쪽)

`include_router`를 빼먹거나 `/products`를 두 번 적어도 서버는 오류 없이 켜져요. 요청을 보내야 404가 보여요. 여섯 파일을 한꺼번에 나누고 확인하면 어디서 틀렸는지 찾기 어려우니, 하나 옮기고 하나 확인해요. 하는 일은 그대로 두고 코드의 자리와 모양만 바꾸는 일을 리팩터링이라고 해요.

### 설정은 왜 코드 밖에 두나요? (18~25쪽)

경로 함수와 SQL은 어느 컴퓨터에서나 같아야 하지만, 데이터베이스 주소와 비밀번호는 컴퓨터마다 달라요. `BaseSettings`는 칸 이름과 타입을 보고 환경 변수, `.env`, 기본값 순서로 값을 찾아요. 기본값이 없는 `dsn`을 못 찾으면 서버가 켜지지 않아요. 값이 있는지와 타입만 보니, 비밀번호가 맞는지는 첫 요청에서 알아요.

`.env`로 옮겨도 이미 커밋한 `main.py`에는 비밀번호가 남아서 `git show`로 볼 수 있어요. 올린 적이 있는 비밀번호는 바꿔요(32~33쪽).

### /docs에 손으로 적을 것은 무엇인가요? (34~36쪽)

`/docs`는 함수 이름과 타입을 읽어 저절로 만들어져요. 타입만 보고는 알 수 없는 세 가지는 손으로 적어요. 이 주소가 하는 일, 우리 상품으로 채운 본문 예시, 함수 안에서 `raise`로 보내는 404예요. 각각 `summary`와 `description`, `examples`, `responses`에 적어요.

셋 다 문서에만 쓰여요. `examples`에 `젤펜세트`를 적어도 `name`을 빼고 보내면 422가 와요. `responses`에 404를 적어도 404를 보내는 것은 `raise HTTPException`이에요. `if product is None:`과 `raise` 두 줄을 지우면 문서에는 404가 남는데 고객은 500을 받아요. 그러니 함수를 고칠 때 이 줄도 같이 봐요.

## 실습

### 1. 기준 답 받아 두기

서버를 켜기 전에 상품과 주문을 처음 상태로 돌려요. 8강에서 받은 `shop.sql`을 다시 넣으면 그동안 등록한 상품과 주문은 지워져요.

```bash
cd ~/shop-api
docker start my-pg
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
uv run fastapi dev
```

다른 터미널에서 세 줄을 보내고 답을 적어 둬요. 셋 다 표를 바꾸지 않아서 몇 번을 보내도 답이 같아요.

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

2단계부터 5단계까지는 서버를 끄지 않아요. **새 파일을 먼저 저장하고 `main.py`를 나중에** 저장해요. 단계가 끝날 때마다 이 세 줄을 다시 보내서 답이 같은지, 서버 터미널에 `200`, `404`, `400`이 찍히는지 봐요.

### 2. models.py

`models.py`를 만들고 이 줄을 맨 위에 적어요. 그 아래에 `main.py`의 클래스 네 개(`ProductIn`, `Product`, `OrderIn`, `Order`)를 잘라서 그대로 붙여요. `models.py`를 저장한 다음 `main.py`로 가요.

```python
from pydantic import BaseModel, Field
```

`main.py`에는 클래스 네 개가 없어야 해요. `app = FastAPI()` 위를 이렇게 바꿔요. `DSN`과 열 이름 세 줄은 아직 그대로 둬요.

```python
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from psycopg.rows import dict_row

from models import Product, ProductIn, Order, OrderIn
```

### 3. db.py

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

`main.py`에서 `DSN`, `PRODUCT_COLS`, `ORDER_COLS`, `get_conn`을 지우고 맨 위를 이렇게 바꿔요.

```python
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from db import PRODUCT_COLS, ORDER_COLS, get_conn
from models import Product, ProductIn, Order, OrderIn
```

### 4. products.py

`products.py`를 만들고 맨 위에 이 일곱 줄을 적어요. 그 아래에 `main.py`의 상품 함수 다섯 개를 잘라 붙여요.

```python
import psycopg
from fastapi import APIRouter, Depends, HTTPException

from db import PRODUCT_COLS, get_conn
from models import Product, ProductIn

router = APIRouter(prefix="/products", tags=["상품"])
```

함수 위의 다섯 줄만 고쳐요. 함수 본문은 그대로예요.

| 고치기 전 | 고친 뒤 |
| --- | --- |
| `@app.get("/products")` | `@router.get("")` |
| `@app.get("/products/{product_id}")` | `@router.get("/{product_id}")` |
| `@app.post("/products", status_code=201)` | `@router.post("", status_code=201)` |
| `@app.put("/products/{product_id}")` | `@router.put("/{product_id}")` |
| `@app.delete("/products/{product_id}", status_code=204)` | `@router.delete("/{product_id}", status_code=204)` |

`main.py`에서 상품 함수 다섯 개를 지우고 맨 위를 바꿔요.

```python
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import products
from db import PRODUCT_COLS, ORDER_COLS, get_conn
from models import Order, OrderIn
```

`app.add_middleware(…)` 바로 아래에는 이 줄을 더해요.

```python
app.include_router(products.router)
```

주문 함수가 아직 `main.py`에 있어도 세 줄의 답은 그대로예요.

### 5. orders.py

`orders.py`의 맨 위예요. 그 아래에 주문 함수 두 개를 잘라 붙여요.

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

이제 `main.py`는 이것만 남아요.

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

```bash
uv add pydantic-settings
```

새로 받은 패키지가 없어서 `+`로 시작하는 줄이 안 나와요. `fastapi[standard]`에 이미 딸려 와 있었어요. 그래도 우리 코드가 직접 `import`하는 패키지라 `pyproject.toml`에 적어 둬요. 나중에 `fastapi[standard]`가 이 패키지를 빼도 우리 코드는 그대로 돌아요.

VS Code에서 `.env`를 만들어요. `cafe1234`는 연습용 컨테이너의 비밀번호예요. 실제로 쓰는 데이터베이스에는 화면에 나온 값을 쓰지 않아요.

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

`db.py`와 `main.py`는 값을 적는 대신 `settings`에서 꺼내 써요. 두 파일 모두 다른 `import` 아래에 `from settings import settings`를 더하고, `db.py`의 `DSN = …` 줄은 지워요.

| 파일 | 고치기 전 | 고친 뒤 |
| --- | --- | --- |
| `db.py` | `psycopg.connect(DSN, row_factory=dict_row)` | `psycopg.connect(settings.dsn, row_factory=dict_row)` |
| `main.py` | `allow_origins=["http://localhost:5173"],` | `allow_origins=[settings.allow_origin],` |

세 줄을 다시 보내 1단계의 답과 같으면 다 옮긴 거예요.

### 7. .gitignore와 .env.example

`uv init`이 만든 `.gitignore`에는 `.env`가 없어요. VS Code로 `.gitignore`를 열어 맨 아래에 `.env` 한 줄을 더해요. 그다음 `.env.example`을 만들어요.

```dotenv
DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=여기에_비밀번호"
ALLOW_ORIGIN=http://localhost:5173
```

`git status --short`를 치면 목록에 `.env.example`은 있고 `.env`는 없어야 해요. 이미 커밋한 적이 있는 `.env`라면 `git rm --cached .env`로 빼고, 적혀 있던 비밀번호를 바꿔요.

### 8. /docs 다듬기

`localhost:8000/docs`에서 `GET /products/{product_id}`를 펼쳐요. 제목은 `Read Product`이고 응답은 200과 422뿐이에요. 9번을 물으면 404가 오는데 문서에는 없어요. `models.py`부터 고쳐요. `ProductIn`의 두 줄을 바꾸고, 클래스 하나를 맨 아래에 더해요.

```python
    name: str = Field(examples=["젤펜세트"])
    price: int = Field(gt=0, examples=[5500])
```

```python
class ErrorBody(BaseModel):
    detail: str = Field(examples=["9번 상품은 없어요"])
```

`products.py`에서는 `from models` 줄에 `ErrorBody`를 더하고(`from models import ErrorBody, Product, ProductIn`), `@router.get("/{product_id}")` 한 줄을 이렇게 늘려요.

```python
@router.get(
    "/{product_id}",
    summary="상품 하나 보기",
    description="목록에서 받은 id를 주소에 넣어요. 품절인 상품도 보여 줘요.",
    responses={404: {"model": ErrorBody, "description": "그 번호의 상품이 없어요"}},
)
```

`/docs`를 새로고침하면 제목과 설명, 404가 보이고, `POST /products`의 예시가 `젤펜세트`와 `5500`으로 바뀌어요. 세 줄을 다시 보내면 답은 1단계 그대로예요. `POST /products`에서 Execute까지 누르면 상품이 하나 늘어나니, 견주기 전에는 누르지 않아요. 이 줄들은 남겨 둬도 돼요. 다음 강의 화면에는 없어서 줄 번호만 조금 달라요.

### 변형: 빠진 설정으로 켜 보기

`.env`의 `DSN`을 `DB_DSN`으로 바꾸고 저장해요. 서버가 바로 멈출지 먼저 예상해 보세요. 멈추지 않아요. `fastapi dev`는 파이썬 파일만 지켜보고, `.env`는 서버가 켜질 때 한 번 읽어요. `Ctrl+C`로 끄고 다시 켜면 `2 validation errors for Settings`로 끝나요. 빠진 이름 `dsn`의 `Field required`와 모르는 이름 `db_dsn`의 `Extra inputs are not permitted`가 같이 나와요. `input_value`에는 `.env`에 적은 값이 그대로 찍혀요. 이 화면을 질문 글에 붙일 때는 비밀번호를 지워요. 이름을 `DSN`으로 되돌리고 다시 켜요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `router = APIRouter(prefix="/products", tags=["상품"])` | 경로를 모아 둘 상자 만들기 |
| `@router.get("")` | `prefix`와 똑같은 주소에 함수 붙이기 |
| `app.include_router(products.router)` | 상자에 모은 경로를 `app`에 붙이기 |
| `uv add pydantic-settings` | 설정을 읽는 도구를 프로젝트에 적어 두기 |
| `model_config = SettingsConfigDict(env_file=".env")` | 읽을 파일 정하기 |
| `Field(gt=0, examples=[5500])` | `/docs`의 본문 예시 정하기 |
| `responses={404: {"model": ErrorBody}}` | `raise`로 보내는 404를 `/docs`에 적기 |
| `cp .env.example .env` | 받은 레포에서 `.env` 만들기 시작하기 |
| `ALLOW_ORIGIN=http://localhost:3000 uv run fastapi dev` | 이번 한 번만 다른 값으로 켜기(Mac, Git Bash) |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `NameError: name 'app' is not defined` | 옮긴 함수에 `@app`이 남았어요 | `@router`로 바꿔요 |
| `ImportError: cannot import name 'PRODUCT_COLS' from 'main'` (뒤에 `consider renaming` 또는 `circular import`) | `products.py`가 `main.py`를 불러와요 | `main` 대신 `db`와 `models`에서 불러오고 `APIRouter`를 써요 |
| `ModuleNotFoundError: No module named 'models'` | `main.py`를 먼저 저장했거나 파일 이름이 달라요 | `models.py`를 저장하면 서버가 다시 켜져요 |
| 주문이 422이고 `"loc":["query","order"]`가 보여요 | `OrderIn`을 `import`하지 않았어요. 서버는 켜져요 | `from models import`에 이름을 더해요 |
| 404 `{"detail":"Not Found"}` | `include_router`를 빼먹었거나 `/products`를 두 번 적었어요 | `/docs`에서 붙은 주소를 보고 고쳐요 |
| `307 Temporary Redirect` 또는 `405 Method Not Allowed` | 경로에 `""` 대신 `"/"`를 적었어요 | `@router.get("")`로 고쳐요 |
| `ValidationError`와 `dsn` 아래 `Field required` | `.env`가 없거나, 다른 폴더에서 켰어요 | `cd ~/shop-api`로 옮겨 켜고 `ls -a`로 `.env`를 확인해요 |
| `Extra inputs are not permitted` | `.env`에 `settings.py`에 없는 이름이 있어요 | 칸 이름과 같게 고치거나 `settings.py`에 칸을 더해요 |
| `NameError: name 'ErrorBody' is not defined` | `products.py`의 `from models` 줄에 이름을 더하지 않았어요 | `from models import ErrorBody, Product, ProductIn`으로 고쳐요 |
| `.env`를 고쳤는데 값이 그대로예요 | 서버가 켜질 때 한 번만 읽어요 | `Ctrl+C`로 끄고 다시 켜요. 같은 이름의 환경 변수가 있으면 그 값이 이겨요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
tools/demo.py      파일을 하나씩 나누며 서버, psql, git을 실제로 실행해 out/res.json에 모아요 (/docs 두 장은 docs.cjs가 Chromium으로 찍어요)
tools/polish.py    34~36쪽의 코드를 실제로 켜서 out/polish.json에 모아요 (swagger.cjs로 Swagger UI의 글자를 읽어요)
tools/gen.py       장 생성 (base.py, slides1.py, slides2.py를 읽어요)
tools/replay.py    이 README의 코드만 옮겨 9강 끝 코드에서 11강 끝 코드까지 따라 해 봐요
tools/verify.py    구성 표, README 코드, 덱 파일을 맞춰 봐요
tools/practice.py  실행 결과로 practice.json(터미널 재생 칸)을 만들어요
```

```bash
python3 tools/demo.py
python3 tools/polish.py
python3 tools/gen.py slides
python3 tools/practice.py
python3 tools/verify.py
python3 tools/replay.py
```

그다음 화면 검사, 플레이어, PDF는 [강의 제작 절차](../COURSE-WORKFLOW.md)의 2절 명령을 그대로 써요.

- 버전: FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, pydantic-settings 2.16.4, Starlette 1.11.2, Uvicorn 0.58.0, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1. 2026-12-23에 macOS에서 실행했어요. Windows Git Bash에서는 돌려 보지 못했어요.
- 시작 코드는 131강 `tools/shop-api-steps`의 `s137`, 끝 코드는 `s189`예요. 중간 코드는 `demo.py`가 두 코드에서 잘라 만들고, 단계마다 세 답과 `/openapi.json`의 주소가 처음과 같은지 확인해요.
- 실제 포트는 8041과 55480, 컨테이너는 `fastapi-lab-189`였고 덱에는 8000, 5432, `my-pg`로 적었어요. `API_PORT`, `PG_PORT`, `PG_CONTAINER`, `UV`, `SHOP_REPO`로 바꿔요. `/docs`를 찍으려면 `NODE_PATH`에 playwright가 있어야 하고, `SKIP_DOCS=1`이면 건너뛰어요.
- `demo.py`는 `products`와 `orders` 표를 지우고 다시 만들어요. 33쪽 장면에서는 `postgres`의 비밀번호를 잠시 바꿨다가 `cafe1234`로 되돌려요. 수업용 데이터가 든 데이터베이스에서는 돌리지 않아요.
- 34~36쪽은 2026-12-30에 Linux에서 실행했어요(PostgreSQL 18.7, 나머지 버전은 같아요). 공식 문서의 Path Operation Configuration, Declare Request Example Data, Additional Responses in OpenAPI를 확인했어요. `/docs`는 브라우저로 찍지 않고 실제 `openapi.json`을 Swagger UI 5.36.0에 넣어 나온 글자로 다시 그렸어요. `polish.py`에는 npm의 `swagger-ui-dist@5`와 `jsdom`이 `NODE_PATH`에 있어야 해요. 8단계의 줄은 `s189`에 넣지 않았어요. 넣은 채로 12강과 13강, 15~19강의 테스트를 돌려 모두 통과하는지 확인했어요. 14강은 복사본의 `products.py`를 통째로 바꾸니 영향이 없어요.
- 설명 그림(실행 결과가 아닌 것): 3쪽 줄 그림, 5쪽 순서, 6쪽 여섯 파일, 18쪽 표. 30쪽은 한 컴퓨터에서 레포를 따로 복제해 얻었어요.
- 노트에 이름만 적은 것: 공식 문서의 `app/routers` 폴더, `lru_cache`로 설정 한 번만 만들기, psql의 `\password`, docstring으로 적는 긴 설명.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 10강 · 재시도와 중복 방지](../178-retry-idempotency) · [커리큘럼](../README.md) · [다음: FastAPI 12강 · API 테스트 →](../190-fastapi-testing)

<!-- /curriculum:nav -->
