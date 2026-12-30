# FastAPI 12강 · API 테스트

> 11강까지는 코드를 고칠 때마다 curl을 다시 보내고 응답을 눈으로 확인했어요. `~/shop-api`에 테스트 파일 세 개를 추가해서 이 확인을 `uv run pytest` 한 번으로 바꿔요. 처음 만든 테스트는 두 번째 실행부터 실패해요. 원인을 찾으면서 테스트용 데이터베이스, `dependency_overrides`, ROLLBACK, fixture를 차례로 추가하고, 완성한 테스트 14개로 고장 난 API를 찾아요. API 코드는 바꾸지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/190-fastapi-testing/fastapi-testing-slides.html) · [PDF 받기](https://axroadmap.com/decks/190-fastapi-testing/fastapi-testing-slides.pdf) | [FastAPI 11강 · 파일 나누기와 설정](../189-fastapi-structure) | [FastAPI 13강 · 로그인과 권한](../191-fastapi-auth) |

<!-- /curriculum:top -->

## 학습 목표

- `TestClient`로 서버를 켜지 않고 요청을 보내고, 상태 코드와 JSON을 `assert`로 확인해요.
- 등록 테스트를 두 번 실행하면 실패하는 이유를 COMMIT으로 설명해요.
- 테스트용 데이터베이스 `shop_test`를 만들고, 테스트할 때만 `app.dependency_overrides`로 연결을 바꿔요.
- `@pytest.fixture`의 `yield` 위에 준비 코드, 아래에 정리 코드를 적고, `conftest.py`에 모아 여러 테스트 파일에서 써요.
- 테스트 결과를 보고 고장 난 API를 고치고, 이 테스트로 확인할 수 없는 것을 설명해요.

## 시작하기 전에

- [FastAPI 11강](../189-fastapi-structure)을 마친 `~/shop-api`에서 이어서 해요. 파이썬 파일 여섯 개(`main.py`, `products.py`, `orders.py`, `models.py`, `db.py`, `settings.py`)와 `.env`, `shop.sql`이 있어야 해요.
- [파이썬 프로그래밍 19강](../176-pytest)의 `assert`, 실패 화면 읽기, `parametrize`와 [FastAPI 8강](../136-fastapi-postgres)의 `get_conn`, `Depends`, ROLLBACK을 알고 있어야 해요.
- `my-pg` 컨테이너를 켜 둬요. 꺼져 있으면 `docker start my-pg`를 실행해요. Windows에서는 Git Bash를 써요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 두 번째 실행부터 실패하는 테스트 | 3~6 | 눈으로 확인하던 curl, 테스트 두 개, 두 번째 실행의 `5 == 4`, `shop_demo`에 남은 지우개 |
| 2 · TestClient로 요청 보내기 | 7~9 | 서버 없이 요청하는 과정, `status_code`와 `json()`, 404가 와야 통과하는 테스트 |
| 3 · 테스트용 데이터베이스에 연결하기 | 10~13 | `shop_test` 만들기, `dependency_overrides`, 다시 실패하는 두 번째 실행 |
| 4 · 테스트가 끝나면 ROLLBACK하기 | 14~16 | COMMIT되는 시점, 테스트에서 여는 연결, COMMIT하지 않은 상품이 보이는 범위 |
| 5 · fixture로 준비와 정리 묶기 | 17~22 | 반복되는 준비 코드, `@pytest.fixture`, `get_conn`과 비교, `client`, 정리 순서, `conftest.py` |
| 6 · 테스트 14개로 늘리기 | 23~26 | 상품 7개, 주문 7개, `14 passed`, `id`를 숫자로 적었을 때의 실패 |
| 7 · 자주 나는 오류 | 27~30 | NameError, `fixture not found`, 만들지 않은 `shop_test`, 빠뜨린 `clear()` |
| 8 · 실제 상황 | 31~36 | 동료가 고친 코드의 고장 두 곳, 테스트가 없던 PUT, COMMIT하지 않는 `get_conn`, 확인할 수 없는 것 |
| 정리 | 37~38 | 오류 해결 표, 추가한 코드와 필요한 이유 |

## 핵심 개념

### 실무 상황 (3, 31~32쪽)

동료가 `products.py`와 `orders.py`를 정리한 뒤 curl을 두 번 보내 확인했어요. 4,900원 이하 상품으로 스프링노트와 가위가 나왔고, 스프링노트 주문도 저장됐어요. 이상이 없어 보여서 그대로 배포했어요.

배포한 뒤 4,800원 이하로 검색한 고객에게는 4,800원인 가위가 나오지 않았어요. 정리하면서 `<=`를 `<`로 잘못 적었기 때문이에요. 품절된 볼펜을 주문하면 "볼펜 상품은 품절이에요" 대신 "2번 상품은 없어요"라는 안내가 나왔어요. 두 요청 모두 배포하기 전에는 보내 보지 않았어요.

### 배우는 내용 (4, 7~8쪽)

요청을 보내고 응답이 맞는지 확인하는 일을 코드로 적어요. FastAPI의 `TestClient`는 실행 중인 서버 없이 `app`에 바로 요청을 보내는 클라이언트예요. 서버만 건너뛰기 때문에 경로 함수, 422 검사, `get_conn`, SQL은 curl로 요청했을 때와 똑같이 실행돼요.

curl의 `-X POST`와 주소는 `client.post("/products", …)`로 적고, `-d`로 보내던 본문은 `json=`에 딕셔너리로 적어요. 응답의 상태 코드는 `res.status_code`에서 숫자로 읽고, 본문은 `res.json()`을 호출해 딕셔너리나 리스트로 받아요. 그다음 `assert res.status_code == 201`처럼 와야 하는 값과 비교해요.

### 필요한 이유 (25, 32~33쪽)

실무 상황의 고장을 테스트 14개로 확인한 결과예요.

| | curl로 확인 | 테스트 14개 |
| --- | --- | --- |
| 결과 판단 | 사람이 응답을 읽어요 | `assert`로 비교해요 |
| 고장 두 곳 | 보낸 요청 두 번이 모두 정상이었어요 | 0.17초 만에 `2 failed, 12 passed` |
| 고친 뒤 다시 확인할 때 | 요청을 처음부터 다시 보내요 | `uv run pytest -q`를 다시 실행해요 |

한 곳을 고치고 다시 실행하면 `1 failed`, 두 곳을 모두 고치면 `14 passed`로 바뀌어요. 급할 때도 테스트에 적어 둔 요청은 빠뜨리지 않고 모두 보내요.

### 두 번째 실행부터 실패하는 이유 (5~6쪽)

상품이 네 개인지 확인하는 테스트와 지우개를 등록하는 테스트를 만들어 실행하면 `2 passed`가 나와요. 코드를 그대로 두고 다시 실행하면 목록 테스트가 `assert 5 == 4`로 실패해요.

테스트가 보낸 POST도 `get_conn`을 거쳐 COMMIT되기 때문이에요. 첫 번째 실행에서 등록한 지우개가 `shop_demo`에 남아서 두 번째 실행은 상품 다섯 개에서 시작해요. 데이터를 저장하는 테스트는 끝난 뒤 처음 상태로 되돌려야 몇 번을 실행해도 결과가 같아요.

### 테스트할 때만 다른 데이터베이스에 연결하기 (10~13쪽)

먼저 `shop_test`를 만들어 테스트가 `shop_demo`를 바꾸지 않게 해요. 데이터베이스를 만들어도 API는 `.env`에 적힌 `shop_demo`에 연결하므로, 테스트할 때는 `get_conn` 대신 `get_test_conn`을 쓰도록 `app.dependency_overrides[get_conn] = get_test_conn`을 적어요.

`app.dependency_overrides`는 `Depends`에 적은 함수를 다른 함수로 교체할 때 쓰는 딕셔너리예요. FastAPI는 `get_conn`을 호출하기 전에 이 딕셔너리를 확인하고, 키에 `get_conn`이 있으면 값에 적은 함수를 호출해요. `.env`를 고쳤다가 되돌릴 필요가 없고 API 코드도 바꾸지 않아요.

데이터베이스를 바꾼 뒤에도 두 번째 실행은 실패해요. `shop_demo`의 상품은 네 개 그대로지만, 이번에는 `shop_test`에 지우개가 남아요.

### 테스트가 끝나면 ROLLBACK하기 (14~16쪽)

등록한 상품을 취소하려면 COMMIT하기 전에 ROLLBACK해야 해요. 요청마다 연결을 열고 닫으면 응답을 받았을 때 이미 COMMIT된 뒤예요. 그래서 테스트가 연결을 열고, `get_test_conn`은 그 연결을 반환하기만 하게 바꿔요. 확인을 모두 마친 뒤 테스트가 `conn.rollback()`을 실행하면 등록이 취소돼요.

COMMIT하지 않은 상품은 저장한 연결에서만 보여요. 테스트에서 목록을 조회하면 지우개까지 다섯 개가 나오지만, 같은 순간에 psql로 `shop_test`를 조회하면 네 개만 나와요.

상품은 취소돼도 IDENTITY가 이미 쓴 번호는 다시 나오지 않아요. 그래서 새 상품의 `id`를 5로 적은 테스트는 다음 실행에서 `assert 6 == 5`로 실패해요. 번호를 직접 적지 말고 응답에서 받은 `id`를 변수에 저장해서 써요(26쪽).

### 준비와 정리 코드를 fixture로 묶기 (17~22쪽)

완성한 테스트 14개는 함수 9개로 적어요. 연결을 열고 되돌리는 코드를 함수마다 적으면 같은 코드를 아홉 번 적어야 하고, `assert`가 실패했을 때 그 아래의 정리 코드도 실행되지 않아요. pytest의 fixture는 테스트에 필요한 값을 준비하고 정리하는 함수예요. `yield` 위에는 준비 코드를, 아래에는 정리 코드를 적어요.

테스트의 매개변수에 `client`라고 적으면 pytest가 이름이 같은 fixture를 실행하고 `yield`로 넘긴 값을 전달해요. `client`는 `conn`을 매개변수로 받기 때문에 `conn`이 먼저 준비되고, 정리할 때는 `client`가 먼저예요. 테스트가 실패해도 정리 코드는 실행돼요.

8강의 `get_conn`과 구조는 같지만 `yield` 다음에 하는 일이 달라요. `get_conn`은 `with` 블록이 끝나며 COMMIT하고, `conn` fixture는 그 전에 `conn.rollback()`을 실행해요. 이 fixture들을 `conftest.py`에 두면 같은 폴더의 테스트 파일에서 `import` 없이 써요.

### 장단점 (34~36쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| `TestClient`와 ROLLBACK | 서버 없이 14개를 0.20초에 실행하고, 끝나면 데이터가 처음 상태로 돌아가요 | 교체한 `get_conn`의 고장은 찾지 못해요. COMMIT을 빠뜨린 `get_conn`으로 바꿔도 `14 passed`가 나와요 |
| 테스트마다 `shop.sql` 다시 실행 | COMMIT까지 서버와 똑같이 실행하고, `id`도 매번 같은 번호에서 시작해요 | 테스트마다 테이블을 지우고 새로 만드는 시간이 들어요 |
| 서버를 켜고 curl로 확인 | 원래 `get_conn`으로 저장되는 것까지 확인해요 | 응답을 사람이 읽어야 하고, 코드를 고칠 때마다 다시 보내야 해요 |

테스트가 모두 통과해도 적지 않은 요청은 확인되지 않아요. `replace_product`의 SQL에서 `WHERE`를 빠뜨려 상품이 모두 필통으로 바뀌어도, PUT 테스트가 없으면 14개는 통과해요. 브라우저가 검사하는 9강의 CORS와 여러 고객이 동시에 보내는 요청도 이 방식으로는 확인할 수 없어요. 한 테스트에서 데이터베이스 오류가 나면 같은 연결에 실패한 트랜잭션이 남으니, 그다음 요청은 새 테스트로 나눠 적어요.

### 선택 기준

- 상태 코드와 응답 본문이 정해진 API에는 `TestClient` 테스트를 적어요. 정상 요청뿐 아니라 404, 400, 422가 와야 하는 요청도 적어요.
- 고장을 발견하면 고치기 전에 그 고장을 재현하는 테스트부터 적어요. 같은 고장이 다시 생기면 테스트가 실패해요.
- `db.py`나 `.env`를 바꿨다면 테스트가 통과한 뒤에도 서버를 켜서 등록하고 조회해요.

## 실습

### 1. 첫 테스트를 두 번 실행하기

강의와 같은 결과가 나오도록 `shop.sql`을 다시 실행해 상품 네 개로 시작해요. 지금까지 `shop_demo`에 저장한 상품과 주문은 지워져요.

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

`uv run pytest -q`를 두 번 실행해요. 두 번째 결과가 어떨지 먼저 예상해 보세요. 첫 번째는 `2 passed`가 나오고, 두 번째는 `test_read_products`가 `assert 5 == 4`로 실패해 `1 failed, 1 passed`로 끝나요.

`docker exec -it my-pg psql -U postgres -d shop_demo -c "SELECT * FROM products"`를 실행하면 지우개가 두 행 나와요. 확인한 뒤 위에서 `shop.sql`을 실행한 명령을 다시 실행해 상품 네 개로 되돌려요.

### 2. 테스트용 데이터베이스 만들기

```bash
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_test"
docker exec -i my-pg psql -U postgres -d shop_test < shop.sql
docker exec -it my-pg psql -U postgres -d shop_test -c "SELECT count(*) FROM products"
```

마지막 명령의 결과가 `4`이면 준비가 끝났어요. `shop_test`는 한 번만 만들면 돼요.

### 3. get_conn을 get_test_conn으로 교체하기

`test_first.py`에서 `def test_read_products` 위의 코드를 모두 지우고 아래 코드로 바꿔요. 테스트 함수 두 개는 그대로 둬요.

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

`TEST_DSN`은 `.env`의 DSN에서 `dbname=shop_demo`를 `dbname=shop_test`로 바꾼 문자열이에요. `.env`에 다른 데이터베이스 이름을 적었다면 바뀌는 글자가 없어서 그 데이터베이스에 그대로 연결돼요. 실행하기 전에 `.env`를 확인하세요.

`uv run pytest -q`를 두 번 실행하면 두 번째는 여전히 실패해요. 두 데이터베이스의 상품을 세어 보면 `shop_demo`는 4개, `shop_test`는 6개예요.

### 4. 테스트에서 연결을 열고 ROLLBACK하기

`docker exec -i my-pg psql -U postgres -d shop_test < shop.sql`을 실행해 `shop_test`를 처음 상태로 되돌려요. `test_first.py`에서 `client = TestClient(app)` 아래를 모두 지우고 등록 테스트 하나만 적어요. 슬라이드에서는 `test_read_products`도 같은 구조로 바꿨어요(17쪽).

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

`uv run pytest -q`를 세 번 실행해도 모두 `1 passed`가 나와요. 그런데 요청을 보내고 확인하는 코드는 가운데 세 줄뿐이고, 나머지 준비와 정리 코드는 테스트를 추가할 때마다 다시 적어야 해요.

### 5. fixture로 옮기기

준비와 정리 코드를 `conftest.py`로 옮겨요. pytest가 이 이름으로 파일을 찾으니 다른 이름을 쓰지 마세요.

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

연습하던 파일은 `rm test_first.py`로 지워요. 그다음 아래의 첫 번째 코드를 `test_products.py`에, 두 번째 코드를 `test_orders.py`에 적어요.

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

`uv run pytest -v`를 실행해 `14 passed`가 나오면 한 번 더 실행해요. 두 번째도 14개가 모두 통과하고, 두 데이터베이스의 상품은 네 개 그대로예요.

### 6. 고장 난 코드를 테스트로 찾기

실무 상황에서 본 고장을 직접 만들어요. `products.py`에서는 `WHERE price <= %s`를 `WHERE price < %s`로 바꿔요. `orders.py`에서는 `if product is None:`부터 품절을 알리는 `raise`까지 네 줄을 아래 두 줄로 바꿔요.

```python
    if product is None or product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
```

`uv run pytest -q`를 실행하면 `2 failed, 12 passed`가 나와요. `E`로 시작하는 줄에서 달라진 안내 문장과 빠진 상품을 찾아보세요. 한 곳을 되돌릴 때마다 다시 실행해서 실패가 2개에서 1개, 0개로 줄어드는지 확인해요.

### 7. 서버를 켜고 저장되는지 확인하기

테스트에서는 원래 `get_conn`을 호출하지 않으니, 서버를 켜고 상품이 저장되는지 따로 확인해요. `uv run fastapi dev`를 실행해 두고 다른 터미널에서 요청을 보내요.

```bash
curl -X POST localhost:8000/products -H "Content-Type: application/json" -d '{"name": "지우개", "price": 5200}'
curl localhost:8000/products
```

목록에 지우개가 있으면 COMMIT까지 된 거예요. 확인한 뒤 실습 1번의 `shop.sql` 실행 명령으로 되돌려요.

### 변형: 테스트가 없던 PUT의 고장 찾기

`products.py`의 `replace_product`에서 ` WHERE id = %s`와 `values`의 `, product_id`를 지워요. 상품 하나를 고치면 모든 상품이 바뀌는 고장이지만 테스트 14개는 모두 통과해요. `test_put.py`를 만들어 이 고장을 재현해 보세요.

```python
def test_put_changes_one_product(client):
    client.put("/products/3", json={"name": "필통", "price": 5800})
    products = client.get("/products").json()
    assert [p["name"] for p in products] == ["스프링노트", "볼펜", "필통", "가위"]
```

상품 이름이 `['필통', '필통', '필통', '필통']`로 나와 실패하는 것을 확인한 다음, 지운 두 곳을 되돌리면 `15 passed`가 나와요. 13강은 테스트 14개에서 시작해요. 강의와 개수를 맞추려면 `test_put.py`를 지워요. 남겨 두면 13강 화면보다 테스트가 하나 많게 나와요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv add --dev pytest` | pytest를 개발용 패키지로 설치하기 |
| `uv run pytest -q`, `uv run pytest -v` | 모든 테스트를 실행하고 결과를 짧게(`-q`), 또는 테스트 이름까지(`-v`) 출력하기 |
| `uv run pytest -q --setup-show` | fixture가 준비되고 정리되는 순서 출력하기 |
| `docker exec -it my-pg psql -U postgres -c "CREATE DATABASE shop_test"` | 테스트용 데이터베이스 만들기 |
| `app.dependency_overrides[get_conn] = get_test_conn` | `Depends(get_conn)`이 `get_conn` 대신 `get_test_conn`을 호출하게 하기 |
| `app.dependency_overrides.clear()` | 교체한 함수를 모두 지우고 원래 함수로 돌아가기 |

## 문제 해결

출력의 맨 아래 요약 줄부터 확인해요. `failed`는 테스트에서 확인한 값이 다르다는 뜻이고, `error`는 fixture를 준비하다가 오류가 났다는 뜻이에요.

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| 두 번째부터 `assert 5 == 4` | 테스트가 등록한 상품이 데이터베이스에 남았어요 | `conn` fixture에 `conn.rollback()`이 있는지 확인하고, `shop_test`에 `shop.sql`을 다시 실행해요 |
| `assert 6 == 5` (`id`를 숫자로 적었을 때) | ROLLBACK해도 IDENTITY가 이미 쓴 번호는 다시 나오지 않아요 | 응답에서 받은 `new_id`를 써요 |
| `NameError: name 'client' is not defined` | 테스트의 매개변수에 `client`를 적지 않았어요 | `def test_read_products(client):`로 고쳐요 |
| `fixture 'clinet' not found` | 매개변수나 `conftest.py` 파일 이름의 철자가 틀렸어요 | `available fixtures` 줄에서 맞는 이름을 찾아 고쳐요 |
| `database "shop_test" does not exist` (`14 errors`) | 테스트용 데이터베이스가 없어요 | 실습 2번의 명령을 실행해요 |
| `psycopg.errors.UndefinedTable: relation "products" does not exist` | `shop_test`에 `shop.sql`을 실행하지 않았어요 | 실습 2번의 두 번째 명령을 실행해요 |
| `psycopg.OperationalError: the connection is closed` | 앞 테스트에서 교체한 함수가 남아 닫힌 연결을 반환해요 | `yield TestClient(app)` 다음에 `app.dependency_overrides.clear()`를 적어요 |
| `psycopg.errors.InFailedSqlTransaction: current transaction is aborted` | 데이터베이스 오류가 난 뒤 같은 테스트에서 요청을 또 보냈어요 | 뒤의 요청을 다른 테스트로 나눠요 |
| `[\ube44\uc2f8\uc694]`가 붙은 테스트 이름 | pytest가 `parametrize`에 넣은 한글 "비싸요"를 이 형식으로 출력해요 | 오류가 아니니 그대로 둬요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

- `tools/demo.py`가 pytest, 서버, curl, psql을 실제로 실행해 `tools/out/res.json`에 저장해요. 단계마다 바뀌는 코드와 고장을 재현하는 코드는 `tools/stages.py`에 있어요. `tools/gen.py`는 `base.py`, `slides1.py`, `slides2.py`를 읽어 슬라이드를 만들고, `tools/practice.py`는 `practice.json`을 만들어요. `tools/verify.py`는 구성 표, README 코드, 확인 문제와 직접 해 보기의 쪽 번호를 대조해요.
- 기준 버전: pytest 9.2.0, FastAPI 0.168.3, fastapi-cli 0.0.34, Starlette 1.11.2, Pydantic 2.14.4, pydantic-settings 2.16.4, psycopg 3.3.10, uv 0.14.0, Python 3.15.3, PostgreSQL 18.6, curl 8.7.1. 2026-12-23에 실행했어요. Windows에서는 실행해 보지 않았어요.
- 시작 코드는 FastAPI 3강 폴더(`131-fastapi-first`)에 있는 `tools/shop-api-steps`의 `s189`, 완성 코드는 `s190`이에요. 실행할 때는 서버 8042, PostgreSQL 55481, 컨테이너 `fastapi-lab-190`을 썼고, 슬라이드에는 8000, 5432, `my-pg`, `/Users/haneul/shop-api`로 바꿔 적었어요. `demo.py`를 실행하기 전에 `shop_demo`와 `shop_test`를 만들어 둬요. 실행하는 동안 두 데이터베이스의 테이블을 여러 번 지우고 `shop_test`는 삭제했다가 다시 만들어요. 수업용 데이터가 든 데이터베이스에서는 실행하지 마세요.
- 슬라이드의 pytest 화면에서는 점 줄, 라이브러리 안쪽 코드, 긴 이름 목록을 뺐어요. 전체 출력은 `out/res.json`에 있어요. 7, 11, 14, 16, 20, 22쪽과 6쪽 오른쪽은 설명용 그림이고 실행 결과가 아니에요.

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
