# FastAPI 14강 · 표 변경 기록과 ORM

> `shop.sql`을 다시 넣어 표를 바꾸면 고객의 주문이 모두 사라져요. 쇼핑몰 API의 복사본에서 표를 파이썬 클래스(SQLAlchemy)로 옮기고, 표를 바꾸는 순서를 파일(Alembic)로 남겨서 주문을 지우지 않고 요청 사항 열을 더해요. 앞 강의의 SQL과 나란히 놓고 보면서 ORM이 나은 자리와 SQL이 나은 자리도 나눠요. `~/shop-api`는 고치지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/204-fastapi-orm/fastapi-orm-slides.html) · [PDF 받기](https://axroadmap.com/decks/204-fastapi-orm/fastapi-orm-slides.pdf) | [FastAPI 13강 · 로그인과 권한](../191-fastapi-auth) | [FastAPI 15강 · 동시 처리와 병렬 처리](../205-fastapi-concurrency) |

<!-- /curriculum:top -->

## 학습 목표

- 표 하나를 SQLAlchemy 클래스로 적고, `CREATE TABLE`의 어느 줄과 같은지 짚고, `select`와 `commit`이 보내는 SQL을 읽어요.
- `alembic revision --autogenerate`로 변경 파일을 만들고, 실행하기 전에 읽고 고쳐요.
- 빈 데이터베이스에는 `upgrade head`, 이미 표가 있는 데이터베이스에는 `stamp head`를 골라 써요.
- 주문이 들어 있는 표에 비워 둘 수 없는 열을 더할 때 `server_default`가 필요한 까닭을 설명해요.
- 열 이름을 바꿀 때 내용이 사라지는 파일을 알아보고 `alter_column`으로 고쳐요.

## 시작하기 전에

- [FastAPI 13강](../191-fastapi-auth) 끝의 `~/shop-api`가 있어야 해요. 이 폴더를 복사해서 써요.
- `CREATE TABLE`과 `ALTER TABLE`은 SQL 과목, `Depends`와 `get_conn`은 [8강](../136-fastapi-postgres), `.env`와 환경 변수는 [11강](../189-fastapi-structure), `conftest.py`는 [12강](../190-fastapi-testing)에서 배웠어요.
- `my-pg` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg`를 쳐요. Windows는 Git Bash에서 쳐요. 이 교안의 화면은 리눅스에서 실행한 결과이고 경로만 `/Users/haneul`로 바꿔 적었어요. Mac과 Windows에서는 돌려 보지 못했어요. 비밀번호는 앞 강의와 같은 `cafe1234`로 적었어요. 다르게 정했다면 주소의 그 자리를 바꿔요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 표를 다시 만들면 주문이 사라져요 | 3~5 | `shop.sql`을 다시 넣은 장면, 한 곳에만 친 `ALTER TABLE`, 변경 파일이라는 답 |
| 2 · 표를 파이썬 클래스로 적기 | 6~11 | 복사본과 새 데이터베이스, `.venv` 다시 만들기, `ProductRow`, `tables.py`, `engine`과 `Session` |
| 3 · SQL과 나란히 보기 | 12~17 | 읽기, 한 줄 찾기, 넣기, 고치기, 지우기, ORM과 SQL 고르기 |
| 4 · 표를 만드는 파일 | 18~22 | `alembic init`, 첫 변경 파일, `upgrade head`, `stamp head` |
| 5 · 주문에 요청 사항 더하기 | 23~27 | `memo` 열, 주문이 있는 표에서 막히기, `server_default`, `history`와 `current` |
| 6 · 이름을 바꿀 때 | 28~30 | 더하고 지우는 파일, 사라진 요청 사항, `alter_column`, 파일에서 볼 것 |
| 7 · 자주 나는 오류 | 31~34 | 옛 표와 새 코드, 어긋난 번호, 빼먹은 `commit`, 복사한 `.venv` |
| 8 · 함께 쓰고 배포할 때 | 35~36 | 새 동료의 빈 데이터베이스, 배포 순서 |
| 정리 | 37~38 | 막힐 때 보는 표, 13강과 바뀐 곳 |

## 핵심 개념

### 표를 바꾸는데 왜 파일이 필요한가요? (3~5쪽)

`shop.sql`은 `DROP TABLE`로 시작해서, 다시 넣으면 안에 든 주문까지 지워요. `ALTER TABLE`을 손으로 치면 주문은 남지만, 서버용 DB와 테스트용 DB와 동료의 DB 가운데 어디에 쳤는지 기록이 없어요. 그래서 바꾸는 순서를 파일로 적어 Git에 넣고, 모든 DB에서 같은 순서로 실행해요. 이런 파일을 마이그레이션이라고 불러요.

### SQLAlchemy와 Alembic은 무엇을 하나요? (6~11쪽)

SQLAlchemy는 표의 한 줄을 파이썬 객체 하나로 다루게 해 주는 ORM이에요. 파이썬에서 가장 많이 쓰는 ORM이라 회사 코드에서도 자주 만나요. FastAPI 공식 문서에는 SQLModel이 나오는데, SQLAlchemy 위에 Pydantic을 얹은 도구라 표를 적는 모양 말고는 거의 같은 방법으로 써요. `Base`를 물려받은 클래스 하나가 표 하나이고, `price: Mapped[int]` 한 줄이 열 하나예요. 기본 키나 외래 키처럼 더 적을 것이 있으면 `mapped_column(...)`을 붙여요.

`models.py`의 `Product`와 `tables.py`의 `ProductRow`는 하는 일이 달라요. `Product`는 고객과 주고받는 JSON의 모양이고 값을 검사해요. `ProductRow`는 표의 모양이고 값을 검사하지 않아요. 경로 함수가 `ProductRow`를 돌려주면 FastAPI가 반환 타입 `Product`에 있는 칸만 골라 내보내요. 반환 타입을 빼면 `password_hash` 같은 열까지 그대로 나가니 꼭 적어요.

Alembic은 그 클래스와 실제 표를 비교해 변경 파일을 만들고, DB마다 어느 파일까지 실행했는지 `alembic_version` 표에 적어 둬요. `engine`은 앱에 하나이고, `Session`은 요청마다 하나예요. 세션은 꺼낸 객체를 지켜보다가 `commit()` 때 달라진 것만 SQL로 보내요. 부르지 않으면 저장되지 않아요.

### ORM을 쓰면 SQL은 몰라도 되나요? (12~17쪽)

아니에요. 데이터베이스가 받는 것은 여전히 SQL이고, 느리거나 이상할 때는 `create_engine(..., echo=True)`로 보낸 SQL을 읽어야 해요. 한 줄씩 다루는 일과 조건이 붙었다 빠지는 목록은 ORM이 편하고, 합계 같은 집계나 많은 줄을 한꺼번에 고치는 일은 SQL이 나아요. 한 앱에서 섞어 써도 돼요.

### `upgrade head`와 `stamp head`는 언제 쓰나요? (18~22쪽)

표가 하나도 없는 DB에는 `alembic upgrade head`를 써요. 파일을 차례로 실행하고 번호를 적어요. 표가 이미 있고 클래스와 같은 DB에는 `alembic stamp head`를 써요. 실행하지 않고 번호만 적어요. `stamp`는 표를 확인하지 않아요. 먼저 `alembic check`로 클래스와 표가 같은지 봐요.

### `default`와 `server_default`는 무엇이 다른가요? (23~27쪽)

`default`는 SQLAlchemy가 새 줄을 INSERT할 때 넣는 값이라 데이터베이스는 몰라요. `server_default`는 데이터베이스가 가진 기본값이에요. 비워 둘 수 없는 열을 더하면 있던 줄에도 값이 필요한데, 이때 데이터베이스가 쓸 수 있는 것은 `server_default`뿐이에요. 표가 비어 있으면 없어도 통과하니, 테스트용 DB만 보고 안심하면 안 돼요.

### 만들어진 파일을 왜 읽나요? (28~30쪽)

Alembic은 앞뒤 모양만 비교해요. 열 이름을 바꾸면 새 열을 더하고 옛 열을 지우는 두 줄이 나오고, 그대로 실행하면 오류 없이 내용이 사라져요. `op.alter_column` 한 줄로 고쳐야 해요. 기본값과 CHECK 조건이 바뀐 것은 알아채지 못해요.
서비스에 올릴 때는 백업하고, `alembic upgrade head`를 한 번 실행하고, 새 코드로 서버를 켜요. 열이 하나 늘어난 표에서는 옛 코드도 돌지만, 열이 없는 표에서 새 코드는 500을 내요(35~36쪽).

## 실습

### 1. 복사본 만들기

`~/shop-api`의 서버가 켜져 있으면 `Ctrl+C`로 꺼요. 복사한 `.venv`는 옛 폴더를 가리키니 지우고 다시 만들어요.

```bash
cp -r ~/shop-api ~/shop-orm
cd ~/shop-orm
rm -rf .venv
uv sync
uv add sqlalchemy alembic
```

`rm -rf`는 되묻지 않고 지워요. 치기 전에 `pwd`로 `shop-orm` 안인지 봐요. `shop-api`를 GitHub에 올려 두었다면 복사본도 같은 저장소를 가리켜요. 이 폴더에서는 커밋만 하고 올리지 않아요.
파일 일곱 개를 받아요. 중괄호 안의 이름을 차례로 받는 명령이라 한 줄로 쳐요. `auth.py`, `conftest.py`, `test_auth.py`는 앞 강의의 파일을 덮어써요. 하는 일은 같고 데이터베이스에 접속하는 자리를 SQLAlchemy로 바꾼 파일이에요.

```bash
curl -O "https://axroadmap.com/decks/204-fastapi-orm/{orm.sql,products.sql,tables.py,auth.py,conftest.py,test_auth.py,try_orm.py}"
```

### 2. 주문이 사라지는 장면 보기

새 데이터베이스 두 개를 만들어요. `orm_demo`에는 주문 3개가 든 `orm.sql`을 넣고, `orm_test`는 비워 둬요.

```bash
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE orm_demo"
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE orm_test"
docker exec -i my-pg psql -U postgres -d orm_demo < orm.sql
docker exec -it my-pg psql -U postgres -d orm_demo -c 'SELECT * FROM orders'
```

3줄이 보여요. `shop.sql`을 다시 넣고 세어 봐요.

```bash
docker exec -i my-pg psql -U postgres -d orm_demo < shop.sql
docker exec -it my-pg psql -U postgres -d orm_demo -c 'SELECT * FROM orders'
docker exec -i my-pg psql -U postgres -d orm_demo < orm.sql
```

가운데 명령에서 0줄이 나와요. 마지막 줄은 `orm.sql`을 다시 넣어 주문을 되살려요.

### 3. 가장 작은 ORM 돌려 보기

`.env`의 `DSN` 줄을 이렇게 바꿔요. 이번에는 큰따옴표가 없어요. `.env.example`의 `DSN`도 비밀번호 자리만 가리고 같은 모양으로 고쳐요.

```dotenv
DSN=postgresql+psycopg://postgres:cafe1234@localhost:5432/orm_demo
```

받은 `try_orm.py`를 읽고 `uv run try_orm.py`로 돌려요. `SELECT` 아래에 `스프링노트 4500`이 나오면 `rm try_orm.py`로 지워요.

### 4. 상품과 주문을 ORM으로 바꾸기

받은 `tables.py`를 열어 `shop.sql`과 한 줄씩 견줘 봐요. 그다음 `db.py`를 모두 지우고 이렇게 적어요.

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from settings import settings

engine = create_engine(settings.dsn)


def get_session():
    with Session(engine) as session:
        yield session
```

`products.py`도 전부 바꿔요. 주소와 응답은 그대로이고 함수의 안쪽이 달라져요.

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from auth import get_admin
from db import get_session
from models import Product, ProductIn
from tables import ProductRow

router = APIRouter(prefix="/products", tags=["상품"])


def find_product(product_id, session):
    product = session.get(ProductRow, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"{product_id}번 상품은 없어요")
    return product


@router.get("")
def read_products(maxPrice: int | None = None, session=Depends(get_session)) -> list[Product]:
    query = select(ProductRow).order_by(ProductRow.id)
    if maxPrice is not None:
        query = query.where(ProductRow.price <= maxPrice)
    return session.scalars(query).all()


@router.get("/{product_id}")
def read_product(product_id: int, session=Depends(get_session)) -> Product:
    return find_product(product_id, session)


@router.post("", status_code=201, dependencies=[Depends(get_admin)])
def create_product(body: ProductIn, session=Depends(get_session)) -> Product:
    product = ProductRow(name=body.name, price=body.price, soldOut=body.soldOut)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.put("/{product_id}", dependencies=[Depends(get_admin)])
def replace_product(product_id: int, body: ProductIn, session=Depends(get_session)) -> Product:
    product = find_product(product_id, session)
    product.name = body.name
    product.price = body.price
    product.soldOut = body.soldOut
    session.commit()
    session.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_admin)])
