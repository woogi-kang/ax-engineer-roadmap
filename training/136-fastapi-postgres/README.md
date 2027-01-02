# FastAPI 8강 · PostgreSQL에 저장하기

> 7강의 쇼핑몰 API에서 상품과 주문을 저장하는 곳을 파이썬 리스트에서 PostgreSQL 테이블로 옮겨요. Docker와 데이터베이스 7강의 `my-pg` 컨테이너에 `products`와 `orders` 테이블을 만들고, 경로 함수의 리스트 코드를 하나씩 SQL로 바꿔요. 요청마다 연결을 열고 닫는 코드는 `get_conn` 함수에 모으고 `Depends`로 연결해요. 주문을 저장하다가 오류가 났을 때 테이블에 무엇이 남는지도 psql로 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/136-fastapi-postgres/fastapi-postgres-slides.html) · [PDF 받기](https://axroadmap.com/decks/136-fastapi-postgres/fastapi-postgres-slides.pdf) | [FastAPI 7강 · 상품 CRUD와 REST](../135-fastapi-crud) | [FastAPI 9강 · React와 Next.js에 붙이기](../137-fastapi-frontend) |

<!-- /curriculum:top -->

## 학습 목표

- 서버를 다시 켜면 리스트에 담은 데이터가 사라지는 이유와, 파일에 저장할 때와 데이터베이스에 저장할 때의 차이를 설명해요.
- `shop.sql`로 `shop_demo`에 테이블을 만들고, `IDENTITY`와 `REFERENCES`가 하는 일을 설명해요.
- `uv add "psycopg[binary]"`로 psycopg를 설치하고, `docker run` 옵션에 맞춰 DSN을 적어요.
- `get_conn`과 `Depends`를 써서 요청마다 연결을 열고 닫아요.
- 경로 함수의 리스트 코드를 `SELECT`, `INSERT`, `UPDATE`, `DELETE`로 바꾸고, `RETURNING`의 결과를 `fetchone()`으로 받아요.
- 열 이름은 `AS "soldOut"`으로 JSON 이름에 맞추고, 요청으로 받은 값은 `%s`로 넘겨요.
- 오류가 난 요청의 SQL이 ROLLBACK되는지 psql로 확인하고, 외래 키 오류를 400으로 응답해요.

## 시작하기 전에

- 7강까지 만든 `~/shop-api`를 이어서 써요. 파일이 없거나 코드가 다르면 [시작 파일](./start/)을 받아 `~/shop-api` 폴더에 덮어쓰세요. 폴더가 없으면 [3강 실습 1번](../131-fastapi-first)을 보고 먼저 만들어요.
- Docker와 데이터베이스 7강에서 만든 `my-pg` 컨테이너(비밀번호 `cafe1234`, `-p 5432:5432`)와 `shop_demo` 데이터베이스를 써요. 지웠다면 실습 1번에서 다시 만들어요.
- SQL 과목에서 배운 IDENTITY와 REFERENCES(2강), 트랜잭션(8강), psycopg(9강)를 써요. FastAPI 1강의 `try`/`except`, 2강의 curl, 6강의 `HTTPException`도 다시 나와요.
- 터미널은 세 개를 열어요. 하나는 서버(`uv run fastapi dev`), 하나는 요청을 보내는 curl, 하나는 psql에 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 데이터베이스에 저장하는 이유 | 3~5 | 지우개를 등록하고 주문한 뒤 `main.py`를 저장했을 때 사라진 데이터, 리스트와 파일과 데이터베이스 비교 |
| 2 · 요청이 처리되는 과정 | 6~7 | curl, FastAPI, psycopg, PostgreSQL이 주고받는 데이터, 요청마다 여는 연결 |
| 3 · 데이터베이스 준비하기 | 8~12 | `my-pg`와 `shop.sql`, 테이블 두 개, psql로 조회한 상품, `uv add "psycopg[binary]"`, DSN |
| 4 · 요청마다 연결을 여는 get_conn | 13~15 | `with`와 `yield`, `Depends(get_conn)`의 실행 순서, `return`으로 바꿨을 때의 오류 |
| 5 · 함수마다 SQL로 바꾸기 | 16~24 | `fetchall`, `AS "soldOut"`, `WHERE price <= %s`, `fetchone`과 None, `RETURNING`, 주문 함수 두 개, f-string과 `%s` 비교 |
| 6 · 트랜잭션과 오류 잡기 | 25~28 | 요청 하나와 트랜잭션 하나, ROLLBACK 확인, 외래 키 오류의 500을 400으로 바꾸기 |
| 7 · 자주 나는 오류 | 29~32 | Connection refused, password authentication failed, UndefinedTable, ResponseValidationError |
| 8 · 실제 상황 | 33~35 | 서버를 다시 켠 뒤 확인하기, psql로 조회하기, 2강의 curl 명령 다시 보내기 |
| 정리 | 36~37 | 오류 해결 표, 7강과 비교, 다음 강의 |

## 핵심 개념

### 실무 상황 (3~4쪽)

오전에 받은 주문을 출고하려고 주문 목록을 열었더니 비어 있었어요. 오류 기록은 없었고, 점심 무렵 코드를 고치느라 서버를 한 번 다시 켠 것이 전부였어요.

7강까지 만든 쇼핑몰 API에서도 같은 일이 생겨요. 지우개를 등록하면 5번 상품이 되고, 한 개를 주문하면 주문 목록에 한 건이 생겨요. 이 상태에서 `main.py`를 저장하면 `fastapi dev`가 서버를 다시 시작해요. 상품은 다섯 개에서 네 개로 줄고, 주문 한 건은 사라져서 `/orders`의 응답이 `[]`가 돼요.

### 배우는 내용 (6~7쪽)

상품과 주문을 PostgreSQL에 저장하도록 바꿔요. PostgreSQL은 FastAPI와 따로 실행되는 데이터베이스 서버라서 FastAPI를 종료해도 데이터가 남아요. FastAPI에서 PostgreSQL에 접속할 때는 SQL 9강에서 쓴 파이썬 패키지 psycopg를 써요. 상품 목록을 요청하면 데이터가 아래 순서로 오가요.

```mermaid
sequenceDiagram
    participant C as curl
    participant F as FastAPI<br/>main.py
    participant P as psycopg
    participant D as PostgreSQL<br/>my-pg, shop_demo
    C->>F: GET /products
    F->>P: conn.execute
    P->>D: SELECT
    D-->>P: 행 4개
    P-->>F: 딕셔너리 4개
    F-->>C: JSON 배열
```

주소와 메서드, 응답 모델은 7강 그대로 두고 경로 함수 안의 코드만 바꿔요. 그래서 상품 목록을 요청하면 7강과 글자 하나까지 같은 응답이 와요.

### 필요한 이유 (4~5쪽)

파이썬 리스트는 서버 프로세스의 메모리에만 있어요. 프로세스가 끝나면 리스트도 사라지고, 새 프로세스는 코드에 적힌 상품 네 개와 빈 주문 목록으로 시작해요.

1강처럼 `orders.json` 파일에 저장하면 서버를 다시 켜도 데이터가 남지만, 여러 요청이 동시에 들어올 때 문제가 생겨요. 주문 3개가 든 파일을 두 요청이 같은 순간에 읽고 각자 하나씩 더해 저장하면, 나중에 저장한 내용이 앞의 내용을 덮어써요. 주문은 5개여야 하는데 4개만 남아요.

| | 서버를 다시 켜면 | 두 요청이 동시에 저장하면 | 주문 만 개 중 하나를 고치면 |
| --- | --- | --- | --- |
| 파이썬 리스트 | 처음 값으로 돌아가요 | 프로세스가 여러 개면 따로 저장돼요 | `for`로 처음부터 찾아요 |
| `orders.json` | 남아요 | 나중에 쓴 내용만 남아요 | 파일 전체를 다시 써요 |
| PostgreSQL | 남아요 | 두 주문이 모두 남아요 | `WHERE`로 그 행만 바꿔요 |

### 테이블 만들고 접속하기 (8~12쪽)

`products`의 `id`는 `GENERATED ALWAYS AS IDENTITY`로 만들어서 데이터베이스가 번호를 붙여요. 그래서 7강에서 번호를 계산하던 `next_product_id()`는 필요 없어요. `orders`의 `product_id`에는 `REFERENCES products (id)`로 외래 키를 지정해요. 외래 키가 있으면 없는 상품 번호로 주문을 저장하거나 주문이 있는 상품을 지울 때 오류가 나요.

접속할 주소와 데이터베이스 이름, 계정은 DSN이라는 문자열 하나에 적어요. `port`는 `docker run`의 `-p`에서 왼쪽 번호와, `password`는 `POSTGRES_PASSWORD`와 같아야 해요. 하나라도 다르면 데이터베이스를 쓰는 요청이 모두 500이 돼요(29~30쪽).

### 요청마다 연결 열고 닫기 (13~15쪽)

`get_conn` 함수에서 연결을 열고, 경로 함수에는 `conn=Depends(get_conn)`이라고 적어요. FastAPI는 요청마다 다음 순서로 실행해요.

1. `get_conn()`을 `yield`까지 실행해 연결을 열어요.
2. 그 연결을 `conn`에 넣어 경로 함수를 호출해요.
3. 경로 함수가 반환한 값으로 응답을 보내요.
4. `yield` 다음부터 이어서 실행해요. `with` 블록이 끝나면서 commit하고 연결을 닫아요.

`yield`는 값을 넘긴 뒤 그 자리에서 멈춰 있어서 경로 함수가 실행되는 동안 연결이 열려 있어요. `return`으로 바꾸면 함수와 함께 `with` 블록도 끝나서 경로 함수는 닫힌 연결을 받아요. 이 연결로 SQL을 보내면 `psycopg.OperationalError: the connection is closed` 오류가 나고 500으로 응답해요.

### 리스트 코드를 SQL로 바꾸기 (16~24쪽)

| 하는 일 | 7강: 파이썬 리스트 | 8강: PostgreSQL |
| --- | --- | --- |
| 목록 조회 | `return products` | `SELECT … ORDER BY id`와 `fetchall()` |
| 하나 조회 | `find_product()` | `SELECT … WHERE id = %s`와 `fetchone()` |
| 등록 | `next_product_id()`, `append` | `INSERT … RETURNING` |
| 수정 | `product.update(…)` | `UPDATE … RETURNING` |
| 삭제 | `products.remove(product)` | `DELETE … RETURNING id` |

`RETURNING`을 붙이면 방금 저장하거나 고친 행을 바로 받아요. 상품 하나를 조회하거나 수정, 삭제할 때 그 번호의 행이 없으면 `fetchone()`이 None을 반환하니, 이때 404를 보내요.

SQL의 열 이름은 `sold_out`이고 JSON의 이름은 `soldOut`이라서 `sold_out AS "soldOut"`으로 바꿔 가져와요. 큰따옴표를 빼면 PostgreSQL이 이름을 소문자 `soldout`으로 바꾸고, 응답 모델 `Product`와 맞지 않아 500이 나요(32쪽).

요청으로 받은 값은 `%s` 자리에 튜플로 넘겨요. f-string으로 SQL에 넣으면 `만년'필`처럼 작은따옴표가 든 이름 하나로도 문법 오류가 나요. 값에 SQL 문장을 끼워 넣어 데이터를 지우거나 훔치는 공격인 SQL 인젝션도 막지 못해요. `PRODUCT_COLS`는 우리가 코드에 적은 열 이름이라 f-string으로 넣어도 안전해요.

### 요청 하나를 트랜잭션 하나로 처리하기 (25~28쪽)

트랜잭션은 여러 SQL을 모두 저장하거나 모두 취소하는 단위예요. `get_conn`의 `with` 블록은 오류 없이 끝나면 COMMIT, 오류가 나면 ROLLBACK을 실행해요. 요청마다 이 블록을 한 번씩 거치니 요청 하나가 트랜잭션 하나가 돼요.

26쪽에서는 주문을 `INSERT`한 다음 줄에서 일부러 `KeyError`를 냈어요. 응답은 500이고, psql로 조회한 `orders`는 `(0 rows)`였어요. 코드를 되돌리고 다시 주문하면 저장되지만 `id`는 2예요. 실패한 `INSERT`도 IDENTITY 번호를 하나 쓰기 때문이에요.

주문이 있는 상품을 지우면 외래 키 때문에 `psycopg.errors.ForeignKeyViolation`이 나고, 처리하지 않으면 500으로 응답해요. 상품을 지우는 대신 품절로 바꾸면 해결되는 문제라서, 이 오류만 `except`로 잡아 400과 "품절로 바꿔 주세요"라는 안내를 보내요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| PostgreSQL에 저장 | 서버를 다시 켜도 데이터가 남고, 외래 키와 `CHECK`로 잘못된 값을 막아요 | 데이터베이스 서버를 따로 켜 둬야 해요. `my-pg`가 꺼지면 상품과 주문을 다루는 요청이 모두 500을 받아요 |
| 요청마다 연결 열기 | 한 요청의 오류가 다른 요청의 연결에 남지 않아요 | 요청마다 연결을 새로 여는 시간이 들어요. 요청이 많은 서비스에서는 연결 몇 개를 미리 열어 두고 번갈아 쓰는 연결 풀을 써요(이 강의에서는 다루지 않아요) |
| SQL 직접 쓰기 | 어떤 SQL이 실행되는지 코드에 그대로 적혀 있어요 | 열 이름과 JSON 이름을 직접 맞춰야 하고, 틀려도 요청을 보내 보기 전에는 몰라요 |

### 선택 기준

- 주문, 회원, 재고처럼 사라지면 안 되고 여러 요청이 함께 고치는 데이터는 데이터베이스에 저장해요.
- 스크립트의 결과나 설정처럼 한 프로그램에서만 쓰는 데이터는 파일로도 충분해요.
- 화면 개발에 쓰는 예시 응답처럼 다시 시작하면 처음 값으로 돌아가도 되는 데이터는 리스트에 둬도 돼요.

## 실습

### 1. my-pg 켜고 테이블 만들기

Docker와 데이터베이스 7강에서 만든 컨테이너가 있으면 `docker start my-pg`로 켜요. 없으면 컨테이너와 `shop_demo` 데이터베이스를 새로 만들어요.

```bash
docker run -d --name my-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 postgres:18
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_demo"
```

데이터베이스가 준비되기 전에 두 번째 명령을 실행하면 `psql: error: connection to server on socket`으로 시작하는 오류가 나요. `docker logs my-pg`에 `ready to accept connections`가 두 번 나올 때까지 몇 초 기다린 뒤 실행해요.

이제 `shop.sql`을 받아 실행하고, 상품이 들어갔는지 확인해요. 이 파일은 `products`와 `orders` 테이블을 지우고 새로 만들어요([내용 보기](shop.sql)). SQL 2강에서 만든 `orders`가 남아 있으면 그 테이블도 지워져요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/136-fastapi-postgres/shop.sql
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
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

`shop.sql`을 처음 실행할 때 나오는 `NOTICE: … does not exist, skipping` 두 줄은 지울 테이블이 아직 없다는 알림이라 신경 쓰지 않아도 돼요. 같은 명령을 다시 실행하면 저장한 상품과 주문까지 지우고 새로 만들어요. 데이터를 처음 상태로 되돌릴 때만 실행하세요.

### 2. psycopg 설치하기

`~/shop-api` 폴더에서 `uv add "psycopg[binary]"`를 실행해요. 출력 끝에 `+ psycopg==3.3.10`처럼 설치된 버전이 나와요.

### 3. main.py 바꾸기

`products`, `orders` 리스트와 `find_product`, `next_product_id` 함수를 지워요. 파일 맨 위와 경로 함수는 아래 두 코드로 바꾸고, `ProductIn`, `Product`, `OrderIn`, `Order` 모델과 `home()`은 7강 코드를 그대로 둬요.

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

### 4. 서버를 켜고 상품 등록하기

서버 터미널에서 `uv run fastapi dev`를 실행하고, 다른 터미널에서 요청을 보내요. `curl localhost:8000/products`를 실행하면 7강과 똑같은 목록이 나와요. 이어서 지우개를 등록하고 한 개를 주문해요.

```bash
curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 5, "qty": 1}'
```

```
{"id":5,"name":"지우개","price":5200,"soldOut":false}
{"id":1,"productId":5,"qty":1,"status":"접수"}
```

### 5. 서버를 다시 켜고 확인하기

서버 터미널에서 `Ctrl+C`로 서버를 끄고 `uv run fastapi dev`로 다시 켠 다음, 상품과 주문 목록을 요청해요.

```bash
curl localhost:8000/products
curl localhost:8000/orders
```

상품 목록 끝에 `{"id":5,"name":"지우개","price":5200,"soldOut":false}`가 있고, 주문 목록은 `[{"id":1,"productId":5,"qty":1,"status":"접수"}]`예요. 서버를 다시 켰는데도 둘 다 남아 있어요. psql에서 `SELECT * FROM orders`를 실행해도 같은 주문이 나와요(34쪽).

### 6. 주문이 있는 상품 지우기

1번 상품인 스프링노트를 두 개 주문한 뒤, 스프링노트 상품을 지워요. 앞에서 지우개를 주문했으니 이번 주문 번호는 2번이에요.

```bash
curl -X POST localhost:8000/orders -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'
curl -i -X DELETE localhost:8000/products/1
```

```
{"id":2,"productId":1,"qty":2,"status":"접수"}
HTTP/1.1 400 Bad Request
(헤더 네 줄은 생략했어요)
{"detail":"주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"}
```

### 변형: 오류를 내고 ROLLBACK 확인하기

`create_order`의 마지막 줄을 아래 세 줄로 바꾸고 저장해요. `RETURNING`에서 이름을 `productId`로 바꿨는데 `product_id`로 값을 꺼내기 때문에 `KeyError`가 나요.

```python
    new = conn.execute(sql, (order.productId, order.qty)).fetchone()
    print("주문 들어옴:", new["product_id"])
    return new
```

`shop.sql`을 다시 실행해 데이터를 처음 상태로 되돌리고 스프링노트를 두 개 주문하면 500이 와요. `orders` 테이블에 몇 행이 있을지 먼저 예상한 뒤 psql로 확인해요. 정답은 26쪽에 있어요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo -c 'SELECT * FROM orders'
```

세 줄을 원래 한 줄로 되돌리고 같은 주문을 보내면 `{"id":2,"productId":1,"qty":2,"status":"접수"}`가 와요. 실패한 `INSERT`가 1번을 써서 `id`는 2예요. 완성한 `main.py`는 [완성 코드](../131-fastapi-first/tools/shop-api-steps/s136/main.py)에서 확인해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `docker start my-pg` | Docker와 데이터베이스 7강에서 만든 컨테이너를 켜요 |
| `curl -O https://axroadmap.com/decks/136-fastapi-postgres/shop.sql` | 테이블 두 개를 만드는 SQL 파일을 받아요 |
| `docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql` | `shop.sql`을 실행해 테이블을 처음 상태로 만들어요 |
| `uv add "psycopg[binary]"` | 프로젝트에 psycopg를 설치해요 |
| `yield conn` | `get_conn`에서 연결을 연 채로 경로 함수에 넘겨요 |
| `conn=Depends(get_conn)` | 경로 함수의 매개변수로 연결을 받아요 |
| `conn.execute(sql, (값,)).fetchall()` | 결과의 모든 행을 리스트로 받아요 |
| `conn.execute(sql, (값,)).fetchone()` | 한 행을 받아요. 없으면 None이에요 |
| `INSERT … RETURNING {PRODUCT_COLS}` | 저장한 행을 `id`까지 함께 받아요 |

## 문제 해결

요청을 보낸 터미널에는 `Internal Server Error`만 나와요. 원인은 서버 터미널 끝부분에서 `psycopg.`나 `fastapi.`로 시작하는 줄을 찾아 확인해요. `localhost`는 `::1`과 `127.0.0.1` 두 주소를 뜻해서, 연결에 실패하면 `Multiple connection attempts failed`와 주소마다 실패한 이유가 더 나오기도 해요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `psycopg.OperationalError: connection failed: connection to server at "127.0.0.1", port 5432 failed: Connection refused` | `my-pg`가 꺼졌거나 DSN의 포트가 달라요 | `docker start my-pg`로 켜고, DSN의 `port`를 `-p`와 맞춰요. 고치면 다음 요청부터 200이 와요 |
| `FATAL:  password authentication failed for user "postgres"` | DSN의 비밀번호가 `POSTGRES_PASSWORD`와 달라요 | DSN에 `password=cafe1234`처럼 같은 값을 적어요 |
| `FATAL:  database "shop_demo" does not exist` | 새로 만든 컨테이너에 `shop_demo`가 없어요 | 실습 1번의 `CREATE DATABASE shop_demo`와 `shop.sql`을 실행해요 |
| `psycopg.errors.UndefinedTable: relation "products" does not exist` | `shop.sql`을 실행하지 않았거나 `dbname`이 달라요 | `docker exec -i … < shop.sql`을 실행하고, psql의 `\dt`로 테이블 두 개를 확인해요 |
| `fastapi.exceptions.ResponseValidationError: 4 validation errors` (`'soldout': False`) | `AS soldOut`에 큰따옴표가 없어서 이름이 `soldout`이 됐어요 | `'id, name, price, sold_out AS "soldOut"'`처럼 큰따옴표로 감싸요 |
| `psycopg.OperationalError: the connection is closed` | `get_conn`에서 `yield` 대신 `return`을 썼어요 | `yield conn`으로 고쳐요 |
| `psycopg.errors.ForeignKeyViolation: update or delete on table "products" violates foreign key constraint "orders_product_id_fkey"` | 주문이 있는 상품을 지웠어요 | `try`/`except`로 잡아 400을 보내요. 팔지 않을 상품은 품절로 바꿔요 |
| `psycopg.errors.SyntaxError: syntax error at or near "필"` | 요청으로 받은 값을 f-string으로 SQL에 넣었어요 | 값은 `%s` 자리에 튜플로 넘겨요. `만년'필`도 그대로 저장돼요 |
| `KeyError: 'product_id'` | `RETURNING`에서 바꾼 이름은 `productId`인데 SQL 이름으로 꺼냈어요 | `ORDER_COLS`에 적은 이름으로 꺼내요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
shop.sql                  수강생이 curl -O로 받는 테이블 두 개(products, orders)와 상품 네 개
start/main.py             7강 완성 코드 (이 강의를 시작할 때의 main.py)
slides/                   순서와 파트 구분은 deck.json, 한 장에 HTML 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  demo.py                 서버와 psql 명령을 실행하고 결과를 out/res.json에 저장해요
  gen.py                  장 생성(slides1.py, slides2.py와 그리기 도구 base.py를 읽어요)
fastapi-postgres-slides.html  배포용 HTML. 같은 이름의 .pdf는 슬라이드 PDF
```

- 기준 버전: FastAPI 0.168.3, fastapi-cli 0.0.34, Pydantic 2.14.4, Starlette 1.11.2, Uvicorn 0.58.0, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1.
- 2026-12-23에 `postgres:18` 컨테이너(PostgreSQL 18.6)로 모든 장면을 다시 실행했고, psql도 `docker exec`으로 실행했어요. 컨테이너를 새로 만들거나 끄지 않아서 `docker run`과 `docker start`의 출력은 덱에 없어요. 실제로는 포트 8031과 55480, 컨테이너 `fastapi-lab-pg`를 썼고, 덱에는 8000, 5432, `my-pg`로 바꿔 적었어요. 경로는 `/Users/haneul/shop-api`로 바꿨어요.
- 시작 코드는 131강 `tools/shop-api-steps`의 `s135`, 완성 코드는 `s136`이에요. `demo.py`는 임시 폴더에서 `uv add "psycopg[binary]"`부터 실행해요. 포트나 컨테이너가 다르면 `API_PORT`, `PG_PORT`, `PG_CONTAINER`로 바꿔요. `demo.py`는 장면마다 `shop.sql`을 다시 실행해서 `products`와 `orders` 테이블을 지워요. 수업용 데이터가 든 데이터베이스에서는 실행하지 마세요. `shop.sql`을 받는 화면은 같은 파일을 로컬 서버에 올려 받은 결과예요.
- 중간 코드(덱 15·22·24·26·27·29~32쪽)는 완성 코드의 한두 줄만 바꿔 만들어요. 29쪽은 DB를 끄지 않고 DSN 포트를 5433으로 바꿔 실행했고, 31쪽은 두 테이블을 지운 뒤 실행했어요. 35쪽의 2강 응답은 `130-http-rest/tools/out/res.json`에서 읽어요. 실행 결과가 아닌 설명 그림은 5쪽 두 요청이 파일에 동시에 쓰는 그림, 6쪽 전체 구조, 7쪽 요청마다 여는 연결, 9쪽 테이블 두 개, 25쪽 SQL 8강과 `with` 블록 비교예요.

```bash
python3 tools/demo.py
python3 tools/gen.py slides
node ../tools/check.js slides shots && node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-postgres-slides.html
node ../tools/export.js slides fastapi-postgres-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 7강 · 상품 CRUD와 REST](../135-fastapi-crud) · [커리큘럼](../README.md) · [다음: FastAPI 9강 · React와 Next.js에 붙이기 →](../137-fastapi-frontend)

<!-- /curriculum:nav -->
