# FastAPI 14강 · 테이블 변경 기록과 ORM

> "문 앞에 놓아 주세요" 같은 배송 요청 사항을 주문마다 저장하려면 `orders` 테이블에 열이 하나 더 필요해요. 이미 받은 주문 3개를 지우지 않고 `memo` 열을 추가하면서 SQLAlchemy와 Alembic을 써요. SQLAlchemy로는 테이블을 파이썬 클래스로 옮기고, Alembic으로는 테이블을 바꾸는 순서를 파일에 남겨요. 앞 강의의 `~/shop-api`는 그대로 두고 복사본에서 작업해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/204-fastapi-orm/fastapi-orm-slides.html) · [PDF 받기](https://axroadmap.com/decks/204-fastapi-orm/fastapi-orm-slides.pdf) | [FastAPI 13강 · 로그인과 권한](../191-fastapi-auth) | [FastAPI 15강 · 동시 처리와 병렬 처리](../205-fastapi-concurrency) |

<!-- /curriculum:top -->

## 학습 목표

- 테이블을 SQLAlchemy 클래스로 옮기고, `select`와 `commit`을 실행할 때 데이터베이스로 보내는 SQL을 읽어요.
- `alembic revision --autogenerate`로 변경 파일을 만들고, 실행하기 전에 내용을 확인해서 고쳐요.
- 빈 데이터베이스에는 `upgrade head`, 이미 테이블이 있는 데이터베이스에는 `stamp head`를 골라 써요.
- 주문이 있는 테이블에 NULL을 허용하지 않는 열을 추가하고, `server_default`가 필요한 이유를 설명해요.
- 열 이름을 바꿀 때 데이터가 지워지는 변경 파일을 찾아서 `alter_column`으로 고쳐요.

## 시작하기 전에

- [FastAPI 13강](../191-fastapi-auth)을 마친 `~/shop-api`가 있어야 해요. 이 폴더를 복사해서 써요.
- SQL 과목에서 배운 `CREATE TABLE`과 `ALTER TABLE`, [8강](../136-fastapi-postgres)의 `Depends`와 `get_conn`, [11강](../189-fastapi-structure)의 `.env`와 환경 변수, [12강](../190-fastapi-testing)의 `conftest.py`를 다시 써요.
- `my-pg` 컨테이너가 꺼져 있으면 `docker start my-pg`로 켜요. 비밀번호는 앞 강의와 같은 `cafe1234`로 적었으니, 다르게 정했다면 접속 주소에서 그 부분을 바꿔요. Windows에서는 명령을 Git Bash에서 실행해요.
- 화면은 리눅스에서 실행한 결과이고 경로만 `/Users/haneul`로 바꿔 적었어요. Mac과 Windows에서는 실행해 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 변경 파일이 필요한 이유 | 3~5 | `shop.sql`을 다시 실행한 결과, DB 한 곳에서만 실행한 `ALTER TABLE`, SQLAlchemy와 Alembic이 하는 일 |
| 2 · 테이블을 파이썬 클래스로 적기 | 6~11 | 복사본과 새 데이터베이스, `.venv` 다시 만들기, `ProductRow`, `tables.py`, `engine`과 `Session` |
| 3 · SQL과 ORM 비교하기 | 12~17 | 목록 조회, 하나 조회, 저장, 수정, 삭제, ORM과 SQL의 선택 기준 |
| 4 · 테이블을 만드는 변경 파일 | 18~22 | `alembic init`, 첫 변경 파일, `upgrade head`, `stamp head` |
| 5 · 주문에 요청 사항 추가하기 | 23~27 | `memo` 열, `NotNullViolation` 오류, `server_default`, `history`와 `current` |
| 6 · 열 이름 바꾸기 | 28~30 | 추가와 삭제로 나온 변경 파일, 지워진 요청 사항, `alter_column`, 직접 적어야 하는 내용 |
| 7 · 자주 나는 오류 | 31~34 | 바꾸지 않은 테이블, 맞지 않는 번호, 빠뜨린 `commit`, 복사한 `.venv` |
| 8 · 함께 개발하고 배포하기 | 35~36 | 새 동료의 빈 데이터베이스, 배포 순서 |
| 정리 | 37~38 | 오류 해결 표, 13강과 달라진 점 |

## 핵심 개념

### 실무 상황 (3~4쪽)

쇼핑몰에서 주문마다 배송 요청 사항을 받기로 했어요. `orders`에 열을 하나 추가해야 하는데, 13강까지 하던 대로라면 `shop.sql`을 고쳐서 다시 실행하면 돼요. 그런데 이 파일은 `DROP TABLE`로 시작해요. 주문 3개가 있는 연습용 DB에서 `shop.sql`을 다시 실행하고 `orders`를 조회했더니 0행이 나왔어요.

`ALTER TABLE`로 열만 추가하면 주문 3개가 그대로 남아요. 하지만 바뀐 것은 명령을 실행한 DB 하나뿐이에요. 테스트용 DB에서 같은 열을 조회하면 `column "memo" does not exist` 오류가 나요. 동료의 컴퓨터와 운영 서버에도 DB가 따로 있는데, 터미널에 입력한 명령은 Git에 남지 않아서 어느 DB까지 바꿨는지 알기 어려워요.

### 배우는 내용 (5쪽)

테이블을 바꾸는 명령을 파일로 적어 Git에 남기고, 모든 DB에서 같은 순서로 실행해요. 이런 파일을 마이그레이션 파일이라고 하고, 이 강의에서는 짧게 변경 파일이라고 적어요.

도구는 두 가지를 써요. SQLAlchemy는 테이블의 한 행을 파이썬 객체 하나로 다루는 ORM(Object-Relational Mapping)이에요. Alembic은 SQLAlchemy 클래스와 실제 테이블을 비교해서 변경 파일을 만들고, DB마다 어느 파일까지 실행했는지 기록해요. 파일은 Alembic이 만들지만, 실행하기 전에 개발자가 내용을 읽고 틀린 곳을 고쳐요. 그림에서는 ③이 그 단계예요.

```mermaid
flowchart TB
    T["① tables.py<br/>클래스 고치기"] --> R["② revision<br/>DB와 비교"] --> V["③ versions/<br/>변경 파일 읽고 고치기"]:::hot
    V --> A["④ upgrade head<br/>테스트용 DB"]
    A -->|"테스트 통과"| B["⑤ upgrade head<br/>다른 DB"]
```

### 필요한 이유 (26, 35쪽)

| | `shop.sql` 다시 실행 | `ALTER TABLE` 직접 실행 | 변경 파일 실행 |
| --- | --- | --- | --- |
| 저장된 주문 3개 | 모두 지워져요 | 남아요 | 남아요 |
| 바꾼 기록 | `shop.sql`의 마지막 모양만 남아요 | 남지 않아요 | 바꾼 순서가 Git에 남아요 |
| 다른 DB에 적용 | 그 DB의 데이터도 지워져요 | 빠뜨린 명령을 찾아서 실행해요 | `upgrade head`가 남은 파일만 실행해요 |

### 테이블을 클래스로 옮기기 (8~11쪽)

`Base`를 상속한 클래스 하나가 테이블 하나이고, `price: Mapped[int]` 한 줄이 열 하나예요. 기본 키나 외래 키처럼 설정을 더 적을 열에는 `mapped_column(...)`을 써요. FastAPI 공식 문서에 나오는 SQLModel은 SQLAlchemy에 Pydantic을 더한 도구예요. 테이블을 적는 문법은 다르지만 나머지는 거의 같은 방법으로 써요.

`models.py`의 `Product`와 `tables.py`의 `ProductRow`는 이름이 비슷하지만 역할이 달라요. `Product`는 고객에게 보내는 JSON의 모양을 정하고 값을 검사해요. `ProductRow`는 테이블의 모양만 정하고 값을 검사하지 않아요. 경로 함수가 `ProductRow`를 반환하면 FastAPI는 반환 타입인 `Product`에 있는 필드만 응답에 넣어요. 반환 타입을 빠뜨리면 `UserRow`의 `password_hash`까지 응답에 나가니 꼭 적어야 해요.

`engine`은 데이터베이스 연결을 관리하는 객체로 앱에 하나만 만들어요. `Session`은 요청마다 새로 만들고, 조회한 객체에서 달라진 속성을 찾아 `commit()` 때 SQL로 보내요. 8강의 `get_conn`은 함수가 끝나면 자동으로 저장했지만 세션은 `commit()`을 호출해야 저장해요.

### ORM이 보내는 SQL 읽기 (12~16쪽)

ORM을 써도 데이터베이스는 SQL을 받아요. `create_engine(settings.dsn, echo=True)`로 바꾸면 보낸 SQL이 서버 터미널에 나와요. `select(ProductRow)`는 `SELECT`로, `.where(...)`는 `WHERE`로 바뀌고 `session.scalars(...)`에 넘길 때 데이터베이스로 보내요.

저장, 수정, 삭제는 `session.commit()`에서 실행돼요. 수정 요청에 이름, 가격, 품절 여부를 모두 담아 보내도 `UPDATE`에는 달라진 `price`만 있어요. 상품을 삭제할 때 나는 외래 키 오류도 `commit()`에서 나므로 이 줄을 `try`로 감싸요.

### 변경 파일을 실행하거나 번호만 저장하기 (18~22쪽)

Alembic은 마지막으로 실행한 변경 파일의 번호를 DB의 `alembic_version` 테이블에 저장해요. 테이블이 없는 DB에서 `alembic upgrade head`를 실행하면 변경 파일을 차례로 실행하고 번호를 저장해요.

이미 테이블이 있는 DB에서 처음부터 실행하면 `DuplicateTable` 오류가 나요. 이때는 `alembic stamp head`로 번호만 저장해요. `stamp`는 테이블이 클래스와 같은지 확인하지 않으니 `alembic check`를 먼저 실행해요.

### 이미 있는 행에 값 넣기 (23~26쪽)

`memo`를 NOT NULL 열로 추가하는 파일은 주문이 없는 `orm_test`에서 통과했지만, 주문 3개가 있는 `orm_demo`에서는 `NotNullViolation`으로 실패했어요. 이미 있는 주문의 `memo`에 무엇을 넣을지 정하지 않았기 때문이에요. `tables.py`에 `default=""`를 적었는데도 실패한 것은 이 값을 SQLAlchemy가 새 행을 INSERT할 때만 쓰기 때문이에요. `server_default=""`로 적으면 데이터베이스가 기본값을 저장해 두고 이미 있는 행에도 넣어요. 비어 있는 테스트용 DB에서 통과했다고 바로 배포하면 운영 DB에서 같은 오류가 나요.

### 만들어진 파일 확인하기 (28~30쪽)

클래스에서 `memo`를 `request`로 바꾸면 Alembic은 `request` 열을 추가하고 `memo` 열을 지우는 파일을 만들어요. 이 파일을 실행하면 오류 없이 끝나고 주문도 4개 그대로지만, 고객이 적은 요청 사항은 모두 빈 문자열이 돼요. 두 줄을 `op.alter_column` 한 줄로 바꾸면 이름만 바뀌고 내용은 남아요. 기본값이나 CHECK 조건을 바꾼 것은 Alembic이 기본 설정에서 찾지 못하니, 변경 파일에 직접 적어요.

### 장단점 (17쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| ORM으로 읽고 쓰기 | 조건에 따라 `where`를 추가하기 쉽고, 클래스와 비교해 변경 파일을 만들어요 | SQL도 읽을 줄 알아야 하고, 많은 행을 하나씩 수정하면 SQL도 그만큼 많이 보내요 |
| SQL 직접 쓰기 | `GROUP BY` 집계나 여러 행을 한꺼번에 고치는 일을 문장 하나로 끝내요 | 열 이름과 `%s`를 매번 맞춰 적고, 테이블을 바꾸는 SQL도 직접 적어요 |
| Alembic 자동 생성 | 테이블과 열이 늘거나 준 것을 찾아 `upgrade`와 `downgrade`를 함께 적어요 | 이름 변경을 추가와 삭제로 적어서, 확인하지 않고 실행하면 데이터가 지워져요 |

### 선택 기준 (17, 36쪽)

- 상품 하나를 조회하거나 고치는 코드, 검색 조건이 여러 개인 목록은 ORM으로 적어요. 상품별 매출 합계나 한 번에 많은 행을 바꾸는 코드는 `session.execute(text("SELECT …"))`로 SQL을 보내요. 한 앱에서 둘을 함께 써도 돼요.
- 지워도 되는 데이터로 혼자 연습할 때는 `shop.sql`로도 충분해요. 데이터를 남겨야 하거나 DB가 두 개 이상이면 변경 파일을 써요.
- 열을 추가할 때는 테이블을 먼저 바꾸고 새 코드를 배포해요. 열을 지울 때는 반대로, 그 열을 쓰지 않는 코드를 먼저 배포해요.

## 실습

### 1. 복사본 만들기

`~/shop-api`의 서버가 실행 중이면 `Ctrl+C`로 종료해요. 폴더를 복사하면 `.venv`의 명령은 옛 폴더를 가리키니 지우고 다시 만들어요. `rm -rf`는 확인을 묻지 않고 지우니, 실행하기 전에 `pwd`로 현재 폴더가 `shop-orm`인지 확인하세요.

```bash
cp -r ~/shop-api ~/shop-orm
cd ~/shop-orm
rm -rf .venv
uv sync
uv add sqlalchemy alembic
curl -O "https://axroadmap.com/decks/204-fastapi-orm/{orm.sql,products.sql,tables.py,auth.py,conftest.py,test_auth.py,try_orm.py}"
```

마지막 명령을 실행하면 중괄호 안의 파일 일곱 개를 차례로 내려받아요. `auth.py`, `conftest.py`, `test_auth.py`는 앞 강의의 파일을 덮어써요. 하는 일은 같고 데이터베이스에 접속하는 코드만 SQLAlchemy로 바뀌었어요. `shop-api`를 GitHub에 올려 두었다면 복사본도 같은 저장소와 연결돼 있으니, 이 폴더에서는 커밋만 하고 push하지 마세요.

### 2. 주문이 지워지는지 확인하기

새 데이터베이스 두 개를 만들어요. `orm_demo`에서는 주문 3개가 든 `orm.sql`을 실행하고, `orm_test`는 비워 둬요. 그다음 `shop.sql`을 다시 실행하기 전과 후의 주문을 조회해요.

```bash
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE orm_demo"
docker exec -it my-pg psql -U postgres -c "CREATE DATABASE orm_test"
docker exec -i my-pg psql -U postgres -d orm_demo < orm.sql
docker exec -it my-pg psql -U postgres -d orm_demo -c 'SELECT * FROM orders'
docker exec -i my-pg psql -U postgres -d orm_demo < shop.sql
docker exec -it my-pg psql -U postgres -d orm_demo -c 'SELECT * FROM orders'
docker exec -i my-pg psql -U postgres -d orm_demo < orm.sql
```

주문을 조회한 결과가 3행에서 0행으로 줄어요. 마지막 명령으로 `orm.sql`을 다시 실행하면 주문 3개가 다시 저장돼요.

### 3. 상품 하나를 ORM으로 조회하기

`.env`의 `DSN` 줄을 아래처럼 바꿔요. 앞 강의와 달리 큰따옴표가 없어요. `.env.example`의 `DSN`도 비밀번호만 가리고 같은 모양으로 고쳐요.

```dotenv
DSN=postgresql+psycopg://postgres:cafe1234@localhost:5432/orm_demo
```

내려받은 `try_orm.py`를 읽고 `uv run try_orm.py`로 실행해요. `SELECT` 아래에 `스프링노트 4500`이 나오면 `rm try_orm.py`로 지워요.

### 4. 상품과 주문을 ORM으로 바꾸기

내려받은 `tables.py`를 열어 `shop.sql`과 한 줄씩 비교해 봐요. 그다음 `db.py`의 내용을 모두 지우고 아래 코드를 적어요.

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from settings import settings

engine = create_engine(settings.dsn)


def get_session():
    with Session(engine) as session:
        yield session
```

`products.py`도 전부 바꿔요. 주소와 응답은 그대로이고 함수 안쪽만 달라져요.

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

`orders.py`도 바꿔요. `user["id"]`로 읽던 값이 `user.id`로 바뀌었어요.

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

`uv run fastapi dev`로 서버를 실행하고 다른 터미널에서 주문을 조회해요. `haneul`의 비밀번호는 `shop-pass-1`이고, 주문 3개가 나오면 성공이에요.

```bash
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
curl localhost:8000/orders -H "Authorization: Bearer $TOKEN"
```

### 5. 첫 변경 파일 만들기

`~/shop-orm` 폴더의 터미널에서 실행해요. `env.py`는 내려받은 파일로 덮어쓰고 18쪽을 보면서 읽어요. `alembic.ini`는 고치지 않아요. `check`에서 `No new upgrade operations detected.`가 나오면 클래스와 `orm_demo`의 테이블이 같아요. 첫 변경 파일은 비어 있는 `orm_test`와 비교해서 만들어요. 명령 앞에 `DSN=$TEST_DSN`을 적으면 그 명령만 `orm_test`에 접속해요.

```bash
uv run alembic init migrations
curl -o migrations/env.py https://axroadmap.com/decks/204-fastapi-orm/env.py
uv run alembic check
TEST_DSN=postgresql+psycopg://postgres:cafe1234@localhost:5432/orm_test
DSN=$TEST_DSN uv run alembic revision --autogenerate -m "create tables"
```

`TEST_DSN`은 이 터미널에서만 쓰는 변수라 터미널을 새로 열면 다시 적어요. `migrations/versions/`에 생긴 파일을 열어 테이블 3개가 모두 있는지 확인해요. 파일 이름 앞의 번호는 사람마다 달라요.

이제 `orm_test`에서 이 파일을 실행하고, 테스트에 필요한 상품을 넣은 다음 테스트해요. `orm_demo`에는 테이블이 이미 있어서 네 번째 명령인 `upgrade head`가 `DuplicateTable`로 실패해요. 오류를 확인하고 `stamp head`로 번호만 저장해요. 테스트 결과가 `23 passed`이고 `current`에 첫 파일의 번호가 나오면 성공이에요. `products.sql`은 한 번만 실행해요.

```bash
DSN=$TEST_DSN uv run alembic upgrade head
docker exec -i my-pg psql -U postgres -d orm_test < products.sql
uv run pytest
uv run alembic upgrade head
uv run alembic stamp head
uv run alembic current
```

### 6. 요청 사항 열 추가하기

`tables.py`의 `OrderRow` 맨 아래에 `memo: Mapped[str] = mapped_column(Text, default="")`를 추가해요. 오류를 확인하려고 일부러 `server_default`를 뺐어요. `models.py`에서는 `OrderIn` 맨 아래에 `memo: str = Field(default="", max_length=100)`을, `Order` 맨 아래에 `memo: str`을 추가해요. `orders.py`에서 `row`를 만드는 줄에는 `memo=order.memo`를 추가해서 `qty=order.qty, memo=order.memo)`로 끝나게 고쳐요. 변경 파일을 만들어 내용을 읽고, 두 DB에서 실행해요.

```bash
uv run alembic revision --autogenerate -m "add memo"
DSN=$TEST_DSN uv run alembic upgrade head
uv run alembic upgrade head
uv run alembic current
```

`orm_test`에서는 통과하고 `orm_demo`에서는 `NotNullViolation` 오류가 나요. `current`에는 여전히 첫 파일의 번호가 나와요. 먼저 `DSN=$TEST_DSN uv run alembic downgrade -1`로 `orm_test`를 이전 상태로 되돌려요. 이름이 `add_memo.py`로 끝나는 변경 파일에서는 `add_column` 줄의 `sa.Text(), ` 뒤에 `server_default='', `를 넣어요. `tables.py`에서는 `memo` 줄의 `default`를 `server_default`로 바꿔서 `memo: Mapped[str] = mapped_column(Text, server_default="")`로 고쳐요. 마지막으로 `test_orders.py` 맨 아래에 두 줄을 비우고 테스트를 추가해요.

```python
def test_order_memo(client, customer):
    body = {"productId": 1, "memo": "문 앞에 놓아 주세요"}
    res = client.post("/orders", json=body, headers=customer)
    assert res.json()["memo"] == "문 앞에 놓아 주세요"