def delete_product(product_id: int, session=Depends(get_session)):
    product = find_product(product_id, session)
    session.delete(product)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(
            status_code=400, detail="주문이 있는 상품은 지울 수 없어요. 품절로 바꿔 주세요"
        )
```

`orders.py`예요. `user["id"]`가 `user.id`로 바뀐 것도 봐요.

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from auth import get_user
from db import get_session
from models import Order, OrderIn
from tables import ProductRow, OrderRow

router = APIRouter(prefix="/orders", tags=["주문"])


@router.get("")
def read_orders(user=Depends(get_user), session=Depends(get_session)) -> list[Order]:
    query = select(OrderRow).order_by(OrderRow.id)
    if not user.isAdmin:
        query = query.where(OrderRow.userId == user.id)
    return session.scalars(query).all()


@router.post("", status_code=201)
def create_order(
    order: OrderIn, user=Depends(get_user), session=Depends(get_session)
) -> Order:
    product = session.get(ProductRow, order.productId)
    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product.soldOut:
        raise HTTPException(status_code=400, detail=f"{product.name} 상품은 품절이에요")
    row = OrderRow(productId=order.productId, userId=user.id, qty=order.qty)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row
```

`uv run fastapi dev`로 서버를 켜고 다른 터미널에서 확인해요. `haneul`의 비밀번호는 `shop-pass-1`이고, 주문 3개가 나오면 돼요.

