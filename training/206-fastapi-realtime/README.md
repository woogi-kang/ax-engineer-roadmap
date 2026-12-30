# FastAPI 16강 · 실시간으로 주고받기

> 새로고침하지 않아도 새 주문이 뜨는 출고 화면을 SSE로 만들어요. SSE는 서버가 화면에 데이터를 계속 보내는 방식이에요. 화면을 오래 열어 두면 데이터베이스 연결이 묶이고 서버가 다시 시작되지 않는데, 이 문제도 직접 재서 고쳐요. 고객과 고객센터 상담원이 함께 쓰는 문의 대화방은 WebSocket으로 만들어요. 화면 파일은 나눠 드리니 파이썬 코드만 작성해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/206-fastapi-realtime/fastapi-realtime-slides.html) · [PDF 받기](https://axroadmap.com/decks/206-fastapi-realtime/fastapi-realtime-slides.pdf) | [FastAPI 15강 · 동시 처리와 병렬 처리](../205-fastapi-concurrency) | [FastAPI 17강 · Redis로 캐시와 요청 제한](../207-fastapi-redis) |

<!-- /curriculum:top -->

## 학습 목표

- 1초마다 다시 요청하는 방법과 서버가 먼저 보내는 방법을 요청 수로 비교해요.
- `yield`와 `EventSourceResponse`로 새 주문을 출고 화면에 보내고, 연결이 끊기면 마지막 번호 다음부터 받아요.
- `PATCH`와 `Literal`로 정해 둔 상태만 받아 주문을 완료로 바꿔요.
- 화면을 오래 열어 두었을 때 데이터베이스 연결, 서버 재시작, 스레드에 생기는 문제를 재고 고쳐요.
- WebSocket 대화방에서 첫 메시지로 받은 토큰을 확인하고, 다른 고객의 방에 들어오면 이유를 보내고 연결을 닫아요.
- 보통 요청, SSE, WebSocket 가운데 기능에 맞는 방법을 골라요.

## 시작하기 전에

- [FastAPI 15강](../205-fastapi-concurrency)을 마치고 테스트 29개가 통과하는 `~/shop-api`와 `my-pg` 컨테이너가 필요해요. 컨테이너가 꺼져 있으면 `docker start my-pg`를 실행해요.
- [13강](../191-fastapi-auth)에서 만든 고객 `haneul`과 관리자 `boss`로 로그인해요. 비밀번호는 둘 다 `shop-pass-1`이에요. 대화방에서는 `boss`가 고객센터 상담원 역할을 해요.
- 터미널은 세 개를 열어요. 첫 번째는 서버, 두 번째는 고객, 세 번째는 관리자가 써요. Windows에서는 Git Bash를 써요.
- 교안의 실행 결과는 Linux에서 나온 값이고, Mac과 Windows에서는 실행해 보지 못했어요. 브라우저 화면은 그림이에요. 화면 파일을 서버에 연결해 실행하고, 거기서 읽은 글자를 옮겨 그렸어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 새로고침해야 보이는 주문 | 3~5 | 바뀌지 않는 출고 화면, 1초마다 다시 요청하기, 보통 요청과 SSE와 WebSocket |
| 2 · SSE로 새 주문 보내기 | 6~10 | `yield`, `data:` 줄과 빈 줄, 새 주문만 보내기, 찾을 때만 데이터베이스에 연결하기 |
| 3 · 출고 화면 연결하기 | 11~15 | 토큰을 넣어 요청하기, 온 만큼 읽기, 완료 버튼, 마지막 번호부터 이어서 받기 |
| 4 · 오래 열린 연결 관리하기 | 16~21 | 묶인 연결과 `scope`, 다시 시작되지 않는 서버, 10초마다 끝내기, 스레드 40개 |
| 5 · WebSocket으로 대화방 만들기 | 22~28 | 가장 작은 WebSocket, 토큰과 1008, 방마다 보내기, 받은 글을 글자로만 표시하기 |
| 6 · 자주 나는 오류 | 29~31 | 200으로 응답되는 401, 없는 주소의 403, `data:`가 없는 응답 |
| 7 · 실제 상황 | 32~36 | 방법 고르기, 테스트, 조건을 지우고 실패 확인하기, 대화방에 남은 문제 |
| 정리 | 37~38 | 증상별 원인과 해결, 기능별로 쓴 방법 |

## 핵심 개념

### 실무 상황 (3~4쪽)

출고 담당자가 아침에 연 출고 화면에는 "주문 없음"이라고 나와 있어요. 그사이 고객이 스프링노트 두 개를 주문해서 서버에는 1번 주문이 저장됐지만, 화면은 새로고침을 누르기 전까지 바뀌지 않아요. 바쁜 시간에 새로고침을 잊으면 그만큼 출고가 늦어져요. 고객센터도 마찬가지라서, 상담원이 문의에 답변을 남겨도 고객은 새로고침해야 볼 수 있어요.

화면이 1초마다 주문 목록을 다시 요청하게 만들면 새로고침은 필요 없어요. 하지만 열 번 요청하는 동안 새 주문은 0건이었고, 서버는 그때마다 토큰을 확인하고 데이터베이스에 연결해 주문을 모두 읽었어요. 화면 하나를 10시간 열어 두면 이런 요청이 36,000번 쌓여요.

### 배우는 내용 (5쪽)

지금까지 만든 API는 요청을 받아야만 응답했어요. 서버가 먼저 보내려면 연결을 끊지 않고 유지해야 해요. SSE(Server-Sent Events)는 서버가 응답을 끝내지 않고 데이터를 계속 보내는 방식이고, WebSocket은 연결한 뒤 양쪽이 아무 때나 메시지를 보내는 방식이에요. 새 주문을 받기만 하는 출고 화면은 SSE로, 고객과 상담원이 서로 보내는 문의 대화방은 WebSocket으로 만들어요.

### 필요한 이유 (4, 8, 20쪽)

| 출고 화면을 10시간 열어 두면 | 1초마다 다시 요청 | SSE |
| --- | --- | --- |
| 화면이 보내는 요청 | 36,000번 | 약 3,300번 |
| 화면이 받는 데이터 | 매번 주문 전체 | 새 주문이 있을 때 그 주문만 |
| 새 주문이 화면에 뜨기까지 | 1초 안팎 | 1초 안팎, 다시 연결하는 사이에는 2초쯤 |

두 요청 수는 계산한 값이에요. 이 강의의 SSE 코드는 10초 동안 보내고 1초 쉰 뒤 다시 연결해요. 서버가 데이터베이스에서 새 주문을 1초마다 찾는 것은 SSE도 같아요. 대신 로그인 확인이 11초에 한 번으로 줄고, 주문 전체를 읽어서 보내지 않아도 돼요.

### yield로 새 주문 보내기 (6~10쪽)

경로에 `response_class=EventSourceResponse`를 적고 함수에서 `yield`를 쓰면, 값이 나올 때마다 FastAPI가 바로 전송해요. 출고 화면으로 보내는 함수는 마지막으로 보낸 번호보다 큰 주문만 찾아서 하나씩 보내고 1초 쉬어요. psycopg는 `await`를 지원하지 않으니 조회는 `asyncio.to_thread`로 스레드에서 실행하고, 데이터베이스 연결도 조회할 때만 열어요. 새 주문이 생기면 화면은 아래와 같은 글자를 받아요.

```
data: {"id": 2, "productId": 1, "qty": 2, "status": "\uc811\uc218"}
id: 2
```

`data:`는 보낸 값, `id:`는 이벤트 번호이고, 그다음 빈 줄이 오면 이벤트 하나가 끝나요. `\uc811\uc218`는 깨진 글자가 아니라 JSON에서 한글 "접수"를 적는 방법 가운데 하나예요. 화면에서 JSON으로 읽으면 다시 한글이 돼요.

### 토큰을 보내고 이어서 받기 (11~15쪽)

브라우저에는 SSE를 받는 `EventSource`가 들어 있지만 헤더를 적을 곳이 없어요. 우리 서버는 `Authorization` 헤더로 관리자인지 확인하니 `EventSource`로 연결하면 `401`이 와요. 그래서 나눠 드리는 `packing.html`은 `fetch`로 요청하고, 응답을 온 만큼 읽어서 빈 줄에서 나눠요.

화면은 마지막으로 받은 번호를 저장해 두었다가 다시 연결할 때 `Last-Event-ID` 헤더로 보내요. 3번까지 받고 연결이 끊긴 사이에 4번과 5번 주문이 들어왔다면, `Last-Event-ID: 3`을 보내서 두 주문을 받아요.

### 오래 열린 연결 관리하기 (16~21쪽)

| 생긴 문제 | 원인 | 바꾼 코드 | 바꾼 뒤 |
| --- | --- | --- | --- |
| 화면 20개를 열자 데이터베이스 연결 20개가 묶였어요 | 로그인 확인에 쓴 연결을 응답이 끝난 뒤에 닫아요 | `Depends(get_conn, scope="function")` | 묶인 연결 0개 |
| 코드를 저장하고 12초가 지나도 서버가 다시 시작되지 않았어요 | 서버가 열린 연결이 끝나기를 기다려요 | `for _ in range(SECONDS):`로 10초마다 응답을 끝내요 | 10초쯤 뒤에 다시 시작 |
| `def`로 만들고 화면 40개를 열자 상품 목록이 6초 넘게 응답하지 않았어요 | 화면마다 스레드를 하나씩 계속 차지해요 | `async def`와 `await asyncio.sleep(1)` | 0.015초 |

`yield`로 만든 의존성은 원래 응답을 다 보낸 뒤에 정리돼요. SSE는 응답이 끝나지 않으니 연결도 닫히지 않아요. PostgreSQL은 연결을 기본으로 100개까지만 받아서, 화면 100개를 열었을 때는 15~32개가 연결 오류로 끊겼어요. `scope="function"`을 적으면 응답을 보내기 전에 연결을 닫아요. 주문을 저장할 때도 변경을 확정(커밋)한 뒤에 응답하게 돼서, 저장에 실패했는데 고객이 `201`을 받던 문제도 함께 해결돼요.

10초마다 응답을 끝내면 다시 연결할 때 로그인도 다시 확인해요. 계속 열어 두었을 때는 30분짜리 토큰이 만료돼도 주문을 받을 수 있었지만, 이제는 다음 연결에서 `401`로 거절해요.

### WebSocket으로 대화방 만들기 (22~28쪽)

대화방은 고객 번호마다 하나씩 있어요. 서버는 딕셔너리 `rooms`에 방마다 연결을 모아 두었다가 메시지가 오면 그 방의 모두에게 보내요. 브라우저의 WebSocket에도 헤더를 적을 곳이 없고, 토큰을 주소에 붙이면 서버 로그에 남아요. 그래서 연결한 뒤 첫 메시지로 토큰을 보내요. 관리자가 아닌데 다른 고객의 방에 들어왔으면 서버가 종료 코드 `1008`과 이유를 보내고 닫아요. 방 번호는 1씩 늘어나는 숫자라서, 이 확인을 빠뜨리면 번호만 바꿔 다른 고객의 상담을 볼 수 있어요.

받은 메시지는 `textContent`로 화면에 넣어요. `innerHTML`은 글을 HTML로 해석하기 때문에, 누군가 보낸 코드가 상담원의 브라우저에서 실행될 수 있어요.

### 로그인을 확인하는 위치 (29~30쪽)

SSE의 로그인과 권한은 `Depends`로 연결한 함수에서 확인해요. `yield`가 있는 함수는 상태 코드 `200`을 보낸 뒤에 실행돼서, 그 안에서 `401`을 내도 클라이언트는 `200`을 받아요. WebSocket에서 이유 없이 `403`이 오면 권한보다 주소를 먼저 봐요. 서버는 맞는 WebSocket 주소가 없을 때도 `403`으로 거절하기 때문이에요.

### 장단점 (32, 36쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 1초마다 다시 요청 | 지금 있는 API를 그대로 쓰고, 끊겨도 다음 요청에서 다시 받아요 | 새 주문이 없어도 요청이 쌓여요. 간격을 늘리면 그만큼 늦게 떠요 |
| SSE | HTTP 응답이라 의존성, 상태 코드, `TestClient`의 `get`을 그대로 써요 | 서버에서 화면으로만 보내요. HTTP/1.1에서는 브라우저가 한 사이트에 6개쯤만 연결해서 탭을 여러 개 열면 막혀요 |
| WebSocket | 연결 하나로 양쪽이 아무 때나 보내요 | 토큰 확인, 재연결, 놓친 메시지 다시 받기를 직접 만들어야 해요 |

`rooms`는 서버 한 대의 메모리에만 있어요. 서버를 다시 시작하면 대화방이 비고, 서버를 두 대 실행하면 다른 서버에 연결된 사람에게 메시지가 가지 않아요. 서버끼리 전달하는 방법은 17강에서 만들어요.

### 선택 기준 (32쪽)

1. 몇 분 늦어도 되면 보통 요청을 써요. 예: 상품 목록, 어제 매출. 필요하면 1분마다 다시 요청해요.
2. 서버만 보내면 되면 SSE를 써요. 예: 출고 화면의 새 주문, 배송 위치. 화면이 가끔 보낼 때는 완료 버튼처럼 보통 요청을 따로 보내요.
3. 양쪽이 자주 보내면 WebSocket을 써요. 예: 문의 대화방, 여러 사람이 함께 고치는 문서

## 실습

### 1. 새로고침이 필요한 주문 목록

첫 번째 터미널에서 서버를 실행해요.

```bash
cd ~/shop-api
uv run fastapi dev
```

두 번째 터미널에서 두 사람의 토큰을 받아요. 응답의 `access_token` 값을 복사해서 `=` 뒤에 붙여요. 토큰은 30분 뒤에 만료되니 `401`이 나오면 다시 받아요.

```bash
curl -X POST localhost:8000/token -d "username=boss" -d "password=shop-pass-1"
BOSS=복사한_토큰
curl -X POST localhost:8000/token -d "username=haneul" -d "password=shop-pass-1"
TOKEN=복사한_토큰
```

주문 목록을 요청하고, 주문을 하나 넣은 뒤 목록을 다시 요청해요. 새 주문은 마지막 요청의 응답에만 있어요.

```bash
curl localhost:8000/orders -H "Authorization: Bearer $BOSS"
curl -X POST localhost:8000/orders -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"productId": 1, "qty": 2}'
curl localhost:8000/orders -H "Authorization: Bearer $BOSS"
```

### 2. 1초마다 숫자 보내기

`Ctrl+C`로 서버를 종료하고, [슬라이드 6쪽](https://axroadmap.com/decks/206-fastapi-realtime/fastapi-realtime-slides.html#6)에 있는 코드 13줄을 그대로 적어 `tick.py`를 만들어요. `uv run fastapi dev tick.py`로 실행하고, 두 번째 터미널에서 `curl -N localhost:8000/tick`을 실행해요. 1초마다 한 줄씩 나와요. 확인했으면 서버를 종료하고 `tick.py`를 지운 다음, `uv run fastapi dev`로 쇼핑몰 서버를 다시 실행해요.

### 3. 출고 화면에 새 주문 보내기

화면 파일 두 개를 받아요.

```bash
cd ~/shop-api
curl -O https://axroadmap.com/decks/206-fastapi-realtime/packing.html
curl -O https://axroadmap.com/decks/206-fastapi-realtime/chat.html
```

`db.py`의 `get_conn`을 아래처럼 바꿔요. 데이터베이스에 연결하는 줄을 `connect` 함수로 분리했어요.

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

`main.py`의 `import delivery` 아래에 `import packing`을, `app.include_router(report.router)` 아래에 `app.include_router(packing.router)`를 추가해요.

세 번째 터미널을 열고 관리자로 연결해요. 터미널마다 변수가 따로라서 `BOSS=`를 여기서도 입력해요.

```bash
BOSS=복사한_토큰
curl -N localhost:8000/packing/orders -H "Authorization: Bearer $BOSS"
```

두 번째 터미널에서 주문을 넣으면 길어도 1초쯤 뒤에 세 번째 터미널에 나와요. 브라우저에서도 `localhost:8000/packing`을 열고 `boss`로 로그인해서 확인해요.

### 4. 완료 버튼 연결하기

`models.py` 맨 위의 `from pydantic …` 줄 위에 `from typing import Literal`을 적고 한 줄을 비워요. `Order` 아래에는 모델을 추가해요.

```python
class OrderPatch(BaseModel):
    status: Literal["접수", "완료"]
```

`orders.py`에서 `auth`와 `models`를 가져오는 두 줄을 `from auth import get_admin, get_user`와 `from models import Order, OrderIn, OrderPatch`로 고치고, 맨 아래에 함수를 추가해요.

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

세 번째 터미널에서 `Ctrl+C`로 `curl`을 끝내고, 브라우저의 출고 화면을 새로고침해요. 다시 로그인해서 완료를 누르면 그 주문이 사라져요. 상태 코드 세 가지는 두 번째 터미널에서 확인해요. 주소의 `1`은 내 주문 번호로 바꿔요. 서버 터미널에 200, 422, 403이 차례로 나와요.

```bash
curl -X PATCH localhost:8000/orders/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"status": "완료"}'
curl -X PATCH localhost:8000/orders/1 -H "Authorization: Bearer $BOSS" -H "Content-Type: application/json" -d '{"status": "다 됨"}'
curl -X PATCH localhost:8000/orders/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"status": "완료"}'
```

끊긴 뒤 이어서 받는 것도 확인해요. 주문을 두세 개 넣고, 3번 실습의 `curl -N` 명령 뒤에 `-H "Last-Event-ID: 3"`을 붙여요. 숫자는 방금 넣은 주문 중 첫 번호로 바꿔요. 그다음 번호의 주문부터 나와요.

### 5. 오래 열린 화면의 문제 고치기

화면 20개를 30초 동안 열어 두고, 3초 뒤에 데이터베이스 연결 수를 세요. `idle in transaction`이 20개쯤 나와요.

```bash
for i in {1..20}; do curl -s -N -m 30 -o /dev/null localhost:8000/packing/orders -H "Authorization: Bearer $BOSS" & done
sleep 3
docker exec -it my-pg psql -U postgres -c "SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'shop_demo' GROUP BY state"
```

`auth.py`, `products.py`, `orders.py`의 `Depends(get_conn)`을 모두 `Depends(get_conn, scope="function")`으로 바꿔요. 편집기의 모두 바꾸기를 쓰면 빨라요. 저장한 뒤 서버가 다시 시작되지 않으면 `Ctrl+C`로 종료하고 다시 실행해요. 위의 세 줄을 다시 실행하면 `idle in transaction`이 없거나 한두 개만 나와요.

이번에는 응답을 10초마다 끝내요. `packing.py`의 `router` 줄 아래에 `SECONDS = 10`을 추가하고, `while True:`를 `for _ in range(SECONDS):`로 바꿔요. 출고 화면을 연 채로 아무 파이썬 파일이나 저장해 봐요. 길어도 10초쯤 뒤에 서버가 다시 시작되고, 화면은 자동으로 다시 연결해요.

### 6. 문의 대화방 만들기

받은 메시지를 다시 보내는 작은 예제부터 실행해요. 서버를 종료하고, [슬라이드 23쪽](https://axroadmap.com/decks/206-fastapi-realtime/fastapi-realtime-slides.html#23)에 있는 코드 14줄을 그대로 적어 `echo.py`를 만들어요. `uv run fastapi dev echo.py`로 실행하고, 두 번째 터미널에서 `uv run websockets ws://localhost:8000/echo`로 연결해요. 메시지를 입력하고 Enter를 누르면 응답이 와요. `Ctrl+C`를 누르면 연결이 끝나요. 확인했으면 서버를 종료하고 `echo.py`를 지운 다음, 대화방 `chat.py`를 만들어요.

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

`main.py`의 `import auth` 아래에 `import chat`을, `app.include_router(packing.router)` 아래에 `app.include_router(chat.router)`를 추가하고 `uv run fastapi dev`로 실행해요. 두 번째 터미널은 고객, 세 번째 터미널은 상담원(관리자 계정)이에요. 연결하기 전에 고객은 `echo $TOKEN`, 상담원은 `echo $BOSS`를 실행해서 토큰을 화면에 띄워요. 그다음 고객의 번호를 확인하고, 두 터미널에서 모두 그 번호의 방에 연결해요. 연결되면 위에 보이는 토큰을 복사해 첫 줄에 붙여 넣고 Enter를 눌러요. 다음 줄부터는 보낼 메시지를 입력해요.

```bash
curl localhost:8000/users/me -H "Authorization: Bearer $TOKEN"
uv run websockets ws://localhost:8000/chat/1
```

고객 터미널에서 옆 번호의 방에 연결하면 `1008`과 이유가 나와요. 브라우저에서는 창 두 개로 `localhost:8000/chat`을 열고, 상담원 창에는 고객의 방 번호를 적어요.

### 7. 테스트

```bash
curl -O https://axroadmap.com/decks/206-fastapi-realtime/conftest.py
curl -O https://axroadmap.com/decks/206-fastapi-realtime/test_packing.py
curl -O https://axroadmap.com/decks/206-fastapi-realtime/test_chat.py
uv run pytest
```

`36 passed`가 나오면 끝이에요. 원래 있던 `conftest.py`는 내려받은 파일로 바뀌어요. 달라진 곳은 `monkeypatch`가 있는 줄과 `with TestClient(app)`이에요. `with`로 열어야 대화방 테스트의 두 연결이 같은 이벤트 루프를 써요.

### 변형: 조건을 지우고 테스트하기

`packing.py`에서 `AND status = '접수'`를 지우면 어떤 테스트가 실패할지 먼저 적고 `uv run pytest`를 실행해요. 확인했으면 되돌려요. 하나 더 해 보려면, 대화방에 연결하고 10초 안에 토큰을 보내지 않으면 `1008`로 닫게 만들어요. `async with asyncio.timeout(10):`과 `except TimeoutError:`를 써요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `curl -N localhost:8000/tick` | 응답을 모아 두지 않고 받는 대로 출력하기. `-i`를 붙이면 `content-type`도 보여요 |
| `yield ServerSentEvent(data=order, id="3")` | 값과 번호를 이벤트 하나로 보내기 |
| `Depends(get_conn, scope="function")` | 응답을 보내기 전에 연결 닫기 |
| `await asyncio.to_thread(find_new_orders, 0)` | `await`를 지원하지 않는 함수를 스레드에서 실행하기 |
| `uv run websockets ws://localhost:8000/chat/1` | 터미널에서 대화방에 연결하기 |
| `await socket.close(1008, "내 대화방이 아니에요")` | 이유를 보내고 연결 닫기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 화면이 비어 있고 오류도 없어요 | `response_class=EventSourceResponse`가 빠졌어요 | `curl -i -N`으로 `content-type`이 `text/event-stream`인지 확인해요 |
| 저장한 뒤 서버가 `Waiting for connections to close`에서 멈춰 있어요 | 열린 화면의 연결이 끝나기를 기다려요 | 10초 기다리거나 `Ctrl+C`로 종료하고 다시 실행해요 |
| `FATAL: sorry, too many clients already` | 열린 화면이 데이터베이스 연결을 계속 쓰고 있어요 | `scope="function"`을 빠뜨린 `Depends(get_conn)`을 찾아요 |
| `ImportError: cannot import name 'EventSourceResponse'` 또는 `No module named 'fastapi.sse'` | FastAPI 버전이 0.135보다 낮아요 | `uv add "fastapi[standard]" --upgrade-package fastapi`를 실행해요 |
| 토큰 없이 요청했는데 `200`이 와요 | `yield`가 있는 함수 안에서 확인했어요 | 경로에 `dependencies=[Depends(get_admin)]`을 적어요 |
| `server rejected WebSocket connection: HTTP 403` | 맞는 WebSocket 주소가 없어요 | 주소가 `/chat/번호`인지 확인해요 |
| 대화방 연결이 `1008`로 닫혀요 | 토큰이 만료됐거나 다른 고객의 방이에요 | 함께 온 이유를 읽고, 토큰 문제면 다시 로그인해요 |
| `uv run pytest`가 끝나지 않아요 | 응답이 끝나지 않거나 대화방 연결을 닫지 않았어요 | `Ctrl+C`로 종료하고 `SECONDS`와 `close`를 쓴 줄을 확인해요 |

<details>
<summary>강사용: 자료 다시 만들기</summary>

```bash
docker run --name fastapi-lab-206 -e POSTGRES_PASSWORD=cafe1234 -p 127.0.0.1:55496:5432 -d postgres:18
docker exec fastapi-lab-206 createdb -U postgres shop_demo
docker exec fastapi-lab-206 createdb -U postgres shop_test
API_PORT=8056 PG_PORT=55496 PG_CONTAINER=fastapi-lab-206 NODE_JSDOM=jsdom이_있는_폴더 python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py && python3 tools/verify.py
node ../tools/build_player.js slides fastapi-realtime-slides.html
```

- 완성 코드는 `../131-fastapi-first/tools/shop-api-steps/s206`에 있고, `demo.py`는 같은 폴더의 `s205`에서 시작해요. 버전: uv 0.14.0, Python 3.15.3, FastAPI 0.168.3, PostgreSQL 18.7. 나머지는 `tools/out/res.json`의 `versions`에 있어요. 2026년 12월 28일에 코어 네 개짜리 Linux에서 실행했어요. 실제 포트는 API 8056, PostgreSQL 55496이고, 화면에는 8000, 5432, `my-pg`로 바꿔 적었어요. 시간은 세 번 재서 가운데 값을 썼어요. 세 번의 값은 `res.json`의 `facts.runs`에 있어요. 토큰은 `고객_토큰`, `관리자_토큰`으로 바꿔 적었어요.
- 13쪽과 28쪽의 브라우저 화면은 그림이에요. `tools/screens.mjs`가 `packing.html`과 `chat.html`을 jsdom으로 서버에 연결해 실행하고 글자를 읽었어요. 실제 브라우저에서는 확인하지 못했으니 수업 전에 한 번 열어 보세요. 18쪽의 결과는 커밋할 때 오류를 내는 트리거를 연습용 데이터베이스에 잠깐 만들고 실행한 것이에요.
- 근거: FastAPI의 [Server-Sent Events](https://fastapi.tiangolo.com/tutorial/server-sent-events/), [WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), MDN의 [Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events), [CloseEvent: code](https://developer.mozilla.org/en-US/docs/Web/API/CloseEvent/code)를 2026년 12월 28일에 확인했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 15강 · 동시 처리와 병렬 처리](../205-fastapi-concurrency) · [커리큘럼](../README.md) · [다음: FastAPI 17강 · Redis로 캐시와 요청 제한 →](../207-fastapi-redis)

<!-- /curriculum:nav -->
