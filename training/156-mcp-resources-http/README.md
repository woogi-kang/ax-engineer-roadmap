# 도구 호출과 MCP 4강 · 리소스, 프롬프트, HTTP 서버

> 3강의 카페 서버는 도구만 줬어요. 이번에는 서버가 주는 나머지 두 가지를 더해요. 앱이 골라 모델에게 읽혀 줄 자료(리소스)로 오늘의 메뉴와 주문 내용을, 사람이 메뉴에서 골라 쓸 요청문(프롬프트)으로 리뷰 답글 요청문을 만들어요. 그리고 서버를 stdio 대신 HTTP로 열어, 다른 컴퓨터의 클라이언트도 주소 하나로 붙을 수 있게 해요. 2026-07-28판에는 세션이 없어서, 같은 서버를 두 대 켜도 주문이 이어진다는 것을 직접 확인해요. 3강의 `cafe_server.py`를 이어서 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/156-mcp-resources-http/mcp-resources-http-slides.html) · [PDF 받기](https://axroadmap.com/decks/156-mcp-resources-http/mcp-resources-http-slides.pdf) | [도구 호출과 MCP 3강 · MCP 서버 만들기](../155-mcp-server) | [도구 호출과 MCP 5강 · MCP 클라이언트와 보안](../157-mcp-client-security) |

<!-- /curriculum:top -->

> 출력 칸은 `mcp` 2.4.0으로 실제로 실행한 결과예요. 이 강의는 모델을 부르지 않아요.

## 학습 목표

- `@mcp.resource("menu://today")`로 고정 리소스를, `orders://{order_id}`로 값이 들어가는 리소스 틀을 만들어요.
- `@mcp.prompt()`로 인자를 받는 프롬프트를 만들고, 클라이언트가 받는 메시지 모양을 봐요.
- 도구, 리소스, 프롬프트를 누가 고르는지(모델, 앱, 사람) 다시 정리하고, 같은 정보를 어느 쪽으로 열지 정해요.
- `mcp.run("streamable-http")`로 서버를 HTTP로 열고, 파이썬 클라이언트와 `curl`로 붙어요.
- 세션이 없는 서버에서는 이어지는 상태를 도구 인자(`order_id`)와 저장소에 둔다는 것을 서버 두 대로 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `curl`, 포트 | Docker와 데이터베이스 3강 |
| HTTP 요청과 응답, 헤더, 상태 코드 | FastAPI 2강 |
| `cafe_server.py`, `ToolError`, Pydantic 결과 | 3강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 세 가지를 누가 고르나, 오늘 더할 것과 두 가지 여는 방법 |
| 2 · 리소스 | 5~9 | `menu://today`와 `orders://{order_id}`, 목록 두 개와 읽기, 빈칸이 인자가 되는 주소 틀, 없는 주문의 `MCPError`, 앱이 고른다는 뜻 |
| 3 · 프롬프트 | 10~13 | `review_reply(review, tone)`, `get_prompt`의 user 메시지, 필수 인자 빠짐과 `tone` 채우기, 사람이 고르는 순서 |
| 4 · HTTP로 열기 | 14~17 | `streamable-http`와 시작 기록, `Client(URL)`, `curl`로 POST 한 번, 헤더와 본문이 다를 때 400 |
| 5 · 세션이 없다는 것 | 18~20 | 서버 두 대에서 주문하고 찾기, 주문을 변수에 두면, 이어지는 정보를 둘 곳 |
| 6 · 비교와 오류 | 21~23 | stdio와 HTTP 비교표, 포트 겹침, `/mcp`를 빠뜨린 `Not Found` |
| 7 · 실제 상황 | 24~25 | 사내 문서·공용 요청문·시스템을 셋으로 나눠 열기, `127.0.0.1`과 `0.0.0.0` |
| 정리 | 26~28 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 서버가 주는 것 | 누가 고르나 | 카페 서버에서 | 클라이언트가 쓰는 말 |
| --- | --- | --- | --- |
| 도구 | 모델 | `place_order`, `find_order` | `tools/list`, `tools/call` |
| 리소스 | 앱 | `menu://today`, `orders://A1` | `resources/list`, `resources/read` |
| 프롬프트 | 사람 | `review_reply` | `prompts/list`, `prompts/get` |

- **리소스**는 주소(URI)로 읽는 자료예요. 무엇을 모델에게 보여 줄지는 앱이 정해요. 예를 들어 앱이 주문 화면을 띄울 때 `orders://A1`을 읽어 모델에게 함께 넘겨요. 읽기만 하고 아무것도 바꾸지 않아요.
- **리소스 틀**(resource template)은 `{order_id}`처럼 빈칸이 있는 주소예요. 빈칸 값이 함수 인자로 들어가요.
- **프롬프트**는 미리 써 둔 요청문이에요. 사람이 호스트의 메뉴(예: Claude Code의 `/` 명령)에서 골라 인자만 채워 써요.
- **Streamable HTTP**는 MCP 메시지를 HTTP POST로 주고받는 방식이에요. 서버 하나에 여러 클라이언트가 주소로 붙을 수 있어요. 옛 예제에 나오는 `sse` 방식은 명세가 지원 중단으로 정해서, 새로 만들 때는 쓰지 않아요. stdio는 클라이언트가 서버를 직접 켜고 끄는 방식이라, 내 컴퓨터 안에서만 써요.
- 2026-07-28판은 **세션이 없어요**. 요청 하나하나가 혼자 완결돼서, 어느 서버 컴퓨터가 받아도 같은 답을 해요. 그래서 "아까 고른 메뉴" 같은 이어지는 상태는 서버 메모리가 아니라 도구 인자(`order_id`)와 파일이나 데이터베이스에 둬요.

## 실습

3강에서 쓴 `llm-cafe` 폴더를 이어 써요. [src](./src)에 든 파이썬 파일 세 개를 `llm-cafe` 바로 아래에 넣고, `cafe_server.py`는 3강 것을 덮어써요. 새 [src/cafe_server.py](./src/cafe_server.py)는 3강 서버에 리소스 둘, 프롬프트 하나, HTTP로 여는 줄을 더한 파일이라 3강 코드가 그대로 들어 있어요. 직접 고쳐 둔 곳이 있으면 덮어쓰기 전에 다른 이름으로 남겨요.

아래 출력의 주문 번호는 저장된 주문이 하나도 없을 때 나온 번호예요. 3강에서 넣은 주문이 `orders.json`에 남아 있으면 그다음 번호가 나와요. 똑같이 A1부터 보려면 서버를 켜기 전에 `orders.json`을 지워요.

### 1. 리소스

```python
@mcp.resource("menu://today", mime_type="application/json")
def today_menu() -> str:
    """오늘 파는 메뉴와 가격이에요."""
    return json.dumps(PRICES, ensure_ascii=False)


@mcp.resource("orders://{order_id}", mime_type="application/json")
def order_detail(order_id: str) -> str:
    """주문 하나의 내용이에요."""
    orders = load_orders()
    if order_id not in orders:
        raise ResourceNotFoundError(f"{order_id} 주문이 없어요.")
    return json.dumps(orders[order_id], ensure_ascii=False)
```

- 주소의 앞부분(`menu://`, `orders://`)은 우리가 정한 이름이에요. 웹 주소처럼 보여도 인터넷에 나가지 않아요.
- `mime_type`은 내용의 종류예요. JSON이라고 알려 두면 앱이 읽기 쉬워요.
- 없는 주문은 `ResourceNotFoundError`로 알려요. 도구의 `ToolError`처럼 서버는 멈추지 않아요.

### 2. 프롬프트

```python
@mcp.prompt()
def review_reply(review: str, tone: str = "친절하게") -> str:
    """손님 리뷰에 사장님 답글을 쓰는 요청문이에요."""
    return f"""[역할]
당신은 '우리 카페' 사장님이에요.
...
<review>
{review}
</review>"""
```

- 기본값이 없는 `review`는 꼭 채워야 하는 인자, `tone`은 안 채워도 되는 인자가 돼요.
- 돌려준 글자는 `user` 역할의 메시지 하나가 돼요. 호스트는 이걸 대화에 넣고 모델에게 보내요.
- LLM 4강의 네 칸 프롬프트를 서버에 두면 팀원 모두가 같은 요청문을 메뉴에서 골라 써요.

### 3. HTTP로 열기

`--http`를 붙이면 HTTP로 열려요.

```python
if "--http" in sys.argv:
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
    mcp.run("streamable-http", host="127.0.0.1", port=port)
else:
    mcp.run()
```

터미널 하나에서 서버를 켜 둬요.

```bash
uv run cafe_server.py --http
```

다른 터미널에서 [src/http_client.py](./src/http_client.py)를 실행해요. stdio 때와 달리 `Client`에 주소만 넘겨요.

```python
URL = "http://127.0.0.1:8000/mcp"

async with Client(URL) as client:
    menu = await client.read_resource("menu://today")
    order = await client.call_tool("place_order", {"menu": "라떼", "qty": 2})
    detail = await client.read_resource(f"orders://{order_id}")
    got = await client.get_prompt("review_reply", {"review": "라떼가 고소해요!"})
```

```bash
uv run http_client.py
```

```
맞춘 명세 판: 2026-07-28
== 리소스 ==
- menu://today 오늘 파는 메뉴와 가격이에요.
- orders://{order_id} 주문 하나의 내용이에요.
menu://today → {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}
== 주문하고 주문 리소스 읽기 ==
orders://A1 → {"order_id": "A1", "menu": "라떼", "qty": 2, "total": 9000}
== 프롬프트 ==
- review_reply [('review', True), ('tone', False)]
user →
[역할]
당신은 '우리 카페' 사장님이에요.

[지시]
아래 손님 리뷰에 친절하게 두 문장으로 답글을 써요. 메뉴 가격은 menu://today 자료만 보고 말해요.

[자료]
<review>
라떼가 고소해요!
</review>
```

리소스 틀 `orders://{order_id}`는 목록에서 따로 나와요. 주문한 뒤 받은 `A1`을 빈칸에 넣어 읽었어요. 프롬프트는 `review`가 필수(`True`), `tone`이 선택(`False`)이에요.

### 4. 서버 두 대로 세션 없음 확인하기

서버를 하나 더, 8001번에 켜요. 두 서버는 같은 `orders.json`을 써요.

```bash
uv run cafe_server.py --http --port 8001
```

[src/two_servers.py](./src/two_servers.py)는 8000번에 주문하고 8001번에서 찾아요.

```bash
uv run two_servers.py
```

```
8000번 서버에서 주문: {'order_id': 'A2', 'menu': '레몬 에이드', 'qty': 1, 'total': 5000}
8001번 서버에서 찾기: {'order_id': 'A2', 'menu': '레몬 에이드', 'qty': 1, 'total': 5000}
```

`http_client.py`가 A1을 저장해 둬서 이번 주문은 A2예요. 주문을 받은 서버와 찾은 서버가 달라도 찾았어요. 서버가 "이 손님이 아까 무엇을 했는지"를 기억할 필요가 없었기 때문이에요. 주문 번호는 도구 인자로 오가고, 주문 내용은 파일에 있어요. 실제 서비스에서는 서버를 여러 대 두고 앞에서 나눠 보내는데(Docker와 데이터베이스 3강의 리버스 프록시), 세션이 없으면 어느 서버로 보내도 돼요.

### 5. curl로 한 줄 보내기

파이썬 클라이언트가 보내는 것도 결국 HTTP POST 한 번이에요.

```bash
curl -s -i -X POST http://127.0.0.1:8000/mcp \
  -H "content-type: application/json" \
  -H "accept: application/json, text/event-stream" \
  -H "mcp-protocol-version: 2026-07-28" \
  -H "mcp-method: resources/read" -H "mcp-name: menu://today" \
  -d '{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"uri":"menu://today","_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}'
```

```
HTTP/1.1 200 OK
content-length: 353
content-type: application/json

{"jsonrpc":"2.0","id":1,"result":{"cacheScope":"private","contents":[{"mimeType":"application/json","text":"{\"\uc544\uba54\ub9ac\uce74\ub178\": 4000, \"\ub77c\ub5bc\": 4500, \"\ub808\ubaac \uc5d0\uc774\ub4dc\": 5000}","uri":"menu://today"}],"resultType":"complete","ttlMs":0,"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"cafe","version":""}}}}
```

- 응답 헤더에 세션 번호가 없어요. 옛 판에서는 `mcp-session-id`를 받아 다음 요청마다 붙였어요.
- 한글은 `\uc544…`처럼 바뀌어 보이지만 같은 글자예요. JSON이 한글을 이렇게 적기도 해요.
- `mcp-method`와 `mcp-name` 헤더는 본문의 `method`와 이름을 겉에 한 번 더 적은 거예요. 본문을 열지 않고도 앞단의 서버가 요청을 나눠 보내거나 막을 수 있게 해요.

헤더와 본문이 다르면 거절해요. `mcp-method`만 `tools/call`로 바꿔 보내면 이래요.

```
HTTP/1.1 400 Bad Request
content-length: 119
content-type: application/json

{"jsonrpc":"2.0","id":1,"error":{"code":-32020,"message":"mcp-method header does not match the request body's method"}}
```

다 쓰면 두 터미널에서 `Ctrl+C`로 서버를 꺼요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `@mcp.resource("menu://today")` | 고정 리소스 |
| `@mcp.resource("orders://{order_id}")` | 빈칸이 있는 리소스 틀 |
| `raise ResourceNotFoundError("…")` | 없는 리소스 알리기 |
| `@mcp.prompt()` | 인자를 받는 프롬프트 |
| `mcp.run("streamable-http", host=…, port=…)` | HTTP로 열기(주소 끝은 `/mcp`) |
| `Client("http://127.0.0.1:8000/mcp")` | 주소로 붙기 |
| `read_resource(주소)`, `list_resource_templates()`, `get_prompt(이름, 인자)` | 리소스 읽기, 틀 목록, 프롬프트 받기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `address already in use`가 든 `ERROR` 줄 | 8000번을 다른 프로그램이 쓰고 있어요. 앞에 붙는 번호는 맥이 `[Errno 48]`, 리눅스가 `[Errno 98]`이에요. Windows는 10048번이고 글도 조금 달라요 | 켜 둔 서버를 끄거나 `--port 8002`로 바꿔요 |
| `httpx2.ConnectError: All connection attempts failed` | 서버를 안 켰거나 포트가 달라요 | 서버 터미널이 켜져 있는지, 시작 기록의 포트가 주소와 같은지 봐요 |
| `mcp.shared.exceptions.MCPError: Not Found` | 서버에는 닿았는데 주소 끝 `/mcp`를 빠뜨렸어요 | 주소를 `http://127.0.0.1:8000/mcp`로 써요 |
| `HTTP/1.1 400 Bad Request` | 헤더의 `mcp-method`가 본문의 `method`와 달라요 | 둘을 같게 적거나 SDK `Client`를 써요 |
| 서버를 다시 켰더니 주문이 사라졌어요 | 주문을 서버 메모리(변수)에 뒀어요 | 3강처럼 파일이나 데이터베이스에 둬요 |
| `host="0.0.0.0"`으로 열었더니 같은 와이파이의 누구나 붙어요 | 모든 네트워크에 열었어요 | 연습은 `127.0.0.1`로만 열어요. 밖에 열 때는 5강의 인증이 필요해요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
uv run --with "mcp==2.4.0" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 156-mcp-resources-http
```

슬라이드에만 쓰는 출력(없는 주문 리소스와 프롬프트 필수 인자, `tone`을 채운 지시 줄, HTTP 서버 시작 기록, 같은 포트로 하나 더 켰을 때, `/mcp`를 빠뜨렸을 때, 주문을 변수에 둔 사본 두 대)은 `tools/gen_slides_extra.py`가 임시 폴더에서 `tools/out/156-05.txt`~`156-09.txt`로 받아요. 서버는 127.0.0.1의 8000번과 8001번에 켰다가 끝나면 모두 꺼요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with "mcp==2.4.0" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides mcp-resources-http-slides.html
node ../tools/export.js slides mcp-resources-http-slides.pdf
```

- `gen_responses.py`가 서버 두 대를 켜고 끄며, `curl` 출력에서 날짜와 `server:` 줄은 지워요.
- 출력은 2026-12-21 클라우드 작업 컴퓨터에서 `mcp` 2.4.0(uvicorn 0.58.0)으로 받았어요.
- `sse`(HTTP+SSE)는 [명세의 지원 중단 목록](https://modelcontextprotocol.io/specification/2026-07-28/deprecated)에 있고, 갈아탈 곳은 Streamable HTTP예요(2026-12-23 확인). SDK 2.4.0에는 `mcp.run("sse")`가 아직 남아 있어요.
- 리소스 구독(`subscriptions/listen`), 목록 바뀜 알림, 응답 캐시 힌트(`ttlMs`, `cacheScope`), SSE로 길게 받는 응답, 인증, 배포는 4강에서 다루지 않아요. 인증은 5강에서 그림으로만 다뤄요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 3강 · MCP 서버 만들기](../155-mcp-server) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 5강 · MCP 클라이언트와 보안 →](../157-mcp-client-security)

<!-- /curriculum:nav -->
