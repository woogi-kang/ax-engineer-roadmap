# 도구 호출과 MCP 2강 · MCP는 왜 생겼나

> 1강에서 가격 도구를 만들었지만, 그 도구는 내 파이썬 루프 안에서만 쓸 수 있어요. Claude Code에서도, 회사 챗봇에서도, 친구가 만든 앱에서도 쓰려면 앱마다 연결 코드를 또 짜야 해요. MCP(Model Context Protocol)는 "도구를 가진 쪽(서버)"과 "모델을 쓰는 쪽(클라이언트)"이 주고받는 말을 하나로 정한 약속이에요. 이 강의에서는 1강의 가격 도구를 열 줄짜리 MCP 서버로 바꾸고, 클라이언트와 서버 사이를 실제로 오가는 JSON 메시지를 한 줄씩 들여다봐요. 명세는 지금 판인 2026-07-28을 따라요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/154-mcp-why/mcp-why-slides.html) · [PDF 받기](https://axroadmap.com/decks/154-mcp-why/mcp-why-slides.pdf) | [도구 호출과 MCP 1강 · 도구 호출 직접 짜기](../153-tool-calling) | [도구 호출과 MCP 3강 · MCP 서버 만들기](../155-mcp-server) |

<!-- /curriculum:top -->

> 출력 칸은 파이썬 MCP SDK `mcp` 2.4.0으로 실제로 실행한 결과예요. 이 강의는 모델을 부르지 않아요.

## 학습 목표

- 앱 N개와 도구 M개를 이으면 연결 코드가 N×M개가 되는 문제를 설명하고, MCP가 이를 N+M으로 줄이는 방법을 그려요.
- 호스트, 클라이언트, 서버가 각각 무엇인지 말해요.
- 서버가 주는 세 가지(도구, 리소스, 프롬프트)를 누가 고르는지(모델, 앱, 사람)로 나눠요.
- MCP 메시지가 JSON-RPC 한 줄이라는 것을 보고, `server/discover`, `tools/list`, `tools/call`을 읽어요.
- 2026-07-28판에서 바뀐 점(연결 절차와 세션이 없어짐, 요청마다 판 번호를 붙임)을 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| JSON | 자바스크립트 7강 |
| 도구, `tool_calls`, 도구 결과 돌려주기 | 1강 |

```bash
uv add "mcp==2.4.0"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 앱마다 다시 짜는 연결 코드(3×3), 약속 하나로 3+3, MCP가 맞춰 주는 것과 아닌 것 |
| 2 · 세 역할 | 6~7 | 호스트, 클라이언트, 서버, stdio로 서버를 하위 프로그램으로 켜기 |
| 3 · 서버가 주는 세 가지 | 8~9 | 도구(모델), 리소스(앱), 프롬프트(사람), `server/discover`의 `capabilities` |
| 4 · 열 줄짜리 서버 | 10~12 | `MCPServer`와 `@mcp.tool()`, `Client`로 목록 받고 부르기, 1.x `FastMCP` 오류 |
| 5 · 오가는 말 보기 | 13~18 | `tee`로 엿보기, JSON-RPC 여섯 줄, `server/discover`, `tools/list`, `tools/call`, 서버의 `print()` |
| 6 · 2026-07-28판 | 19~21 | 봉투 열쇠가 빠진 요청, `_meta` 없는 옛 요청과 `initialize`, 세션이 없어진 까닭 |
| 7 · 실제 상황 | 22~23 | 쓰는 서비스마다 서버 붙이기, 회사 주문 시스템을 MCP로 열기 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph H["호스트 (Claude Code, 챗봇 앱, 내 파이썬 프로그램)"]
        M["모델"] <--> C1["MCP 클라이언트"]:::hot
        M <--> C2["MCP 클라이언트"]
        M <--> C3["MCP 클라이언트"]
    end
    C1 <-->|"JSON-RPC"| S1["카페 MCP 서버<br/>도구, 리소스, 프롬프트"]
    C2 <-->|"JSON-RPC"| S2["GitHub MCP 서버"]
    C3 <-->|"JSON-RPC"| S3["DB MCP 서버"]
```

JSON-RPC는 stdio나 HTTP로 오가요.

- **호스트**는 사람이 쓰는 앱이에요. Claude Code, 챗봇 화면, 내가 짠 파이썬 프로그램이 호스트가 될 수 있어요.
- **클라이언트**는 호스트 안에서 서버 하나와 말을 주고받는 부분이에요. 서버가 셋이면 클라이언트도 셋이에요.
- **서버**는 도구나 자료를 가진 쪽이에요. 한 번 만들면 MCP를 아는 모든 호스트가 같은 서버를 써요. 앱 N개와 서버 M개가 각자 MCP만 맞추면 되니 연결은 N+M번이면 돼요.
- 서버가 주는 세 가지는 누가 고르는지가 달라요. **도구**는 모델이 부를지 정하고, **리소스**(읽을 자료)는 앱이 골라 넣고, **프롬프트**(미리 만든 요청문)는 사람이 메뉴에서 골라요. 리소스와 프롬프트는 4강에서 만들어요.
- 2026-07-28판부터는 처음에 연결을 맺는 절차(`initialize`)와 세션이 없어요. 요청마다 판 번호와 클라이언트 정보를 `_meta`에 붙여 보내서, 어느 서버 컴퓨터가 받아도 혼자 처리할 수 있어요. 서버를 여러 대로 늘리기 쉬워졌어요.

### 더 깊이 보기

[AI 에이전트와 도구 호출](https://axroadmap.com/ax/agents/) 글에서는 읽기만 하는 도구 서버를 만들고, 도구를 부르는 횟수와 예산을 제한해요.

## 실습

1강에서 쓴 `llm-cafe` 폴더를 이어 써요. [src](./src)에 든 파이썬 파일 세 개를 `llm-cafe` 바로 아래에 넣고, 명령도 그 폴더에서 쳐요.

### 1. 열 줄짜리 MCP 서버

[src/server.py](./src/server.py)는 1강의 `get_price()`를 MCP 서버의 도구로 열어요.

```python
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("cafe")


@mcp.tool()
def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요."""
    ...


if __name__ == "__main__":
    mcp.run()
```

- 함수 위의 `@mcp.tool()`처럼 `@`로 시작하는 줄을 데코레이터라고 해요. 지금은 "이 함수를 서버에 도구로 등록한다"는 표시로 읽으면 돼요. 1강처럼 함수 이름, 타입 힌트, docstring이 도구 설명이 돼요.
- `mcp.run()`은 아무것도 안 적으면 **stdio** 방식으로 열려요. 표준 입력으로 한 줄씩 받고, 표준 출력으로 한 줄씩 답해요. 서버를 직접 켜면 입력을 기다리며 멈춰 있어요. 끌 때는 `Ctrl+D`로 입력을 닫아요. Windows는 `Ctrl+Z`를 누르고 Enter예요. 입력을 기다리는 중이라 `Ctrl+C`는 한 번으로 안 꺼질 수 있어요.

### 2. 파이썬 클라이언트로 불러 보기

[src/client.py](./src/client.py)는 서버를 하위 프로그램으로 켜고 도구 목록을 받은 뒤 도구를 불러요.

```python
server = StdioServerParameters(command=sys.executable, args=["server.py"])
async with Client(server) as client:
    listed = await client.list_tools()
    result = await client.call_tool("get_price", {"menu": "라떼"})
```

- `sys.executable`은 지금 이 파이썬의 경로예요. 같은 가상환경의 파이썬으로 서버를 켜요.
- 서버를 켜면 그 파일의 코드가 내 권한으로 실행돼요. 도구 목록만 보려고 켤 때도 똑같아요. 남이 만든 서버는 출처와 코드를 먼저 보고 켜요. 순서는 5강에서 직접 해 봐요.
- `async`와 `await`는 기다리는 동안 다른 일을 할 수 있게 하는 문법이에요. 지금은 "MCP 함수 앞에는 `await`를 붙이고, `async def` 안에서 쓴다"까지만 알면 돼요.

```bash
uv run client.py
```

```
맞춘 명세 판: 2026-07-28
도구: get_price - 메뉴 이름을 받아 가격을 알려 줘요.
결과: 라떼은(는) 4500원이에요.
```

### 3. 오가는 말 보기

[src/spy.py](./src/spy.py)는 서버를 `tee`로 감싸 클라이언트와 서버 사이를 오간 줄을 `wire.log`에 남기고 찍어요. macOS와 리눅스, Windows는 Git Bash에서 돌아가요.

```bash
uv run spy.py
```

```
{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"mcp","version":"0.1.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":1,"result":{"cacheScope":"private","capabilities":{"prompts":{"listChanged":true},"resources":{"listChanged":true,"subscribe":true},"tools":{"listChanged":true}},"resultType":"complete","supportedVersions":["2026-07-28"],"ttlMs":0,"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"cafe","version":""}}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"mcp","version":"0.1.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":2,"result":{"cacheScope":"private","resultType":"complete","tools":[{"description":"메뉴 이름을 받아 가격을 알려 줘요.","inputSchema":{"type":"object","properties":{"menu":{"type":"string"}},"required":["menu"]},"name":"get_price","outputSchema":{"properties":{"result":{"type":"string"}},"required":["result"],"type":"object"}}],"ttlMs":0,"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"cafe","version":""}}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_price","arguments":{"menu":"라떼"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"mcp","version":"0.1.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":3,"result":{"content":[{"text":"라떼은(는) 4500원이에요.","type":"text"}],"isError":false,"resultType":"complete","structuredContent":{"result":"라떼은(는) 4500원이에요."},"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"cafe","version":""}}}}
```

여섯 줄이 요청과 답 세 쌍이에요. 순서는 `spy.py`가 부른 순서예요. `Client`가 서버에 붙으며 첫 쌍을, `list_tools()`가 둘째 쌍을, `call_tool()`이 셋째 쌍을 만들었어요.

| 순서 | `method` | 하는 일 |
| :---: | --- | --- |
| 1 | `server/discover` | 서버가 어떤 판을 지원하고 무엇(도구, 리소스, 프롬프트)을 주는지 물어요 |
| 2 | `tools/list` | 도구 목록과 각 도구의 `inputSchema`(인자 모양)를 받아요 |
| 3 | `tools/call` | 도구 이름과 인자를 보내고 결과(`content`, `structuredContent`)를 받아요 |

- 모든 줄이 `"jsonrpc":"2.0"`으로 시작하는 JSON-RPC 메시지예요. 요청과 답은 같은 `id`로 짝을 지어요.
- 요청마다 `_meta`에 판 번호(`protocolVersion`), 클라이언트 이름(`clientInfo`), 클라이언트가 할 수 있는 일(`clientCapabilities`)이 붙어 있어요. 이게 2026-07-28판의 "봉투"예요.
- 1강에서 모델에게 보낸 도구 설명(`name`, `description`, 인자 스키마)이 `tools/list`의 답에 거의 그대로 들어 있어요. 클라이언트는 이걸 받아 모델에게 넘겨요.

### 4. 봉투 없이 말 걸기

서버에 직접 한 줄을 넣어 봐요. `clientCapabilities`를 빼고 보내면 이렇게 답해요.

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"menu":"라떼"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28"}}}' | uv run server.py
```

```
{"jsonrpc":"2.0","id":1,"error":{"code":-32602,"message":"params._meta is missing the required envelope key(s): io.modelcontextprotocol/clientCapabilities"}}
```

판 번호와 `clientCapabilities`는 꼭 있어야 해요. `clientInfo`는 없어도 받아 주지만, 누가 보냈는지 알 수 있게 명세가 넣기를 권해요.

이번에는 빠진 열쇠를 채워서 보내 봐요. 맞는 요청은 `echo`로 보내지 않고 켜 둔 서버에 붙여 넣어요. `echo`는 한 줄을 보내자마자 입력을 닫고, stdio 서버는 입력이 닫히면 꺼져요. 그래서 도구 결과를 쓰기 전에 꺼져 아무것도 안 찍힐 수 있어요.

```bash
uv run server.py
```

멈춰 있는 화면에 이 줄을 붙여 넣고 Enter를 눌러요.

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"menu":"라떼"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}
```

```
{"jsonrpc":"2.0","id":1,"result":{"content":[{"text":"라떼은(는) 4500원이에요.","type":"text"}],"isError":false,"resultType":"complete","structuredContent":{"result":"라떼은(는) 4500원이에요."},"_meta":{"io.modelcontextprotocol/serverInfo":{"name":"cafe","version":""}}}}
```

`id`가 같은 답이 왔어요. `Ctrl+D`를 누르면(Windows는 `Ctrl+Z`와 Enter) 입력이 닫히고 서버가 꺼져요.

`_meta`를 통째로 빼면 서버는 옛 방식(2025-11-25까지)의 요청으로 읽고, 연결 절차를 먼저 하라고 해요.

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | uv run server.py
```

```
{"jsonrpc":"2.0","id":1,"error":{"code":-32602,"message":"Received request before initialization was complete","data":""}}
```

옛 판에서는 `initialize`로 연결을 맺어야 다른 요청을 받았어요. SDK 2.4.0은 두 방식을 모두 알아들어서, 옛 클라이언트도 그 절차를 거치면 이 서버를 쓸 수 있어요. 우리가 쓰는 `Client`는 먼저 `server/discover`로 새 방식을 물어보고, 서버가 모르면 옛 방식으로 바꿔요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `MCPServer("이름")` | MCP 서버 만들기 |
| `@mcp.tool()` | 함수를 도구로 등록 |
| `mcp.run()` | stdio로 서버 열기 |
| `Client(StdioServerParameters(command, args))` | 서버를 하위 프로그램으로 켜고 붙기 |
| `await client.list_tools()`, `await client.call_tool(이름, 인자)` | 도구 목록 받기, 도구 부르기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'mcp.server.fastmcp'` | 인터넷의 옛 예제(SDK 1.x)를 따라 했어요. 2.x에서 `FastMCP`가 `MCPServer`로 바뀌었어요 | `from mcp.server.mcpserver import MCPServer` |
| `uv run server.py`가 아무것도 안 하고 멈춰 있어요 | stdio 서버는 입력을 기다려요 | 정상이에요. 클라이언트가 켜고 끄는 서버예요. 직접 켰으면 `Ctrl+D`(Windows는 `Ctrl+Z`와 Enter)로 꺼요 |
| 맞는 요청을 `echo`로 보냈는데 아무 답도 없어요 | 답을 쓰기 전에 입력이 닫혀 서버가 꺼졌어요 | 서버를 켜 둔 채로 그 줄을 붙여 넣어요 |
| `{"jsonrpc":"2.0","id":1,"error":{"code":-32602,"message":"params._meta is missing the required envelope key(s): io.modelcontextprotocol/clientCapabilities"}}` | 2026-07-28판 요청에 봉투 값이 빠졌어요 | 직접 보내지 말고 SDK의 `Client`를 써요 |
| 서버에서 `print()`를 했더니 클라이언트가 깨져요 | stdio 서버의 표준 출력은 JSON-RPC만 오가는 길이에요 | `server.py` 맨 위에 `import sys`를 적고, 찍을 것은 `print(..., file=sys.stderr)`로 보내요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
uv run --with "mcp==2.4.0" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 154-mcp-why
```

슬라이드에만 쓰는 출력(옛 방식 `initialize` 뒤의 답, 서버에서 `print()`를 했을 때와 `stderr`로 보냈을 때, 1.x `FastMCP` 불러오기 오류)은 `tools/gen_slides_extra.py`가 `tools/out/154-05.txt`~`154-08.txt`로 받아요. 고친 서버는 임시 폴더의 사본이라 `src/`는 그대로예요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with "mcp==2.4.0" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides mcp-why-slides.html
node ../tools/export.js slides mcp-why-slides.pdf
```

- 출력은 2026-12-21 클라우드 작업 컴퓨터에서 `mcp` 2.4.0(지원 판: 2024-11-05~2025-11-25 연결 절차 방식, 2026-07-28 봉투 방식)으로 실제로 실행해 옮겼어요. `clientInfo`의 `"name":"mcp","version":"0.1.0"`은 SDK가 붙이는 기본값이에요.
- 명세 변경 사항: https://modelcontextprotocol.io/specification/2026-07-28/changelog 덱을 만들 때 다시 열어 확인하고 노트에 적어요.
- 2026-07-28판에서 지원 중단 예정인 Roots, Sampling, Logging은 다루지 않아요. 구독(`subscriptions/listen`), 캐시 힌트(`ttlMs`, `cacheScope`), 확장(Extensions)은 이름만 소개해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 1강 · 도구 호출 직접 짜기](../153-tool-calling) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 3강 · MCP 서버 만들기 →](../155-mcp-server)

<!-- /curriculum:nav -->
