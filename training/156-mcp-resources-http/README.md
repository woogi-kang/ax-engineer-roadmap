# 도구 호출과 MCP 4강 · 리소스, 프롬프트, HTTP 서버

> 내 컴퓨터에서만 쓰던 MCP 서버를 주소로 접속하는 서버로 바꿔요. 앱이 골라 읽는 자료(리소스)와 사람이 골라 쓰는 요청문(프롬프트)도 추가해요. 마지막에는 서버를 두 대 켜서, 주문을 받지 않은 서버에서도 그 주문을 찾을 수 있는지 확인해요. 이번에도 모델은 실행하지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/156-mcp-resources-http/mcp-resources-http-slides.html) · [PDF 받기](https://axroadmap.com/decks/156-mcp-resources-http/mcp-resources-http-slides.pdf) | [도구 호출과 MCP 3강 · MCP 서버 만들기](../155-mcp-server) | [도구 호출과 MCP 5강 · MCP 클라이언트와 보안](../157-mcp-client-security) |

<!-- /curriculum:top -->

## 학습 목표

- 주소가 정해진 리소스와, 주문 번호에 따라 주소가 달라지는 리소스를 만들어요.
- 인자를 받아 요청문을 만드는 프롬프트를 등록하고, 클라이언트가 받는 메시지를 확인해요.
- 어떤 기능을 도구, 리소스, 프롬프트 가운데 무엇으로 만들지 정해요.
- 서버를 HTTP로 열고 파이썬 클라이언트와 `curl`로 요청을 보내요.
- 주문을 변수에 둘 때와 파일에 둘 때를 비교하고, 서버가 여러 대일 때 데이터를 어디에 저장할지 정해요.

## 시작하기 전에

| 이어서 쓰는 것 | 배운 곳 |
| --- | --- |
| `shop_server.py`, `ToolError`, `orders.json` | [3강](../155-mcp-server) |
| HTTP 요청과 응답, 헤더, 상태 코드 | [FastAPI 2강](../130-http-rest) |
| `curl`, 포트, 리버스 프록시 | [Docker와 데이터베이스 3강](../31-nginx-basics) |

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 들어가기 | 3~4 | 도구, 리소스, 프롬프트를 고르는 쪽, 오늘 추가할 것 |
| 2 · 리소스 | 5~9 | 상품 목록과 주문 내용을 주소로 읽기, 없는 주문의 오류, 앱이 자료를 붙이는 순서 |
| 3 · 프롬프트 | 10~13 | 리뷰 답글 요청문 만들기, 받은 메시지, 빠뜨린 인자, 사람이 고르는 순서 |
| 4 · HTTP로 열기 | 14~17 | 서버 켜기, 주소로 접속하기, `curl`로 보낸 요청, 헤더가 틀렸을 때 |
| 5 · 서버 두 대로 나누기 | 18~20 | 다른 서버에서 주문 찾기, 변수에 저장했을 때, 데이터를 둘 곳 |
| 6 · 비교와 오류 | 21~23 | stdio와 HTTP 비교, 포트가 겹친 오류, `/mcp`를 빠뜨린 오류 |
| 7 · 업무에 적용하기 | 24~25 | 사내 자료를 세 가지로 나누기, `127.0.0.1`과 `0.0.0.0` |
| 정리 | 26~28 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 상담원마다 따로 저장된 주문 A1 (3~4쪽)

3강에서 만든 주문 서버를 상담팀에서도 쓰고 싶다고 해요. 그런데 stdio 방식의 서버는 쓰는 사람의 컴퓨터에서 실행돼요. 상담원마다 서버 파일을 설치해야 하고, 주문도 각자의 컴퓨터에 있는 `orders.json`에 따로 저장돼요. 두 상담원이 첫 주문을 받으면 둘 다 번호가 A1이라서, 고객이 A1을 취소해 달라고 해도 어느 주문인지 알 수 없어요.

상담원이 쓰는 방법도 저마다 달라요. 화면에 주문을 띄워 놓고 "이 주문 언제 와요?"라고 물어도, 모델이 `find_order`를 호출하지 않으면 주문 내용을 모른 채 답해요. 리뷰 답글을 부탁하는 글도 사람마다 달라서 답글의 길이와 말투가 제각각이에요.

### 배우는 내용 (3~4쪽)

MCP 서버는 도구 말고도 두 가지를 더 제공해요. **리소스**는 주소로 읽는 자료이고, **프롬프트**는 미리 써 둔 요청문이에요. 오늘은 상품 목록과 주문 내용을 리소스로, 리뷰 답글 요청문을 프롬프트로 만들어요. 그리고 서버 한 대를 켜 두고 여러 사람이 주소로 접속하는 **Streamable HTTP** 방식으로 열어요.

```mermaid
flowchart TB
    A["상담원 A의 앱"] -->|"HTTP 요청"| S["shop_server.py<br/>http://127.0.0.1:8000/mcp"]:::hot
    B["상담원 B의 앱"] -->|"HTTP 요청"| S
    S --> T["도구 네 개<br/>3강 그대로"]
    S --> R["리소스 두 개<br/>products://today<br/>orders://A1"]
    S --> P["프롬프트 한 개<br/>review_reply"]
    T --> O[("orders.json")]
    R --> O
```

실습에서는 서버와 클라이언트를 모두 내 컴퓨터에서 실행해요.

### 필요한 이유 (3, 21쪽)

| 하려는 일 | 3강의 서버 | 오늘 만드는 서버 |
| --- | --- | --- |
| 화면에 띄운 주문을 모델에게 알려 주기 | 모델이 `find_order`를 호출해야 알 수 있어요 | 앱이 `orders://A1`을 읽어서 질문과 함께 보내요 |
| 리뷰 답글 쓰기 | 상담원마다 요청문을 새로 써요 | `review_reply`를 골라 리뷰만 넣어요 |
| 여러 상담원이 함께 쓰기 | 컴퓨터마다 설치하고 주문도 따로 저장돼요 | 주소 하나로 접속하고 주문을 한곳에 저장해요 |

세 가지의 차이는 언제 쓸지를 누가 정하는지에 있어요. 도구는 모델이 대화를 읽고 고르고, 리소스는 앱이 고르고, 프롬프트는 사람이 골라요.

### 리소스: 주소로 읽는 자료 (5~9쪽)

`@mcp.resource("products://today")`를 함수 위에 적으면, 클라이언트가 이 주소를 읽을 때 함수가 실행되고 반환한 글이 전달돼요. `products://`나 `orders://`는 우리가 지은 이름이에요. 웹 주소처럼 생겼지만 인터넷에 접속하지 않아요.

주문마다 리소스를 하나씩 등록할 수는 없으니 `orders://{order_id}`처럼 빈자리가 있는 주소를 등록해요. 이런 주소를 **리소스 템플릿**이라고 해요. `orders://A1`을 읽으면 `A1`이 함수의 `order_id` 인자로 들어가요. 템플릿은 빈자리를 채우기 전에는 읽을 수 없어서 목록도 따로 받아요.

없는 주문을 읽으면 도구와 다르게 실패해요. 도구는 `isError`가 `true`인 결과를 보내서 모델이 이유를 읽게 해요. 리소스는 앱이 읽는 자료라서 오류로 답하고, 파이썬 클라이언트에서는 `MCPError` 예외가 나요. 앱에서 `try`로 처리하고 화면에 주문이 없다고 안내해요.

### 프롬프트: 사람이 골라 쓰는 요청문 (10~13쪽)

`@mcp.prompt()`를 붙인 함수는 인자를 받아 요청문을 반환해요. 기본값이 없는 `review`는 꼭 넣어야 하고, 기본값이 있는 `tone`은 넣지 않아도 돼요. 클라이언트가 `get_prompt`로 받은 글은 `user` 메시지가 돼요.

서버는 여기서 모델을 호출하지 않아요. 호스트가 이 메시지를 대화에 넣어 모델에게 보내야 답글이 나와요. Claude Code에서는 `/`를 입력하면 나오는 명령 목록에서 프롬프트를 골라요. 요청문을 고칠 때도 서버 한 곳만 바꾸면 모두가 새 요청문을 써요.

### HTTP로 열기 (14~17쪽)

Streamable HTTP는 MCP 메시지를 HTTP POST로 주고받는 방식이에요. 코드에서는 `mcp.run()`에 `"streamable-http"`와 포트를 넘기고, 클라이언트에는 서버를 켜는 명령 대신 주소를 넘겨요. 주소 끝에는 `/mcp`를 붙여요. 도구, 리소스, 프롬프트를 쓰는 코드는 stdio일 때와 같아요.

요청에는 `mcp-method`와 `mcp-name` 헤더가 들어가요. 본문에 있는 메서드와 이름을 헤더에도 적는 이유는, 서버 앞에서 요청을 나눠 보내는 리버스 프록시가 본문을 열지 않고도 어떤 요청인지 알 수 있게 하려는 거예요. 헤더와 본문이 다르면 서버는 400으로 거절해요. 리버스 프록시는 조회 요청으로 보고 통과시켰는데 서버는 주문을 실행하는 일을 막기 위해서예요. SDK의 `Client`를 쓰면 두 값을 똑같이 적어 줘요.

### 서버가 여러 대일 때 데이터를 둘 곳 (18~20쪽)

접속이 늘면 같은 서버를 여러 대 켜고 요청을 나눠 받아요. 그러면 주문은 8000번 서버가 받고, 그 주문을 찾는 요청은 8001번 서버로 갈 수 있어요. 주문을 어디에 저장했는지에 따라 결과가 달라졌어요.

| 주문을 저장한 곳 | 8000번에서 주문 | 8001번에서 찾기 |
| --- | --- | --- |
| 두 서버가 함께 쓰는 `orders.json` | 볼펜 1개, A2 | A2를 찾았어요 |
| 서버 안의 변수 | 볼펜 1개, A1 | `A1 주문이 없어요.` |

예전 MCP에는 서버가 접속한 클라이언트마다 번호를 주고, 다음 요청에서 그 번호를 보고 앞의 요청과 이어 주는 세션이 있었어요. [2026-07-28판에서는 세션을 없앴고](https://modelcontextprotocol.io/specification/2026-07-28/changelog), 이어서 써야 하는 값은 도구의 인자로 보내게 했어요. 우리 서버에서는 주문 번호가 그 값이에요. 모델이 대화에 나온 `A2`를 `find_order`의 인자로 다시 보내면, 어느 서버가 받아도 저장된 주문을 찾을 수 있어요.

### 실무에서 쓰는 방식 (20, 25쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `orders.json`을 함께 쓰기 | 데이터베이스에 저장하고, 주문 번호도 데이터베이스가 만들기 | 동시에 주문하면 번호가 겹치거나 파일이 깨져요 | 6번 실습에서 주문 20건을 한꺼번에 보내 보세요 |
| 인증 없이 `127.0.0.1`에만 열기 | 사내망에 열고, 로그인한 직원의 요청만 받기 | 주소를 아는 사람은 누구나 주문을 넣을 수 있어요 | 서버를 켠 채로 `http://내 컴퓨터의 IP:8000/mcp`에 접속해서 거절되는지 확인해 보세요 |
| 번호가 맞으면 주문 보여 주기 | 로그인한 사람이 볼 수 있는 주문인지 요청마다 확인하기 | 번호만 바꿔 넣으면 다른 고객의 주문이 보여요 | `orders://A1`부터 `orders://A3`까지 차례로 읽어 보세요 |

- [Streamable HTTP 명세](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)는 내 컴퓨터에서 실행할 때 `127.0.0.1`에만 열고, 모든 접속에 인증을 붙이라고 권해요. 인증의 흐름은 [5강](../157-mcp-client-security)에서 봐요.
- 명세는 서버가 `Origin` 헤더도 검사하게 해요. 브라우저로 연 다른 사이트가 내 컴퓨터의 서버에 몰래 요청을 보내는 공격을 막으려는 거예요. 파이썬 SDK는 `127.0.0.1`로 열면 이 검사를 자동으로 켜고, `0.0.0.0`으로 열면 켜지 않아요. 밖에 열 때는 허용할 주소를 `transport_security`에 직접 적어야 해요.

### 장단점 (21쪽)

| 방식 | 장점 | 단점 |
| --- | --- | --- |
| stdio | 호스트가 켜고 꺼서 관리할 서버가 없고, 밖에서 접속할 수 없어요 | 사용자마다 설치해야 하고, 데이터가 컴퓨터마다 나뉘어요 |
| Streamable HTTP | 한 번 켜 두면 여러 사람이 쓰고, 고칠 때도 한 곳만 바꿔요 | 서버를 계속 켜 두고 인증, 접속 범위, 장애를 관리해야 해요 |

### 선택 기준 (21, 24쪽)

- 내 컴퓨터의 파일을 다루거나 혼자 쓰는 도구는 stdio로 충분해요.
- 팀이 같은 데이터를 쓰거나, 데이터베이스 비밀번호처럼 사용자의 컴퓨터에 두면 안 되는 값이 필요하면 HTTP로 열어요.
- 대화를 읽어야 쓸지 말지 알 수 있는 기능은 도구로 만들어요. 화면을 연 순간 필요한 자료가 정해지면 리소스로, 사람이 버튼이나 명령으로 시작하는 일이면 프롬프트로 만들어요.
- 호스트마다 지원하는 범위가 달라요. 리소스와 프롬프트를 만들기 전에, 팀이 쓰는 앱에서 둘을 골라 쓸 수 있는지 먼저 확인해요.

## 실습

`llm-shop` 폴더를 이어서 써요. [src](./src)의 파이썬 파일 세 개를 `llm-shop` 바로 아래에 넣고, `shop_server.py`는 3강의 파일에 덮어써요. 직접 고친 곳이 있으면 먼저 다른 이름으로 복사해 둬요.

아래 출력은 `mcp` 2.4.0으로 실행한 결과이고, 저장된 주문이 없을 때의 번호예요. A1부터 똑같이 보려면 서버를 켜기 전에 `orders.json`을 지워요.

### 1. 리소스 만들기 (5~8쪽)

```python
@mcp.resource("products://today", mime_type="application/json")
def today_products() -> str:
    """오늘 파는 상품과 가격이에요."""
    return json.dumps(PRICES, ensure_ascii=False)


@mcp.resource("orders://{order_id}", mime_type="application/json")
def order_detail(order_id: str) -> str:
    """주문 하나의 내용이에요."""
    orders = load_orders()
    if order_id not in orders:
        raise ResourceNotFoundError(f"{order_id} 주문이 없어요.")
    return json.dumps(orders[order_id], ensure_ascii=False)
```

`mime_type`에는 내용의 형식을 적어요. 앱은 이 값을 보고 글을 JSON으로 읽을지 정해요. 주소의 `{order_id}`와 함수의 인자 이름은 같아야 해요.

### 2. 프롬프트 만들기 (10~12쪽)

```python
@mcp.prompt()
def review_reply(review: str, tone: str = "친절하게") -> str:
    """고객 리뷰에 관리자 답글을 쓰는 요청문이에요."""
    return f"""[역할]
당신은 '우리 문구' 관리자예요.
...
<review>
{review}
</review>"""
```

역할, 지시, 자료로 나눈 모양은 [LLM API와 프롬프팅 4강](../141-prompt-four-parts)에서 만든 프롬프트와 같아요.

### 3. HTTP로 켜고 접속하기 (14~15쪽)

파일 맨 아래에서는 실행할 때 `--http`를 붙였는지 확인해요.

```python
if "--http" in sys.argv:
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
    mcp.run("streamable-http", host="127.0.0.1", port=port)
else:
    mcp.run()
```

터미널 하나에서 서버를 켜고 그대로 둬요.

```bash
uv run shop_server.py --http
```

두 번째 터미널에서 [http_client.py](./src/http_client.py)를 실행해요.

```bash
uv run http_client.py
```

```
맞춘 명세 판: 2026-07-28
== 리소스 ==
- products://today 오늘 파는 상품과 가격이에요.
- orders://{order_id} 주문 하나의 내용이에요.
products://today → {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}
== 주문하고 주문 리소스 읽기 ==
orders://A1 → {"order_id": "A1", "product": "스프링노트", "qty": 2, "total": 9000}
== 프롬프트 ==
- review_reply [('review', True), ('tone', False)]
user →
[역할]
당신은 '우리 문구' 관리자예요.

[지시]
아래 고객 리뷰에 친절하게 두 문장으로 답글을 써요. 상품 가격은 products://today 자료만 보고 말해요.

[자료]
<review>
스프링노트가 튼튼해요!
</review>
```

`orders://{order_id}`는 템플릿이라 목록을 따로 받았고, 주문한 다음에 받은 `A1`을 넣어서 읽었어요. `review_reply`의 인자에서 `True`는 꼭 넣어야 한다는 뜻이에요.

Claude Code에도 주소로 등록할 수 있어요. 3강에서 등록한 `shop`이 남아 있으면 `claude mcp remove shop`으로 먼저 지워요.

```bash
claude mcp add --transport http shop http://127.0.0.1:8000/mcp
```

### 4. 서버 두 대로 나눠 보내기 (18~19쪽)

세 번째 터미널에서 같은 서버를 8001번 포트로 하나 더 켜요.

```bash
uv run shop_server.py --http --port 8001
```

[two_servers.py](./src/two_servers.py)는 8000번 서버에 주문하고 8001번 서버에서 찾아요.

```bash
uv run two_servers.py
```

```
8000번 서버에서 주문: {'order_id': 'A2', 'product': '볼펜', 'qty': 1, 'total': 5000}
8001번 서버에서 찾기: {'order_id': 'A2', 'product': '볼펜', 'qty': 1, 'total': 5000}
```

앞에서 A1을 저장했으니 이번 주문은 A2예요. 두 서버가 같은 `orders.json`을 읽어서 8001번에서도 A2를 찾았어요. 서버가 서로 다른 컴퓨터에 있으면 파일을 함께 쓸 수 없으니 데이터베이스가 필요해요.

### 5. curl로 직접 보내기 (16~17쪽)

파이썬 클라이언트가 보내는 요청을 `curl`로 똑같이 보내 봐요.

```bash
curl -s -i -X POST http://127.0.0.1:8000/mcp \
  -H "content-type: application/json" \
  -H "accept: application/json, text/event-stream" \
  -H "mcp-protocol-version: 2026-07-28" \
  -H "mcp-method: resources/read" -H "mcp-name: products://today" \
  -d '{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"uri":"products://today","_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}'
```

```
HTTP/1.1 200 OK
content-length: 344
content-type: application/json

{"jsonrpc":"2.0","id":1,"result":{"cacheScope":"private","contents":[{"mimeType":"application/json","text":"{\"\ud615\uad11\ud39c\": 4000, \"\uc2a4\ud504\ub9c1\ub178\ud2b8\": 4500, \"\ubcfc\ud39c\": 5000}","uri":"products://today"}],"resultType":"complete","ttlMs":0,"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"shop","version":""}}}}
```

`\ud615\uad11\ud39c`는 "형광펜"을 유니코드 번호로 적은 거예요. 응답 헤더에는 세션 번호가 없어요. 예전 판에서는 `mcp-session-id`를 받아 다음 요청마다 붙였어요. 출력에서 날짜와 `server` 헤더는 뺐어요.

본문은 그대로 두고 헤더만 `mcp-method: tools/call`, `mcp-name: find_order`로 바꾸면 400이 와요.

```
HTTP/1.1 400 Bad Request
content-length: 119
content-type: application/json

{"jsonrpc":"2.0","id":1,"error":{"code":-32020,"message":"mcp-method header does not match the request body's method"}}
```

### 6. 주문 20건을 동시에 보내기

`orders.json`에 여러 요청이 한꺼번에 저장하면 어떻게 되는지 확인해요. 서버 두 대를 켠 채로 `rush_orders.py`를 만들어요.

```python
import asyncio

from mcp import Client


async def main() -> None:
    async with Client("http://127.0.0.1:8000/mcp") as first, Client("http://127.0.0.1:8001/mcp") as second:
        order = {"product": "볼펜", "qty": 1}
        results = await asyncio.gather(*[c.call_tool("place_order", order) for c in [first, second] * 10])
    for result in results:
        print("오류" if result.is_error else result.structured_content["order_id"])


asyncio.run(main())
```

`uv run rush_orders.py`를 실행하고, 같은 번호가 두 번 나오거나 `오류`가 섞이는지, `orders.json`에 주문이 몇 건 남았는지 확인해 보세요. 한 서버가 파일을 쓰는 사이에 다른 서버가 읽거나 쓰면 주문이 사라지기도 해요. 결과는 실행할 때마다 달라요. 파일이 깨지면 그다음 주문도 모두 실패하니 `orders.json`을 지우고 다시 시작해요. 데이터베이스에서는 [트랜잭션](../43-sql-transaction)과 자동으로 늘어나는 번호로 이 문제를 막아요.

다 했으면 서버를 켠 터미널에서 `Ctrl+C`를 눌러요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `@mcp.resource("products://today")` | 주소가 정해진 리소스 만들기 |
| `@mcp.resource("orders://{order_id}")` | 리소스 템플릿 만들기 |
| `raise ResourceNotFoundError("…")` | 없는 리소스라고 알리기 |
| `@mcp.prompt()` | 인자를 받는 프롬프트 만들기 |
| `mcp.run("streamable-http", host=…, port=…)` | HTTP로 열기 (주소 끝은 `/mcp`) |
| `Client("http://127.0.0.1:8000/mcp")` | 주소로 접속하기 |
| `read_resource(주소)`, `list_resource_templates()` | 리소스 읽기, 템플릿 목록 받기 |
| `get_prompt(이름, 인자)` | 프롬프트로 만든 메시지 받기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `address already in use`가 있는 `ERROR` 줄 | 다른 프로그램이 8000번 포트를 쓰고 있어요. 앞의 번호는 Mac에서 48, 리눅스에서 98이고 Windows에서는 10048이에요 | 켜 둔 서버를 끄거나 `--port 8002`로 바꿔요 |
| `httpx2.ConnectError: All connection attempts failed` | 서버가 꺼져 있거나 포트가 달라요 | 서버의 시작 기록에 나온 포트와 주소를 비교해요 |
| `mcp.shared.exceptions.MCPError: Not Found` | 주소 끝의 `/mcp`를 빠뜨렸어요 | `http://127.0.0.1:8000/mcp`로 고쳐요 |
| `HTTP/1.1 400 Bad Request` | 헤더의 메서드나 이름이 본문과 달라요 | 두 값을 맞추거나 SDK의 `Client`를 써요 |
| 서버를 다시 켰더니 주문이 사라졌어요 | 주문을 서버의 변수에 저장했어요 | 파일이나 데이터베이스에 저장해요 |
| 다른 컴퓨터에서 접속되지 않아요 | `127.0.0.1`로 열면 같은 컴퓨터에서만 접속돼요 | 연습에서는 그대로 둬요. 밖에 열려면 인증부터 붙여요 |

## 강사용

<details>
<summary>출력 다시 받기, 슬라이드 만들기, 근거</summary>

```bash
uv run --with "mcp==2.4.0" tools/gen_responses.py
uv run --with "mcp==2.4.0" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림해요
node ../tools/build_player.js slides mcp-resources-http-slides.html
node ../tools/export.js slides mcp-resources-http-slides.pdf
```

- `gen_responses.py`는 README의 출력을 `tools/out/156-01.txt`~`156-04.txt`에, `gen_slides_extra.py`는 슬라이드에만 쓰는 출력을 `156-05.txt`~`156-09.txt`에 저장해요. 두 스크립트 모두 8000번과 8001번 포트에 서버를 켰다가 꺼요.
- 출력은 2027년 1월 2일에 리눅스 서버에서 `mcp` 2.4.0으로 받았어요. `156-04`와 `156-08`은 2026년 12월 21일의 출력과 같아요. Mac과 Windows에서는 실행해 보지 못했어요.
- 6번 실습은 2027년 1월 3일에 `mcp` 2.3.0으로 확인했어요. 빈 파일로 세 번 실행했더니 번호가 겹치고 오류가 섞였고, 20건 가운데 9건이나 10건만 파일에 남았어요. 파일을 지우지 않고 이어서 실행했을 때는 `orders.json`이 깨져서 JSON으로 읽히지 않은 적도 있어요. `Origin` 검사도 같은 버전에서 403을 확인했고, `0.0.0.0`에서 검사가 꺼지는 것은 SDK의 코드로 확인했어요.
- SDK는 예전 판으로 접속한 클라이언트에는 지금도 `mcp-session-id`를 줘요(2.3.0에서 확인). 서버를 켤 때 나오는 `StreamableHTTP session manager started`도 그 기능의 기록이에요.
- 예전 예제에 나오는 `sse` 방식은 [지원 중단 목록](https://modelcontextprotocol.io/specification/2026-07-28/deprecated)에 있어요. 새로 만들 때는 Streamable HTTP를 써요.
- 근거(2027년 1월 3일에 확인): MCP 명세 2026-07-28판의 [리소스](https://modelcontextprotocol.io/specification/2026-07-28/server/resources), [프롬프트](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts), [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), [바뀐 점](https://modelcontextprotocol.io/specification/2026-07-28/changelog), [Claude Code의 MCP 문서](https://code.claude.com/docs/en/mcp).
- 다루지 않은 것: 리소스가 바뀌었다는 알림, 응답 캐시(`ttlMs`, `cacheScope`), 길게 이어 받는 응답, 인증 만들기, 배포.

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 3강 · MCP 서버 만들기](../155-mcp-server) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 5강 · MCP 클라이언트와 보안 →](../157-mcp-client-security)

<!-- /curriculum:nav -->
