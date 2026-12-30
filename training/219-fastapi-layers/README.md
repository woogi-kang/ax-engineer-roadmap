# 풀스택 코드 구조 1강 · 규칙을 웹에서 떼어 내기

> 전화로 받은 주문을 터미널에서 넣으려고 `create_order`를 불렀더니 품절 안내 대신 `HTTPException` 오류 화면이 나와요. FastAPI 19강에서 끝낸 카페 API를 받아서 주문 규칙, SQL, 일의 순서를 파일로 나누고, 전화 주문도 웹 주문도 같은 규칙을 지나가게 해요. 기능은 그대로라 테스트 48개가 옮길 때마다 통과해요. 나눠서 얻는 것과 드는 비용을 재고, 나누지 않을 코드도 골라요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/219-fastapi-layers/fastapi-layers-slides.html) · [PDF 받기](https://axroadmap.com/decks/219-fastapi-layers/fastapi-layers-slides.pdf) | [AWS와 GCP 12강 · 어느 클라우드를 고를까요](../203-cloud-choose) | [풀스택 코드 구조 2강 · 화면, 규칙, 저장 나누기](../220-next-layers) |

<!-- /curriculum:top -->

## 학습 목표

- 주문 함수 하나에 섞인 입구, 규칙, 저장, 순서를 색으로 나눠 봐요.
- FastAPI도 데이터베이스도 모르는 `order_rules.py`를 만들고, 웹은 `OrderError`를 400으로 바꿔 답하게 해요.
- SQL은 `order_store.py`, 일의 순서는 `order_service.py`로 옮기고, 옮길 때마다 테스트를 돌려요.
- 전화 입구 `phone_order.py`를 붙여서 웹과 같은 규칙과 같은 영수증 작업을 지나가게 해요.
- 규칙만 시험하는 파일과, `import`를 읽어 방향을 지키는 시험을 만들어요.
- 나누면 늘어나는 것을 세어 보고, 나눌 때와 그냥 둘 때를 골라요.

## 시작하기 전에

- FastAPI 19강까지 들었으면 돼요. 19강까지 만든 `~/shop-api`는 건드리지 않아요. 19강 끝과 기능이 같고 상품 대신 카페 메뉴를 쓰는 [시작 파일](./start/)을 새 폴더 `~/practice/cafe-layers`에 풀어요.
- `my-pg`와 `my-redis` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg my-redis`를 쳐요. 데이터베이스는 `layers_demo`와 `layers_test`를 새로 만들어 써요.
- 터미널을 두 개 써요. 하나는 카페 서버, 하나는 명령을 치는 곳이에요. `~/shop-api`의 서버가 켜져 있으면 먼저 꺼요. 둘 다 8000번을 써요.
- Windows는 Git Bash에서 쳐요. `unzip: command not found`가 나오면 `unzip -o`를 `/c/Windows/System32/tar.exe -xf`로, `-d`를 `-C`로 바꿔 쳐요. 이 교안의 화면은 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 전화 주문을 받아 보니 | 3~7 | `create_order` 불러 보기, 갇힌 품절 안내, 빠진 영수증, 네 가지 일, 화살표의 방향 |
| 2 · 규칙부터 떼어 내기 | 8~11 | `order_rules.py`, `OrderError`, 웹의 말로 바꾸기, 테스트 48개 |
| 3 · SQL과 순서 옮기기 | 12~17 | `order_store.py`, `order_service.py`, `later`, 얇아진 `orders.py` |
| 4 · 입구를 하나 더 붙이기 | 18~23 | `phone_order.py`, 50잔 주문, 10잔이 적힌 세 곳, 규칙에 넘길 값 |
| 5 · 규칙만 시험하고 방향 지키기 | 24~28 | 규칙 시험, 걸리는 시간, 조용히 깨지는 방향, `test_layers.py` |
| 6 · 언제 나누고 언제 그냥 둘까요 | 29~34 | 늘어난 줄, 그대로 둔 `menus.py`, 자료마다 다른 말, 고르는 표 |
| 정리 | 35~36 | 막힐 때 보는 표, 한 장 정리 |

## 핵심 개념

### 안쪽은 바깥쪽을 몰라요 (6~7쪽, 17쪽)

입구가 순서를 부르고, 순서가 규칙과 저장을 불러요. 규칙은 다른 파일을 부르지 않아요.

- **입구**: 받은 것을 꺼내고, 자기 말로 답해요. 웹은 상태 코드로, 전화는 한 줄로 답해요.
- **규칙**: 무엇을 못 파는지만 알아요. `import`가 한 줄도 없어요.
- **저장**: SQL로 읽고 적어요. 연결은 받아서 쓰고, 언제 COMMIT할지는 바깥이 정해요.
- **순서**: 메뉴를 읽고, 규칙을 보고, 저장하고, 영수증을 맡기는 차례예요. 서비스(service)나 유스케이스라고도 불러요.

지킬 것은 화살표의 방향 하나예요. 규칙이 바깥을 부르지 않으면 바깥이 무엇으로 바뀌어도 규칙은 그대로예요. 클린 아키텍처에서는 이것을 의존성 규칙이라고 해요. 순서가 저장을 바로 부르는 것은 원래 글보다 느슨한 모양이에요(32쪽). 폴더 이름이나 겹의 수는 정해져 있지 않아요.

### 오류는 입구가 번역해요 (4쪽, 9~10쪽)

규칙은 `OrderError("라떼는 품절이에요")`만 던져요. 웹 입구는 이것을 받아 `HTTPException(status_code=400)`으로 바꾸고, 전화 입구는 한 줄로 찍어요. 규칙이 400을 말하면 새 입구마다 400을 알아들어야 해요.

### 나중에 할 일은 입구가 정해요 (5쪽, 15쪽)

`tasks.add_task`는 FastAPI가 답을 보낸 뒤에 꺼내서 실행해 주는 목록이에요. 터미널에는 꺼내 줄 FastAPI가 없어서 영수증 작업이 조용히 빠졌어요. 그래서 `place_order`는 `later`라는 함수를 받아요. 웹은 `tasks.add_task`를 넘기고, 전화는 목록에 모았다가 COMMIT된 뒤에 직접 줄 세워요.

### 같은 10잔이 세 곳에 있어도 돼요 (20~22쪽)

| 자리 | 적힌 것 | 하는 일 |
| --- | --- | --- |
| 입구 | `Field(ge=1, le=MAX_QTY)` | 잘못 적은 요청을 422로 빨리 돌려보내요 |
| 규칙 | `check_order` | 어느 입구로 와도 지켜요. 까닭을 우리 말로 알려 줘요 |
| 저장 | `CHECK (qty BETWEEN 1 AND 10)` | 코드가 틀려도 이상한 값이 표에 안 남아요 |

파이썬의 숫자는 규칙 파일의 `MAX_QTY` 하나예요. 표의 숫자는 SQL이라 따로 바꿔야 해요.

### 나누면 드는 비용 (29~34쪽)

주문 코드는 파일 하나 49줄에서 파일 넷 89줄이 됐어요. 전화 입구는 빼고 센 수예요. 입구가 하나뿐이면 나누지 않는 편이 읽기 쉬워요. 입구가 하나 더 생기거나 규칙이 자꾸 늘 때 나눠요. `menus.py`처럼 넣고 빼기만 하는 코드를 나누면 받은 것을 그대로 넘기는 함수만 생겨요.

## 실습

### 1. 시작 파일 준비하기

```bash
mkdir -p ~/practice/cafe-layers
unzip -o ~/Downloads/219-fastapi-layers-start.zip -d ~/practice/cafe-layers
cd ~/practice/cafe-layers
cp .env.example .env
openssl rand -hex 32
```

`.env`를 열어 `여기에_비밀번호`를 `my-pg`의 비밀번호로, `SECRET_KEY=` 뒤를 방금 나온 값으로 바꿔요. 데이터베이스를 만들고 테스트를 돌려요.

```bash
docker exec my-pg createdb -U postgres layers_demo
docker exec my-pg createdb -U postgres layers_test
docker exec -i my-pg psql -U postgres -d layers_demo < cafe.sql
docker exec -i my-pg psql -U postgres -d layers_test < cafe.sql
docker exec my-redis redis-cli -n 2 DEL jobs:waiting
uv run pytest -q
```

`48 passed`가 나오면 준비가 끝났어요. 여기서 `git init`을 하고 단계마다 커밋해 두면 되돌리기 쉬워요.

### 2. 전화 주문을 그냥 넣어 보기

`first_try.py`를 만들어요.

```python
import sys

from fastapi import BackgroundTasks

from db import connect, pool
from models import OrderIn
from orders import create_order

order = OrderIn(menuId=int(sys.argv[1]), qty=int(sys.argv[2]))

with pool:
    with connect() as conn:
        print(create_order(order, BackgroundTasks(), {"id": 1}, conn))
```

품절인 라떼 한 잔과 모카 두 잔을 넣고, 영수증 작업이 몇 개인지 세요.

```bash
uv run first_try.py 2 1
uv run first_try.py 3 2
docker exec my-redis redis-cli -n 2 LLEN jobs:waiting
```

첫 명령은 `fastapi.exceptions.HTTPException: 400: 라떼는 품절이에요`로 끝나는 오류 화면이에요. 모카는 저장되지만 작업은 `0`개예요. 다 봤으면 `rm first_try.py`로 지워요.

### 3. 규칙 떼어 내기

`order_rules.py`를 만들어요. `import`가 없어요.

```python
class OrderError(Exception):
    pass


def check_order(menu, menu_id):
    if menu is None:
        raise OrderError(f"{menu_id}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise OrderError(f"{menu['name']}는 품절이에요")
```

`orders.py`의 `from models import …` 아래에 `from order_rules import OrderError, check_order`를 더해요. `create_order`에서 `if menu is None:`부터 네 줄을 지우고 이렇게 적은 다음, `uv run pytest -q`를 쳐서 `48 passed`를 봐요.

```python
    try:
        check_order(menu, order.menuId)
    except OrderError as error:
        raise HTTPException(status_code=400, detail=str(error))
```

### 4. SQL 옮기기

`order_store.py`를 만들어요.

```python
from db import MENU_COLS, ORDER_COLS


def find_menu(conn, menu_id):
    sql = f"SELECT {MENU_COLS} FROM menus WHERE id = %s"
    return conn.execute(sql, (menu_id,)).fetchone()


def add_order(conn, menu_id, user_id, qty):
    sql = f"""
    INSERT INTO orders (menu_id, user_id, qty) VALUES (%s, %s, %s)
    RETURNING {ORDER_COLS}
    """
    return conn.execute(sql, (menu_id, user_id, qty)).fetchone()


def list_orders(conn, user_id=None):
    if user_id is None:
        return conn.execute(f"SELECT {ORDER_COLS} FROM orders ORDER BY id").fetchall()
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE user_id = %s ORDER BY id"
    return conn.execute(sql, (user_id,)).fetchall()


def set_status(conn, order_id, status):
    sql = f"UPDATE orders SET status = %s WHERE id = %s RETURNING {ORDER_COLS}"
    return conn.execute(sql, (status, order_id)).fetchone()
```

`orders.py`는 여섯 곳을 고쳐요. 다섯 곳은 표대로 해요.

| 자리 | 지울 것 | 적을 것 |
| --- | --- | --- |
| `from auth` 위 | 없어요 | `import order_store` |
| `from db` 줄 | `MENU_COLS, ORDER_COLS, get_conn` | `get_conn` |
| `read_orders` 안 | 네 줄 모두 | `return order_store.list_orders(conn, None if user["isAdmin"] else user["id"])` |
| `create_order` 안 | `sql`과 `menu`를 만드는 두 줄 | `menu = order_store.find_menu(conn, order.menuId)` |
| `change_status` 안 | `sql`과 `order`를 만드는 두 줄 | `order = order_store.set_status(conn, order_id, body.status)` |

남은 하나는 `create_order`에 있어요. `sql = f"""`부터 `saved = …`까지 다섯 줄을 한 줄로 바꿔요.

```python
    saved = order_store.add_order(conn, order.menuId, user["id"], order.qty)
```

다시 `uv run pytest -q`를 쳐요. `48 passed`예요.

### 5. 순서 옮기기

`order_service.py`를 만들어요.

```python
import order_store
from jobs import add_job
from order_rules import check_order


def place_order(conn, later, user_id, menu_id, qty):
    menu = order_store.find_menu(conn, menu_id)
    check_order(menu, menu_id)
    order = order_store.add_order(conn, menu_id, user_id, qty)
    later(add_job, "receipt", order["id"])
    return order
```

`orders.py`에서 `from jobs import add_job`을 지우고, `from order_rules` 줄에서 `, check_order`를 지우고, 그 아래에 `from order_service import place_order`를 더해요. `create_order`의 `) -> Order:` 아래는 이 네 줄만 남겨요. 다시 `uv run pytest -q`를 쳐서 이번에도 `48 passed`면 다 옮긴 거예요.

```python
    try:
        return place_order(conn, tasks.add_task, user["id"], order.menuId, order.qty)
    except OrderError as error:
        raise HTTPException(status_code=400, detail=str(error))
```

### 6. 전화 입구 붙이기

`phone_order.py`를 만들어요. `*job`은 몇 개가 오든 하나로 묶어 받아요. `for add, *args`는 첫 칸을 함수로, 나머지를 넘길 값으로 꺼내요.

```python
import sys

from db import connect, pool
from order_rules import OrderError
from order_service import place_order

PHONE_USER = 1


def phone_order(menu_id, qty):
    jobs = []

    def later(*job):
        jobs.append(job)

    with pool:
        with connect() as conn:
            order = place_order(conn, later, PHONE_USER, menu_id, qty)
        for add, *args in jobs:
            add(*args)
    return order


if __name__ == "__main__":
    try:
        order = phone_order(int(sys.argv[1]), int(sys.argv[2]))
        print(f"{order['id']}번 주문을 받았어요")
    except OrderError as error:
        print(f"주문을 못 받았어요: {error}")
```

```bash
uv run phone_order.py 2 1
uv run phone_order.py 3 2
docker exec my-redis redis-cli -n 2 LLEN jobs:waiting
```

첫 줄은 `주문을 못 받았어요: 라떼는 품절이에요`, 둘째 줄은 `2번 주문을 받았어요`이고, 작업은 `1`개예요. 웹도 봐요. 다른 터미널에서 `uv run fastapi run`을 켜고, 회원을 만들어 토큰을 받아요.

```bash
curl -X POST -s localhost:8000/users -H "Content-Type: application/json" -d '{"name": "haneul", "password": "cafe-pass-1"}'
curl -X POST -s localhost:8000/token -d "username=haneul" -d "password=cafe-pass-1"
```

`access_token` 값을 복사해 `TOKEN=` 뒤에 붙여 치고, 라떼를 주문해요. 전화와 같은 까닭이 나와요. `menuId`를 3, `qty`를 2로 바꾸면 저장되고, `qty`가 50이면 `less_than_equal`이 적힌 422예요.

```bash
curl -X POST -s localhost:8000/orders -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"menuId": 2, "qty": 1}'
```

### 7. 50잔 막기

`uv run phone_order.py 3 50`을 쳐요. `orders_qty_check`가 적힌 데이터베이스 오류가 나와요. 웹은 `OrderIn`의 `le=10`이 막았는데 전화는 그 검사를 지나지 않아요. `order_rules.py` 맨 위에 `MAX_QTY = 10`을 적고 두 줄을 비워요. `check_order`는 `qty`도 받게 `def check_order(menu, menu_id, qty):`로 고치고, 맨 아래에 두 줄을 더해요.

```python
    if not 1 <= qty <= MAX_QTY:
        raise OrderError(f"한 번에 1잔부터 {MAX_QTY}잔까지예요")
```

`order_service.py`에서는 `check_order(menu, menu_id, qty)`로 넘겨요. `models.py`는 `from pydantic …` 아래를 한 줄 비우고 `from order_rules import MAX_QTY`를 더한 다음, `le=10`을 `le=MAX_QTY`로 바꿔요. 다시 50잔을 넣으면 `주문을 못 받았어요: 한 번에 1잔부터 10잔까지예요`가 나와요.

### 8. 규칙만 시험하기

`test_order_rules.py`를 만들어요.

```python
import pytest

from order_rules import OrderError, check_order

MOCHA = {"name": "모카", "soldOut": False}
LATTE = {"name": "라떼", "soldOut": True}


def test_ok():
    check_order(MOCHA, 3, 2)


@pytest.mark.parametrize(
    "menu, menu_id, qty, reason",
    [
        (None, 99, 1, "99번 메뉴는 없어요"),
        (LATTE, 2, 1, "라떼는 품절이에요"),
        (MOCHA, 3, 0, "한 번에 1잔부터 10잔까지예요"),
        (MOCHA, 3, 11, "한 번에 1잔부터 10잔까지예요"),
    ],
)
def test_reject(menu, menu_id, qty, reason):
    with pytest.raises(OrderError, match=reason):
        check_order(menu, menu_id, qty)
```

`uv run pytest -q test_order_rules.py`와 `uv run pytest -q test_orders.py`를 차례로 쳐서 끝에 적힌 시간을 견줘요.

### 9. 방향 지키기

안쪽 파일의 `import`를 읽어서 부르면 안 되는 이름이 있는지 보는 시험이에요. 길어서 받아 써요. 카페 폴더에서 `curl -O https://axroadmap.com/decks/219-fastapi-layers/test_layers.py`를 치고, 열어서 맨 위의 `FORBIDDEN`을 봐요. 다른 앱에서 쓸 때는 여기만 고쳐요.

일부러 깨 봐요. `order_rules.py` 맨 위에 `from fastapi import HTTPException`을 적고, 품절일 때의 `raise`를 `raise HTTPException(status_code=400, detail=f"{menu['name']}는 품절이에요")`로 바꿔요.

```bash
uv run pytest -q test_orders.py
uv run phone_order.py 2 1
uv run pytest -q test_order_rules.py test_layers.py
```

웹 시험 7개는 모두 통과하는데 전화 입구는 다시 오류 화면이에요. 규칙 시험은 품절 한 줄이 실패하고, 방향 시험은 `{'fastapi'} == set()`을 보여 주며 실패해요. 방향 시험은 규칙 시험에 안 적은 경우까지 잡고, 어느 파일인지 알려 줘요. 두 줄을 되돌리고 `uv run pytest -q`를 쳐서 `56 passed`로 끝내요.

### 변형: 녹차는 두 잔부터

"녹차는 2잔부터 주문할 수 있어요"를 `order_rules.py`에 더하고 `test_order_rules.py`에 한 줄을 더해요. 켜 둔 카페 서버는 옛 코드로 돌고 있으니 `Ctrl+C`로 끄고 다시 켜요. 전화는 `uv run phone_order.py 4 1`로, 웹은 6단계 `curl`의 `menuId`를 4로 바꿔서 함께 막히는지 봐요. 토큰은 30분만 써요. 다시 로그인하라고 나오면 6단계처럼 새로 받아요. 다 해 봤으면 되돌려요. 3강이 `56 passed`인 코드에서 시작해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run pytest -q test_order_rules.py` | 서버와 데이터베이스 없이 규칙만 시험하기 |
| `uv run pytest -q test_layers.py` | 안쪽 파일이 바깥을 부르는지 보기 |
| `docker exec my-redis redis-cli -n 2 LLEN jobs:waiting` | 줄 서 있는 작업 세기 |
| `except OrderError as error:` | 우리 규칙에 걸린 것만 받아 입구의 말로 바꾸기 |
| `place_order(conn, tasks.add_task, …)` | 나중에 해 줄 함수를 값으로 넘기기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `database "layers_demo" does not exist` | 데이터베이스를 안 만들었어요 | 1단계의 `createdb` 두 줄부터 |
| `HTTPException: 400: 라떼는 품절이에요` 오류 화면 | 터미널에서 `create_order`를 불렀어요 | `place_order`를 부르기 |
| `violates check constraint "orders_qty_check"` | 규칙이 잔 수를 안 봐요 | 7단계처럼 `check_order`에 잔 수 더하기 |
| `takes 2 positional arguments but 3 were given` | 부르는 쪽만 `qty`를 넘겨요 | `order_rules.py`도 고치기 |
| `assert {'fastapi'} == set()` | 안쪽 파일이 웹을 불러와요 | 그 `import`를 입구로 옮기기 |
| 전화 주문 뒤 작업이 `0`개예요 | `later`에 모으기만 했어요 | `with connect()` 바깥에서 `add(*args)` |

## 강사용

<details>
<summary>자료 다시 만들기</summary>

끝 코드는 `tools/end`, 옮기는 길의 코드는 `tools/steps`에 있어요. 2강과 3강이 `tools/end`를 이어서 써요. `demo.py`는 `my-pg`의 `layers_demo`와 `layers_test` 표를 지우고 다시 만들고, `my-redis`의 1번과 2번을 비워요.

```bash
UV=$(command -v uv) python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-layers-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, psycopg 3.3.10, pydantic 2.14.4, pytest 9.2.0, PostgreSQL 18.7. 2026년 12월 30일에 Linux에서 실행했어요. 화면의 경로는 `/Users/haneul`로 바꿔 적었어요.
- 25쪽의 시간은 세 번 재서 가운데 값이에요. 다른 일이 함께 도는 컴퓨터에서 쟀어요. 전체 값은 `tools/out/res.json`의 `facts`에 있어요. 30쪽의 `menu_service.py`는 비교하려고 적은 코드이고, 33쪽은 해 보지 않은 생각 그림이에요.
- 31쪽의 근거: [The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html), [FastAPI Bigger Applications](https://fastapi.tiangolo.com/tutorial/bigger-applications/), [full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template), [fastapi-best-practices](https://github.com/zhanymkanov/fastapi-best-practices), [Architecture Patterns with Python](https://www.cosmicpython.com/book/chapter_02_repository.html)를 2026년 12월 30일에 봤어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 12강 · 어느 클라우드를 고를까요](../203-cloud-choose) · [커리큘럼](../README.md) · [다음: 풀스택 코드 구조 2강 · 화면, 규칙, 저장 나누기 →](../220-next-layers)

<!-- /curriculum:nav -->
