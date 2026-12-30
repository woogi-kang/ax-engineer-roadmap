# FastAPI 12강 · API 테스트

> 코드를 고칠 때마다 `curl`을 다시 치고 눈으로 읽던 일을 `uv run pytest` 한 줄로 바꿔요. 11강에서 파일을 나눈 `~/shop-api`에 테스트 파일 세 개를 더하고, API 코드는 고치지 않아요. 진짜 데이터베이스에 대고 테스트를 두 번 돌리면 실패하는 장면에서 시작해, 막힐 때마다 연습용 데이터베이스, 바꿔 끼우기, ROLLBACK, fixture를 하나씩 더해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/190-fastapi-testing/fastapi-testing-slides.html) · [PDF 받기](https://axroadmap.com/decks/190-fastapi-testing/fastapi-testing-slides.pdf) | [FastAPI 11강 · 파일 나누기와 설정](../189-fastapi-structure) | [FastAPI 13강 · 로그인과 권한](../191-fastapi-auth) |

<!-- /curriculum:top -->

## 학습 목표

- `TestClient`로 서버를 켜지 않고 요청을 보내, 상태 코드와 JSON을 `assert`로 확인해요.
- 테스트를 두 번 돌리면 깨지는 까닭을 COMMIT으로 설명해요.
- 연습용 데이터베이스 `shop_test`를 만들고, `app.dependency_overrides`로 테스트할 때만 그쪽에 연결해요.
- 준비와 정리를 `@pytest.fixture`의 `yield` 위아래에 두고, `conftest.py`로 여러 파일이 함께 써요.
- 고장 난 API를 테스트 결과로 찾아 고치고, 이 테스트가 확인하지 못하는 것을 말해요.

## 시작하기 전에

- [FastAPI 11강](../189-fastapi-structure) 끝의 `~/shop-api`에서 이어 해요. 파일 여섯 개(`main.py`, `products.py`, `orders.py`, `models.py`, `db.py`, `settings.py`)와 `.env`, `shop.sql`이 있어야 해요.
- `test_` 이름, `assert`, 실패 화면 읽기, `parametrize`는 [파이썬 프로그래밍 19강](../176-pytest)에서 배웠어요. 여기서는 다시 설명하지 않아요.
- `get_conn`의 `yield`와 `Depends`, ROLLBACK해도 번호는 돌아오지 않는 것은 [FastAPI 8강](../136-fastapi-postgres)에서 봤어요.
- `my-pg` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg`를 쳐요. Windows는 Git Bash에서 쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 두 번 돌리면 깨지는 테스트 | 3~6 | 눈으로 읽던 curl, 테스트 두 개, 두 번째 실행의 `5 == 4`, 표에 남은 지우개 |
| 2 · TestClient로 요청 보내기 | 7~9 | 서버를 건너뛰는 길, `status_code`와 `json()`, 404가 맞는 요청 |
| 3 · 연습용 데이터베이스로 바꿔 끼우기 | 10~13 | `shop_test` 만들기, `dependency_overrides`, 그래도 실패하는 두 번째 |
| 4 · 끝나면 ROLLBACK | 14~16 | COMMIT되는 순간, 테스트가 들고 있는 연결, 이 연결에서만 보이는 줄 |
| 5 · fixture로 준비와 정리 묶기 | 17~22 | 되풀이되는 줄, `@pytest.fixture`, 두 `yield` 비교, `client`, 정리 순서, `conftest.py` |
| 6 · 테스트 14개로 늘리기 | 23~26 | 상품 7개, 주문 7개, `14 passed`, 번호를 숫자로 적은 함정 |
| 7 · 자주 나는 오류 | 27~30 | NameError, `fixture not found`, `shop_test` 없음, 빼먹은 `clear()` |
| 8 · 실제 상황 | 31~36 | 동료가 고친 두 곳 찾기, 테스트가 없던 PUT, 진짜 `get_conn`, 확인하지 못하는 것 |
| 정리 | 37~38 | 막힐 때 보는 표, 하나씩 더한 까닭 |

## 핵심 개념

### 어제 통과한 테스트가 왜 오늘 실패하나요? (3~6쪽)

테스트가 보낸 POST도 진짜 요청이에요. `get_conn`은 요청이 끝나면 COMMIT하니까 지우개가 `shop_demo`에 저장돼요. 첫 실행은 상품 네 개에서 시작했지만 두 번째 실행은 다섯 개에서 시작해요. 그래서 코드를 안 고쳤는데 `assert 5 == 4`가 나와요. 조회만 하는 테스트는 몇 번을 돌려도 같아요. 표에 쓰는 테스트가 있으면, 끝난 뒤 처음 상태로 돌려놓는 일까지 테스트의 몫이에요.

### 서버를 안 켰는데 어떻게 답이 오나요? (7~9쪽)

`curl`은 8000번에서 기다리는 서버로 요청을 보내고, 서버가 그 요청을 `app`에 넘겨요. `TestClient(app)`은 서버를 건너뛰고 `app`에 바로 넘겨요. 경로 함수, 422 검사, `get_conn`, SQL은 똑같이 돌아요.

메서드는 `client.post`처럼 이름으로, `-d`의 본문은 `json=`에 딕셔너리로 적어요. 답의 `201`은 `res.status_code`, 본문은 `res.json()`으로 꺼내요. 목록이면 리스트, 하나면 딕셔너리예요.

### 연습용 데이터베이스만 있으면 되지 않나요? (10~13쪽)

`shop_test`를 만들어도 API는 `.env`에 적힌 `shop_demo`에 연결해요. `.env`를 고쳤다 되돌리는 방법은 한 번만 잊어도 서버가 연습용을 봐요. 그래서 `app.dependency_overrides[get_conn] = get_test_conn`을 적어요. FastAPI는 `Depends`에 적힌 함수를 부르기 전에 이 딕셔너리를 먼저 보고, 짝이 있으면 그 함수를 대신 불러요. 이제 진짜 상품은 안전해요. 그런데 두 번째 실행은 여전히 실패해요. 지우개가 쌓이는 장소가 `shop_test`로 바뀌었을 뿐이에요.

### ROLLBACK은 누가 언제 하나요? (14~16쪽)

ROLLBACK은 COMMIT 전에만 돼요. 요청이 연결을 열고 닫으면 테스트가 끼어들 틈 없이 COMMIT돼요. 그래서 연결을 여는 쪽을 테스트로 옮겨요. 테스트가 연결을 열고, `get_test_conn`은 그 연결을 `return`만 해요. 확인이 끝나면 테스트가 `conn.rollback()`을 불러요. 8강에서는 `return conn`이 닫힌 연결을 넘겼지만, 여기서는 `with` 블록이 함수 바깥에 있어서 연결이 열려 있어요.

### fixture의 yield는 get_conn의 yield와 무엇이 다른가요? (17~22쪽)

모양은 같아요. 연결을 열고 `yield`로 빌려준 채 기다렸다가, 빌려 간 쪽이 끝나면 나머지를 돌려요. `get_conn`은 FastAPI가 요청마다 부르고, fixture는 pytest가 테스트마다 불러요. 정말 다른 곳은 `yield` 다음이에요. `get_conn`은 블록이 끝나며 COMMIT하고, fixture는 `conn.rollback()`부터 불러서 표에 남는 것이 없어요.

테스트의 매개변수에 `client`라고 적으면 pytest가 같은 이름의 fixture를 찾아 실행하고 값을 넣어 줘요. `client`가 `conn`을 받으니 `conn`부터 준비해요. 정리는 반대로 `client`가 먼저예요. 테스트가 실패해도 `yield` 다음 줄은 돌아요.

### 14개가 통과하면 안심해도 되나요? (31~36쪽)

적어 둔 것만 맞다는 뜻이에요. `replace_product`에서 `WHERE`가 빠져 상품이 모두 필통으로 바뀌어도, PUT 테스트가 없으면 14개는 초록이에요(34쪽). 바꿔 끼운 것도 확인할 수 없어요. 진짜 `get_conn`이 COMMIT을 빠뜨려도 테스트는 그 함수를 부르지 않아서 모두 통과해요(35쪽).

| 확인하지 못하는 것 | 까닭 | 이렇게 봐요 |
| --- | --- | --- |
| 진짜 `get_conn`의 연결과 COMMIT | 테스트용 연결로 바꿔 끼웠어요 | 서버를 켜고 등록한 뒤 다시 조회해요 |
| 9강의 CORS | 브라우저가 막는 일이고, 적은 테스트도 없어요 | 화면을 열고 Console을 봐요 |
| 여러 고객이 동시에 보내는 요청 | 요청을 하나씩, 한 연결로 보내요 | 오늘 방법으로는 못 봐요 |
| 데이터베이스 오류 뒤의 다음 요청 | 한 연결이라 실패한 트랜잭션이 이어져요 | 다음 요청은 새 테스트로 나눠요 |

## 실습

### 1. 진짜 데이터베이스에 두 번 돌려 보기

화면과 숫자를 맞추려고 `shop.sql`을 다시 넣어 상품 네 개로 시작해요. 앞에서 만든 상품과 주문은 지워져요.

```bash
cd ~/shop-api
docker exec -i my-pg psql -U postgres -d shop_demo < shop.sql
uv add --dev pytest
```

`test_first.py`를 만들어요.

```python
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_read_products():
    res = client.get("/products")
    assert len(res.json()) == 4


def test_create_product():
    res = client.post("/products", json={"name": "지우개", "price": 5200})
    assert res.status_code == 201
```

같은 명령을 두 번 쳐요. 두 번째 결과를 먼저 예상해 봐요.

```bash
uv run pytest -q
uv run pytest -q
```

첫 번째는 `2 passed`, 두 번째는 이렇게 끝나요.

```
FAILED test_first.py::test_read_products - AssertionError: assert 5 == 4
1 failed, 1 passed in 0.77s
```

`docker exec -it my-pg psql -U postgres -d shop_demo -c "SELECT * FROM products"`를 치면 지우개가 두 줄 보여요. 1단계의 `shop.sql` 넣는 명령을 다시 쳐서 되돌려요.

### 2. 연습용 데이터베이스 만들기

```bash
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_test"
docker exec -i my-pg psql -U postgres -d shop_test < shop.sql
docker exec -it my-pg psql -U postgres -d shop_test -c "SELECT count(*) FROM products"
```

마지막에 `4`가 나오면 돼요. 한 번 만들면 다시 만들지 않아요.

### 3. get_conn 자리에 바꿔 끼우기

`test_first.py`에서 `def test_read_products` 위를 모두 지우고 이렇게 바꿔요. 테스트 함수 두 개는 그대로 둬요.

```python
import psycopg
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from db import get_conn
from main import app
from settings import settings

TEST_DSN = settings.dsn.replace("dbname=shop_demo", "dbname=shop_test")
client = TestClient(app)


def get_test_conn():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:
        yield conn


app.dependency_overrides[get_conn] = get_test_conn
```

`TEST_DSN`은 `.env`의 DSN에서 `dbname=shop_demo`만 바꾼 글자예요. `.env`에 다른 이름을 적었다면 아무것도 바뀌지 않아 진짜 데이터베이스를 보니, 먼저 확인해요. `uv run pytest -q`를 두 번 치면 두 번째는 아직 실패해요. 두 데이터베이스의 상품을 세어 보면 `shop_demo`는 4, `shop_test`는 6이에요.

### 4. 테스트가 연결을 들고 있다가 되돌리기

`shop_test`를 처음 상태로 되돌려요.

```bash
docker exec -i my-pg psql -U postgres -d shop_test < shop.sql
```

`test_first.py`에서 `client = TestClient(app)` 아래를 모두 지우고 테스트 하나만 이렇게 적어요. 덱에서는 `test_read_products`도 같은 모양으로 바꿨어요.

```python
def test_create_product():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:

        def get_test_conn():
            return conn

        app.dependency_overrides[get_conn] = get_test_conn
        res = client.post("/products", json={"name": "지우개", "price": 5200})
        assert res.status_code == 201
        assert len(client.get("/products").json()) == 5
        conn.rollback()
    app.dependency_overrides.clear()
```

세 번을 돌려도 `1 passed`예요. 확인하는 줄은 가운데 세 줄이고, 준비 여섯 줄과 정리 두 줄은 테스트마다 또 적어야 해요.

### 5. fixture로 옮기기

준비와 정리를 `conftest.py`로 옮겨요. 파일 이름은 이대로 적어요.

```python
import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from db import get_conn
from main import app
from settings import settings


@pytest.fixture
def conn():
    dsn = settings.dsn.replace("dbname=shop_demo", "dbname=shop_test")
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        yield conn
        conn.rollback()


@pytest.fixture
def client(conn):
    def get_test_conn():
        return conn

    app.dependency_overrides[get_conn] = get_test_conn
    yield TestClient(app)
    app.dependency_overrides.clear()
```

`rm test_first.py`로 연습하던 파일을 지우고, `test_products.py`(첫 번째 칸)와 `test_orders.py`(두 번째 칸)를 만들어요.

```python
import pytest


def test_read_products(client):
    res = client.get("/products")
    assert res.status_code == 200
    assert len(res.json()) == 4


def test_read_products_max_price(client):
    res = client.get("/products?maxPrice=4800")
    names = [p["name"] for p in res.json()]
    assert names == ["스프링노트", "가위"]


def test_missing_product_is_404(client):
    res = client.get("/products/999")
    assert res.status_code == 404
    assert res.json()["detail"] == "999번 상품은 없어요"


def test_create_product(client):
    res = client.post("/products", json={"name": "지우개", "price": 5200})
    assert res.status_code == 201
    new_id = res.json()["id"]
    assert client.get(f"/products/{new_id}").json()["name"] == "지우개"


@pytest.mark.parametrize("price", [0, -100, "비싸요"])
def test_bad_price_is_422(client, price):
    res = client.post("/products", json={"name": "지우개", "price": price})
    assert res.status_code == 422
```

```python
import pytest


def test_create_order(client):
    res = client.post("/orders", json={"productId": 1, "qty": 2})
    assert res.status_code == 201
    assert res.json()["qty"] == 2
    assert res.json()["status"] == "접수"


def test_sold_out_is_400(client):
    res = client.post("/orders", json={"productId": 2})
    assert res.status_code == 400
    assert res.json()["detail"] == "볼펜 상품은 품절이에요"
    assert client.get("/orders").json() == []


@pytest.mark.parametrize("qty, status", [(0, 422), (1, 201), (10, 201), (11, 422)])
def test_qty_limits(client, qty, status):
    res = client.post("/orders", json={"productId": 1, "qty": qty})
    assert res.status_code == status


def test_ordered_product_cannot_be_deleted(client):
    client.post("/orders", json={"productId": 1})
    res = client.delete("/products/1")
    assert res.status_code == 400
```

```bash
uv run pytest -v
```

`14 passed`가 나오면 한 번 더 돌려요. 그래도 14개가 통과하고, 두 데이터베이스의 상품은 네 줄 그대로예요.

### 6. 고장 난 코드를 테스트로 찾기

동료가 정리했다고 생각하고 두 곳을 일부러 고쳐요. `products.py`에서는 `WHERE price <= %s`를 `WHERE price < %s`로 바꿔요. `orders.py`에서는 `if product is None:`부터 품절을 알리는 `raise`까지 네 줄을 아래 두 줄로 바꿔요.

```python
    if product is None or product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
```

`uv run pytest -q`를 치면 `2 failed, 12 passed`예요. `E` 줄에서 빠진 상품과 달라진 문장을 찾아요. 한 곳을 되돌릴 때마다 다시 돌려서 실패가 2, 1, 0으로 줄어드는지 봐요.

### 7. 서버도 한 번 켜 보기

테스트는 진짜 `get_conn`을 부르지 않아요. 그래서 서버를 켜고 등록한 상품을 다시 조회해 봐요. `uv run fastapi dev`를 켠 채 다른 터미널에서 쳐요.

```bash
curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
curl localhost:8000/products
```

목록에 지우개가 있으면 COMMIT까지 됐어요. 확인한 뒤 1단계의 `shop.sql` 넣는 명령으로 되돌려요.

### 변형: 적지 않은 고장 잡기

`products.py`의 `replace_product`에서 ` WHERE id = %s`와 `values`의 `, product_id`를 지워요. 14개는 모두 통과해요. `test_put.py`를 만들어 이 고장을 잡아 보세요.

```python
def test_put_changes_one_product(client):
    client.put("/products/3", json={"name": "필통", "price": 5800})
    products = client.get("/products").json()
    assert [p["name"] for p in products] == ["스프링노트", "볼펜", "필통", "가위"]
```

`['필통', '필통', '필통', '필통']`로 실패하는 것을 본 다음, 지운 두 곳을 되돌려 `15 passed`를 확인해요. 13강은 14개에서 시작해요. 개수까지 똑같이 맞추려면 `test_put.py`를 지우고, 남겨 두면 13강에서 나오는 개수에 하나를 더해 읽어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv add --dev pytest` | pytest를 개발용 패키지로 넣기 |
| `uv run pytest -q` | 테스트를 모두 돌리고 짧게 보기 |
| `uv run pytest -v` | 테스트 이름을 한 줄씩 보기 |
| `uv run pytest -q --setup-show` | fixture가 준비되고 정리되는 순서 보기 |
| `docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_test"` | 연습용 데이터베이스 만들기 |
| `app.dependency_overrides[get_conn] = get_test_conn` | `Depends(get_conn)` 자리에 다른 함수 끼우기 |
| `app.dependency_overrides.clear()` | 바꿔 끼운 것 모두 빼기 |

## 문제 해결

맨 아래 요약 줄부터 봐요. `failed`는 확인한 값이 틀린 것이고, `error`는 fixture가 준비하다가 막힌 거예요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 두 번째부터 `assert 5 == 4` | 테스트가 넣은 줄이 표에 남았어요 | `conn` fixture의 `conn.rollback()`을 확인하고, `shop.sql`을 `shop_test`에 다시 넣어요 |
| `assert 6 == 5` (`id`를 숫자로 적었을 때) | ROLLBACK해도 써 버린 번호는 돌아오지 않아요 | 답에서 받은 `new_id`를 써요 |
| `NameError: name 'client' is not defined` | 테스트의 매개변수에 `client`를 안 적었어요 | `def test_read_products(client):`로 고쳐요 |
| `fixture 'clinet' not found` | 매개변수나 `conftest.py` 파일 이름의 철자가 틀려요 | `available fixtures` 줄에서 맞는 이름을 찾아요 |
| `database "shop_test" does not exist` (`14 errors`) | 연습용 데이터베이스가 없어요 | 실습 2단계의 명령을 쳐요 |
| `psycopg.errors.UndefinedTable: relation "products" does not exist` | `shop_test`에 `shop.sql`을 안 넣었어요 | `-d shop_test < shop.sql`로 넣어요 |
| `psycopg.OperationalError: the connection is closed` | 앞 테스트가 끼운 함수가 남아 닫힌 연결을 건네요 | `yield TestClient(app)` 다음에 `app.dependency_overrides.clear()`를 적어요 |
| `psycopg.errors.InFailedSqlTransaction: current transaction is aborted` | 한 테스트에서 데이터베이스 오류가 난 뒤 요청을 또 보냈어요 | 뒤의 요청을 다른 테스트로 나눠요 |
| `[\ube44\uc2f8\uc694]` 같은 테스트 이름 | pytest가 `parametrize`의 한글 값을 이렇게 바꿔 적어요 | 고장이 아니에요. 그대로 둬요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/                   한 장에 한 파일, 순서와 파트는 deck.json
tools/
  stages.py               단계마다 바뀌는 코드와 일부러 고장 낸 코드
  demo.py                 pytest, 서버, curl, psql을 실제로 실행해 out/res.json에 모아요
  gen.py                  장 생성(base.py, slides1.py, slides2.py를 읽어요)
  practice.py             out/res.json에서 practice.json 만들기
  verify.py               구성 표, README 코드, 문제와 실습 칸의 쪽 번호 대조
```

- 기준 버전: pytest 9.2.0, FastAPI 0.168.3, fastapi-cli 0.0.34, Starlette 1.11.2, Pydantic 2.14.4, pydantic-settings 2.16.4, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1. 2026-12-23에 실행했어요.
- 시작 코드는 131강 `tools/shop-api-steps`의 `s189`, 끝 코드는 `s190`이에요.
- 실제 포트는 서버 8042, PostgreSQL 55481, 컨테이너는 `fastapi-lab-190`이었어요. 덱에는 8000, 5432, `my-pg`, `/Users/haneul/shop-api`로 바꿔 적었어요.
- `demo.py`는 `shop_demo`와 `shop_test`의 표를 여러 번 지우고 `shop_test`를 지웠다 다시 만들어요. 수업용 데이터가 든 데이터베이스에서는 돌리지 않아요. 두 데이터베이스는 미리 만들어 둬요.
- 덱의 pytest 화면은 볼 줄만 옮겼어요. 점 줄, 라이브러리 안쪽 줄, 긴 이름 목록은 뺐고 노트에 적었어요. 전체 화면은 `out/res.json`에 있어요.
- 설명 그림(실행 결과가 아닌 것): 7, 11, 14, 16, 20, 22쪽과 6쪽 오른쪽 그림.
- Windows에서는 실행해 보지 않았어요.

```bash
UV="uvx uv@0.14.0" API_PORT=8042 PG_PORT=55481 PG_CONTAINER=fastapi-lab-190 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/check.js slides shots && node ../tools/boxcheck.js slides
node ../tools/build_player.js slides fastapi-testing-slides.html && node ../tools/export.js slides fastapi-testing-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 11강 · 파일 나누기와 설정](../189-fastapi-structure) · [커리큘럼](../README.md) · [다음: FastAPI 13강 · 로그인과 권한 →](../191-fastapi-auth)

<!-- /curriculum:nav -->
