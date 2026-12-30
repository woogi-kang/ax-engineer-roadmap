# FastAPI 8강 · PostgreSQL에 저장하기

> 7강에서 만든 쇼핑몰 API는 상품과 주문을 파이썬 리스트에 담아서, `main.py`를 저장해 서버가 다시 켜지면 등록한 상품과 주문이 사라져요. 이번 강의는 Docker와 데이터베이스 7강의 `my-pg` 컨테이너, `shop_demo` 데이터베이스에 표 두 개(`products`, `orders`)를 만들고, SQL 9강의 psycopg로 경로 함수를 하나씩 SQL로 바꿔요. 연결은 `get_conn`과 `Depends`로 요청마다 빌려 쓰고, 요청 하나가 트랜잭션 하나가 되는 것과 외래 키 오류를 `try`/`except`로 잡는 법까지 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/136-fastapi-postgres/fastapi-postgres-slides.html) · [PDF 받기](https://axroadmap.com/decks/136-fastapi-postgres/fastapi-postgres-slides.pdf) | [FastAPI 7강 · 메뉴 CRUD와 REST](../135-fastapi-crud) | [FastAPI 9강 · React와 Next.js에 붙이기](../137-fastapi-frontend) |

<!-- /curriculum:top -->

## 학습 목표

- 리스트에 담은 데이터가 서버를 다시 켜면 사라지는 까닭을 프로세스 메모리로 설명하고, 파일 대신 데이터베이스를 쓰는 이유를 말해요.
- `shop.sql`을 받아 `my-pg`의 `shop_demo`에 넣고, `products`와 `orders` 표의 IDENTITY와 REFERENCES를 읽어요.
- `uv add "psycopg[binary]"`로 psycopg를 넣고, DSN 한 줄을 `docker run` 옵션과 짝 맞춰 읽어요.
- `get_conn`의 `with` 블록과 `yield`, `conn=Depends(get_conn)`으로 요청마다 연결을 빌려주고 돌려받는 순서를 말해요.
- 경로 함수의 리스트 코드를 `SELECT`, `INSERT … RETURNING`, `UPDATE … RETURNING`, `DELETE … RETURNING id`와 `fetchone()`, `fetchall()`로 바꿔요.
- `sold_out AS "soldOut"`의 큰따옴표가 왜 필요한지, 고객이 보낸 값은 왜 f-string이 아니라 `%s`로 넣는지 설명해요.
- 요청 하나가 트랜잭션 하나라서 오류가 나면 ROLLBACK된다는 것을 psql로 확인하고, 외래 키 오류를 400으로 바꿔요.

## 시작하기 전에

- FastAPI 7강까지 만든 `~/shop-api`(상품 CRUD, 주문, `uv run fastapi dev`)에서 이어서 해요. 앞 강의 파일이 없거나 다르면 [시작 파일](./start/)을 받아 `~/shop-api` 폴더에 덮어써요. 폴더부터 없으면 [3강 실습 1번](../131-fastapi-first)으로 먼저 만들어요.
- Docker와 데이터베이스 7강의 `my-pg` 컨테이너(비밀번호 `cafe1234`, `-p 5432:5432`)와 `shop_demo` 데이터베이스, SQL 2강의 IDENTITY와 REFERENCES, SQL 8강의 트랜잭션, SQL 9강의 psycopg(DSN, `with psycopg.connect`, `dict_row`, `%s`)를 배운 것으로 써요.
- FastAPI 1강의 `try`/`except`, 2강의 curl, 6강의 `HTTPException`을 다시 써요.
- 터미널은 셋을 써요. 서버(`uv run fastapi dev`), 고객(curl), psql이에요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 왜 데이터베이스에 저장하나요 | 3~5 | 지우개 등록과 주문, `main.py` 저장 뒤 사라진 데이터와 바뀐 프로세스 번호, 파일 저장과 비교 |
| 2 · 큰 그림 | 6~7 | curl, FastAPI, psycopg, PostgreSQL, 요청마다 연결 빌리기 |
| 3 · 데이터베이스 준비하기 | 8~12 | `my-pg` 켜기와 `shop.sql` 넣기, 표 두 개, psql로 본 줄, `uv add "psycopg[binary]"`, DSN |
| 4 · 연결을 빌려주는 get_conn | 13~15 | `with`와 `yield`, `Depends(get_conn)`의 순서, `return`으로 바꾸면 닫힌 연결 |
| 5 · 함수마다 SQL로 바꾸기 | 16~24 | `fetchall`, `AS "soldOut"`, `WHERE price <= %s`, `fetchone`과 None, INSERT·UPDATE·DELETE의 RETURNING, 주문 두 함수, f-string과 `%s` |
| 6 · 트랜잭션과 오류 잡기 | 25~28 | 요청 하나 = 트랜잭션 하나, ROLLBACK 확인, 외래 키 500, `try`/`except`로 400 |
| 7 · 자주 나는 오류 | 29~32 | Connection refused, password authentication failed, UndefinedTable, ResponseValidationError |
| 8 · 실제 상황 | 33~35 | 껐다 켜도 남는 지우개, psql로 같은 줄 보기, 2강 curl 그대로 보내기 |
| 정리 | 36~37 | 막힐 때 보는 표, 7강과 바뀐 곳, 다음 강의 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant C as curl
    participant F as FastAPI<br/>main.py
    participant P as psycopg
    participant D as PostgreSQL<br/>my-pg, shop_demo
    C->>F: HTTP
    F->>P: conn.execute
    P->>D: SQL
    D-->>P: 표의 줄
    P-->>F: 딕셔너리
    F-->>C: JSON
```

### 왜 리스트에 넣은 지우개가 사라지나요? (3~5쪽)

7강의 `products`와 `orders`는 파이썬 리스트라서 서버 프로세스의 메모리에만 있어요. `main.py`를 저장하면 `fastapi dev`가 프로세스를 새로 켜고, 새 프로세스는 코드에 적힌 상품 네 개와 빈 주문 리스트로 시작해요. 1강처럼 `orders.json` 파일에 쓰면 남기는 하지만, 두 요청이 같은 순간에 파일을 읽고 쓰면 하나가 덮여요. 주문 하나를 고칠 때도 파일 전체를 다시 써야 해요. Docker와 데이터베이스 4강에서 본 이유(끄고 켜도 남기, 동시에 써도 지키기, 조건으로 바로 찾기) 그대로 데이터베이스에 저장해요.

### 표 두 개는 어떻게 생겼나요? (8~12쪽)

`products`의 `id`는 `GENERATED ALWAYS AS IDENTITY`라서 번호를 데이터베이스가 붙여요. 7강의 `next_product_id()`가 하던 일이에요. `orders`의 `product_id`는 `REFERENCES products (id)`라서 없는 상품으로는 주문을 넣을 수 없고, 주문이 있는 상품은 지울 수 없어요. SQL 이름은 `sold_out`처럼 밑줄로 써요. PostgreSQL은 따옴표 없는 이름을 소문자로 바꿔서 `soldOut`이라고 써도 `soldout`이 돼요.

### get_conn과 Depends는 어떤 순서로 도나요? (13~15쪽)

1. 요청이 오면 FastAPI가 `get_conn()`을 `yield`까지 돌려 연결을 열어요.
2. 그 연결을 `conn=Depends(get_conn)` 칸에 넣어 경로 함수를 불러요.
3. 경로 함수가 `return`하면 응답이 고객에게 가요.
4. 그다음 `yield` 뒤가 돌아 `with` 블록이 끝나요. commit하고 연결을 닫아요. 경로 함수에서 오류가 났으면 commit 대신 rollback이에요.

`yield`를 `return`으로 바꾸면 함수가 끝나며 `with` 블록도 끝나서, 닫힌 연결이 넘어가요. 그러면 `psycopg.OperationalError: the connection is closed`로 500이 나요(15쪽). `yield`가 든 함수의 원리는 다루지 않고, 연결을 빌려주는 모양으로만 기억해요.

### 리스트 코드는 무엇으로 바뀌나요? (16~24쪽)

| 할 일 | 7강: 파이썬 리스트 | 8강: PostgreSQL |
| --- | --- | --- |
| 목록 | `return products` | `SELECT … ORDER BY id` → `fetchall()` |
| 하나 | `find_product()` → None | `SELECT … WHERE id = %s` → `fetchone()`, 없으면 None |
| 만들기 | `next_product_id()`, `append` | `INSERT … RETURNING` (번호는 IDENTITY) |
| 바꾸기 | `product.update(…)` | `UPDATE … RETURNING`, 고친 줄이 없으면 None |
| 지우기 | `products.remove(product)` | `DELETE … RETURNING id` |

`PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'`은 SQL 이름을 JSON 이름으로 바꿔서 꺼내요. 큰따옴표를 빼면 `soldout`이 돼서 응답 모델 `Product`와 이름이 어긋나요(17쪽, 32쪽). 열 이름처럼 우리가 코드에 적은 글자는 f-string으로 끼워도 되지만, 고객이 보낸 값은 반드시 `%s`와 튜플로 넘겨요. f-string으로 끼우면 이름에 작은따옴표 하나만 들어가도 SQL이 깨지고(24쪽), 고객이 SQL 문장을 끼워 넣는 SQL 인젝션의 틈이 돼요.

### 요청 중에 오류가 나면 넣은 줄은 어떻게 되나요? (25~28쪽)

요청 하나가 `with` 블록 하나이고, 그 블록이 트랜잭션 하나예요. 26쪽은 `INSERT` 다음 줄에 일부러 `KeyError`를 넣은 코드예요. 고객은 500을 받고, psql로 보면 `orders`가 `(0 rows)`예요. 블록이 오류로 끝나서 ROLLBACK됐어요. 그 줄을 지우고 다시 보내면 주문 id가 2예요. 실패한 INSERT도 IDENTITY 번호 하나를 써요(SQL 2강).

주문이 있는 상품을 지우면 `psycopg.errors.ForeignKeyViolation`으로 500이 나요(27쪽). 고객이 고칠 수 있는 일이라 1강의 `try`/`except`로 이 오류만 잡고 400과 할 일을 돌려줘요(28쪽).

## 실습

### 1. my-pg 켜고 shop.sql 넣기

Docker와 데이터베이스 7강에서 만든 컨테이너가 있으면 `docker start my-pg`로 켜요. 없으면 새로 만들어요.

```bash
docker run -d --name my-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 postgres:18
```

새 컨테이너에는 `shop_demo` 데이터베이스가 없어요. `docker logs my-pg`에 `ready to accept connections`가 두 번 보일 때까지 몇 초 기다렸다가 만들어요. 그 전에 치면 `psql: error: connection to server on socket`으로 시작하는 오류가 나요. 조금 뒤에 다시 쳐요.

```bash
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_demo"
```

이제 `shop.sql`을 받아 넣어요. `products`와 `orders` 표를 지우고 새로 만드는 파일이에요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/136-fastapi-postgres/shop.sql
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
```

```
NOTICE:  table "orders" does not exist, skipping
DROP TABLE
NOTICE:  table "products" does not exist, skipping
DROP TABLE
CREATE TABLE
CREATE TABLE
INSERT 0 4
```

`NOTICE`와 `DROP TABLE` 네 줄은 순서가 섞여 나오기도 해요. 같은 명령을 다시 치면 NOTICE 없이 표를 지우고 새로 만들어요. 데이터를 처음 상태로 돌리고 싶을 때 쳐요. [shop.sql](shop.sql)은 이 폴더에 있어요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo -c "SELECT * FROM products"
```

```
 id |    name    | price | sold_out
----+------------+-------+----------
  1 | 스프링노트 |  4500 | f
  2 | 볼펜       |  5000 | t
  3 | 필통       |  5500 | f
  4 | 가위       |  4800 | f
(4 rows)
```

### 2. psycopg 넣기

```bash
uv add "psycopg[binary]"
```

```
Resolved 65 packages in 103ms
Installed 2 packages in 4ms
 + psycopg==3.3.10
 + psycopg-binary==3.3.10
```

### 3. main.py 바꾸기

`products`, `orders` 리스트와 `find_product`, `next_product_id` 함수를 지우고, 맨 위와 경로 함수를 아래처럼 바꿔요. `ProductIn`, `Product`, `OrderIn`, `Order` 모델과 `home()`은 7강 그대로예요.

```python
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DSN = "host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"

PRODUCT_COLS = 'id, name, price, sold_out AS "soldOut"'
ORDER_COLS = 'id, product_id AS "productId", qty, status'

app = FastAPI()


def get_conn():
    with psycopg.connect(DSN, row_factory=dict_row) as conn:
        yield conn
```

```python
@app.get("/products")
def read_products(maxPrice: int | None = None, conn=Depends(get_conn)) -> list[Product]:
    if maxPrice is None:
        return conn.execute(f"SELECT {PRODUCT_COLS} FROM products ORDER BY id").fetchall()
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE price <= %s ORDER BY id"
    return conn.execute(sql, (maxPrice,)).fetchall()


@app.get("/products/{product_id}")
def read_product(product_id: int, conn=Depends(get_conn)) -> Product:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (product_id,)).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@app.post("/products", status_code=201)
def create_product(body: ProductIn, conn=Depends(get_conn)) -> Product:
    sql = f"""
    INSERT INTO products (name, price, sold_out) VALUES (%s, %s, %s)
    RETURNING {PRODUCT_COLS}
    """
    return conn.execute(sql, (body.name, body.price, body.soldOut)).fetchone()


@app.put("/products/{product_id}")
def replace_product(product_id: int, body: ProductIn, conn=Depends(get_conn)) -> Product:
    sql = f"""
    UPDATE products SET name = %s, price = %s, sold_out = %s WHERE id = %s
    RETURNING {PRODUCT_COLS}
    """
    values = (body.name, body.price, body.soldOut, product_id)
    product = conn.execute(sql, values).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, conn=Depends(get_conn)):
    sql = "DELETE FROM products WHERE id = %s RETURNING id"
    try:
        row = conn.execute(sql, (product_id,)).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(
            status_code=400, detail="주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"
        )
    if row is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")


@app.get("/orders")
def read_orders(conn=Depends(get_conn)) -> list[Order]:
    return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()


@app.post("/orders", status_code=201)
def create_order(order: OrderIn, conn=Depends(get_conn)) -> Order:
    sql = f"SELECT {PRODUCT_COLS} FROM products WHERE id = %s"
    product = conn.execute(sql, (order.productId,)).fetchone()
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
    sql = f"""
    INSERT INTO orders (product_id, qty) VALUES (%s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (order.productId, order.qty)).fetchone()
```

### 4. 서버를 켜고 보내 보기

서버 터미널에서 `uv run fastapi dev`로 켜고, 고객 터미널에서 보내요. `curl localhost:8000/products`로 받은 목록은 7강과 글자 하나까지 같아요. 이어서 지우개를 등록해요.

```bash
curl -i -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
```

```
HTTP/1.1 201 Created
date: Wed, 23 Dec 2026 04:32:00 GMT
server: uvicorn
content-length: 56
content-type: application/json

{"id":5,"name":"지우개","price":5200,"soldOut":false}
```

### 5. 껐다 켜도 남는지 확인하기

지우개를 한 개 주문해요.

```bash
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 5, "qty": 1}'
```

`{"id":1,"productId":5,"qty":1,"status":"접수"}`가 와요. 서버 터미널에서 `Ctrl+C`로 끄고 `uv run fastapi dev`로 다시 켠 다음, 상품과 주문을 받아 봐요.

```bash
curl localhost:8000/products
curl localhost:8000/orders
```

```
[{"id":1,"name":"스프링노트","price":4500,"soldOut":false},{"id":2,"name":"볼펜","price":5000,"soldOut":true},{"id":3,"name":"필통","price":5500,"soldOut":false},{"id":4,"name":"가위","price":4800,"soldOut":false},{"id":5,"name":"지우개","price":5200,"soldOut":false}]
[{"id":1,"productId":5,"qty":1,"status":"접수"}]
```

지우개도 주문도 그대로 있어요. psql로 `SELECT * FROM orders`를 보면 같은 줄이 보여요(34쪽).

### 6. 주문이 있는 상품 지우기

1번 스프링노트를 두 개 주문한 뒤 스프링노트를 지워 봐요. 지우개 주문이 1번이라 이번 주문은 2번이에요.

```bash
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'
curl -i -X DELETE localhost:8000/products/1
```

```
{"id":2,"productId":1,"qty":2,"status":"접수"}
HTTP/1.1 400 Bad Request
date: Wed, 23 Dec 2026 05:54:15 GMT
server: uvicorn
content-length: 88
content-type: application/json

{"detail":"주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"}
```

### 변형: ROLLBACK 눈으로 보기

`create_order`의 마지막 줄을 아래 세 줄로 바꾸고 저장해요. RETURNING에서 바꾼 이름(`productId`) 대신 SQL 이름(`product_id`)으로 꺼내서 `KeyError`가 나요.

```python
    new = conn.execute(sql, (order.productId, order.qty)).fetchone()
    print("주문 들어옴:", new["product_id"])
    return new
```

`shop.sql`을 다시 넣어 처음 상태로 만든 뒤 주문을 보내면 500이에요. 먼저 `orders` 표에 몇 줄이 있을지 예상하고 psql로 확인해요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo -c 'SELECT * FROM orders'
```

```
 id | product_id | qty | status
----+---------+-----+--------
(0 rows)
```

세 줄을 원래 한 줄로 되돌리고 같은 주문을 보내면 `{"id":2,"productId":1,"qty":2,"status":"접수"}`가 와요. id가 2인 까닭은 26쪽에 있어요. 오늘의 `main.py` 전체는 [끝 코드](../131-fastapi-first/tools/shop-api-steps/s136/main.py)에 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker start my-pg` | Docker와 데이터베이스 7강에서 만든 컨테이너 다시 켜기 |
| `curl -O https://axroadmap.com/decks/136-fastapi-postgres/shop.sql` | 표 두 개를 만드는 SQL 파일 받기 |
| `docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql` | `shop.sql`을 넣어 표를 처음 상태로 만들기 |
| `uv add "psycopg[binary]"` | psycopg를 프로젝트에 넣기 |
| `yield conn` | 연결을 연 채로 빌려주기(`get_conn` 안) |
| `conn=Depends(get_conn)` | 경로 함수가 연결을 받는 칸 |
| `conn.execute(sql, (값,)).fetchall()` | 여러 줄 받기 |
| `conn.execute(sql, (값,)).fetchone()` | 한 줄 받기, 없으면 None |
| `INSERT … RETURNING {PRODUCT_COLS}` | 넣은 줄을 번호까지 돌려받기 |

## 문제 해결

고객 쪽에는 `Internal Server Error`만 보여요. 원인은 서버 터미널 끝부분의 `psycopg.`나 `fastapi.`로 시작하는 줄에서 찾아요. `localhost`는 `::1`과 `127.0.0.1` 두 주소라서, 연결 오류면 그 아래에 `Multiple connection attempts failed`와 주소마다 한 번씩 적은 줄이 더 붙기도 해요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `psycopg.OperationalError: connection failed: connection to server at "127.0.0.1", port 5432 failed: Connection refused` | `my-pg`가 꺼졌거나 DSN의 포트가 달라요 | `docker start my-pg`, DSN의 `port`를 `-p`와 맞춰요. 고치면 다음 요청부터 200이에요 |
| `FATAL:  password authentication failed for user "postgres"` | DSN의 비밀번호가 `POSTGRES_PASSWORD`와 달라요 | DSN에 `password=cafe1234`처럼 같은 값을 적어요 |
| `FATAL:  database "shop_demo" does not exist` | 컨테이너를 새로 만들어 `shop_demo`가 없어요 | 실습 1의 `CREATE DATABASE shop_demo`를 치고 `shop.sql`을 넣어요 |
| `psycopg.errors.UndefinedTable: relation "products" does not exist` | `shop.sql`을 안 넣었거나 `dbname`이 달라요 | `docker exec -i … < shop.sql`로 넣어요. psql `\dt`에 두 표가 보이면 돼요 |
| `fastapi.exceptions.ResponseValidationError: 4 validation errors` (`'soldout': False`) | `AS soldOut`에 큰따옴표가 없어 `soldout`이 됐어요 | `'id, name, price, sold_out AS "soldOut"'`처럼 감싸요 |
| `psycopg.OperationalError: the connection is closed` | `get_conn`에서 `yield` 대신 `return`을 썼어요 | `yield conn`으로 고쳐요 |
| `psycopg.errors.ForeignKeyViolation: update or delete on table "products" violates foreign key constraint "orders_product_id_fkey"` | 주문이 있는 상품을 지웠어요 | `try`/`except`로 잡아 400을 보내고, 상품은 품절로 바꿔요 |
| `psycopg.errors.SyntaxError: syntax error at or near "차"` | 고객이 보낸 값을 f-string으로 SQL에 끼웠어요 | `%s` 자리와 튜플로 넘겨요. 그러면 `유자'차`도 그대로 저장돼요 |
| `KeyError: 'product_id'` | RETURNING의 이름(`productId`) 대신 SQL 이름으로 꺼냈어요 | `ORDER_COLS`에 적은 이름으로 꺼내요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
shop.sql                  수강생이 curl -O로 받는 표 두 개(products, orders)와 상품 4줄
start/main.py             7강 끝 코드 (이 강의를 시작할 때의 main.py)
slides/                   순서와 파트 구분은 deck.json, 한 장에 HTML 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py                 서버와 psql 장면을 실제로 실행해 out/res.json에 모아요
  gen.py                  장 생성(slides1.py, slides2.py와 그리기 도구 base.py를 읽어요)
fastapi-postgres-slides.html  배포용 HTML. 같은 이름의 .pdf는 슬라이드 PDF
```

- 기준 버전: FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1.
- 2026-12-23에 `postgres:18` 컨테이너(PostgreSQL 18.6)로 모든 장면을 다시 실행했어요. psql도 `docker exec`으로 쳤어요. 컨테이너를 새로 만들거나 끄지는 않아서 `docker run`과 `docker start`의 출력은 덱에 없어요. 실제 포트는 8031과 55480, 컨테이너 이름은 `fastapi-lab-pg`였고 덱에는 8000, 5432, `my-pg`로 바꿔 적었어요. 경로는 `/Users/haneul/shop-api`예요.
- 시작 코드는 131강 `tools/shop-api-steps`의 `s135`, 끝 코드는 `s136`이에요. `demo.py`가 임시 폴더에서 `uv add "psycopg[binary]"`부터 실제로 쳐요. 포트나 컨테이너가 다르면 `API_PORT`, `PG_PORT`, `PG_CONTAINER`로 바꿔요.
- `demo.py`는 장면마다 `shop.sql`을 다시 넣어서 `products`와 `orders` 표를 지워요. 수업용 데이터가 든 데이터베이스에서는 돌리지 않아요. `shop.sql` 받기는 같은 파일을 로컬 서버에 올려 받은 결과예요.
- 중간 코드(덱 15·22·24·26·27·29~32쪽)는 끝 코드의 한두 줄만 바꿔 만들어요. 29쪽은 DB를 끄지 않고 DSN 포트를 5433으로 바꿔 찍었고, 31쪽은 두 표를 지운 뒤 찍었어요. 35쪽 왼쪽 칸은 `130-http-rest/tools/out/res.json`에서 읽어요.
- 설명 그림(실행 결과가 아닌 것): 5쪽 파일에 둘이 동시에 쓰는 그림, 6쪽 큰 그림, 7쪽 연결 빌리기, 9쪽 표 두 개, 25쪽 SQL 8강과 `with` 블록 짝.

```bash
python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-postgres-slides.html
node ../tools/export.js slides fastapi-postgres-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 7강 · 메뉴 CRUD와 REST](../135-fastapi-crud) · [커리큘럼](../README.md) · [다음: FastAPI 9강 · React와 Next.js에 붙이기 →](../137-fastapi-frontend)

<!-- /curriculum:nav -->