```bash
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN"
```

### 5. 첫 변경 파일 만들기

`~/shop-orm`의 터미널에서 해요. `env.py`는 받은 것으로 덮어쓰고 18쪽과 견줘 읽어요. `alembic.ini`는 그대로 둬요.

```bash
uv run alembic init migrations
curl -o migrations/env.py https://axroadmap.com/decks/204-fastapi-orm/env.py
```

`check`가 `No new upgrade operations detected.`라고 하면 클래스와 `orm_demo`의 표가 같은 거예요. 첫 파일은 빈 `orm_test`와 비교해서 만들어요. `TEST_DSN`은 이 터미널에서만 쓰는 이름이라, 새로 열면 다시 적어요.

```bash
uv run alembic check
TEST_DSN=postgresql+psycopg://postgres:cafe1234@localhost:5432/orm_test
DSN=$TEST_DSN uv run alembic revision --autogenerate -m "create tables"
```

`migrations/versions/`에 생긴 파일을 열어 표 3개가 다 있는지 읽어요. 파일 이름 앞의 번호는 사람마다 달라요. 이제 `orm_test`에 실행하고, 테스트가 쓰는 상품을 넣고, 테스트를 돌려요.

```bash
DSN=$TEST_DSN uv run alembic upgrade head
docker exec -i my-pg psql -U postgres -d orm_test < products.sql
uv run pytest
```

