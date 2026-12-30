# FastAPI 20강 · 느린 조회 찾아 고치기

> 주문이 네 건일 때 7ms였던 주문 목록이 100만 건이 되자 3초예요. 무엇이 느린지 짐작하지 않고 데이터베이스에게 `EXPLAIN ANALYZE`로 물어봐요. 처음부터 다 읽는 조회에는 인덱스를 만들고, 답은 스무 건씩 나눠 보내고, 요청 한 번에 101번 나가던 SQL은 한 번으로 줄여요. 3초가 7ms로 돌아와요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/214-fastapi-slow-query/fastapi-slow-query-slides.html) · [PDF 받기](https://axroadmap.com/decks/214-fastapi-slow-query/fastapi-slow-query-slides.pdf) | [FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) | [FastAPI 21강 · 사진 한 장 받기](../215-fastapi-upload) |

<!-- /curriculum:top -->

## 학습 목표

- 느린 요청을 찾아, 찾는 일이 느린지 답을 만드는 일이 느린지 나눠 봐요.
- `EXPLAIN ANALYZE`의 결과에서 세 군데를 읽고 데이터베이스가 줄을 어떻게 찾았는지 말해요.
- `CREATE INDEX`로 인덱스를 만들고, 인덱스가 있어도 안 쓰이는 때를 알아봐요.
- `LIMIT`과 `before`로 목록을 스무 건씩 나눠 주고, `OFFSET`과 무엇이 다른지 설명해요.
- 요청 한 번에 SQL이 몇 번 나가는지 세고, `JOIN`으로 한 번에 받아요.

## 시작하기 전에

- FastAPI 19강 끝의 `~/shop-api`에서 이어 해요. `uv run pytest`가 `48 passed`인 상태면 돼요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요.
- 연습용 주문 100만 건을 `shop_demo`에 넣어요. 디스크를 100MB쯤 써요. 끝에 표를 비울 때 그동안 넣은 내 주문도 함께 지워져요. 남기고 싶으면 `docker exec my-pg pg_dump -U postgres shop_demo > before-20.sql`로 먼저 떠 둬요.
- 터미널을 세 개 써요. 하나는 쇼핑몰 서버, 하나는 요청을 보내는 곳, 하나는 psql이에요. Windows는 Git Bash에서 치고, 새 창을 열 때마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.
- 이 교안의 화면은 코어 네 개짜리 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 시간은 컴퓨터마다 다르니 앞뒤가 몇 배인지를 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 주문이 100만 건이 되자 3초예요 | 3~6 | 3초가 어디서 나오는지, 고객 50명, 느린 SQL 기록 |
| 2 · 어떻게 찾았는지 묻기 | 7~10 | `EXPLAIN ANALYZE`, 다 읽는 조회, 기본 키 |
| 3 · 인덱스로 바로 찾기 | 11~13 | 찾아보기, `CREATE INDEX`, 다시 재기 |
| 4 · 인덱스가 있어도 안 쓰는 때 | 14~18 | 출고 화면, 흔한 값, 칸을 계산할 때, 인덱스의 값 |
| 5 · 스무 개씩 나눠 받기 | 19~27 | `LIMIT`, `OFFSET`의 두 문제, `before`, 두 칸 인덱스 |
| 6 · 요청 한 번에 SQL이 101번 | 28~33 | N+1, `JOIN`, 테스트, 고치는 순서 |
| 정리 | 34~36 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 느린 까닭은 둘이에요 (4~5쪽)

관리자의 주문 목록은 답이 51MB예요. 데이터베이스가 읽는 데는 0.15초이고, 나머지는 파이썬으로 옮기고 JSON으로 바꾸는 시간이에요. 보내는 줄을 줄여야 해요. 고객 한 명의 목록은 답이 작은데 찾느라 100만 줄을 다 읽어요. 이쪽은 찾는 방법을 바꿔야 해요. 혼자 재면 32ms라 괜찮아 보여도 고객 50명이 함께 열면 724ms예요.

### EXPLAIN ANALYZE에서 볼 세 군데 (7~10쪽)

| 보는 곳 | 뜻 |
| --- | --- |
| `Seq Scan`, `Index Scan` | 표를 처음부터 다 읽었는지, 인덱스로 바로 갔는지 |
| `Rows Removed by Filter` | 읽었는데 버린 줄의 수. 크면 헛일이 많아요 |
| `Execution Time` | 실제로 걸린 시간 |

`ANALYZE`를 붙이면 SQL을 정말 실행해요. `UPDATE`와 `DELETE`에 붙이면 줄이 바뀌니, 고객이 쓰는 데이터베이스에서는 `SELECT`로만 해요.

### 인덱스를 만들 자리 (11~18쪽)

인덱스는 책 뒤의 찾아보기예요. 칸의 값이 순서대로 놓여 있고, 그 줄이 표의 어디에 있는지 적혀 있어요. 자주 도는 조회의 `WHERE`에 나오고, 찾는 줄이 전체에 비해 적을 때 만들어요. 기본 키와 `UNIQUE` 칸에는 저절로 생기지만, `user_id` 같은 외래 키에는 생기지 않아요.
거의 모든 줄이 맞는 값을 찾거나 `date(created_at)`처럼 칸을 계산하면 있어도 안 쓰여요. 공짜도 아니에요. 줄을 넣을 때마다 인덱스에도 적어요.

### 몇 번째 대신 어디까지 봤는지 (20~27쪽)

`OFFSET 900000`은 90만 줄을 세면서 버려요. 보는 사이에 새 주문이 들어오면 같은 주문이 다음 쪽에 또 나와요. 마지막으로 본 번호를 `before`로 보내면 그 자리로 바로 가고 겹치지 않아요. 대신 37쪽으로 바로 가는 화면은 못 만들어요.
이때 인덱스는 `(user_id, id)`처럼 두 칸으로 만들어요. 고객으로 먼저 세우고 그 안에서 번호로 세워서, 주문이 하나도 없는 고객도 바로 끝나요.

### 목록 한 번, 줄마다 한 번씩 (28~31쪽)

주문을 꺼내고 `for`로 돌며 상품 이름을 물으면 주문 100건에 SQL이 101번이에요. N+1이라고 불러요. 답은 맞아서 눈에 안 띄고, 서버와 데이터베이스가 멀어질수록 느려져요. `JOIN`으로 한 번에 받아요.

## 실습

### 1. 주문 100만 건 넣기

파일 세 개를 받아요. `load.py`는 19강 것을 새것으로 바꿔요. 로그인이 필요한 주소에도 보낼 수 있어요. `test_order_pages.py`는 6번까지 고친 뒤에 통과해요.

```bash
cd ~/shop-api
curl -O "https://axroadmap.com/decks/214-fastapi-slow-query/{many_orders.sql,load.py,test_order_pages.py}"
```

첫 번째 터미널에서 `uv run fastapi run`으로 서버를 켜요. 코드를 고칠 때마다 `Ctrl+C`로 끄고 다시 켜요. 두 번째 터미널에서는 고객 haneul과 관리자의 토큰을 받아요. 이름과 비밀번호는 13강에서 정한 것이에요. `=` 뒤에 응답의 `access_token` 글자를 붙여요. 토큰은 30분짜리라 `401`이 나오면 다시 받아요.

```bash
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
CUSTOMER=복사한_토큰
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl localhost:8000/users/me -H "Authorization: Bearer $CUSTOMER"
```

`401`이 나오면 이름이 다르거나 아직 없는 거예요. `POST /users`로 만들고, 관리자는 `docker exec my-pg psql -U postgres -d shop_demo -c "UPDATE users SET is_admin = true WHERE name = 'boss'"`로 정해요. 마지막 줄의 `id`가 내 번호예요. 아래의 `user_id = 1`은 이 번호로 바꿔 적어요.

지금 목록을 재 두고, 주문을 넣고, 다시 재요. 넣는 데 10초쯤 걸려요.

```bash
curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\n" localhost:8000/orders -H "Authorization: Bearer $BOSS"
docker exec -i my-pg psql -U postgres -d shop_demo < many_orders.sql
curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\n" localhost:8000/orders -H "Authorization: Bearer $BOSS"
curl -s -o /dev/null -w "%{time_total}초  %{size_download}바이트\n" localhost:8000/orders -H "Authorization: Bearer $CUSTOMER"
TOKEN=$CUSTOMER uv run load.py 50 500 /orders
```

관리자는 몇 초, 고객은 수십 ms예요. 고객 50명을 보내면 가운데 고객도 몇백 ms를 기다려요.

### 2. 어떻게 찾았는지 묻기

세 번째 터미널에서 psql을 켜요.

```bash
docker exec -it my-pg psql -U postgres -d shop_demo
```

```sql
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id = 500000;
```

첫 결과에는 `Seq Scan`과 `Rows Removed by Filter`가, 둘째에는 `Index Scan`이 있어요. 두 `Execution Time`을 적어 둬요. 결과가 화면을 넘겨서 `:`이 보이면 `q`를 눌러 나와요.

### 3. 인덱스 만들고 다시 재기

```sql
CREATE INDEX orders_user_idx ON orders (user_id);
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1;
```

`Index`라는 말이 보이고 `Rows Removed`가 없어졌어요. 두 번째 터미널에서 `TOKEN=$CUSTOMER uv run load.py 50 500 /orders`를 다시 쳐서 앞의 숫자와 견줘요.

출고 화면이 쓰는 조회도 고쳐요. 앞뒤로 시간을 재요.

```sql
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id;
CREATE INDEX orders_status_id_idx ON orders (status, id);
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id > 0 AND status = '접수' ORDER BY id;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE status = '완료';
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id + 0 = 1;
```

뒤의 둘은 인덱스가 있는데도 `Seq Scan`이에요. 하나는 거의 모든 줄이 맞아서, 하나는 칸을 계산해서예요.

### 4. 스무 건씩 나눠 주기

`OFFSET`과 `before`를 같은 자리에서 견줘요. 첫 조회가 보여 준 `id`가 앞 쪽의 마지막 번호예요. 셋째 조회의 `100005`를 그 번호로 바꿔 적어요. 둘째와 셋째는 같은 스무 줄이에요.

```sql
SELECT id FROM orders ORDER BY id DESC LIMIT 1 OFFSET 899999;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders ORDER BY id DESC LIMIT 20 OFFSET 900000;
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE id < 100005 ORDER BY id DESC LIMIT 20;
```

`orders.py`에서 첫 줄의 `import`에 `Query`를 더하고, `router = …` 아래에 `LAST_ID`를 적고, `read_orders`를 통째로 바꿔요.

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

서버를 다시 켜고 두 건씩 받아요. 둘째 줄의 번호는 첫 답의 마지막 `id`예요.

```bash
curl "localhost:8000/orders?limit=2" -H "Authorization: Bearer $CUSTOMER"
curl "localhost:8000/orders?limit=2&before=999270" -H "Authorization: Bearer $CUSTOMER"
curl "localhost:8000/orders?limit=1000000" -H "Authorization: Bearer $CUSTOMER"
```

마지막은 `422`예요. 1번에서 쓴 시간 재는 명령을 관리자로 다시 치면 수 ms예요. `TOKEN=$CUSTOMER uv run load.py 50 500 /orders`도 다시 쳐서 앞의 두 번과 견줘요.

### 5. 두 칸을 묶은 인덱스

주문이 없는 새 고객을 만들고 번호를 봐요.

```bash
curl -X POST localhost:8000/users -H "Content-Type: application/json" -d '{"name": "newbie", "password": "shop-pass-1"}'
```

psql에서 그 번호로 물어보고, 인덱스를 바꾼 뒤 다시 물어요.

```sql
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1003 ORDER BY id DESC LIMIT 20;
DROP INDEX orders_user_idx;
CREATE INDEX orders_user_id_idx ON orders (user_id, id);
EXPLAIN ANALYZE SELECT id, product_id, qty, status FROM orders WHERE user_id = 1003 ORDER BY id DESC LIMIT 20;
```

만든 인덱스는 파일로 남겨요. `indexes.sql`을 만들어요.

```sql
CREATE INDEX IF NOT EXISTS orders_user_id_idx ON orders (user_id, id);
CREATE INDEX IF NOT EXISTS orders_status_id_idx ON orders (status, id);
```

```bash
docker exec -i my-pg psql -U postgres -d shop_demo < indexes.sql
```

이미 있으니 건너뛴다는 `NOTICE`가 두 번 나와요.

### 6. 상품 이름을 한 번에 받기

`models.py`의 `class Order` 아래에 더해요. 위아래로 두 줄씩 비워요.

```python
class OrderLine(Order):
    productName: str
```

`db.py`의 `ORDER_COLS`를 바꿔요. 표를 둘 붙이면 `id`가 둘이라 어느 표인지 적어야 해요.

```python
ORDER_COLS = 'orders.id, orders.product_id AS "productId", orders.qty, orders.status'
```

`orders.py`는 `models`에서 `OrderLine`도 가져오고, `LAST_ID` 아래에 `LINES`를 더하고, `read_orders`를 고쳐요.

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

서버를 다시 켜고 봐요. 줄마다 `productName`이 있어요.

```bash
curl "localhost:8000/orders?limit=2" -H "Authorization: Bearer $CUSTOMER"
```

SQL이 정말 한 번인지 세 봐요. psql에서 모든 SQL을 기록하게 켜고, 1분쯤 다른 요청을 보내지 않은 다음에 세요. 한 줄씩 쳐요.

```sql
ALTER SYSTEM SET log_statement = 'all';
SELECT pg_reload_conf();
```

```bash
curl -s -o /dev/null "localhost:8000/orders?limit=100" -H "Authorization: Bearer $BOSS"
docker logs --since 1m my-pg 2>&1 | grep -c "JOIN products"
```

`1`이면 돼요. `0`이면 1분이 지난 거니 다시 보내고 바로 세요. `2`가 넘으면 1분 안에 여러 번 보낸 거예요. 다 셌으면 psql에서 꼭 꺼요. 켜 두면 고객 이름 같은 값까지 기록에 쌓이고, 컨테이너를 껐다 켜도 설정이 남아요.

```sql
ALTER SYSTEM RESET log_statement;
SELECT pg_reload_conf();
```

### 7. 테스트 돌리기

```bash
uv run pytest
```

`55 passed`면 돼요. `orders.py`의 고객 쪽 SQL에서 `orders.user_id = %s AND`와 `user["id"],`를 잠깐 지우고 다시 돌려 봐요. 남의 주문이 보여서 두 개가 실패해요. 본 다음 되돌려요.

### 8. 변형: 완료된 주문 스무 건

완료된 주문 가운데 최근 스무 건을 찾는 조회를 적고 `EXPLAIN ANALYZE`로 봐요. 앞에서 `status = '완료'`는 인덱스를 안 썼어요. 이번에는 어떤지, 왜 달라졌는지 말해 봐요.

### 9. 연습용 주문 지우기

```sql
TRUNCATE orders;
DELETE FROM users WHERE name LIKE '연습고객%';
```

`TRUNCATE`는 `shop_demo`의 주문을 모두 지워요. 연습용이 아닌 내 주문도 함께예요. 인덱스는 남아요. 21강은 주문이 몇 건이든 괜찮아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `EXPLAIN ANALYZE SELECT …` | 실제로 실행하고, 어떻게 찾았는지와 걸린 시간 보기 |
| `CREATE INDEX 이름 ON orders (user_id, id)` | 고객으로 먼저, 그 안에서 번호로 세운 인덱스 만들기 |
| `DROP INDEX 이름` | 인덱스 지우기. 표의 줄은 그대로예요 |
| `\d orders` | psql에서 표의 칸과 인덱스 보기 |
| `ORDER BY id DESC LIMIT 20` | 최근 스무 줄만 받기 |
| `limit: int = Query(default=20, ge=1, le=100)` | 1에서 100까지만 받고, 안 적으면 20 |
| `ALTER SYSTEM SET log_min_duration_statement = '100'` | 100ms보다 오래 걸린 SQL을 기록에 남기기 |
| `TOKEN=$CUSTOMER uv run load.py 50 500 /orders` | 로그인한 고객 50명이 모두 500번 요청하기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| 인덱스를 만들었는데 `Seq Scan`이에요 | 표가 작거나, 맞는 줄이 많거나, 칸을 계산했어요 | 줄 수와 `WHERE` 보기. 고장이 아닐 때가 많아요 |
| `relation "orders_user_idx" already exists` | 같은 이름의 인덱스가 있어요 | `DROP INDEX orders_user_idx;` 뒤에 다시 만들기 |
| `column reference "id" is ambiguous` | 두 표에 `id`가 다 있어요 | `orders.id`처럼 표 이름 붙이기 |
| `NameError: name 'Query' is not defined` | `import`에 `Query`가 없어요 | `orders.py` 첫 줄 고치기 |
| 부하 시험이 `401`뿐이에요 | 토큰이 비었거나 30분이 지났어요 | 다시 로그인해 `CUSTOMER` 받기 |
| `/orders`에 스무 건만 와요 | 오늘 바꾼 약속이에요 | `limit`과 `before`로 이어 받기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s214`에 있어요. `demo.py`는 같은 폴더의 `s209`에서 시작해요. PostgreSQL 설정을 잠깐씩 바꾸니 꼭 따로 만든 컨테이너를 써요. 설정을 켜기 전에 1분씩 기다려서 6분쯤 걸려요.

```bash
docker run --name lab-pg -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55414:5432 -d postgres:18
docker run --name lab-rd -p 127.0.0.1:56414:6379 -d redis:8
for db in shop_demo shop_test; do docker exec lab-pg createdb -U postgres $db; done
API_PORT=8064 PG_PORT=55414 REDIS_PORT=56414 PG_CONTAINER=lab-pg REDIS_CONTAINER=lab-rd python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-slow-query-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, psycopg 3.3.10, PostgreSQL 18.7. 2026년 12월 30일에 코어 네 개짜리 Linux에서 실행했어요. 화면에는 8000, 5432, 6379와 `/Users/haneul`로 바꿔 적었어요.
- 시간은 세 번에서 다섯 번 재서 가운데 값을 적었어요. 전체 값은 `tools/out/res.json`의 `facts`에 있어요. 코어 수가 다르면 `Parallel Seq Scan`과 `Workers` 줄이 없을 수 있고, 새 고객의 계획도 다를 수 있어요. `setseed`를 써서 주문이 나뉘는 모양은 같은 버전에서 같아요.
- 변형의 답: 완료 스무 건은 기본 키 인덱스를 거꾸로 읽어서 0.05ms예요. 완료가 거의 모든 줄이라 몇 줄만 봐도 스무 건이 차요. `(status, id)`를 쓸 때도 있어요. 둘 다 표를 다 읽지 않아요.
- 21강부터의 `shop-api`는 이 강의의 `ORDER_COLS`, `OrderLine`, `indexes.sql`을 그대로 써요.
- 14강처럼 SQLAlchemy를 쓰는 코드에서는 N+1을 `selectinload`나 `joinedload`로 고쳐요. 이 강의에서는 SQL로만 다뤄요.
- 근거: 실행 결과와 PostgreSQL 18 문서의 [EXPLAIN 쓰기](https://www.postgresql.org/docs/18/using-explain.html), [인덱스 소개](https://www.postgresql.org/docs/18/indexes-intro.html), [여러 칸 인덱스](https://www.postgresql.org/docs/18/indexes-multicolumn.html), [LIMIT과 OFFSET](https://www.postgresql.org/docs/18/queries-limit.html)을 2026년 12월 30일에 봤어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 19강 · 배포 준비](../209-fastapi-deploy-ready) · [커리큘럼](../README.md) · [다음: FastAPI 21강 · 사진 한 장 받기 →](../215-fastapi-upload)

<!-- /curriculum:nav -->
