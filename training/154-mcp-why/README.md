# 도구 호출과 MCP 2강 · MCP는 왜 생겼나

> 1강의 가격 조회 함수를 MCP 서버로 바꾸고, 파이썬 클라이언트로 연결해서 실행해요. 클라이언트와 서버가 주고받은 JSON 여섯 줄을 요청과 응답으로 짝지어 읽고, 필수 항목을 빼고 요청하면 어떤 오류가 오는지도 봐요. MCP 명세는 2026-07-28 버전을 기준으로 하고, 모델은 호출하지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/154-mcp-why/mcp-why-slides.html) · [PDF 받기](https://axroadmap.com/decks/154-mcp-why/mcp-why-slides.pdf) | [도구 호출과 MCP 1강 · 도구 호출 직접 짜기](../153-tool-calling) | [도구 호출과 MCP 3강 · MCP 서버 만들기](../155-mcp-server) |

<!-- /curriculum:top -->

## 학습 목표

- 앱과 도구를 하나씩 직접 연결할 때와 MCP로 연결할 때 필요한 연결 코드의 수를 비교해요.
- 호스트, 클라이언트, 서버가 하는 일을 구분해요.
- 도구, 리소스, 프롬프트를 각각 누가 골라 쓰는지 설명해요.
- `MCPServer`로 서버를 만들고 `Client`로 도구 목록을 받아 실행해요.
- `server/discover`, `tools/list`, `tools/call`의 요청과 응답을 `id`로 짝지어 읽어요.
- 요청마다 `_meta`에 명세 버전을 넣는 이유를 설명해요.

## 시작하기 전에

- 도구, `tool_calls`, 도구 결과를 대화에 추가하는 방법은 [1강](../153-tool-calling)에서, JSON은 [자바스크립트 7강](../72-js-json)에서 배웠어요.
- `async`와 `await`는 [FastAPI 15강](../205-fastapi-concurrency)에서 배웠어요. 이 강의에서는 MCP 함수를 호출할 때 앞에 `await`를 붙이는 정도만 알면 돼요.
- 1강에서 쓴 `llm-shop` 폴더에 파이썬 MCP SDK를 설치해요. MCP 서버와 클라이언트를 만들 때 쓰는 공식 라이브러리예요. 강의에 나오는 출력은 모두 이 버전으로 실행한 결과예요.

```bash
uv add "mcp==2.4.0"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 앱마다 만든 연결 코드 | 3~5 | 앱 3개와 도구 묶음 3개를 연결하는 코드 9벌과 6벌, MCP가 정하지 않는 것 |
| 2 · 호스트, 클라이언트, 서버 | 6~7 | 세 역할이 하는 일, 서버를 하위 프로그램으로 켜서 통신하는 stdio |
| 3 · 서버가 제공하는 세 가지 | 8~9 | 도구, 리소스, 프롬프트를 누가 고르는지, 서버가 첫 응답에 적는 `capabilities` |
| 4 · 가격 서버 만들기 | 10~12 | `MCPServer`로 서버 만들기, `Client`로 연결하기, 옛 `FastMCP` 예제의 오류 고치기 |
| 5 · 주고받은 메시지 읽기 | 13~18 | `tee`로 저장한 JSON 여섯 줄을 요청과 응답으로 읽기, 서버에서 `print()`를 쓰면 나는 오류 |
| 6 · 요청마다 보내는 정보 | 19~21 | `_meta`의 필수 항목을 뺐을 때의 오류, 옛 버전의 연결 절차와 그 절차를 없앤 이유 |
| 7 · 실무에서 쓰기 | 22~23 | 남이 만든 서버를 연결하기 전에 확인할 것, 사내 주문 시스템을 MCP 서버로 만들기 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 인자 이름을 바꾸자 멈춘 사내 챗봇 (3쪽)

가격 도구의 인자 이름을 `product`에서 `product_name`으로 바꿨더니, 1강에서 만든 챗봇은 잘 됐는데 사내 챗봇은 `TypeError`로 멈췄어요. 함수는 같은 것을 쓰지만, 도구 설명을 모델에게 보내고 요청받은 함수를 실행하는 코드는 사내 챗봇에 따로 만들어 두었기 때문이에요. 그쪽 도구 설명에는 옛 이름이 남아 있어서, 모델이 여전히 `product`에 값을 넣어 요청했어요.

연결할 앱과 도구가 늘면 고칠 곳도 함께 늘어요. 가격 조회를 Claude Code에서도 쓰고 GitHub와 데이터베이스의 도구까지 더하면, 앱 3개와 도구 묶음 3개를 하나씩 이어야 해서 연결 코드가 9벌 필요해요.

### 배우는 내용 (4, 6쪽)

MCP(Model Context Protocol)는 AI 앱이 도구를 가진 프로그램과 메시지를 주고받을 때 따르는 규칙이에요. 요청의 이름과 응답의 형식이 정해져 있어서, 이 규칙을 따르는 앱은 누가 만든 서버든 같은 방법으로 도구를 찾아 실행해요. 규칙을 적은 공식 문서를 명세라고 하고, 명세의 버전은 날짜로 표시해요.

```mermaid
flowchart TB
    subgraph H["호스트 (Claude Code, 챗봇, 내 프로그램)"]
        M["모델"] <--> C1["MCP 클라이언트"]:::hot
        M <--> C2["MCP 클라이언트"]
        M <--> C3["MCP 클라이언트"]
    end
    C1 <-->|"JSON-RPC"| S1["쇼핑몰 MCP 서버<br/>도구, 리소스, 프롬프트"]
    C2 <-->|"JSON-RPC"| S2["GitHub MCP 서버"]
    C3 <-->|"JSON-RPC"| S3["DB MCP 서버"]
```

- **호스트**는 사람이 쓰는 AI 앱이에요. Claude Code나 사내 챗봇, 직접 만든 파이썬 프로그램이 호스트가 돼요.
- **클라이언트**는 호스트 안에서 서버 하나와 메시지를 주고받는 부분이에요. 서버를 세 개 연결하면 클라이언트도 세 개가 생겨요.
- **서버**는 도구나 자료를 제공하는 프로그램이에요. 모델은 서버와 직접 통신하지 않고, 호스트를 거쳐 도구 목록과 결과를 받아요.

그림에서 클라이언트와 서버를 잇는 JSON-RPC가 메시지의 형식이에요. 1강의 가격 조회를 서버로 만든 다음, 이 메시지를 파일에 저장해서 읽어요.

### 필요한 이유 (3~5쪽)

| 상황 | 앱마다 직접 연결하기 | MCP로 연결하기 |
| --- | ---: | ---: |
| 앱 3개, 도구 묶음 3개 | 3 × 3 = 9벌 | 3 + 3 = 6벌 |
| 앱을 1개 더 추가할 때 | 4 × 3 = 12벌 | 4 + 3 = 7벌 |
| 도구의 인자를 바꿀 때 | 앱 3개의 코드를 고쳐요 | 서버 1개를 고쳐요 |

앱에는 MCP로 요청하는 코드를, 도구 쪽에는 MCP로 응답하는 코드를 한 번씩만 만들면 돼요. 다만 MCP에서 정한 것은 메시지를 주고받는 방법까지예요. 도구가 설명대로 동작하는지, 서버를 믿어도 되는지, 실행하기 전에 사람에게 확인할지는 호스트를 만들거나 쓰는 사람이 정해야 해요.

### 서버가 제공하는 세 가지 (8~9쪽)

| 종류 | 누가 고르나요 | 쇼핑몰 서버의 예 |
| --- | --- | --- |
| 도구(tool) | 모델이 질문을 읽고 쓸지 정해요 | `get_price`로 가격 조회하기 |
| 리소스(resource) | 앱이 골라 대화에 넣어요 | 오늘의 상품 목록 `products://today` 읽기 |
| 프롬프트(prompt) | 사람이 앱의 메뉴에서 골라요 | 리뷰 답장을 쓰는 요청문 `review_reply`로 시작하기 |

이번 강의에서는 도구만 만들고, 리소스와 프롬프트는 [4강](../156-mcp-resources-http)에서 만들어요. 클라이언트는 서버의 첫 응답에 있는 `capabilities`를 보고 셋 가운데 무엇을 요청할 수 있는지 알아요. 우리 서버에는 도구 하나만 있지만 SDK가 셋을 모두 적기 때문에, 프롬프트 목록도 요청할 수 있고 빈 목록이 와요.

### 서버와 클라이언트 만들기 (7, 10~12쪽)

함수 위에 `@mcp.tool()`을 적으면 서버가 그 함수를 도구로 등록해요. FastAPI에서 쓴 `@app.get()`과 같은 데코레이터예요. 도구 설명은 1강처럼 함수 이름, 타입 힌트, docstring으로 만들어져요.

클라이언트와 서버는 stdio 방식으로 통신해요. 클라이언트가 서버를 하위 프로그램으로 켠 다음, 서버의 표준 입력에 요청을 한 줄씩 보내고 표준 출력에서 응답을 한 줄씩 읽는 방식이에요. 같은 컴퓨터 안에서 주고받기 때문에 주소와 포트가 필요 없어요. 다른 컴퓨터의 서버에는 HTTP로 연결하고, 이 방식도 4강에서 배워요.

### 주고받은 메시지 읽기 (13~18쪽)

클라이언트가 서버에 연결해서 도구를 한 번 실행하는 동안 JSON이 여섯 줄 오갔어요. 요청 세 개에 응답이 하나씩 왔어요.

| `id` | `method` | 요청하는 내용 | 응답에서 볼 항목 |
| :---: | --- | --- | --- |
| 1 | `server/discover` | 서버가 지원하는 명세 버전과 기능 | `supportedVersions`, `capabilities` |
| 2 | `tools/list` | 도구 목록 | 도구의 이름과 설명, 인자의 종류를 적은 `inputSchema` |
| 3 | `tools/call` | 도구 실행 | 모델이 읽을 글 `content`, 프로그램이 쓸 값 `structuredContent` |

모든 줄은 JSON-RPC 2.0 형식이에요. JSON-RPC는 다른 프로그램의 기능을 실행하려고 그 이름과 값을 JSON으로 보내는 규칙이에요. 요청에 번호 `id`를 붙이고 응답에도 같은 번호를 적어서 둘을 짝지어요. `tools/list`의 응답에는 1강에서 모델에게 보낸 도구 설명과 거의 같은 내용이 들어 있어요. 호스트는 이 목록을 모델에게 보내고, 모델이 도구를 요청하면 `tools/call`로 서버에 실행을 요청해요.

stdio 서버의 표준 출력에는 이 메시지만 써야 해요. 도구 안에서 `print()`를 쓰면 그 글도 표준 출력으로 나가고, 클라이언트가 JSON으로 읽으려다 실패해서 `Failed to parse JSONRPC message from server` 오류가 나요. 확인용 글은 표준 오류(`sys.stderr`)로 출력해요.

### 요청마다 필요한 정보 보내기 (19~21쪽)

세 요청에는 모두 `_meta`가 있어요. 요청이 따르는 명세 버전과 클라이언트의 정보를 적는 곳이에요. SDK의 오류 메시지에 나오는 `envelope`(봉투)는 `_meta`에 적는 이 항목들을 가리켜요.

| `_meta`의 항목 | 뜻 | 빠뜨리면 |
| --- | --- | --- |
| `protocolVersion` | 요청이 따르는 명세 버전 | 서버가 옛 버전의 요청으로 읽고, 연결 절차가 끝나지 않았다는 오류를 보내요 |
| `clientCapabilities` | 클라이언트가 지원하는 기능 | 서버가 필수 항목이 없다는 오류를 보내요 |
| `clientInfo` | 클라이언트의 이름과 버전 | 오류는 나지 않지만, 명세에서 넣으라고 권해요 |

2025-11-25 버전까지는 `initialize`로 먼저 연결하고, 서버는 보통 그 연결의 정보를 세션으로 저장했어요. 그래서 서버 컴퓨터를 여러 대로 늘리면 다음 요청도 세션을 저장한 컴퓨터로 보내야 했어요. [2026-07-28 버전](https://modelcontextprotocol.io/specification/2026-07-28/changelog)에서는 이 절차와 세션을 없애고 필요한 정보를 요청마다 보내기 때문에, 어느 컴퓨터가 요청을 받아도 처리할 수 있어요.

### 실무에서 쓰는 방식 (22쪽)

GitHub나 데이터베이스처럼 널리 쓰는 서비스는 이미 만들어진 서버를 연결하면 돼요. 다만 stdio 서버는 켜는 순간 내 계정의 권한으로 실행되는 프로그램이라서, 연결하기 전에 확인할 것이 있어요.

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 직접 만든 서버 켜기 | 만든 곳과 패키지 이름을 확인하고, 버전을 `==`로 고정해요 | 이름이 비슷한 가짜 패키지를 설치할 수 있어요 | [공식 레지스트리](https://registry.modelcontextprotocol.io/)에서 쓰는 서비스를 찾아, 이름 앞부분에 그 회사의 도메인이나 GitHub 계정이 있는지 보기 |
| 내 계정으로 바로 실행하기 | 컨테이너 안에서 실행하고 필요한 폴더만 연결해요 | 내 계정으로 읽을 수 있는 파일을 서버도 모두 읽을 수 있어요 | [5강](../157-mcp-client-security)에서 서버를 켜는 순간 실행되는 코드 보기 |
| 도구 하나만 연결하기 | 쓰지 않는 서버는 설정에서 빼요 | 쓰지 않는 도구의 설명까지 모델에게 보내서 토큰이 늘어요 | 연결한 서버마다 `list_tools()`로 도구 수 세기 |
| 각자 컴퓨터에서 켜기 | 내 컴퓨터의 파일이 필요 없는 서버는 한 곳에 켜 두고 HTTP로 연결해요 | 서버를 고칠 때마다 팀원이 모두 다시 설치해야 해요 | [4강](../156-mcp-resources-http)에서 HTTP 서버 만들기 |

모두 MCP 문서의 [로컬 서버 보안 안내](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security)에서 권하는 방법이에요. [레지스트리](https://modelcontextprotocol.io/registry/about)는 서버를 올린 사람이 그 계정이나 도메인의 주인인지 확인하지만, 코드가 안전한지는 검사하지 않아요. MCP 공식 저장소의 [예제 서버](https://github.com/modelcontextprotocol/servers)도 학습용이라고 적혀 있으니 서비스에 그대로 쓰지 마세요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 앱 안에 함수로 두기 | 서버를 따로 켜지 않고 앱 하나만 실행하면 돼요 | 다른 앱에서 쓰려면 연결 코드를 다시 만들어야 해요 |
| MCP 서버로 만들기 | Claude Code처럼 소스 코드를 고칠 수 없는 앱에도 연결해요 | 서버를 켜고 버전과 권한을 관리하는 일이 늘어요 |
| 이미 있는 서버 연결하기 | 도구를 만들지 않아도 돼요 | 만든 곳과 코드를 확인해야 하고, 업데이트 뒤에 도구가 바뀔 수 있어요 |

### 선택 기준 (23쪽)

- 도구를 앱 하나에서만 쓰면 1강처럼 함수로 둬요.
- 같은 도구를 앱 두 개 이상에서 쓰거나, Claude Code 같은 앱에 사내 시스템을 연결할 때 MCP 서버로 만들어요.
- 매일 밤 재고를 집계하는 일처럼 모델이 판단할 것이 없으면, MCP를 거치지 않고 코드에서 API를 바로 호출해요.

읽기만 하는 도구 서버를 만들고 호출 횟수와 예산을 제한하는 과정은 [AI 에이전트와 도구 호출](https://axroadmap.com/ax/agents/)에서 이어서 볼 수 있어요.

## 실습

[src](./src)에 있는 파이썬 파일 세 개를 `llm-shop` 바로 아래에 넣고, 명령도 이 폴더에서 실행해요.

### 1. 가격 서버 읽기 (10쪽)

[server.py](./src/server.py)에서는 1강의 `get_price()`를 MCP 서버의 도구로 등록해요.

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("shop")


@mcp.tool()
def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요."""
    ...


if __name__ == "__main__":
    mcp.run()
```

`mcp.run()`에 아무것도 적지 않으면 stdio 방식으로 요청을 기다려요. 그래서 이 파일을 직접 실행하면 아무것도 출력하지 않고 멈춘 것처럼 보이는데, 정상이에요. `Ctrl+D`를 누르면 입력이 닫히고 서버가 꺼져요. Windows에서는 `Ctrl+Z`와 Enter를 차례로 눌러요. `Ctrl+C`는 한 번에 꺼지지 않을 수 있어요.

### 2. 클라이언트로 도구 실행하기 (11쪽)

[client.py](./src/client.py)를 실행하면 서버를 켜서 도구 목록을 받고, `get_price`를 한 번 실행해요.

```python
server = StdioServerParameters(command=sys.executable, args=["server.py"])
async with Client(server) as client:
    listed = await client.list_tools()
    result = await client.call_tool("get_price", {"product": "스프링노트"})
```

`sys.executable`은 지금 실행 중인 파이썬의 경로예요. 이렇게 적으면 서버도 `mcp`를 설치한 같은 가상환경에서 켜져요.

```bash
uv run client.py
```

```
맞춘 명세 버전: 2026-07-28
도구: get_price - 상품 이름을 받아 가격을 알려 줘요.
결과: 스프링노트은(는) 4500원이에요.
```

첫 줄의 "명세 버전"은 클라이언트와 서버가 함께 쓰기로 정한 MCP 명세의 버전이에요. 결과는 1강과 같지만, `client.py`에는 `get_price` 함수가 없어요. 서버에 실행을 요청해서 받은 값이에요.

### 3. 주고받은 메시지 보기 (13~17쪽)

[spy.py](./src/spy.py)를 실행하면 클라이언트와 서버가 주고받은 줄을 `tee` 명령으로 `wire.log`에 저장하고, 끝나면 그 내용을 출력해요. `tee`는 받은 글을 다음 프로그램에 넘기면서 파일에도 저장하는 명령이에요. macOS, 리눅스, Windows의 Git Bash에서 실행해요.

```bash
uv run spy.py
```

```
{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"mcp","version":"0.1.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":1,"result":{"cacheScope":"private","capabilities":{"prompts":{"listChanged":true},"resources":{"listChanged":true,"subscribe":true},"tools":{"listChanged":true}},"resultType":"complete","supportedVersions":["2026-07-28"],"ttlMs":0,"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"shop","version":""}}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"mcp","version":"0.1.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":2,"result":{"cacheScope":"private","resultType":"complete","tools":[{"description":"상품 이름을 받아 가격을 알려 줘요.","inputSchema":{"type":"object","properties":{"product":{"type":"string"}},"required":["product"]},"name":"get_price","outputSchema":{"properties":{"result":{"type":"string"}},"required":["result"],"type":"object"}}],"ttlMs":0,"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"shop","version":""}}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_price","arguments":{"product":"스프링노트"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"mcp","version":"0.1.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"스프링노트은(는) 4500원이에요.","type":"text"}],"isError":false,"resultType":"complete","structuredContent":{"result":"스프링노트은(는) 4500원이에요."},"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"shop","version":""}}}}
```

`id`가 같은 줄끼리 짝을 지어 보세요. 1번은 서버에 연결할 때, 2번은 `list_tools()`를 호출할 때, 3번은 `call_tool()`을 호출할 때 보낸 요청이에요. 마지막 줄의 `content`와 `structuredContent`에는 같은 결과가 들어 있어요.

### 4. 요청을 직접 보내기 (19~20쪽)

SDK의 `Client`를 쓰지 않고 요청 한 줄을 직접 써서 보내요. 먼저 `_meta`에서 `clientCapabilities`를 빼 봐요.

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"product":"스프링노트"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28"}}}' | uv run server.py
```

```
{"jsonrpc":"2.0","id":1,"error":{"code":-32602,"message":"params._meta is missing the required envelope key(s): io.modelcontextprotocol/clientCapabilities"}}
```

오류에 나온 항목을 넣어 다시 보내요. `echo`로 보내면 한 줄을 보내자마자 입력이 닫혀서, 서버가 도구 결과를 보내기 전에 꺼질 수 있어요. 그래서 이 요청은 켜 둔 서버에 붙여 넣어요. `uv run server.py`를 실행한 다음 아래 줄을 붙여 넣고 Enter를 눌러요.

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"product":"스프링노트"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}
```

`result`의 `content`에 "스프링노트은(는) 4500원이에요."가 들어 있으면 성공이에요. 서버를 끄고, 이번에는 `_meta`를 모두 빼서 보내요.

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | uv run server.py
```

```
{"jsonrpc":"2.0","id":1,"error":{"code":-32602,"message":"Received request before initialization was complete","data":""}}
```

명세 버전이 없으니 서버가 옛 버전의 요청으로 읽고, `initialize`로 연결하기 전에 요청이 왔다고 응답했어요. SDK 2.4.0은 두 방식을 모두 지원해요. `Client`는 `server/discover`를 먼저 보내고, 서버가 새 방식을 지원하지 않으면 옛 방식으로 연결해요.

### 5. 변형: 운영 시간 도구 추가하기

1강의 `HOURS`와 `get_hours()`를 `server.py`에 옮기고 도구로 등록해 보세요. `client.py`는 고치지 않고 다시 실행해요. `도구:`로 시작하는 줄이 두 개 나오면 성공이에요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `MCPServer("이름")` | MCP 서버 만들기 |
| `@mcp.tool()` | 바로 아래 함수를 도구로 등록하기 |
| `mcp.run()` | stdio 방식으로 요청 기다리기 |
| `Client(StdioServerParameters(command, args))` | 서버를 하위 프로그램으로 켜고 연결하기 |
| `await client.list_tools()` | 도구 목록 받기 |
| `await client.call_tool(이름, 인자)` | 서버에 도구 실행 요청하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'mcp.server.fastmcp'` | SDK 1.x용 예제예요. 2.x에서는 `FastMCP`의 이름이 `MCPServer`로 바뀌었어요 | `from mcp.server.mcpserver import MCPServer`로 고쳐요 |
| `uv run server.py`가 멈춘 것처럼 보여요 | 표준 입력으로 요청이 오기를 기다리고 있어요 | `Ctrl+D`(Windows는 `Ctrl+Z`와 Enter)로 끄고 `client.py`를 실행해요 |
| 올바른 요청을 `echo`로 보냈는데 응답이 없어요 | 응답을 보내기 전에 입력이 닫혀서 서버가 꺼졌어요 | 서버를 켜 둔 채로 요청을 붙여 넣어요 |
| `params._meta is missing the required envelope key(s)` | `_meta`에 필수 항목이 없어요 | 오류에 적힌 항목을 넣거나 SDK의 `Client`를 써요 |
| `Received request before initialization was complete` | `_meta`에 명세 버전이 없어요 | `protocolVersion`을 넣거나 SDK의 `Client`를 써요 |
| `Failed to parse JSONRPC message from server` | 서버의 도구에서 `print()`를 썼어요 | `import sys`를 적고 `print(..., file=sys.stderr)`로 바꿔요 |

## 강사용

<details>
<summary>출력 다시 받기, 파일 구조, 버전</summary>

```bash
uv run --with "mcp==2.4.0" tools/gen_responses.py
uv run --with "mcp==2.4.0" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides mcp-why-slides.html
node ../tools/export.js slides mcp-why-slides.pdf
```

- `gen_responses.py`는 README의 출력(`154-01`~`154-04`), `gen_slides_extra.py`는 슬라이드에만 쓰는 출력(`154-05`~`154-08`)을 저장해요. 고친 서버는 임시 폴더의 사본이라 `src/`는 바뀌지 않아요. 슬라이드 원본은 `tools/gen.py`, 함께 쓰는 그리기 도구는 `../tools/llmdeck.py`예요.
- 출력은 2027년 1월 2일에 리눅스 서버(GitHub Actions)에서 Python 3.13과 `mcp` 2.4.0으로 실행해 받았어요. `clientInfo`의 `"name":"mcp","version":"0.1.0"`은 SDK의 기본값이에요.
- 2026-07-28 버전에서 지원을 중단할 예정인 Roots, Sampling, Logging은 다루지 않아요. `listChanged`, `ttlMs`, `cacheScope`는 이름만 나와요.
- 확인한 문서(2027년 1월 3일): MCP의 [변경 사항](https://modelcontextprotocol.io/specification/2026-07-28/changelog), [도구](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [로컬 서버 보안](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security), [레지스트리](https://modelcontextprotocol.io/registry/about).

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 1강 · 도구 호출 직접 짜기](../153-tool-calling) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 3강 · MCP 서버 만들기 →](../155-mcp-server)

<!-- /curriculum:nav -->
