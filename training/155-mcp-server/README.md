# 도구 호출과 MCP 3강 · MCP 서버 만들기

> 2강의 열 줄짜리 서버를 쓸 만한 카페 서버로 키워요. 가격과 영업시간을 알려 주는 읽기 도구, 주문을 받아 파일에 저장하는 쓰기 도구, 주문을 찾는 도구를 만들어요. 인자는 `Literal`과 `Field`로 범위를 막고, 결과는 Pydantic 모델로 돌려줘 `outputSchema`가 생기게 하고, 실패는 `ToolError`로 알려요. 다 만든 서버를 MCP Inspector로 하나씩 불러 보고, Claude Code에 등록해서 연결까지 확인해요. LLM 5강의 Pydantic과 2강의 `MCPServer`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/155-mcp-server/mcp-server-slides.html) · [PDF 받기](https://axroadmap.com/decks/155-mcp-server/mcp-server-slides.pdf) | [도구 호출과 MCP 2강 · MCP는 왜 생겼나](../154-mcp-why) | [도구 호출과 MCP 4강 · 리소스, 프롬프트, HTTP 서버](../156-mcp-resources-http) |

<!-- /curriculum:top -->

> 출력 칸은 `mcp` 2.4.0, MCP Inspector 2.20.0, Claude Code 2.1.353으로 실제로 실행한 결과예요. 이 강의는 모델을 부르지 않아요.

## 학습 목표

- 도구 네 개를 가진 MCP 서버를 만들고, 읽기만 하는 도구에 `read_only_hint`를 달아요.
- `Literal`과 `Annotated[int, Field(ge=1, le=20)]`로 인자를 막으면 `inputSchema`가 어떻게 바뀌는지 봐요.
- Pydantic 모델을 돌려주면 `structuredContent`와 `outputSchema`가 생기는 것을 확인해요.
- `ToolError`로 실패를 알리면 클라이언트가 `isError: true`를 받는다는 것을 봐요.
- MCP Inspector CLI로 도구를 불러 보고, `claude mcp add`로 Claude Code에 등록해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 파일 읽고 쓰기, `json` | FastAPI 1강 |
| Pydantic 모델, `Literal`, `Field` | LLM API와 프롬프팅 5강 |
| `MCPServer`, `@mcp.tool()`, stdio, `Client` | 2강 |

MCP Inspector는 Node.js의 `npx`로 실행해요(자바스크립트 과목에서 설치했어요). Claude Code는 설치되어 있으면 5번을 따라 하고, 없으면 출력만 읽어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 도구 네 개 지도(읽기만 셋, 쓰기 하나), 시험 클라이언트로 한 번 훑기 |
| 2 · 읽기 도구 | 5~7 | `ToolError`와 `Literal`, `enum`과 '토요일' 거절, `readOnlyHint` |
| 3 · 쓰기 도구 | 8~12 | `Order`와 `place_order`, `Field`가 만든 `minimum`·`maximum`, `outputSchema`와 `structuredContent`, `orders.json`, `find_order` |
| 4 · 실패 알리기 | 13~15 | 없는 메뉴의 `isError: true`, 0잔 거절, 1강 `KeyError`와 비교 |
| 5 · Inspector로 불러 보기 | 16~17 | Inspector 명령 세 덩어리, 시험 클라이언트·Inspector·호스트 고르기 |
| 6 · Claude Code에 붙이기 | 18~19 | `claude mcp add`와 `list`, `--scope project`의 `.mcp.json`과 허락 대기 |
| 7 · 실제 상황 | 20~21 | 상대 경로로 엉뚱한 폴더에 생긴 `orders.json`, 사내 시스템에서 열 도구 고르기 |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    S["cafe_server.py"] --> A["get_price(menu)<br/>읽기만"] --> RA["#quot;라떼은(는) 4500원이에요.#quot;"]
    S --> B["get_hours(day)<br/>읽기만"] --> RB["#quot;오전 10시부터 오후 8시까지#quot;"]
    S --> C["place_order(menu, qty)<br/>쓰기"]:::hot --> RC["Order {order_id, menu, qty, total}<br/>orders.json에 저장"]
    S --> D["find_order(order_id)<br/>읽기만"] --> RD["Order 또는<br/>ToolError(#quot;A9 주문이 없어요.#quot;)"]
```

- **inputSchema**는 도구 인자의 모양이에요. 타입 힌트에서 만들어지고, 모델은 이것만 보고 인자를 채워요. `Literal`로 고를 값을, `Field`로 범위를 정하면 서버가 범위 밖 값을 실행 전에 막아요.
- **outputSchema**는 결과의 모양이에요. Pydantic 모델을 돌려주면 생기고, 결과는 글자(`content`)와 함께 JSON(`structuredContent`)으로도 가요. 받는 쪽 프로그램이 글자를 다시 읽지 않아도 돼요.
- **도구 오류**는 서버가 멈추는 게 아니라 `isError: true`인 결과예요. 모델은 오류 글을 읽고 다르게 다시 시도할 수 있어요.
- **read_only_hint**는 "이 도구는 아무것도 바꾸지 않아요"라는 힌트예요. 호스트는 이걸 보고 쓰기 도구에만 사람 확인을 붙일 수 있어요. 힌트일 뿐이라 믿을 만한 서버에서만 믿어요(5강).

## 실습

1강부터 쓴 `llm-cafe` 폴더를 이어 써요. [src](./src)에 든 파이썬 파일 두 개를 `llm-cafe` 바로 아래에 넣고, 명령도 그 폴더에서 쳐요.

### 1. 읽기 도구

[src/cafe_server.py](./src/cafe_server.py)의 앞부분이에요.

```python
mcp = MCPServer("cafe", instructions="'우리 카페'의 메뉴 가격, 영업시간, 주문을 다루는 서버예요.")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요. 메뉴는 아메리카노, 라떼, 레몬 에이드예요."""
    if menu not in PRICES:
        raise ToolError(f"'{menu}'은(는) 메뉴에 없어요.")
    return f"{menu}은(는) {PRICES[menu]}원이에요."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_hours(day: Literal["평일", "주말"]) -> str:
    """평일 또는 주말의 영업시간을 알려 줘요."""
    return HOURS[day]
```

- `instructions`는 서버 전체의 안내문이에요. 호스트가 모델에게 함께 보여 줄 수 있어요.
- 1강의 `get_price`는 없는 메뉴에 안내 문장을 돌려줬어요. 여기서는 `ToolError`를 던져 "실패한 결과"라는 것을 분명히 해요.
- 모델에게 까닭까지 알리려면 꼭 `ToolError`여야 해요. `ValueError` 같은 다른 오류를 던져도 `isError`는 `true`지만, SDK가 내용을 가리고 `Error executing tool get_price`까지만 보내요. 까닭은 서버 쪽 기록에만 남아요.

### 2. 쓰기 도구

```python
class Order(BaseModel):
    order_id: str
    menu: str
    qty: int
    total: int


@mcp.tool()
def place_order(menu: Menu, qty: Annotated[int, Field(ge=1, le=20, description="잔 수")]) -> Order:
    """주문을 하나 받아 저장하고, 주문 번호와 합계를 돌려줘요."""
    orders = load_orders()
    order = Order(order_id=f"A{len(orders) + 1}", menu=menu, qty=qty, total=PRICES[menu] * qty)
    orders[order.order_id] = order.model_dump()
    save_orders(orders)
    return order
```

- 번호는 저장된 주문 수에 1을 더해 지어요. 이 서버에는 주문을 지우는 도구가 없어서 번호가 겹치지 않아요. 5강에서 취소 도구를 더할 때는 남은 번호 가운데 가장 큰 수에 1을 더하도록 바꿔요.
- 합계는 모델이 아니라 서버 코드가 계산해요. LLM 3강에서 모델이 합계를 틀렸던 것을 도구로 막았어요.
- `Annotated[int, Field(...)]`는 "정수인데 1 이상 20 이하"라는 뜻이에요. 범위 밖 값은 함수가 실행되기 전에 막혀요.
- 주문은 서버 파일 옆의 `orders.json`에 저장해요. 서버를 껐다 켜도 남아요.

파일을 읽고 쓰는 부분은 따로 함수로 뺐어요.

```python
ORDERS_FILE = Path(__file__).resolve().parent / "orders.json"


def load_orders() -> dict:
    if not ORDERS_FILE.exists():
        return {}
    return json.loads(ORDERS_FILE.read_text(encoding="utf-8"))


def save_orders(orders: dict) -> None:
    ORDERS_FILE.write_text(json.dumps(orders, ensure_ascii=False, indent=2), encoding="utf-8")
```

- `Path`는 파일 위치를 다루는 파이썬 기본 도구예요(`from pathlib import Path`). `open()`으로 열고 닫던 일을 `read_text()`와 `write_text()` 한 번으로 해요.
- `__file__`은 지금 실행하는 파일의 위치예요. `.resolve()`로 전체 주소를 얻고, `.parent`로 그 파일이 든 폴더를 골라요.
- 여기서 `/`는 나누기가 아니라 폴더 뒤에 파일 이름을 잇는 표시예요. 그래서 서버를 어느 폴더에서 켜든 같은 파일을 가리켜요.

[src/test_client.py](./src/test_client.py)로 도구 목록, 스키마, 주문과 없는 주문 찾기를 확인해요.

```bash
uv run test_client.py
```

```
서버 안내: '우리 카페'의 메뉴 가격, 영업시간, 주문을 다루는 서버예요.
- get_price (읽기만: True)
- get_hours (읽기만: True)
- place_order (읽기만: None)
- find_order (읽기만: True)
place_order 인자: {"type": "object", "properties": {"menu": {"enum": ["아메리카노", "라떼", "레몬 에이드"], "type": "string"}, "qty": {"description": "잔 수", "maximum": 20, "minimum": 1, "type": "integer"}}, "required": ["menu", "qty"]}
place_order 결과: {"properties": {"order_id": {"type": "string"}, "menu": {"type": "string"}, "qty": {"type": "integer"}, "total": {"type": "integer"}}, "required": ["order_id", "menu", "qty", "total"], "title": "Order", "type": "object"}
주문: {'order_id': 'A1', 'menu': '라떼', 'qty': 2, 'total': 9000}
없는 주문: True Error executing tool find_order: A9 주문이 없어요.
Tool 'find_order' failed: 'Error executing tool find_order: A9 주문이 없어요.'
```

- `place_order`만 `읽기만: None`이에요. 쓰기 도구라 힌트를 달지 않았어요.
- `menu`는 고를 값(`enum`), `qty`는 범위(`minimum`, `maximum`)가 스키마에 들어갔어요.
- `place_order 결과`가 `outputSchema`예요. `Order`의 칸이 그대로 들어 있어요.
- `Tool 'find_order' failed: …` 줄은 서버가 표준 오류(stderr)에 남긴 기록이에요. 클라이언트는 `is_error`가 `True`인 결과를 받았어요.

### 3. MCP Inspector로 불러 보기

MCP Inspector는 MCP 서버를 시험하는 공식 도구예요. `--cli`를 붙이면 터미널에서, 빼면 브라우저 화면에서 써요.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run cafe_server.py \
  --method tools/call --tool-name place_order --tool-arg "menu=레몬 에이드" --tool-arg qty=3
```

```
{
  "content": [
    {
      "type": "text",
      "text": "{\"order_id\":\"A2\",\"menu\":\"레몬 에이드\",\"qty\":3,\"total\":15000}"
    }
  ],
  "structuredContent": {
    "order_id": "A2",
    "menu": "레몬 에이드",
    "qty": 3,
    "total": 15000
  },
  "isError": false
}
```

같은 결과가 `content`에는 JSON 글자로, `structuredContent`에는 JSON 그대로 들어 있어요. 앞에서 `test_client.py`가 A1을 저장해 둬서 이번 주문은 A2예요. `test_client.py`를 두 번 돌렸다면 더 큰 번호가 나와요. A1부터 다시 하려면 `orders.json`을 지워요.

범위 밖 값을 넣어 봐요.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run cafe_server.py \
  --method tools/call --tool-name place_order --tool-arg menu=라떼 --tool-arg qty=0
```

```
{
  "content": [
    {
      "type": "text",
      "text": "Error executing tool place_order: 1 validation error for place_orderArguments\nqty\n  Input should be greater than or equal to 1 [type=greater_than_equal]\n    For further information visit https://errors.pydantic.dev/2.14/v/greater_than_equal"
    }
  ],
  "isError": true
}
Tool 'place_order' rejected arguments: ['qty']
{"error":{"code":"tool_is_error","message":"Tool 'place_order' returned isError:true."}}
```

없는 메뉴도 불러 봐요.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run cafe_server.py \
  --method tools/call --tool-name get_price --tool-arg "menu=녹차 라떼"
```

```
{
  "content": [
    {
      "type": "text",
      "text": "Error executing tool get_price: '녹차 라떼'은(는) 메뉴에 없어요."
    }
  ],
  "isError": true
}
Tool 'get_price' failed: "Error executing tool get_price: '녹차 라떼'은(는) 메뉴에 없어요."
{"error":{"code":"tool_is_error","message":"Tool 'get_price' returned isError:true."}}
```

두 경우 모두 서버는 멈추지 않고 `isError: true`인 결과를 돌려줬어요. 맨 아래 `{"error": …}` 줄은 Inspector가 "도구가 오류를 돌려줬다"고 덧붙인 거예요. `--cli`를 빼고 실행하면 브라우저에 화면이 열리고, 같은 일을 버튼으로 할 수 있어요.

### 4. Claude Code에 붙이기

프로젝트 폴더에서 서버를 등록해요. `--` 뒤가 서버를 켜는 명령이에요.

```bash
claude mcp add cafe -- uv run cafe_server.py
claude mcp list
```

```
Added stdio MCP server cafe with command: python cafe_server.py to local config
File modified: ~/.claude.json [project: ~/cafe-mcp]

Checking MCP server health…

cafe: python cafe_server.py - √ Connected
```

- 출력의 명령(`python cafe_server.py`)은 강사 컴퓨터에서 등록한 모양이에요. 여러분 화면에는 `uv run cafe_server.py`가 보여요.
- 범위를 안 적으면 `local`이에요. 이 폴더에서 나만 써요. `--scope project`로 등록하면 폴더에 `.mcp.json`이 생겨 Git으로 팀원과 나눌 수 있어요. 팀원은 처음 쓸 때 이 서버를 허락할지 질문을 받아요.
- `√ Connected`가 보이면 Claude Code를 켜고 "라떼 두 잔 주문해 줘"라고 해 봐요. Claude Code는 MCP 도구를 부르기 전에 허락을 물어요. 무엇을 실행할지 마지막으로 정하는 건 사람이에요.
- 다 쓰면 `claude mcp remove cafe`로 지워요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `MCPServer("이름", instructions="…")` | 서버와 안내문 |
| `@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))` | 읽기만 하는 도구 |
| `Literal[...]`, `Annotated[int, Field(ge=1, le=20)]` | 고를 값, 범위 |
| Pydantic 모델 돌려주기 | `structuredContent`, `outputSchema` |
| `raise ToolError("…")` | `isError: true` 결과 |
| `npx -y @modelcontextprotocol/inspector --cli 명령 --method tools/call …` | 터미널에서 도구 시험 |
| `claude mcp add 이름 -- 명령`, `claude mcp list`, `claude mcp remove 이름` | Claude Code에 등록, 확인, 지우기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `claude mcp list`에 `✗ Failed to connect` | 등록한 폴더가 아닌 곳에서 켰거나, `uv run`이 `mcp` 패키지를 못 찾아요 | 프로젝트 폴더에서 등록하고, `uv run cafe_server.py`가 혼자 켜지는지 먼저 봐요 |
| `Pending approval` | `--scope project`로 등록한 서버는 처음에 허락이 필요해요 | `claude`를 켜고 묻는 창에서 허락해요 |
| `orders.json`이 엉뚱한 폴더에 생겨요 | 상대 경로를 썼어요. 호스트가 서버를 다른 폴더에서 켤 수 있어요 | `Path(__file__).resolve().parent`로 서버 파일 옆에 둬요 |
| Inspector가 `npx` 설치를 묻고 멈춰요 | 처음 받는 패키지예요 | `npx -y`를 붙여요 |

## 강사용

<details>
<summary>출력 채우기와 파일 구조</summary>

```bash
uv run --with "mcp==2.4.0" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 155-mcp-server
```

슬라이드에만 쓰는 출력(Inspector의 도구 목록, 주문 두 번과 `find_order`, `orders.json` 내용, '토요일' 거절, `--scope project` 등록과 `.mcp.json`, 이름과 힌트 줄만 고른 목록, 상대 경로로 바꾼 사본)은 `tools/gen_slides_extra.py`가 임시 폴더에서 `tools/out/155-06.txt`~`155-13.txt`로 받아요. `src/`와 그 안의 `orders.json`은 건드리지 않아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with "mcp==2.4.0" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides mcp-server-slides.html
node ../tools/export.js slides mcp-server-slides.pdf
```

- `gen_responses.py`는 Claude Code 장면을 임시 폴더(`~/cafe-mcp`로 바꿔 적음)에서 등록했다가 지워요. 실행하는 컴퓨터의 `~/.claude.json`에 잠깐 기록이 생겼다가 사라져요.
- 출력은 2026-12-21 클라우드 작업 컴퓨터에서 받았어요. `mcp` 2.4.0, MCP Inspector 2.20.0(`npx`, Node.js 22), Claude Code 2.1.353.
- `--scope project`로 등록하면 `claude mcp list`가 `⏸ Pending approval (run claude here and approve when asked)`를 보여 줘요(같은 날 확인).
- 도구 결과에 그림 넣기, 진행률 알리기, 도구 목록 바뀜 알림, 서버 시작·종료 처리(lifespan)는 3강에서 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 2강 · MCP는 왜 생겼나](../154-mcp-why) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 4강 · 리소스, 프롬프트, HTTP 서버 →](../156-mcp-resources-http)

<!-- /curriculum:nav -->
