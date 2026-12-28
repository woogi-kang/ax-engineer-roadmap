# 206 실시간으로 주고받기 범위

206 `fastapi-realtime`(실시간으로 주고받기, FastAPI 16강)는 새 주문이 들어와도 주방 화면이 그대로인 장면에서 시작해요. 서버가 새 주문을 먼저 보내고(SSE), 화면을 오래 열어 두면 생기는 일을 재서 고친 뒤, 손님과 매장이 양쪽으로 말하는 대화방(WebSocket)을 만들어요. 15강 끝의 `~/cafe-api`(s205)를 이어 써요.

## 끝나면 할 수 있는 일

- `yield`와 `EventSourceResponse`로 새 주문을 보내고, `Last-Event-ID`로 끊긴 다음부터 이어 받아요.
- 토큰이 필요한 스트림을 화면에서 `fetch`로 읽는 까닭을 말해요.
- 열린 화면이 붙드는 데이터베이스 연결, 서버 다시 켜기, 스레드를 재고 고쳐요.
- 첫 말로 받은 토큰을 확인하고 남의 방은 `1008`로 닫는 대화방을 만들어요.
- 보통 요청, SSE, WebSocket 가운데 하나를 까닭과 함께 골라요.

## 앞에서 배운 것

- `PATCH`(130), `with`와 `yield` 의존성(136), CORS(137), `dependency_overrides`(190), `get_user`와 `get_admin`(191), `async def`, `await`, 스레드 40개(205), JS의 `fetch`와 `textContent`(74, 78. 화면 파일은 나눠 주니 건너뛰어도 돼요).
- 여기서 처음 나오는 것: `EventSourceResponse`, `ServerSentEvent`, `Header`, `Literal`, `FileResponse`, `asyncio.to_thread`, `Depends(scope="function")`, `WebSocket`, `WebSocketDisconnect`, `setdefault`, `set`, `monkeypatch`, `nullcontext`, `websocket_connect`, `curl -N`, `websockets` 명령.

## 다루는 것

- 1초마다 묻기와 서버가 보내기의 차이, `data:`와 `id:`와 빈 줄, `curl`에 `\uc811`로 보이는 한글.
- `EventSource`에는 헤더를 적을 수 없는 것, 온 만큼 읽어 빈 줄에서 자르는 화면 코드(읽기만 해요).
- 로그인 확인이 쓴 연결이 스트림이 끝날 때까지 묶이는 것과 `scope="function"`, 저장에 실패했는데 201이 가던 것.
- 열린 화면 때문에 `fastapi dev`가 다시 켜지지 않는 것, 10초마다 끝내고 다시 잇기, `def` 스트림이 스레드 40개를 모두 쓰는 것.
- 대화방의 `accept`, 첫 말로 토큰 받기, `1008`, 방마다 연결 모으기, `textContent`와 `innerHTML`.
- `yield` 함수 안의 401이 200으로 가는 것, 없는 WebSocket 주소가 403인 것, `response_class`를 빠뜨린 것.

## 다루지 않는 것

- 서버 여러 대에 말 전하기(17강), 말을 표에 저장하기, 접속자 수만 명, 음성과 영상, Socket.IO 같은 도구.
- 새 주문이 생기는 순간 알려 주기(PostgreSQL의 LISTEN, Redis). 여기서는 1초마다 찾아요.
- 화면 만들기. `kitchen.html`과 `chat.html`은 나눠 줘요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/cafe-api-steps/s206`이고 테스트는 36개예요. `kitchen.py`, `chat.py`, 화면 파일 두 개가 늘었고, 모든 `Depends(get_conn)`에 `scope="function"`이 붙었어요. `conftest.py`는 `with TestClient(app)`으로 열어요.

## 근거

- 화면과 숫자는 `206-fastapi-realtime/tools/demo.py`가 2026-12-28에 Linux에서 Python 3.15.3, FastAPI 0.168.3으로 실행한 결과예요. 시간은 세 번 쟀고 전체 값은 `tools/out/res.json`에 있어요.
- 브라우저 화면은 `tools/screens.mjs`가 두 화면 파일을 jsdom으로 서버에 붙여 돌리고 읽은 글자로 그렸어요. 진짜 브라우저, Windows, Mac에서는 실행하지 않았어요.
- [FastAPI Server-Sent Events](https://fastapi.tiangolo.com/tutorial/server-sent-events/), [WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), MDN의 [Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)와 [CloseEvent: code](https://developer.mozilla.org/en-US/docs/Web/API/CloseEvent/code)(2026-12-28 확인).