`23 passed`가 나와요. `products.sql`은 한 번만 넣어요. `orm_demo`에는 표가 이미 있어서 `upgrade head`가 `DuplicateTable`로 실패해요. 직접 보고 나서 번호만 적어요.

```bash
uv run alembic upgrade head
uv run alembic stamp head
uv run alembic current
```

### 6. 요청 사항 열 더하기

`tables.py`의 `OrderRow` 맨 아래에 `memo: Mapped[str] = mapped_column(Text, default="")`를 더해요. 일부러 `server_default`를 뺀 모양이에요.

`models.py`의 `OrderIn` 맨 아래에 첫 줄을, `Order` 맨 아래에 둘째 줄을 더해요.

```python
    memo: str = Field(default="", max_length=100)
    memo: str
```

`orders.py`에서 `row`를 만드는 줄은 끝에 `memo=order.memo`를 더해 `qty=order.qty, memo=order.memo)`로 끝나게 해요.

파일을 만들고, 열어서 읽고, 두 DB에 올려 봐요.

```bash
uv run alembic revision --autogenerate -m "add memo"
DSN=$TEST_DSN uv run alembic upgrade head
uv run alembic upgrade head
uv run alembic current
```

`orm_test`는 되고 `orm_demo`는 `NotNullViolation`이에요. `current`는 첫 파일의 번호 그대로예요. `DSN=$TEST_DSN uv run alembic downgrade -1`로 `orm_test`를 한 칸 내린 다음, `add_memo.py`의 `add_column` 줄에서 `sa.Text(), ` 뒤에 `server_default='', `를 끼워 넣어요. `tables.py`의 `memo` 줄에서는 `default`를 `server_default`로 바꿔요. `memo: Mapped[str] = mapped_column(Text, server_default="")`가 되면 돼요.

