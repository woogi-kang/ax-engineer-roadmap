# 206 실시간으로 주고받기 범위

206 `fastapi-realtime`(실시간으로 주고받기, FastAPI 16강)는 새로고침해야 새 주문이 보이는 출고 화면에서 시작해요. 서버가 새 주문을 먼저 보내게 하고(SSE), 화면을 오래 열어 두면 생기는 문제를 재서 고친 뒤, 고객과 고객센터 상담원(관리자 계정)의 문의 대화방(WebSocket)을 만들어요. 15강 끝의 `~/shop-api`(s205)를 이어서 써요.

## 끝나면 할 수 있는 일

- `yield`와 `EventSourceResponse`로 새 주문을 보내고, `Last-Event-ID`로 끊긴 뒤의 주문부터 받아요.
- 토큰이 필요한 SSE 응답을 화면에서 `fetch`로 읽는 이유를 설명해요.
- 열린 화면이 데이터베이스 연결, 서버 재시작, 스레드에 주는 영향을 재고 고쳐요.
- 첫 메시지로 받은 토큰을 확인하고, 다른 고객의 방이면 `1008`로 닫는 대화방을 만들어요.
- 보통 요청, SSE, WebSocket 가운데 하나를 이유와 함께 골라요.

## 앞에서 배운 것

- `PATCH`(130), `with`와 `yield` 의존성(136), CORS(137), `dependency_overrides`(190), `get_user`와 `get_admin`(191), `async def`, `await`, 스레드 40개(205), JS의 `fetch`와 `textContent`(74, 78. 화면 파일은 나눠 주니 건너뛰어도 돼요).
- 여기서 처음 나오는 것: `EventSourceResponse`, `ServerSentEvent`, `Header`, `Literal`, `FileResponse`, `asyncio.to_thread`, `Depends(scope="function")`, `WebSocket`, `WebSocketDisconnect`, `setdefault`, `set`, `monkeypatch`, `nullcontext`, `websocket_connect`, `curl -N`, `websockets` 명령.

## 다루는 것

- 1초마다 다시 요청하기와 서버가 먼저 보내기의 차이, `data:`와 `id:`와 빈 줄, `curl`에 `\uc811`로 보이는 한글.
- `EventSource`에는 헤더를 적을 수 없는 것, 온 만큼 읽어 빈 줄에서 나누는 화면 코드(읽기만 해요).
- 로그인 확인에 쓴 연결이 응답이 끝날 때까지 묶이는 문제와 `scope="function"`, 저장에 실패했는데 201을 보내던 문제.
- 열린 화면 때문에 `fastapi dev`가 다시 시작되지 않는 문제, 10초마다 응답을 끝내고 다시 연결하기, `def`로 만들면 스레드 40개를 모두 쓰는 문제.
- 대화방의 `accept`, 첫 메시지로 토큰 받기, `1008`, 방마다 연결 모으기, `textContent`와 `innerHTML`.
- `yield`가 있는 함수 안의 401이 200으로 응답되는 문제, 없는 WebSocket 주소의 403, `response_class`를 빠뜨렸을 때의 응답.

## 다루지 않는 것

- 서버 여러 대에 메시지 전달하기(17강), 메시지를 테이블에 저장하기, 접속자 수만 명, 음성과 영상, Socket.IO 같은 도구.
- 새 주문이 저장되는 순간 알리기(PostgreSQL의 LISTEN, Redis). 여기서는 1초마다 찾아요.
- 화면 만들기. `packing.html`과 `chat.html`은 나눠 줘요.

## 다음 강의로 넘기는 모양

끝 코드는 `131-fastapi-first/tools/shop-api-steps/s206`이고 테스트는 36개예요. `packing.py`, `chat.py`, 화면 파일 두 개가 늘었고, 모든 `Depends(get_conn)`에 `scope="function"`이 붙었어요. `conftest.py`는 `with TestClient(app)`으로 열어요.

## 근거

- 화면과 숫자는 `206-fastapi-realtime/tools/demo.py`가 2026-12-28에 Linux에서 Python 3.15.3, FastAPI 0.168.3으로 실행한 결과예요. 시간은 세 번 쟀고 전체 값은 `tools/out/res.json`에 있어요.
- 브라우저 화면은 `tools/screens.mjs`가 두 화면 파일을 jsdom으로 서버에 연결해 실행하고 읽은 글자로 그렸어요. 실제 브라우저, Windows, Mac에서는 실행하지 않았어요.
- [FastAPI Server-Sent Events](https://fastapi.tiangolo.com/tutorial/server-sent-events/), [WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), MDN의 [Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)와 [CloseEvent: code](https://developer.mozilla.org/en-US/docs/Web/API/CloseEvent/code)(2026-12-28 확인).