```

두 DB에서 다시 실행하고 확인해요. `24 passed`가 나오고 주문 3개가 그대로 있으면 성공이에요. 마지막 `curl`은 `TOKEN`을 적은 터미널에서 실행하고, 로그인한 지 30분이 지났으면 토큰을 새로 받아요.

```bash
DSN=$TEST_DSN uv run alembic upgrade head
uv run alembic upgrade head
uv run pytest
docker exec -it my-pg psql -U postgres -d orm_demo -c 'SELECT * FROM orders'
curl -X POST localhost:8000/orders -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"productId": 1, "memo": "문 앞에 놓아 주세요"}'
```

### 7. 이름을 바꾸는 변경 파일 읽기

`tables.py`에서 `memo`라는 이름만 `request`로 고치고 `uv run alembic revision --autogenerate -m "rename memo"`를 실행해요. 만들어진 파일은 읽기만 하고 `upgrade`하지 마세요. 파일에 `add_column`과 `drop_column` 두 줄이 있어요. 이름만 바꾸려면 두 줄을 `op.alter_column('orders', 'memo', new_column_name='request')` 한 줄로 고쳐야 해요. 확인했으면 `rm migrations/versions/*_rename_memo.py`로 파일을 지우고 `tables.py`의 이름을 `memo`로 되돌려요. `uv run alembic check`에서 `No new upgrade operations detected.`가 나오면 끝이에요.

### 변형: NULL을 허용하는 열 추가하기

`UserRow` 맨 아래에 `phone: Mapped[str | None] = mapped_column(Text)`를 추가해요. `orm_demo`에는 사용자가 두 명 있어요. `server_default` 없이 실행하면 실패할지 먼저 적어 보고 `revision`과 `upgrade head`를 실행해요. 이번에는 통과하고, 두 사용자의 `phone`에는 NULL이 들어가요. `orm_test`에서는 실행하지 않았으니 이 상태로 `uv run pytest`를 실행하면 실패해요. 원래대로 되돌리려면 `uv run alembic downgrade -1`을 먼저 실행하고 변경 파일과 `phone` 줄을 지워요. 파일부터 지우면 32쪽의 `Can't locate revision` 오류가 나요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `session.scalars(select(ProductRow)).all()` | 테이블의 행을 객체 목록으로 조회하기 |
| `uv run alembic revision --autogenerate -m "add memo"` | 클래스와 테이블을 비교해 변경 파일 만들기 |
| `uv run alembic upgrade head` | 아직 실행하지 않은 변경 파일을 모두 실행하기 |
| `uv run alembic downgrade -1` | 마지막 변경 파일 하나를 되돌리기 |
| `uv run alembic stamp head` | 파일을 실행하지 않고 마지막 번호만 저장하기 |
| `uv run alembic current` | 이 DB에서 마지막으로 실행한 파일 확인하기. 파일의 순서는 `history` |
| `uv run alembic check` | 클래스와 테이블에 다른 점이 있는지 확인하기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `UndefinedColumn … does not exist` | 코드만 바꾸고 테이블을 바꾸지 않았어요 | `uv run alembic upgrade head` |
| `DuplicateTable … already exists` | 테이블이 이미 있는 DB에서 첫 변경 파일을 실행했어요 | `check`로 같은지 확인하고 `stamp head` |
| `NotNullViolation … contains null values` | 이미 있는 행에 넣을 값이 없어요 | `server_default`를 변경 파일과 클래스에 적기 |
| `Target database is not up to date` | 실행하지 않은 변경 파일이 있어요 | `upgrade head`를 먼저 실행하기 |
| `Can't locate revision identified by` | 실행한 파일이 `versions/`에 없어요 | Git에서 되살리기. 다음부터는 `downgrade`한 뒤 지우기 |
| `200`인데 다시 조회하면 옛 값이에요 | `session.commit()`을 빠뜨렸어요 | `return` 앞에 넣기 |
| `No module named 'sqlalchemy'` | 복사한 `.venv`가 옛 폴더를 가리켜요 | `rm -rf .venv` 다음 `uv sync` |
| 테스트에서 `relation "products" does not exist` | `orm_test`에 테이블이 없어요 | `DSN=$TEST_DSN uv run alembic upgrade head` |

<details>
<summary>강사용: 자료 다시 만들기</summary>

```bash
docker run --name fastapi-lab-204 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55494:5432 -d postgres:18
docker exec -it fastapi-lab-204 psql -U postgres -c "CREATE DATABASE shop_test"
API_PORT=8054 PG_PORT=55494 PG_CONTAINER=fastapi-lab-204 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
```

- 완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s204`에 있어요. 나눠 주는 `tables.py`는 완성 코드에서 `memo` 한 줄을 뺀 파일이에요. 버전은 uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, SQLAlchemy 2.1.10, Alembic 1.20.1, psycopg 3.3.10, pytest 9.2.0, PostgreSQL 18.7이고, 2026년 12월 30일에 리눅스에서 실행했어요. 실제 포트는 API 8054, PostgreSQL 55494이고, 화면에는 8000, 5432, `my-pg`, `/Users/haneul`로 바꿔 적었어요.
- `demo.py`는 `orm_`으로 시작하는 데이터베이스를 지우고 다시 만드니, 수업에 쓰는 컨테이너에서는 실행하지 마세요. 변경 파일의 번호는 `--rev-id`로 완성 코드와 맞췄고 화면에는 이 옵션을 적지 않았어요. 29쪽은 `orm_demo`의 복사본 두 개, 33쪽은 두 줄을 지운 코드, 34쪽은 `.venv`를 지우지 않은 폴더에서 실행한 결과예요. 36쪽은 설명용 그림이에요.
- 기준은 [SQLAlchemy의 ORM 빠른 시작](https://docs.sqlalchemy.org/en/21/orm/quickstart.html), [FastAPI의 SQL 데이터베이스 문서](https://fastapi.tiangolo.com/tutorial/sql-databases/), [Alembic의 자동 생성 문서](https://alembic.sqlalchemy.org/en/latest/autogenerate.html), [SQLAlchemy의 테스트용 세션 문서](https://docs.sqlalchemy.org/en/21/orm/session_transaction.html)이고 2026년 12월 30일에 확인했어요. FastAPI 문서는 `SessionDep`이라는 이름을 만들어 쓰지만, 앞 강의와 맞추려고 `Depends`를 그대로 썼어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 13강 · 로그인과 권한](../191-fastapi-auth) · [커리큘럼](../README.md) · [다음: FastAPI 15강 · 동시 처리와 병렬 처리 →](../205-fastapi-concurrency)

<!-- /curriculum:nav -->