`test_orders.py` 맨 아래에 두 줄을 비우고 테스트를 더해요.

```python
def test_order_memo(client, customer):
    body = {"productId": 1, "memo": "얼음 빼 주세요"}
    res = client.post("/orders", json=body, headers=customer)
    assert res.json()["memo"] == "얼음 빼 주세요"
```

두 DB에 다시 올리고 확인해요. `24 passed`가 나오고 주문 3개가 그대로 있으면 돼요.

```bash
DSN=$TEST_DSN uv run alembic upgrade head
uv run alembic upgrade head
uv run pytest
docker exec -it my-pg psql -U postgres -d orm_demo -c 'SELECT * FROM orders'
curl -X POST localhost:8000/orders -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"productId": 1, "memo": "얼음 빼 주세요"}'
```

`curl`은 `TOKEN`을 적은 터미널에서 쳐요. 로그인한 지 30분이 지났으면 토큰을 새로 받아요.

### 7. 이름 바꾸기 함정 읽기

`tables.py`에서 `memo`라는 이름만 `request`로 고치고 `uv run alembic revision --autogenerate -m "rename memo"`를 쳐요. 실행하지 않고 읽기만 해요.

`add_column`과 `drop_column` 두 줄이 있어요. 이름만 바꾸려면 두 줄을 `op.alter_column('orders', 'memo', new_column_name='request')` 한 줄로 고쳐야 해요. 읽었으면 파일을 지우고 `tables.py`의 이름을 `memo`로 되돌려요. `check`가 다른 곳이 없다고 하면 끝이에요.

```bash
rm migrations/versions/*_rename_memo.py
uv run alembic check
```

### 변형: 비워도 되는 열 더하기

