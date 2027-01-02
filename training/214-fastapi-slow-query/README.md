# FastAPI 20강 · 느린 조회 찾아 고치기

> 주문 100만 건이 쌓여 느려진 조회를 고쳐요. `EXPLAIN ANALYZE`로 PostgreSQL이 주문을 어떻게 찾았는지 확인하고, 테이블을 모두 읽는 조회에는 인덱스를 만들어요. 목록은 스무 건씩 나눠 보내고, 요청 하나에 101번 나가던 SQL은 `JOIN`을 써서 한 번으로 줄여요. 모두 고치면 관리자의 주문 목록이 3초에서 7ms로 줄어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/214-fastapi-slow-query/fastapi-slow-query-slides.html) · [PDF 받기](https://axroadmap.com/decks/214-fastapi-slow-query/fastapi-slow-query-slides.pdf) | [FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) | [FastAPI 21강 · 사진 한 장 받기](../215-fastapi-upload) |

<!-- /curriculum:top -->

## 학습 목표

- 느린 요청의 시간을 조회하는 시간과 응답을 만드는 시간으로 나눠 재요.
- `EXPLAIN ANALYZE`의 결과에서 행을 찾은 방법, 읽고 버린 행의 수, 걸린 시간을 확인해요.
- `CREATE INDEX`로 인덱스를 만들고, 인덱스가 있어도 쓰이지 않는 경우를 구분해요.
- `LIMIT`과 `before`로 목록을 스무 건씩 나눠 보내고, `OFFSET`을 쓸 때와 무엇이 다른지 설명해요.
- 요청 하나에 SQL이 몇 번 나가는지 세고, `JOIN`으로 한 번에 조회해요.

## 시작하기 전에

- FastAPI 19강까지 만든 `~/shop-api`에서 이어서 해요. `uv run pytest`를 실행해 `48 passed`가 나오는지 확인하세요. `orders` 테이블에 `unit_price` 열이 없으면 [18강](../208-fastapi-job-queue) 실습 1을 먼저 해요. 열을 추가하지 않고 `many_orders.sql`을 실행하면 `column "unit_price" of relation "orders" does not exist` 오류가 나요.
- `my-pg`와 `my-redis` 컨테이너가 실행 중이어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 실행해요.
- 연습용 주문 100만 건을 `shop_demo`에 저장해요. 디스크를 100MB쯤 쓰고, 마지막에 테이블을 비울 때 그동안 넣은 내 주문도 함께 지워져요. 남기고 싶으면 `docker exec my-pg pg_dump -U postgres shop_demo > before-20.sql`로 먼저 백업하세요.
- 터미널 세 개를 써요. 1번은 쇼핑몰 서버, 2번은 요청 보내기, 3번은 psql이에요. Windows에서는 Git Bash를 쓰고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 실행해요.
- 이 강의의 화면은 코어가 네 개인 Linux에서 실행한 결과이고, Mac과 Windows에서는 실행해 보지 못했어요. 시간은 컴퓨터마다 다르니 고치기 전과 비교해 몇 배 빨라졌는지를 보세요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 주문 100만 건에서 3초 걸린 목록 | 3~6 | 3초를 단계별로 나눠 재기, 고객 50명의 응답 시간, 느린 SQL 로그 |
| 2 · EXPLAIN ANALYZE로 원인 찾기 | 7~10 | 실행 계획 읽기, 테이블을 모두 읽는 조회, 기본 키로 찾는 조회 |
| 3 · 인덱스 만들기 | 11~13 | 인덱스의 구조, `CREATE INDEX`, 고친 뒤 다시 재기 |
| 4 · 인덱스를 쓰지 않는 조회 | 14~18 | 출고 화면, 대부분의 행이 맞는 조건, 계산한 열, 인덱스를 만들 열 고르기 |
| 5 · 목록을 스무 건씩 나눠 보내기 | 19~27 | `LIMIT`, `OFFSET`의 문제 두 가지, `before`, 열 두 개를 묶은 인덱스 |
| 6 · SQL 101번을 1번으로 줄이기 | 28~33 | N+1 문제, `JOIN`, 테스트, 고치는 순서 |
| 정리 | 34~36 | 오류 해결 표, 한 장 요약 |

## 핵심 개념

### 실무 상황 (3~5쪽)

서비스를 막 시작해서 주문이 네 건뿐일 때는 관리자의 주문 목록이 7ms 만에 나왔어요. 그 뒤로 코드는 바뀌지 않았는데, 주문이 100만 건으로 늘자 같은 목록을 여는 데 3초가 걸려요. 응답 하나의 크기는 51MB예요.

고객이 보는 본인의 주문 목록은 혼자 열면 32ms라서 문제가 없어 보여요. 그런데 고객 50명이 함께 열면 응답 시간의 중간값이 724ms로 늘어요. 배포하기 전에 몇 건만 넣고 혼자 테스트하면 두 문제 모두 찾기 어려워요.

### 배우는 내용 (4쪽)

느린 요청을 고치려면 먼저 시간을 어디에 쓰는지 재야 해요. 관리자의 요청은 100만 건을 파이썬으로 옮기고 JSON으로 바꾸느라 느리고, 고객의 요청은 본인의 주문을 찾느라 100만 행을 모두 읽어서 느려요. 원인이 다르니 고치는 방법도 달라요.

```mermaid
flowchart TB
    A["느린 요청"] --> B["로그에서<br/>실행한 SQL 확인"]:::hot
    B -->|"행을 많이 읽고 버리면"| C["인덱스 만들기"]
    B -->|"응답이 크면"| D["LIMIT으로<br/>나눠 보내기"]
    B -->|"SQL이 여러 번이면"| E["JOIN으로<br/>한 번에 조회"]
    C --> F["같은 방법으로<br/>다시 재기"]
    D --> F
    E --> F
```

인덱스(index)는 열의 값을 정렬해서 행의 위치와 함께 저장한 데이터예요. 인덱스가 있으면 테이블을 모두 읽지 않고 필요한 행의 위치를 바로 찾아요.

### 필요한 이유 (12~13쪽, 24~26쪽, 31쪽)

| 고친 곳 | 고치기 전 | 고친 뒤 |
| --- | --- | --- |
| 고객 한 명의 주문 조회에 인덱스 만들기 | 19ms | 3.6ms |
| 관리자의 목록을 스무 건씩 보내기 | 2.9초 | 15ms |
| 주문이 없는 새 고객의 조회에 `(user_id, id)` 인덱스 만들기 | 78ms | 0.06ms |
| 주문 100건의 상품 이름을 `JOIN`으로 조회하기 | 26ms | 9ms |

고객 50명이 함께 열 때의 중간값은 처음에 724ms였어요. 인덱스를 만들자 430ms, 스무 건씩 보내자 255ms로 줄었어요. 조회 시간은 5분의 1로 줄었는데 응답 시간이 그만큼 줄지 않은 이유는, 찾은 주문 986건을 JSON으로 바꾸는 시간이 남아 있었기 때문이에요. 한 곳을 고친 뒤에는 다시 재서 다음으로 느린 곳을 찾아야 해요.

### 실행 계획 읽기 (7~10쪽)

SQL 앞에 `EXPLAIN ANALYZE`를 붙이면 조회 결과 대신 실행 계획이 나와요. 실행 계획은 PostgreSQL이 행을 어떤 방법과 순서로 찾았는지 적은 거예요. 이 가운데 아래 세 가지를 먼저 확인해요.

| 결과에서 볼 곳 | 뜻 |
| --- | --- |
| `Seq Scan`, `Index Scan` | 테이블을 처음부터 모두 읽었는지, 인덱스로 찾았는지 |
| `Rows Removed by Filter` | 읽었지만 조건에 맞지 않아 버린 행의 수 |
| `Execution Time` | 실제로 걸린 시간 |

인덱스가 없을 때는 986행을 찾으려고 999,018행을 읽고 버렸어요. 다만 `ANALYZE`를 붙이면 시간을 재려고 SQL을 실제로 실행해요. `UPDATE`나 `DELETE`에 붙이면 데이터가 바뀌니, 고객이 쓰는 데이터베이스에서는 `SELECT`에만 붙이세요.

### 인덱스를 만들 열 고르기 (11~18쪽)

인덱스는 자주 실행하는 조회의 `WHERE`에 나오고, 찾는 행이 전체에 비해 적은 열에 만들어요. 기본 키와 `UNIQUE` 열에는 인덱스가 자동으로 생기지만 `user_id` 같은 외래 키에는 생기지 않아요.

인덱스가 있어도 PostgreSQL이 쓰지 않을 때가 있어요. 주문 100만 건 가운데 999,970건이 `완료`라서, 완료된 주문을 모두 찾을 때는 테이블을 처음부터 읽는 편이 더 빨라요. `WHERE user_id + 0 = 1`처럼 열을 계산한 조건에도 쓰지 못해요. 인덱스에는 계산하기 전의 값만 저장돼 있기 때문이에요. 날짜 열을 `date()`로 감싼 조건이라면 열은 그대로 두고 시작과 끝을 범위로 적어요.

### 마지막으로 본 번호부터 이어 받기 (19~27쪽)

`OFFSET 900000`은 건너뛸 90만 행도 하나씩 읽어서 138ms가 걸려요. 게다가 첫 페이지를 보는 사이에 새 주문이 들어오면 순서가 하나씩 밀려서, 방금 본 주문이 다음 페이지에 또 나와요. 마지막으로 본 주문 번호를 `before`로 보내 `WHERE id < 번호`로 찾으면 0.05ms밖에 걸리지 않고, 새 주문이 들어와도 겹치지 않아요.

이 조회에는 `(user_id, id)`처럼 열 두 개를 묶은 인덱스를 만들어요. 고객별로 먼저 정렬하고 같은 고객 안에서는 주문 번호로 정렬하기 때문에, 그 고객의 최근 주문 스무 건만 읽고 멈춰요. `user_id` 인덱스만 있을 때는 주문이 없는 새 고객의 조회가 기본 키 인덱스를 끝까지 읽느라 78ms 걸렸어요.

### 요청 하나에 나가는 SQL 줄이기 (28~31쪽)

주문을 조회하고 `for` 문에서 상품 이름을 하나씩 조회하면, 주문 100건에 SQL이 101번 나가요. 목록 1번에 행마다 N번을 더한다고 해서 N+1 문제라고 해요. 응답은 맞게 나와서 코드만 보고는 놓치기 쉽고, 서버와 데이터베이스가 다른 컴퓨터에 있으면 SQL을 보낼 때마다 네트워크를 오가는 시간도 더해져요. `JOIN`을 쓰면 상품 이름까지 SQL 한 번에 조회해요.

### 장단점 (17쪽, 27쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 인덱스 | SQL과 파이썬 코드를 고치지 않아도 조회가 빨라져요 | 행을 저장할 때마다 인덱스도 함께 고쳐요. 인덱스 두 개를 추가하자 주문 10만 건을 저장하는 시간이 0.92초에서 1.16초로 늘었어요 |
| `OFFSET`으로 나누기 | 37페이지처럼 원하는 페이지로 바로 가요 | 뒤 페이지로 갈수록 느려지고, 보는 사이에 행이 바뀌면 겹치거나 빠져요 |
| `before`로 나누기 | 뒤 페이지도 시간이 거의 같고 겹치지 않아요 | 다음 페이지로만 갈 수 있어요. 응답을 쓰는 화면도 함께 고쳐야 해요 |

### 선택 기준 (18쪽, 27쪽, 33쪽)

- `Rows Removed by Filter`가 찾은 행보다 훨씬 많으면 `WHERE`와 `ORDER BY`에 맞춰 인덱스를 만들어요. 열이 여러 개면 `=`로 찾는 열을 앞에, 정렬하는 열을 뒤에 적어요.
- 몇백 행뿐인 테이블이나, 품절 여부처럼 값이 두세 가지이고 고르게 섞인 열에는 인덱스를 만들지 않아요.
- 주문, 채팅, 알림처럼 계속 쌓이는 목록은 `before`로 나눠요. 상품 관리처럼 행이 적고 페이지 번호가 필요한 화면은 `OFFSET`으로 충분해요.
- 세 가지를 모두 고쳐도 느리면 17강의 캐시를 검토해요.

## 실습

### 1. 주문 100만 건 넣기

2번 터미널에서 실습 파일 세 개를 받아요. `load.py`는 로그인이 필요한 주소에도 요청을 보낼 수 있게 고친 파일이라, 19강에서 받은 파일을 덮어써요. `test_order_pages.py`는 실습 6까지 고친 뒤에 통과해요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/214-fastapi-slow-query/{many_orders.sql,load.py,test_order_pages.py}"
```

1번 터미널에서 `uv run fastapi run`으로 서버를 실행해요. 코드를 고칠 때마다 `Ctrl+C`로 종료하고 다시 실행해야 해요. 2번 터미널에서는 고객 haneul과 관리자 boss로 로그인해 토큰을 받아요. 비밀번호는 13강에서 정한 `shop-pass-1`이에요. `=` 뒤에는 응답의 `access_token` 값을 붙여 넣어요. 토큰은 30분이 지나면 만료되니 `401`이 나오면 다시 받으세요.

```bash
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
CUSTOMER=복사한_토큰
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl localhost:8000/users/me -H "Authorization: Bearer $CUSTOMER"
```

여기서 `401`이 나오면 이름이 다르거나 아직 가입하지 않은 거예요. `POST /users`로 가입하고, 관리자 권한은 `docker exec my-pg psql -U postgres -d shop_demo -c "UPDATE users SET is_admin = true WHERE name = 'boss'"`로 줘요. 마지막 명령의 응답에 있는 `id`가 내 번호예요. 1이 아니면 아래 SQL의 `user_id = 1`을 그 번호로 바꿔요.

주문이 적을 때의 시간을 먼저 재고, 100만 건을 넣은 뒤 다시 재요. 넣는 데 10초쯤 걸려요.

```bash
curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\n" localhost:8000/orders -H "Authorization: Bearer $BOSS"
docker exec -i my-pg psql -U postgres -d shop_demo < many_orders.sql
curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\n" localhost:8000/orders -H "Authorization: Bearer $BOSS"
curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\n" localhost:8000/orders -H "Authorization: Bearer $CUSTOMER"
TOKEN=$CUSTOMER uv run load.py 50 500 /orders
```

관리자의 목록은 몇 초, 고객의 목록은 수십 ms가 걸려요. 고객 50명으로 부하 테스트를 하면 `가운데 고객`에 몇백 ms가 나와요. `가운데 고객`은 요청 500번의 응답 시간을 짧은 순서로 늘어놓았을 때 가운데 있는 값이에요.

### 2. 실행 계획 확인하기

3번 터미널에서 psql로 접속해요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo
```

```sql
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id = 500000;
```

첫 결과에는 `Seq Scan`과 `Rows Removed by Filter`가, 둘째 결과에는 `Index Scan`이 나와요. 두 `Execution Time`을 적어 두세요. 결과가 길어 화면 아래에 `:`이 보이면 `q`를 눌러 나와요.

### 3. 인덱스 만들고 다시 재기

```sql
CREATE INDEX orders_user_idx ON orders (user_id);
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1;
```

실행 계획에 `Bitmap Index Scan`이 나오고 `Rows Removed`는 없어져요. 2번 터미널에서 `TOKEN=$CUSTOMER uv run load.py 50 500 /orders`를 다시 실행해 인덱스가 없을 때의 시간과 비교해요.

출고 화면이 쓰는 조회도 고쳐요. 인덱스를 만들기 전과 후의 시간을 재요.

```sql
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id;
CREATE INDEX orders_status_id_idx ON orders (status, id);
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE status = '완료';
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id + 0 = 1;
```

마지막 두 조회에서는 인덱스가 있는데도 `Seq Scan`이 나와요. 하나는 거의 모든 행이 조건에 맞기 때문이고, 다른 하나는 조건에서 `user_id`를 계산했기 때문이에요.

### 4. 스무 건씩 나눠 보내기

같은 스무 건을 `OFFSET`과 번호 조건으로 각각 조회해 시간을 비교해요. 첫 번째 조회 결과의 `id`가 앞 페이지의 마지막 번호예요. 세 번째 조회의 `100005`를 그 번호로 바꿔 실행하세요.

```sql
SELECT id FROM orders ORDER BY id DESC LIMIT 1 OFFSET 899999;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders ORDER BY id DESC LIMIT 20 OFFSET 900000;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id < 100005 ORDER BY id DESC LIMIT 20;
```

`orders.py`에서 첫 줄의 `import`에 `Query`를 추가하고, `router = …` 아래에 `LAST_ID`를 적어요. `read_orders` 함수는 아래 코드로 모두 바꿔요.

```python
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
```

```python
LAST_ID = 2_147_483_647
```

```python
@router.get("")
def read_orders(
    limit: int = Query(default=20, ge=1, le=100),
    before: int = LAST_ID,
    user=Depends(get_user),
    conn=Depends(get_conn, scope="function"),
) -> list[Order]:
    if user["isAdmin"]:
        sql = f"SELECT {ORDER_COLS} FROM orders WHERE id < %s ORDER BY id DESC LIMIT %s"
        return conn.execute(sql, (before, limit)).fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s AND id < %s ORDER BY id DESC LIMIT %s"
    return conn.execute(sql, (user["id"], before, limit)).fetchall()
```

서버를 다시 실행하고 두 건씩 받아요. 둘째 줄의 `999270`은 첫 응답에 있는 마지막 `id`로 바꿔요.

```bash
curl "localhost:8000/orders?limit=2" -H "Authorization: Bearer $CUSTOMER"
curl "localhost:8000/orders?limit=2&before=999270" -H "Authorization: Bearer $CUSTOMER"
curl "localhost:8000/orders?limit=1000000" -H "Authorization: Bearer $CUSTOMER"
```

마지막 요청에는 `422`가 와요. 실습 1에서 쓴 명령으로 관리자의 목록을 다시 재면 3초 걸리던 요청이 15ms쯤으로 줄어 있어요. `TOKEN=$CUSTOMER uv run load.py 50 500 /orders`도 다시 실행해 앞의 두 결과와 비교하세요.

### 5. 열 두 개를 묶은 인덱스 만들기

주문이 없는 새 고객을 만들고 응답에서 번호를 확인해요.

```bash
curl -X POST localhost:8000/users -H "Content-Type: application/json" -d '{"name": "newbie", "password": "shop-pass-1"}'
```

psql에서 `1003`을 그 번호로 바꿔 조회하고, 인덱스를 바꾼 뒤 다시 조회해요.

```sql
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1003 ORDER BY id DESC LIMIT 20;
DROP INDEX orders_user_idx;
CREATE INDEX orders_user_id_idx ON orders (user_id, id);
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1003 ORDER BY id DESC LIMIT 20;
```

다른 팀원의 데이터베이스에도 같은 인덱스를 만들 수 있게 `indexes.sql` 파일로 저장해요.

```sql
CREATE INDEX IF NOT EXISTS orders_user_id_idx ON orders (user_id, id);
CREATE INDEX IF NOT EXISTS orders_status_id_idx ON orders (status, id);
```

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < indexes.sql
```

이미 있는 인덱스라 건너뛴다는 `NOTICE`가 두 번 나와요.

### 6. 상품 이름을 한 번에 조회하기

`models.py`의 `class Order` 아래에 응답 모델을 추가해요. 위아래로 두 줄씩 비워요.

```python
class OrderLine(Order):
    productName: str
```

`db.py`의 `ORDER_COLS`를 바꿔요. `orders`와 `products`에 모두 `id` 열이 있어서 어느 테이블의 열인지 적어야 해요.

```python
ORDER_COLS = 'orders.id, orders.product_id AS "productId", orders.qty, orders.status'
```

`orders.py`에서는 `models`에서 `OrderLine`도 가져오고, `LAST_ID` 아래에 `LINES`를 추가해요. `read_orders`는 `) -> list[Order]:`부터 끝까지 바꿔요.

```python
from models import Order, OrderIn, OrderLine, OrderPatch
```

```python
LINES = f"""
SELECT {ORDER_COLS}, products.name AS "productName"
FROM orders JOIN products ON products.id = orders.product_id
"""
```

```python
) -> list[OrderLine]:
    if user["isAdmin"]:
        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"
        return conn.execute(sql, (before, limit)).fetchall()
    sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"
    return conn.execute(sql, (user["id"], before, limit)).fetchall()
