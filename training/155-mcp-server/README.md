# 도구 호출과 MCP 3강 · MCP 서버 만들기

> 상품 가격을 조회하고 주문까지 받는 MCP 서버를 만들어요. 서버는 범위를 벗어난 값을 저장하기 전에 거절하고, 어떤 값이 틀렸는지 모델이 읽을 수 있게 알려 줘요. 완성한 서버는 MCP Inspector로 시험하고 Claude Code에 등록해요. 모델을 실행하지 않는 강의라 Ollama는 꺼 둬도 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/155-mcp-server/mcp-server-slides.html) · [PDF 받기](https://axroadmap.com/decks/155-mcp-server/mcp-server-slides.pdf) | [도구 호출과 MCP 2강 · MCP는 왜 생겼나](../154-mcp-why) | [도구 호출과 MCP 4강 · 리소스, 프롬프트, HTTP 서버](../156-mcp-resources-http) |

<!-- /curriculum:top -->

## 학습 목표

- 읽기 도구 세 개와 쓰기 도구 하나를 가진 MCP 서버를 만들고, 읽기 도구에는 `read_only_hint`를 붙여요.
- `Literal`과 `Field`로 인자의 값을 제한하고, 그 제한이 `inputSchema`에 어떻게 적히는지 확인해요.
- 결과를 Pydantic 모델로 반환해서 다른 프로그램이 JSON으로 바로 읽게 해요.
- `ToolError`로 실패한 이유를 알리고, 서버가 멈추지 않는 것을 확인해요.
- MCP Inspector로 요청을 하나씩 보내 보고, `claude mcp add`로 Claude Code에 등록해요.

## 시작하기 전에

| 이어서 쓰는 것 | 배운 곳 |
| --- | --- |
| 파일을 읽고 쓰기, `json` | [FastAPI 1강](../129-python-errors-files) |
| Pydantic 모델, `Literal`, `Field` | [LLM API와 프롬프팅 5강](../142-structured-output) |
| `MCPServer`, `@mcp.tool()`, stdio, `Client` | [2강](../154-mcp-why) |

MCP Inspector는 자바스크립트 과목에서 설치한 Node.js의 `npx`로 실행해요. Claude Code가 없으면 5번 실습은 출력만 읽어도 돼요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · 들어가기 | 3~4 | 도구 네 개가 하는 일, 시험 클라이언트로 서버 전체 확인하기 |
| 2 · 읽기 도구 | 5~7 | 없는 상품과 `토요일`을 거절하는 코드, 읽기 전용이라고 알리는 힌트 |
| 3 · 쓰기 도구 | 8~12 | 주문 저장하기, 수량의 범위, 글과 JSON으로 함께 가는 결과, 저장한 주문 찾기 |
| 4 · 실패 알리기 | 13~15 | 없는 상품과 0개 주문의 결과, 프로그램을 멈춘 `KeyError`와 비교하기 |
| 5 · Inspector로 시험하기 | 16~17 | Inspector 명령 읽기, 시험하는 방법 네 가지 비교 |
| 6 · Claude Code에 등록하기 | 18~19 | 혼자 쓰는 등록과 팀이 함께 쓰는 등록 |
| 7 · 업무에 적용하기 | 20~21 | 다른 폴더에 생긴 주문 파일, 도구로 만들 일과 만들지 않을 일 |
| 정리 | 22~24 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 세 팀이 함께 쓰게 된 주문 기능 (3쪽)

"우리 문구"의 상담 챗봇에는 가격을 조회하고 주문을 넣는 기능이 있어요. 이 기능을 개발팀은 Claude Code에서, 물류팀은 직접 만든 앱에서도 쓰고 싶다고 해요. 2강에서 본 것처럼 MCP 서버로 옮기면 앱마다 연결 코드를 따로 짜지 않아도 돼요.

대신 어떤 모델이 어떤 값을 보낼지 예상하기 어려워져요. 운영 시간을 `토요일`로 물을 수도 있고, 목록에 없는 "미니 스프링노트"의 가격을 물을 수도 있어요. 챗봇 하나만 쓸 때는 챗봇 코드에서 걸러도 됐지만, 이제는 서버에서 막아야 세 앱에 모두 적용돼요. 막지 않으면 스프링노트 0개, 합계 0원짜리 주문도 그대로 저장돼요.

### 배우는 내용 (3~4쪽)

MCP 서버는 도구를 모아 여러 AI 앱에 제공하는 프로그램이에요. 오늘은 도구 네 개를 만들고, 도구마다 받을 값과 결과의 모양, 실패했을 때 할 말을 코드로 정해요.

```mermaid
flowchart LR
    S["shop_server.py"] --> A["get_price(product)<br/>가격 조회"] --> RA["#quot;스프링노트은(는)<br/>4500원이에요.#quot;"]
    S --> B["get_hours(day)<br/>수령 창구 운영 시간"] --> RB["#quot;오전 10시부터<br/>오후 8시까지#quot;"]
    S --> C["place_order(product, qty)<br/>주문 저장"]:::hot --> RC["주문 번호와 합계<br/>orders.json에 저장"]
    S --> D["find_order(order_id)<br/>주문 찾기"] --> RD["주문 내용 또는<br/>#quot;A9 주문이 없어요.#quot;"]
```

색이 다른 `place_order`만 데이터를 바꾸는 쓰기 도구이고, 나머지 셋은 읽기 도구예요.

### 필요한 이유 (6, 13~15쪽)

2강의 서버처럼 인자를 `str`이나 `int`로만 적으면, 타입이 맞는 값은 모두 함수 안까지 들어와요. 같은 요청을 오늘 만드는 서버에 보내면 결과가 이렇게 달라져요.

| 모델이 보낸 요청 | 타입만 적었을 때 | 오늘 만드는 서버 |
| --- | --- | --- |
| `토요일`의 운영 시간 | 함수에서 `KeyError`가 나고, 모델은 이유가 빠진 오류만 받아요 | `평일`이나 `주말`을 보내라고 알려 줘요 |
| 스프링노트 0개 주문 | 합계 0원짜리 주문을 저장해요 | 1 이상이어야 한다고 알리고 저장하지 않아요 |
| 없는 주문 `A9` 찾기 | 함수에서 `KeyError`가 나고, 모델은 이유가 빠진 오류만 받아요 | `A9 주문이 없어요.`라고 알려 줘요 |

무엇이 틀렸는지 알면 모델이 값을 고쳐 다시 요청하거나 고객에게 되물을 수 있어요.

### 읽기 도구와 받을 값 정하기 (5~7쪽)

도구의 인자에 적은 타입은 `inputSchema`라는 JSON이 되어 모델에게 가요. 모델은 이 JSON과 도구 설명을 읽고 인자를 채워요. `day: Literal["평일", "주말"]`이라고 적으면 고를 수 있는 값이 `enum`에 들어가요. 그래도 다른 값이 오면 서버가 함수를 실행하기 전에 거절해요. 1강에서는 설명 글에 "평일 또는 주말"이라고 적어 두기만 해서, 다른 값이 와도 함수가 실행됐어요.

`read_only_hint=True`는 데이터를 바꾸지 않는 도구라는 표시예요. 호스트(Claude Code처럼 사람이 쓰는 앱)는 이 표시를 보고 조회는 바로 실행하고 쓰기 도구만 사람에게 확인받게 할 수 있어요. 다만 힌트는 서버를 만든 사람이 적은 말이에요. [MCP 명세](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)도 믿을 수 있는 서버가 아니면 힌트를 믿지 말라고 해요.

### 쓰기 도구와 결과의 모양 (8~12쪽)

`place_order`의 수량은 `Field(ge=1, le=20)`으로 제한해요. `ge`는 이상(greater or equal), `le`는 이하(less or equal)이고, `inputSchema`에는 `minimum`과 `maximum`으로 적혀요. 주문 번호와 합계는 모델에게 맡기지 않고 서버 코드로 계산해요.

결과는 Pydantic 모델 `Order`로 반환해요. 그러면 도구 목록에 결과의 모양인 `outputSchema`가 생기고, 같은 결과가 두 가지 형식으로 가요. `content`에는 모델이 읽을 글이, `structuredContent`에는 프로그램이 읽을 JSON이 들어 있어요. 물류팀 앱은 글에서 숫자를 찾지 않고 `structuredContent`의 `total`을 바로 꺼내면 돼요.

주문은 서버 파일과 같은 폴더의 `orders.json`에 저장해요. 경로를 `Path("orders.json")`으로 적으면 서버 파일이 아니라 서버를 실행한 폴더에 파일이 생겨요. 어느 폴더에서 실행할지는 호스트가 정하니, `__file__`로 서버 파일의 위치를 구해 그 옆에 저장해요.

### 실패를 결과로 알리기 (13~15쪽)

도구에서 `ToolError`를 내면 서버는 계속 실행되고, 클라이언트는 `isError`가 `true`인 결과를 받아요. 결과의 글에는 `ToolError`에 적은 문장이 들어 있어서 모델이 읽고 다르게 시도할 수 있어요.

`ValueError` 같은 다른 오류를 내도 `isError`는 `true`예요. 하지만 SDK는 예상하지 못한 오류라고 보고 내용을 가려서, 클라이언트에는 `Error executing tool get_price`까지만 가요. 코드의 내부 사정이 밖으로 나가지 않게 하려는 동작이에요. 모델에게 알려 줄 이유는 `ToolError`에 적어요.

### 시험하고 등록하기 (16~19쪽)

MCP Inspector는 서버에 요청을 하나씩 보내 보는 공식 도구예요. 클라이언트 코드를 짜기 전에 서버만 따로 확인할 때 써요. 확인이 끝나면 `claude mcp add`로 Claude Code에 등록해요. 그냥 등록하면 이 폴더에서 나만 쓰고, `--scope project`를 붙이면 `.mcp.json` 파일이 생겨 Git으로 팀원과 함께 써요.

`.mcp.json`에는 팀원의 컴퓨터에서 실행할 명령이 적혀 있어요. 그래서 Claude Code는 이 파일에 있는 서버를 처음 쓸 때 허용할지 물어요. 다만 대화 화면 없이 실행하는 `claude -p`는 [묻지 않고 서버를 켜요](https://code.claude.com/docs/en/mcp). 자동화 작업에 쓰는 저장소라면 이 파일이 바뀔 때 더 꼼꼼히 검토해요.

### 실무에서 쓰는 방식 (21쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 도구 이름과 설명을 바로 고치기 | 도구 목록을 파일로 저장해 두고, 달라지면 검토받기 | 설명 한 줄만 바뀌어도 모델이 다른 도구를 고를 수 있어요 | 6번 실습처럼 설명을 고치고 `diff`로 비교해 보세요 |
| SDK가 남기는 오류 기록만 보기 | 언제 어떤 도구를 어떤 값으로 호출했는지 표준 오류(stderr)에 기록하기 | 잘못 들어간 주문이 어떤 요청에서 나왔는지 찾지 못해요 | `import sys`를 추가하고, `place_order`에 `print(order, file=sys.stderr)`를 넣어 주문해 보세요 |
| 요청이 올 때마다 새 주문 만들기 | 요청마다 고유한 키를 받아 한 번만 저장하기 | 응답을 못 받은 앱이 다시 보내면 주문이 두 건이 돼요 | 같은 주문을 두 번 보내고 `orders.json`을 확인해 보세요 |

- 표준 출력(stdout)에는 기록을 남기지 않아요. [stdio 명세](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio)에 따라 표준 출력에는 MCP 메시지만 쓰고, 기록은 표준 오류로 보내요. `print()`가 섞였을 때의 오류는 [2강](../154-mcp-why)에서 봤어요.
- 고유한 키로 중복을 막는 방법은 [FastAPI 10강](../178-retry-idempotency)에서 배웠어요.
- 명세는 서버가 입력 검사와 함께 접근 제어와 호출 횟수 제한도 하라고 정해요. 오늘 서버에는 입력 검사만 있어요. 누가 호출했는지 확인하는 인증은 [5강](../157-mcp-client-security)에서 흐름만 봐요.

### 장단점 (17, 21쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 앱 안에 함수로 두기 | 앱 하나만 고치면 되고, 실행할 프로그램이 늘지 않아요 | 다른 앱에서 쓰려면 연결 코드를 또 짜야 해요 |
| MCP 서버로 만들기 | MCP를 지원하는 앱은 모두 같은 도구와 같은 검사를 써요 | 서버 실행, 버전, 권한을 따로 관리해야 해요 |
| REST API로 만들기 | 화면이나 다른 서버처럼 모델을 쓰지 않는 프로그램도 호출해요 | 모델에게 줄 도구 설명과 연결 코드는 앱마다 만들어야 해요 |

### 선택 기준 (21쪽)

- 두 개 이상의 AI 앱에서 쓸 기능이면 MCP 서버로 만들어요. 이미 REST API가 있다면 도구 함수 안에서 그 API를 호출하면 돼요.
- 조회는 읽기 도구로 넉넉히 열고, 주문처럼 데이터를 바꾸는 도구는 꼭 필요한 것만 만들어요.
- 상품 삭제나 가격 변경처럼 되돌리기 어려운 일은 도구로 만들지 않고, 담당자가 관리 화면에서 해요.

## 실습

1강부터 쓴 `llm-shop` 폴더를 이어서 써요. [src](./src)의 파이썬 파일 두 개를 `llm-shop` 바로 아래에 넣고, 명령도 그 폴더에서 실행해요. 아래 출력은 `mcp` 2.4.0, MCP Inspector 2.20.0, Claude Code 2.1.353으로 실행한 결과예요.

### 1. 읽기 도구 만들기 (5~7쪽)

[shop_server.py](./src/shop_server.py)의 읽기 도구 두 개예요.

```python
mcp = MCPServer("shop", instructions="'우리 문구'의 상품 가격, 수령 창구 운영 시간, 주문을 다루는 서버예요.")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요. 상품은 형광펜, 스프링노트, 볼펜이에요."""
    if product not in PRICES:
        raise ToolError(f"'{product}'은(는) 상품 목록에 없어요.")
    return f"{product}은(는) {PRICES[product]}원이에요."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def get_hours(day: Literal["평일", "주말"]) -> str:
    """평일 또는 주말의 수령 창구 운영 시간을 알려 줘요."""
    return HOURS[day]
```

`instructions`는 서버 전체의 안내문이에요. 호스트가 이 글을 모델에게 함께 보낼 수 있어요. 1강의 `get_price`는 없는 상품이 오면 안내 문장을 `return`해서 성공한 결과와 구분되지 않았어요. 여기서는 `ToolError`를 내서 실패했다고 알려요.

### 2. 쓰기 도구 만들기 (8~12쪽)

```python
class Order(BaseModel):
    order_id: str
    product: str
    qty: int
    total: int


@mcp.tool()
def place_order(product: Product, qty: Annotated[int, Field(ge=1, le=20, description="개수")]) -> Order:
    """주문을 하나 받아 저장하고, 주문 번호와 합계를 알려 줘요."""
    orders = load_orders()
    order = Order(order_id=f"A{len(orders) + 1}", product=product, qty=qty, total=PRICES[product] * qty)
    orders[order.order_id] = order.model_dump()
    save_orders(orders)
    return order
```

- `Product`는 `Literal["형광펜", "스프링노트", "볼펜"]`에 붙인 이름이에요.
- 주문 번호는 저장된 주문 수에 1을 더해서 만들어요. 이 서버에는 주문을 지우는 도구가 없어서 한 건씩 주문하면 번호가 겹치지 않아요. 취소 도구를 추가하는 5강에서 번호 만드는 방법을 바꿔요.

주문을 저장할 위치와 파일을 읽는 함수는 이렇게 적었어요.

```python
ORDERS_FILE = Path(__file__).resolve().parent / "orders.json"


def load_orders() -> dict:
    if not ORDERS_FILE.exists():
        return {}
    return json.loads(ORDERS_FILE.read_text(encoding="utf-8"))
```

`__file__`은 지금 실행하는 파일의 위치예요. `.resolve()`로 전체 경로를 구하고 `.parent`로 그 파일이 있는 폴더를 얻어요. `/`는 폴더 뒤에 파일 이름을 잇는 `Path`의 문법이에요. `read_text()`는 파일을 열고 읽고 닫는 일을 한 번에 해요.

[test_client.py](./src/test_client.py)로 도구 목록과 주문을 확인해요.

```bash
uv run test_client.py
```

```
서버 안내: '우리 문구'의 상품 가격, 수령 창구 운영 시간, 주문을 다루는 서버예요.
- get_price (읽기만: True)
- get_hours (읽기만: True)
- place_order (읽기만: None)
- find_order (읽기만: True)
place_order 인자: {"type": "object", "properties": {"product": {"enum": ["형광펜", "스프링노트", "볼펜"], "type": "string"}, "qty": {"description": "개수", "maximum": 20, "minimum": 1, "type": "integer"}}, "required": ["product", "qty"]}
place_order 결과: {"properties": {"order_id": {"type": "string"}, "product": {"type": "string"}, "qty": {"type": "integer"}, "total": {"type": "integer"}}, "required": ["order_id", "product", "qty", "total"], "title": "Order", "type": "object"}
주문: {'order_id': 'A1', 'product': '스프링노트', 'qty': 2, 'total': 9000}
없는 주문: True Error executing tool find_order: A9 주문이 없어요.
Tool 'find_order' failed: 'Error executing tool find_order: A9 주문이 없어요.'
```

`place_order`만 `읽기만: None`이에요. 쓰기 도구라서 힌트를 붙이지 않았어요. `place_order 인자`에는 고를 수 있는 상품 세 개와 수량의 범위가 들어 있고, `place_order 결과`에는 `Order`의 네 항목이 들어 있어요. 마지막 줄은 서버가 표준 오류에 남긴 기록이라 화면에서 다른 자리에 나올 수도 있어요.

### 3. Inspector로 요청 보내기 (10, 13~14, 16쪽)

`--cli`를 붙이면 결과가 터미널에 나오고, 빼면 브라우저에 화면이 열려요.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py \
  --method tools/call --tool-name place_order --tool-arg "product=볼펜" --tool-arg qty=3
```

```
{
  "content": [
    {
      "type": "text",
      "text": "{\"order_id\":\"A2\",\"product\":\"볼펜\",\"qty\":3,\"total\":15000}"
    }
  ],
  "structuredContent": {
    "order_id": "A2",
    "product": "볼펜",
    "qty": 3,
    "total": 15000
  },
  "isError": false
}
```

`content`와 `structuredContent`에 같은 주문이 들어 있어요. 2번 실습에서 A1을 저장했으니 이번 번호는 A2예요. `test_client.py`를 여러 번 실행했다면 더 큰 번호가 나와요. A1부터 다시 하려면 `orders.json`을 지워요.

### 4. 일부러 틀린 값 보내기 (13~14쪽)

```bash
npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py \
  --method tools/call --tool-name place_order --tool-arg product=스프링노트 --tool-arg qty=0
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

없는 상품의 가격도 물어봐요.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py \
  --method tools/call --tool-name get_price --tool-arg "product=미니 스프링노트"
```

```
{
  "content": [
    {
      "type": "text",
      "text": "Error executing tool get_price: '미니 스프링노트'은(는) 상품 목록에 없어요."
    }
  ],
  "isError": true
}
Tool 'get_price' failed: "Error executing tool get_price: '미니 스프링노트'은(는) 상품 목록에 없어요."
{"error":{"code":"tool_is_error","message":"Tool 'get_price' returned isError:true."}}
```

두 번 모두 `isError`가 `true`인 결과가 왔고, 결과의 글에 이유가 적혀 있어요. 아래 두 줄은 결과가 아니에요. `Tool …`로 시작하는 줄은 서버가 표준 오류에 남긴 기록이고, `{"error": …}`는 Inspector가 도구 오류를 알리려고 덧붙인 줄이에요.

### 5. Claude Code에 등록하기 (18~19쪽)

`--` 뒤에 서버를 실행하는 명령을 적어요.

```bash
claude mcp add shop -- uv run shop_server.py
claude mcp list
```

```
Added stdio MCP server shop with command: python shop_server.py to local config
File modified: ~/.claude.json [project: ~/shop-mcp]

Checking MCP server health…

shop: python shop_server.py - ✔ Connected
```

출력은 `python shop_server.py`로 등록한 컴퓨터에서 받았어요. 위 명령을 그대로 쓰면 `uv run shop_server.py`가 보여요.

`✔ Connected`가 나오면 `claude`를 실행하고 "스프링노트 두 개 주문해 줘"라고 입력해 보세요. Claude Code는 도구를 실행하기 전에 도구 이름과 인자를 보여 주고 허용할지 물어요. 다 썼으면 `claude mcp remove shop`으로 등록을 지워요.

### 6. 도구 목록이 바뀐 곳 찾기

서버를 고치기 전과 후의 도구 목록을 저장해서 비교해요.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py --method tools/list > before.json
# shop_server.py에서 find_order의 설명을 "지난 주문을 조회해요."로 바꿔요
npx -y @modelcontextprotocol/inspector --cli uv run shop_server.py --method tools/list > after.json
diff before.json after.json
```

파이썬 코드는 그대로 동작하지만, 모델이 도구를 고를 때 읽는 글은 달라졌어요. 바뀐 `description` 줄이 `diff`에 나오는지 확인하고, 설명을 원래대로 되돌려요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `MCPServer("shop", instructions="…")` | 서버 이름과 안내문 정하기 |
| `ToolAnnotations(read_only_hint=True)` | 데이터를 바꾸지 않는 도구라고 표시하기 |
| `Literal[…]`, `Annotated[int, Field(ge=1, le=20)]` | 고를 수 있는 값과 범위 정하기 |
| `-> Order` | 결과를 글과 JSON으로 함께 보내기 |
| `raise ToolError("…")` | 실패한 이유를 결과로 알리기 |
| `npx -y @modelcontextprotocol/inspector --cli 명령 --method tools/call …` | 터미널에서 요청 하나 보내기 |
| `claude mcp add 이름 -- 명령` | Claude Code에 등록하기 |
| `claude mcp list`, `claude mcp remove 이름` | 연결 확인하기, 등록 지우기 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `claude mcp list`에 `Failed to connect`가 나와요 | 등록한 명령으로 서버가 실행되지 않아요 | 프로젝트 폴더에서 `uv run shop_server.py`가 오류 없이 실행되는지 먼저 확인해요 |
| `Pending approval`이 나와요 | `.mcp.json`에 있는 서버를 아직 허용하지 않았어요 | `claude`를 실행하고, 등록된 명령을 읽은 다음 허용해요 |
| 모델이 받은 오류에 이유가 없어요 | `ToolError`가 아닌 오류가 났어요 | 서버의 표준 오류 기록에서 원인을 찾고, 알려 줄 내용은 `ToolError`로 적어요 |
| `orders.json`이 다른 폴더에 생겨요 | 경로를 `Path("orders.json")`처럼 적었어요 | `Path(__file__).resolve().parent`로 서버 파일 옆에 저장해요 |
| `npx`가 설치할지 묻고 멈춰요 | Inspector를 처음 받는 컴퓨터예요 | `npx -y`로 실행해요 |

## 강사용

<details>
<summary>출력 다시 받기, 슬라이드 만들기, 근거</summary>

```bash
uv run --with "mcp==2.4.0" tools/gen_responses.py
uv run --with "mcp==2.4.0" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림해요
node ../tools/build_player.js slides mcp-server-slides.html
node ../tools/export.js slides mcp-server-slides.pdf
```

- `gen_responses.py`는 README의 출력을 `tools/out/155-01.txt`~`155-05.txt`에, `gen_slides_extra.py`는 슬라이드에만 쓰는 출력을 `155-06.txt`~`155-13.txt`에 저장해요. README를 고칠 때는 이 파일의 내용을 그대로 옮겨요.
- 두 스크립트는 Claude Code에 서버를 등록했다가 지워요. 실행하는 컴퓨터의 `~/.claude.json`에 잠깐 기록이 생겼다가 사라져요.
- 출력은 2027년 1월 2일에 리눅스 서버에서 받았어요. `155-03`, `155-10`, `155-12`는 2026년 12월 21일의 출력과 같아요. Mac과 Windows에서는 실행해 보지 못했어요.
- "필요한 이유" 표의 "타입만 적었을 때"와 `ValueError`를 냈을 때의 오류는 2027년 1월 3일에 `mcp` 2.3.0으로 확인했어요. 6번 실습의 `diff`는 실행한 출력이 없어 바뀌는 줄만 설명했어요.
- 근거(2027년 1월 3일에 확인): MCP 명세 2026-07-28판의 [도구](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)와 [stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio), [Inspector CLI](https://modelcontextprotocol.io/docs/2026-07-28/tools/inspector/cli), [Claude Code의 MCP 문서](https://code.claude.com/docs/en/mcp).
- 다루지 않은 것: 도구 결과에 그림 넣기, 진행률 알리기, 도구 목록이 바뀌었다는 알림, 서버를 시작하고 끝낼 때의 처리(lifespan).

</details>

---

<!-- curriculum:nav -->

[← 이전: 도구 호출과 MCP 2강 · MCP는 왜 생겼나](../154-mcp-why) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 4강 · 리소스, 프롬프트, HTTP 서버 →](../156-mcp-resources-http)

<!-- /curriculum:nav -->