`UserRow` 맨 아래에 `phone: Mapped[str | None] = mapped_column(Text)`를 더해요. `orm_demo`에는 고객이 두 명 있어요. `server_default` 없이 올리면 실패할지 먼저 적고, `revision`과 `upgrade head`를 해 봐요. 이번에는 통과하고, 있던 두 사람의 `phone`은 NULL이에요. `orm_test`에는 올리지 않았으니 이 상태로 `uv run pytest`를 돌리면 실패해요. 되돌리려면 `uv run alembic downgrade -1`로 내린 다음 파일과 `phone` 줄을 지워요. 순서를 바꾸면 32쪽의 `Can't locate revision`을 만나요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `session.scalars(select(ProductRow)).all()` | 표의 줄을 객체 목록으로 읽기 |
| `uv run alembic init migrations` | 설정과 변경 파일 폴더 만들기 |
| `uv run alembic revision --autogenerate -m "add memo"` | 클래스와 표를 비교해 변경 파일 만들기 |
| `uv run alembic upgrade head` | 실행 안 한 파일을 끝까지 실행하기 |
| `uv run alembic downgrade -1` | 한 칸 되돌리기 |
| `uv run alembic stamp head` | 실행하지 않고 끝까지 했다고 적기 |
| `uv run alembic current` | 이 DB가 어디까지 왔는지 보기. `history`는 파일의 순서 |
| `uv run alembic check` | 클래스에 파일로 안 만든 변경이 있는지 보기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `UndefinedColumn … does not exist` | 새 코드인데 표를 안 올렸어요 | `uv run alembic upgrade head` |
| `DuplicateTable … already exists` | 이미 표가 있는 DB에 처음 파일을 실행했어요 | `check`로 같은지 보고 `stamp head` |
| `NotNullViolation … contains null values` | 있던 줄에 넣을 값이 없어요 | `server_default`를 파일과 클래스에 적기 |
| `Target database is not up to date` | 실행하지 않은 파일이 있어요 | `upgrade head`를 먼저 하기 |
| `Can't locate revision identified by` | 실행한 파일이 `versions/`에 없어요 | Git에서 되살리기. 다음부터는 `downgrade`한 뒤 지우기 |
| `200`인데 다시 읽으면 옛 값이에요 | `session.commit()`이 없어요 | `return` 앞에 넣기 |
| `No module named 'sqlalchemy'` | 복사한 `.venv`가 옛 폴더를 가리켜요 | `rm -rf .venv` 다음 `uv sync` |
| 테스트가 `relation "products" does not exist` | `orm_test`에 표가 없어요 | `DSN=$TEST_DSN uv run alembic upgrade head` |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s204`에 있어요. 나눠 주는 `tables.py`는 끝 코드에서 `memo` 한 줄을 뺀 파일이에요.

```bash
docker run --name fastapi-lab-204 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55494:5432 -d postgres:18
docker exec -it fastapi-lab-204 psql -U postgres -c "CREATE DATABASE shop_test"
API_PORT=8054 PG_PORT=55494 PG_CONTAINER=fastapi-lab-204 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, SQLAlchemy 2.1.10, Alembic 1.20.1, psycopg 3.3.10, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 30일에 리눅스에서 실행했어요. 실제 포트는 API 8054, PostgreSQL 55494이고, 화면에는 8000, 5432, `my-pg`, `/Users/haneul`로 바꿔 적었어요.
- `demo.py`는 `orm_`으로 시작하는 데이터베이스를 지우고 다시 만들어요. 수업에 쓰는 컨테이너에는 돌리지 않아요. 변경 파일의 번호는 `--rev-id`로 끝 코드와 맞췄고, 화면에는 그 옵션을 적지 않았어요. 29쪽은 `orm_demo`의 복사본 두 개, 33쪽은 두 줄을 지운 코드, 34쪽은 `.venv`를 지우지 않은 폴더에서 돌린 결과예요. 36쪽은 설명용 그림이에요.
- 기준은 [SQLAlchemy의 ORM 빠른 시작](https://docs.sqlalchemy.org/en/21/orm/quickstart.html), [FastAPI의 SQL 데이터베이스 문서](https://fastapi.tiangolo.com/tutorial/sql-databases/), [Alembic의 자동 생성 문서](https://alembic.sqlalchemy.org/en/latest/autogenerate.html), [SQLAlchemy의 테스트용 세션 문서](https://docs.sqlalchemy.org/en/21/orm/session_transaction.html)이고 2026년 12월 30일에 확인했어요. FastAPI 문서는 `SessionDep`이라는 이름을 만들어 쓰지만, 앞 강의와 맞추려고 `Depends`를 그대로 썼어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 13강 · 로그인과 권한](../191-fastapi-auth) · [커리큘럼](../README.md) · [다음: FastAPI 15강 · 동시 처리와 병렬 처리 →](../205-fastapi-concurrency)

<!-- /curriculum:nav -->