```

서버를 다시 실행하고 요청을 보내면 주문마다 `productName`이 있어요.

```bash
curl "localhost:8000/orders?limit=2" -H "Authorization: Bearer $CUSTOMER"
```

SQL이 한 번만 나가는지 로그에서 세어 봐요. psql에서 모든 SQL을 로그에 남기도록 설정하고, 1분쯤 다른 요청을 보내지 않은 다음 요청을 보내고 세요. 두 SQL은 한 줄씩 실행해요.

```sql
ALTER SYSTEM SET log_statement = 'all';
SELECT pg_reload_conf();
```

```bash
curl -s -o /dev/null "localhost:8000/orders?limit=100" -H "Authorization: Bearer $BOSS"
docker logs --since 1m my-pg 2>&1 | grep -c "JOIN products"
```

`1`이 나오면 돼요. `0`이면 요청을 보낸 지 1분이 지난 것이니 다시 보내고 바로 세세요. `2` 이상이면 1분 안에 요청을 여러 번 보낸 거예요. 다 셌으면 psql에서 설정을 꼭 되돌리세요. 그대로 두면 고객 이름 같은 값까지 로그에 쌓이고, 컨테이너를 다시 시작해도 설정이 남아요.

```sql
ALTER SYSTEM RESET log_statement;
SELECT pg_reload_conf();
```

### 7. 테스트 실행하기

`uv run pytest`를 실행해 `55 passed`가 나오는지 확인해요. 그다음 `orders.py`의 고객 쪽 SQL에서 `orders.user_id = %s AND`와 `user["id"],`를 잠깐 지우고 다시 실행하면, 다른 고객의 주문이 보여서 테스트 두 개가 실패해요. 확인한 뒤 되돌리세요.

### 8. 직접 해 보기: 완료된 주문 스무 건

완료된 주문 가운데 최근 스무 건을 찾는 SQL을 적고 `EXPLAIN ANALYZE`로 확인해요. 실습 3에서 `status = '완료'`로 찾을 때는 인덱스를 쓰지 않았어요. 이번에는 실행 계획이 어떻게 다른지, 왜 달라졌는지 설명해 보세요.

### 9. 연습용 주문 지우기

```sql
TRUNCATE orders;
DELETE FROM users WHERE name LIKE '연습고객%';
```

`TRUNCATE`를 실행하면 `shop_demo`의 주문이 모두 지워져요. 연습용이 아닌 내 주문도 함께 지워지지만, 인덱스는 남아요. 21강은 주문이 몇 건이든 시작할 수 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `EXPLAIN ANALYZE SELECT …` | SQL을 실행하고 행을 찾은 방법과 걸린 시간 보기 |
| `CREATE INDEX 이름 ON orders (user_id, id)` | 고객별로, 같은 고객 안에서는 주문 번호로 정렬한 인덱스 만들기 |
| `DROP INDEX 이름` | 인덱스 지우기. 테이블의 행은 지워지지 않아요 |
| `\d orders` | psql에서 테이블의 열과 인덱스 보기 |
| `ORDER BY id DESC LIMIT 20` | 최근 스무 건만 조회하기 |
| `limit: int = Query(default=20, ge=1, le=100)` | 1부터 100까지만 받고, 적지 않으면 20 쓰기 |
| `ALTER SYSTEM SET log_min_duration_statement = '100'` | 100ms보다 오래 걸린 SQL을 로그에 남기기. `SELECT pg_reload_conf();`까지 실행해야 적용돼요 |
| `TOKEN=$CUSTOMER uv run load.py 50 500 /orders` | 로그인한 고객 50명이 요청 500번을 나눠 보내기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 인덱스를 만들었는데 `Seq Scan`이 나와요 | 테이블이 작거나, 조건에 맞는 행이 많거나, 조건에서 열을 계산했어요 | 행 수와 `WHERE`를 확인해요. 앞의 두 경우에는 고치지 않아도 돼요 |
| `relation "orders_user_idx" already exists` | 같은 이름의 인덱스가 있어요 | `DROP INDEX orders_user_idx;`로 지우고 다시 만들어요 |
| `column reference "id" is ambiguous` | 두 테이블에 모두 `id` 열이 있어요 | `orders.id`처럼 테이블 이름을 붙여요 |
| `NameError: name 'Query' is not defined` | `import`에 `Query`가 없어요 | `orders.py`의 첫 줄에 추가해요 |
| 부하 테스트의 응답이 모두 `401`이에요 | 토큰이 비었거나 30분이 지났어요 | 다시 로그인해 `CUSTOMER`를 바꿔요 |
| `/orders`에 스무 건만 나와요 | `limit`의 기본값이 20이에요 | `limit`과 `before`로 이어서 받아요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s214`에 있고, `demo.py`는 같은 폴더의 `s209`에서 시작해요. 실행하는 동안 PostgreSQL 설정을 바꾸니 수업에 쓰는 컨테이너가 아닌 새 컨테이너에서 실행하세요. 로그를 세기 전에 1분씩 기다려서 모두 6분쯤 걸려요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55414:5432 -d postgres:18
docker run --name lab-rd -p 127.0.0.1:56414:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8064 PG_PORT=55414 REDIS_PORT=56414 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-slow-query-slides.html
```

- 버전은 uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, psycopg 3.3.10, PostgreSQL 18.7이에요. 2026년 12월 30일에 코어가 네 개인 Linux에서 실행했고, 화면에는 포트를 8000, 5432, 6379로, 경로를 `/Users/haneul`로 바꿔 적었어요.
- 시간은 세 번에서 다섯 번 재서 중간값을 적었고, 전체 값은 `tools/out/res.json`의 `facts`에 있어요. 코어 수가 다르면 `Parallel Seq Scan`과 `Workers` 줄이 없을 수 있고, 새 고객의 실행 계획도 다를 수 있어요. `many_orders.sql`에서 `setseed`를 쓰기 때문에 PostgreSQL 버전이 같으면 주문이 고객에게 똑같이 나뉘어요.
- 2026년 12월 31일에 `orders`에 `unit_price` 열이 생겨서 `many_orders.sql`과 21쪽의 `INSERT`를 고치고, 21쪽만 다시 실행했어요. 나머지 시간과 실행 계획은 열을 추가하기 전에 잰 값이에요. 지금은 주문 한 행이 커져서 테이블이 50MB(6,370페이지)에서 57MB(7,353페이지)로 늘고, 실행 계획의 `Buffers`와 `cost`도 화면보다 크게 나와요. 주문 번호, 상품, 고객, 수량은 그대로예요.
- 실습 8의 답: 완료된 주문 스무 건은 기본 키 인덱스를 큰 번호부터 거꾸로 읽어서 0.05ms에 찾아요. 거의 모든 행이 완료라서 50행만 읽고 스무 건을 채워요. `(status, id)` 인덱스를 쓸 때도 있는데, 어느 쪽이든 테이블을 모두 읽지는 않아요.
- 21강부터의 `shop-api`는 이 강의의 `ORDER_COLS`, `OrderLine`, `indexes.sql`을 그대로 써요. 14강처럼 SQLAlchemy를 쓰는 코드에서는 `selectinload`나 `joinedload`로 N+1 문제를 고쳐요. 이 강의에서는 SQL로만 다뤄요.
- 근거: 실행 결과와 PostgreSQL 18 문서의 [EXPLAIN 쓰기](https://www.postgresql.org/docs/18/using-explain.html), [인덱스 소개](https://www.postgresql.org/docs/18/indexes-intro.html), [여러 열을 묶은 인덱스](https://www.postgresql.org/docs/18/indexes-multicolumn.html), [LIMIT과 OFFSET](https://www.postgresql.org/docs/18/queries-limit.html)을 2026년 12월 30일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) · [커리큘럼](../README.md) · [다음: FastAPI 21강 · 사진 한 장 받기 →](../215-fastapi-upload)

<!-- /curriculum:nav -->
