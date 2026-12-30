# FastAPI 16강 · 실시간으로 주고받기

> 새 주문이 들어와도 출고 화면은 그대로예요. 1초마다 다시 물으면 바뀐 게 없어도 요청이 쌓여요. 서버가 새 주문을 먼저 보내게 만들고(SSE), 화면을 오래 열어 두면 생기는 일을 하나씩 재서 고쳐요. 마지막에는 고객과 매장이 양쪽으로 말하는 대화방(WebSocket)을 만들어요. 화면 파일은 나눠 드려서 파이썬만 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/206-fastapi-realtime/fastapi-realtime-slides.html) · [PDF 받기](https://axroadmap.com/decks/206-fastapi-realtime/fastapi-realtime-slides.pdf) | [FastAPI 15강 · 동시 처리와 병렬 처리](../205-fastapi-concurrency) | [FastAPI 17강 · Redis로 캐시와 요청 제한](../207-fastapi-redis) |

<!-- /curriculum:top -->

## 학습 목표

- 화면이 자꾸 묻는 방법과 서버가 보내는 방법의 차이를 요청 수로 말해요.
- `yield`와 `EventSourceResponse`로 새 주문을 출고 화면에 보내고, 끊긴 뒤에는 마지막 번호부터 이어 받아요.
- `PATCH`와 `Literal`로 정해 둔 상태만 받아서 주문을 완료로 바꿔요.
- 오래 열린 화면이 데이터베이스 연결, 서버 다시 켜기, 스레드에 주는 영향을 재고 고쳐요.
- WebSocket으로 대화방을 만들고, 첫 말로 받은 토큰을 확인해 남의 방을 막아요.
- 보통 요청, SSE, WebSocket 가운데 무엇을 쓸지 골라요.

## 시작하기 전에

- [FastAPI 15강](../205-fastapi-concurrency) 끝의 `~/shop-api`에서 이어 해요. 테스트 29개가 통과하는 상태면 돼요.
- `my-pg` 컨테이너가 켜져 있어야 해요. 꺼져 있으면 `docker start my-pg`를 쳐요.
- [13강](../191-fastapi-auth)에서 만든 고객 `haneul`과 관리자 `boss`를 써요. 비밀번호는 둘 다 `shop-pass-1`이에요.
- 터미널을 세 개 써요. 하나는 서버, 둘은 고객과 관리자예요. Windows는 Git Bash에서 쳐요.
- 이 교안의 화면은 Linux에서 실행한 결과예요. Mac과 Windows에서는 직접 돌려 보지 못했어요. 브라우저 화면은 그린 그림이고, 글자는 화면 파일을 서버에 붙여 돌려서 읽었어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 새 주문이 와도 화면은 그대로예요 | 3~5 | 바뀌지 않는 화면, 1초마다 묻기, 보통 요청과 SSE와 WebSocket |
| 2 · 서버가 계속 보내게 하기 | 6~10 | `yield`, `data:` 한 줄, 새 주문 보내기, 연결은 잠깐만 |
| 3 · 출고 화면 붙이기 | 11~15 | 토큰을 실어 받기, 온 만큼 읽기, 완료 버튼, 이어 받기 |
| 4 · 화면이 열려 있는 동안 생기는 일 | 16~21 | 묶인 연결과 `scope`, 다시 안 켜지는 서버, 10초마다 끝내기, 스레드 40개 |
| 5 · 고객과 매장이 대화하기 | 22~28 | 가장 작은 WebSocket, 토큰과 1008, 방, 받은 말 안전하게 보여 주기 |
| 6 · 자주 나는 오류 | 29~31 | 200으로 가는 401, 주소가 틀린 403, `data:`가 없는 답 |
| 7 · 실제 상황 | 32~36 | 고르는 순서, 테스트, 조건을 지워 보기, 남은 일 |
| 정리 | 37~38 | 막힐 때 보는 표, 무엇에 무엇을 쓰는지 |

## 핵심 개념

### SSE와 WebSocket은 무엇이 다른가요? (5쪽, 32쪽)

보통 요청은 화면이 묻고 서버가 한 번 답하면 끝이에요. SSE는 한 번 이으면 서버가 계속 보내고, WebSocket은 양쪽이 아무 때나 말해요. 늦어도 되면 보통 요청, 듣기만 하면 SSE, 서로 자주 말하면 WebSocket이에요. SSE는 보통 HTTP라 의존성과 상태 코드를 그대로 쓰고, WebSocket은 이은 뒤 첫 말로 토큰을 직접 확인해요.

### SSE로 오가는 글자 (6~7쪽)

보통 HTTP 답을 끝내지 않고 조금씩 보내요. `yield`한 값마다 `data:` 한 줄과 빈 줄이 가요. 번호를 함께 보내려면 `ServerSentEvent(data=…, id=…)`를 써요. 화면은 마지막 번호를 `Last-Event-ID` 헤더에 적어 다시 잇고, 서버는 그다음부터 보내요.

`curl`로 보면 `접수`가 `\uc811\uc218`로 보여요. JSON이 한글을 적는 다른 방법이고, 화면에서 읽으면 한글이에요.

### 화면을 오래 열어 두면 (16~21쪽)

- **데이터베이스 연결**: `yield` 의존성은 답을 다 보낸 뒤에 정리해요. 답이 안 끝나면 로그인 확인에 쓴 연결이 계속 묶여요. `Depends(get_conn, scope="function")`이면 답을 보내기 전에 돌려줘요.
- **서버 다시 켜기**: 서버는 열린 연결이 끝나야 꺼져요. 10초마다 답을 끝내면 저장한 뒤 길어도 10초쯤에 새 서버가 켜져요. 이을 때마다 토큰도 다시 확인해요.
- **스레드**: 보내는 함수를 `def`로 만들면 화면 하나가 스레드 한 명을 붙들어요. 화면 40개면 다른 고객까지 멈춰요.

### 확인과 보여 주기 (28~29쪽)

`yield`가 있는 함수는 상태 코드 200이 나간 다음에 돌아요. 그 안에서 401을 내도 고객은 200을 받아요. 토큰과 권한 확인은 `Depends`에 둬요.

다른 사람이 친 글은 `textContent`로 넣어요. `innerHTML`은 글을 HTML로 읽어서, 누군가 보낸 코드가 내 화면에서 돌 수 있어요.

## 실습

### 1. 그대로인 화면 보기

첫 번째 터미널에서 서버를 켜 둬요.

```bash
cd ~/shop-api
uv run fastapi dev
```

두 번째 터미널에서 두 사람의 토큰을 받아요. `=` 뒤에 응답의 `access_token` 글자를 붙여요. 토큰은 30분짜리라 `401`이 나오면 다시 받아요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
```

주문을 읽고, 새로 넣고, 다시 읽어요. 다시 물어야만 새 주문이 보여요.

```bash
curl localhost:8000/orders -H "Authorization: Bearer $BOSS"
curl -X POST localhost:8000/orders -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'
curl localhost:8000/orders -H "Authorization: Bearer $BOSS"
```

### 2. 가장 작은 스트림

`Ctrl+C`로 서버를 끄고 `tick.py`를 만들어요.

```python
import asyncio

from fastapi import FastAPI
from fastapi.sse import EventSourceResponse

app = FastAPI()


@app.get("/tick", response_class=EventSourceResponse)
async def tick():
    for number in range(1, 4):
        yield {"number": number}
        await asyncio.sleep(1)
```

`uv run fastapi dev tick.py`로 켜고, 두 번째 터미널에서 `curl -N localhost:8000/tick`을 쳐요. 1초마다 한 줄씩 와요. 봤으면 서버를 끄고 `tick.py`는 지워요. `uv run fastapi dev`로 쇼핑몰 서버를 다시 켜요.

### 3. 새 주문을 출고에 보내기

화면 파일 두 개를 받아요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/206-fastapi-realtime/packing.html
curl -O https://axroadmap.com/decks/206-fastapi-realtime/chat.html
```

`db.py`의 `get_conn`을 이렇게 바꿔요. 연결을 여는 줄을 `connect`로 떼어 내요.

```python
def connect():
    return psycopg.connect(settings.dsn, row_factory=dict_row)


def get_conn():
    with connect() as conn:
        yield conn
```

`packing.py`를 만들어요.

```python
import asyncio

from fastapi import APIRouter, Depends, Header
from fastapi.responses import FileResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent

from auth import get_admin
from db import ORDER_COLS, connect

router = APIRouter(prefix="/packing", tags=["출고"])


def find_new_orders(last_id):
    sql = f"SELECT {ORDER_COLS} FROM orders WHERE id > %s AND status = '접수' ORDER BY id"
    with connect() as conn:
        return conn.execute(sql, (last_id,)).fetchall()


@router.get("")
def show_packing():
    return FileResponse("packing.html")


@router.get(
    "/orders", response_class=EventSourceResponse, dependencies=[Depends(get_admin)]
)
async def watch_orders(last_event_id: int = Header(default=0)):
    last_id = last_event_id
    while True:
        for order in await asyncio.to_thread(find_new_orders, last_id):
            last_id = order["id"]
            yield ServerSentEvent(data=order, id=str(last_id))
        await asyncio.sleep(1)
```

`main.py`에는 `import delivery` 아래에 `import packing`을, `app.include_router(report.router)` 아래에 `app.include_router(packing.router)`를 더해요.

세 번째 터미널을 열고 관리자로 이어 둬요. `BOSS=`는 이 터미널에서도 한 번 넣어요.

```bash
BOSS=복사한_토큰
curl -N localhost:8000/packing/orders -H "Authorization: Bearer $BOSS"
```

두 번째 터미널에서 주문을 넣으면 길어도 1초쯤 뒤에 떠요. 브라우저로 `localhost:8000/packing`을 열고 `boss`로 로그인해서도 봐요.

### 4. 완료 누르기

`models.py` 맨 위의 `from pydantic …` 줄 위에 `from typing import Literal`을 적고 한 줄을 띄워요. `Order` 아래에 모델을 더해요.

```python
class OrderPatch(BaseModel):
    status: Literal["접수", "완료"]
```

`orders.py`의 가져오는 줄 두 개를 `from auth import get_admin, get_user`와 `from models import Order, OrderIn, OrderPatch`로 고치고, 맨 아래에 함수를 더해요.

```python
@router.patch("/{order_id}", dependencies=[Depends(get_admin)])
def change_status(
    order_id: int, body: OrderPatch, conn=Depends(get_conn)
) -> Order:
    sql = f"UPDATE orders SET status = %s WHERE id = %s RETURNING {ORDER_COLS}"
    order = conn.execute(sql, (body.status, order_id)).fetchone()
    if order is None:
        raise HTTPException(status_code=404, detail=f"{order_id}번 주문은 없어요")
    return order
```

`Ctrl+C`로 이어 둔 `curl`을 끊고 출고 화면을 새로 고쳐요. 로그인하고 완료를 누르면 줄이 사라져요. 번호는 여러분의 주문 번호로 바꿔서 상태 세 가지를 견줘 봐요. 서버 터미널에 200, 422, 403이 차례로 보여요.

```bash
curl -X PATCH localhost:8000/orders/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"status": "완료"}'
curl -X PATCH localhost:8000/orders/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"status": "다 됨"}'
curl -X PATCH localhost:8000/orders/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"status": "완료"}'
```

이어 받기도 봐요. 주문을 두세 개 넣고, 3단계의 `curl -N` 명령 뒤에 `-H "Last-Event-ID: 3"`처럼 그중 앞 번호를 적어 이으면 그다음 것부터 와요.

### 5. 오래 열린 화면 고치기

화면 20개를 30초 동안 열어 두고, 3초쯤 뒤에 데이터베이스의 연결을 세요. `idle in transaction`이 20개쯤이에요.

```bash
for i in {1..20}; do curl -s -N -m 30 -o /dev/null localhost:8000/packing/orders -H "Authorization: Bearer $BOSS" & done
sleep 3
docker exec -it my-pg psql -U postgres -c "SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'shop_demo' GROUP BY state"
```

`auth.py`, `products.py`, `orders.py`에서 `Depends(get_conn)`을 모두 `Depends(get_conn, scope="function")`으로 바꿔요. 편집기의 모두 바꾸기를 쓰면 빨라요.

서버가 안 켜지면 `Ctrl+C`로 끄고 다시 켜요. 위의 세 줄을 다시 치면 `idle in transaction`이 없거나 한두 개예요.

이제 답을 10초마다 끝내요. `packing.py`의 `router` 줄 아래에 `SECONDS = 10`을 더하고, `while True:`를 `for _ in range(SECONDS):`로 바꿔요.

화면을 연 채로 아무 파일이나 저장해 봐요. 길어도 10초쯤 뒤에 서버가 다시 켜지고, 화면은 알아서 다시 이어요.

### 6. 대화방 만들기

서버를 끄고 가장 작은 WebSocket부터 해 봐요. `echo.py`를 만들어요.

```python
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


@app.websocket("/echo")
async def echo(socket: WebSocket):
    await socket.accept()
    try:
        while True:
            text = await socket.receive_text()
            await socket.send_text(f"{text} 잘 들었어요")
    except WebSocketDisconnect:
        print("고객이 나갔어요")
```

`uv run fastapi dev echo.py`로 켜고 두 번째 터미널에서 `uv run websockets ws://localhost:8000/echo`로 이어요. 말을 치고 Enter를 눌러요. 끝낼 때는 `Ctrl+C`예요. 봤으면 서버를 끄고 `echo.py`는 지워요. 대화방 `chat.py`를 만들어요.

```python
import asyncio

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from auth import get_user
from db import connect

router = APIRouter(prefix="/chat", tags=["문의"])
rooms = {}


def find_user(token):
    with connect() as conn:
        return get_user(token, conn)


async def send_all(people, message):
    for person in list(people):
        try:
            await person.send_json(message)
        except (RuntimeError, WebSocketDisconnect):
            people.discard(person)


@router.get("")
def show_chat():
    return FileResponse("chat.html")


@router.websocket("/{customer_id}")
async def talk(socket: WebSocket, customer_id: int):
    await socket.accept()
    people = set()
    try:
        user = await asyncio.to_thread(find_user, await socket.receive_text())
        if not user["isAdmin"] and user["id"] != customer_id:
            await socket.close(1008, "내 대화방이 아니에요")
            return
        people = rooms.setdefault(customer_id, set())
        people.add(socket)
        while True:
            text = await socket.receive_text()
            await send_all(people, {"name": user["name"], "text": text})
    except HTTPException as error:
        await socket.close(1008, error.detail)
    except WebSocketDisconnect:
        pass
    finally:
        people.discard(socket)
```

`main.py`에는 `import auth` 아래에 `import chat`을, `app.include_router(packing.router)` 아래에 `app.include_router(chat.router)`를 더하고 `uv run fastapi dev`로 켜요. 내 번호를 보고, 그 번호의 방에 들어가요. 두 번째 터미널은 고객, 세 번째 터미널은 관리자예요. 잇기 전에 고객은 `echo $TOKEN`, 관리자는 `echo $BOSS`를 쳐서 토큰을 화면에 띄워 둬요. 이어지면 위에 보이는 토큰을 복사해 첫 줄에 붙여 넣고 Enter를 눌러요. 그다음부터는 하고 싶은 말을 쳐요.

```bash
curl localhost:8000/users/me -H "Authorization: Bearer $TOKEN"
uv run websockets ws://localhost:8000/chat/1
```

고객이 옆 번호의 방에 들어가면 `1008`과 까닭이 보여요. 브라우저에서는 창 두 개로 `localhost:8000/chat`을 열어요. 관리자 창에는 고객의 방 번호를 적어요.

### 7. 테스트

```bash
curl -O https://axroadmap.com/decks/206-fastapi-realtime/conftest.py
curl -O https://axroadmap.com/decks/206-fastapi-realtime/test_packing.py
curl -O https://axroadmap.com/decks/206-fastapi-realtime/test_chat.py
uv run pytest
```

`36 passed`가 나오면 끝이에요. `conftest.py`는 새 파일로 바뀌어요. 바뀐 곳은 `monkeypatch`가 있는 줄과 `with TestClient(app)`이에요. `with`로 열어야 대화방 테스트의 두 연결이 같은 이벤트 루프를 써요.

### 변형: 조건 하나 지워 보기

`packing.py`에서 `AND status = '접수'`를 지우면 어떤 테스트가 실패할지 먼저 적고 `uv run pytest`를 돌려요. 되돌려요.
더 해 보려면 대화방에 이어 놓고 10초 안에 토큰을 보내지 않는 연결을 `1008`로 닫아요. `async with asyncio.timeout(10):`과 `except TimeoutError:`를 써요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -N localhost:8000/tick` | 온 만큼 바로 보여 주며 받기 |
| `curl -i -N localhost:8000/tick` | 헤더의 `content-type`까지 보기 |
| `yield ServerSentEvent(data=order, id="3")` | 값과 번호를 한 건으로 보내기 |
| `Depends(get_conn, scope="function")` | 답을 보내기 전에 연결 돌려주기 |
| `await asyncio.to_thread(find_new_orders, 0)` | `await` 없는 함수를 스레드에 맡기기 |
| `uv run websockets ws://localhost:8000/chat/1` | 터미널에서 대화방에 들어가기 |
| `await socket.close(1008, "내 대화방이 아니에요")` | 까닭을 적어 대화방 닫기 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| 화면이 비어 있고 오류도 없어요 | `response_class=EventSourceResponse`가 빠졌어요 | `curl -i -N`으로 `text/event-stream`인지 보기 |
| 저장했는데 서버가 `Waiting for connections to close`에서 멈췄어요 | 열린 화면을 기다려요 | 10초 기다리거나 `Ctrl+C`로 끄고 다시 켜기 |
| `FATAL: sorry, too many clients already` | 화면이 연결을 쥐고 있어요 | `scope="function"`을 빠뜨린 곳 찾기 |
| `ImportError: cannot import name 'EventSourceResponse'` 또는 `No module named 'fastapi.sse'` | FastAPI가 0.135보다 낮아요 | `uv add "fastapi[standard]" --upgrade-package fastapi` |
| 토큰 없이도 `200`이 와요 | `yield` 함수 안에서 확인했어요 | `dependencies=[Depends(get_admin)]` |
| `server rejected WebSocket connection: HTTP 403` | 그런 WebSocket 주소가 없어요 | `/chat/번호`인지 보기 |
| 대화방이 `1008`로 닫혀요 | 토큰이 지났거나 남의 방이에요 | 함께 온 까닭을 읽고 다시 로그인하기 |
| `uv run pytest`가 끝나지 않아요 | 끝나지 않는 스트림이나 안 닫는 대화방이 있어요 | `Ctrl+C`로 끄고 `SECONDS`와 `close` 보기 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

끝 코드는 `../131-fastapi-first/tools/shop-api-steps/s206`에 있어요. `demo.py`는 같은 폴더의 `s205`에서 시작해요.

```bash
docker run --name fastapi-lab-206 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55496:5432 -d postgres:18
docker exec fastapi-lab-206 createdb -U postgres shop_demo
docker exec fastapi-lab-206 createdb -U postgres shop_test
API_PORT=8056 PG_PORT=55496 PG_CONTAINER=fastapi-lab-206 NODE_JSDOM=jsdom이_있는_폴더 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-realtime-slides.html
```

- 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7. 나머지는 `tools/out/res.json`의 `versions`에 있어요. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 실제 포트는 API 8056, PostgreSQL 55496이에요. 화면에는 8000, 5432, `my-pg`로 바꿔 적었어요.
- 시간은 세 번 재서 가운데 값을 썼어요. 세 번의 값은 `res.json`의 `facts.runs`에 있어요. 토큰은 `고객_토큰`, `관리자_토큰`으로 바꿔 적었어요.
- 13쪽과 28쪽의 브라우저 화면은 그린 그림이에요. `tools/screens.mjs`가 `packing.html`과 `chat.html`을 jsdom으로 서버에 붙여 돌리고 글자를 읽었어요. 진짜 브라우저에서는 보지 못했으니 수업 전에 한 번 열어 봐요.
- 18쪽은 확정할 때 오류를 내는 트리거를 연습용 데이터베이스에 잠깐 걸고 돌렸어요.
- 근거: FastAPI의 [Server-Sent Events](https://fastapi.tiangolo.com/tutorial/server-sent-events/), [WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), MDN의 [Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events), [CloseEvent: code](https://developer.mozilla.org/en-US/docs/Web/API/CloseEvent/code)를 2026년 12월 28일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 15강 · 동시 처리와 병렬 처리](../205-fastapi-concurrency) · [커리큘럼](../README.md) · [다음: FastAPI 17강 · Redis로 캐시와 요청 제한 →](../207-fastapi-redis)

<!-- /curriculum:nav -->
