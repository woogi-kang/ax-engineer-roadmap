# LangChain과 LangGraph 4강 · 에이전트와 도구

> 1강의 에이전트는 가격과 운영 시간을 조회하기만 했어요. 이번에는 주문을 저장하는 도구까지 연결하되, 관리자가 승인한 주문만 저장하게 만들어요. 도구는 `@tool`로 직접 만들거나 MCP 서버에서 불러오고, 질문 하나에 몇 번까지 쓸지도 정해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/161-langchain-agent/langchain-agent-slides.html) · [PDF 받기](https://axroadmap.com/decks/161-langchain-agent/langchain-agent-slides.pdf) | [LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) | [LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) |

<!-- /curriculum:top -->

> 실행 결과는 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0으로 받았어요. 모델이 쓴 문장은 컴퓨터와 버전에 따라 조금 다를 수 있어요.

## 학습 목표

- `@tool`로 도구를 만들고, 모델에게 전달되는 이름, 설명, 인자를 확인해요.
- 메시지 기록을 읽고 모델이 어떤 도구를 몇 번 골랐는지 알아내요.
- `MCPAdapter`로 MCP 서버의 도구를 불러와 에이전트에 연결해요.
- 모델과 도구의 호출 횟수를 제한하고, 한도를 넘었을 때의 동작을 `end`와 `continue` 중에서 골라요.
- 주문 도구를 실행하기 전에 에이전트를 멈추고, 승인이나 거절을 받아 이어서 실행해요.

## 시작하기 전에

| 이 강의에서 쓰는 것 | 배운 강의 |
| --- | --- |
| 도구 호출 반복문, 도구 설명이 되는 docstring | [도구 호출과 MCP 1강](../153-tool-calling) |
| 도구를 등록하는 데코레이터 | [도구 호출과 MCP 2강](../154-mcp-why) |
| `async`와 `await` | [FastAPI 15강](../205-fastapi-concurrency) |
| 쇼핑몰 MCP 서버 `shop_server.py`와 주문을 저장하는 `orders.json` | [도구 호출과 MCP 3강](../155-mcp-server) |
| 데이터를 바꾸는 도구는 사람이 확인한다는 규칙 | [도구 호출과 MCP 5강](../157-mcp-client-security) |
| `create_agent`와 메시지 종류 | [LangChain과 LangGraph 1강](../158-why-framework) |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 주문을 맡기기 전에 | 3 | 1강의 에이전트에 추가할 도구, 횟수 제한, 승인 |
| 2 · `@tool` | 4~6 | 함수를 도구로 바꾸기, 이름과 설명과 인자 확인하기, `invoke`로 실행하기 |
| 3 · 에이전트 | 7~9 | `system_prompt`로 규칙 정하기, `get_price`를 두 번 고른 메시지 기록 읽기 |
| 4 · MCP 도구 불러오기 | 10~13 | `MCPAdapter`로 쇼핑몰 서버의 도구 네 개 불러오기, 인자의 범위 확인하기, 옛 예제 바꿔 쓰기 |
| 5 · 횟수 제한 | 14~17 | 미들웨어가 실행되는 순서, `run_limit`으로 횟수 정하기, `end`와 `continue`의 결과 비교 |
| 6 · 사람 승인 | 18~23 | 주문을 저장하기 전에 멈추기, 관리자에게 보여 줄 값, 결정 네 가지, 승인한 주문과 거절한 주문의 결과 |
| 7 · 오류와 실제 상황 | 24~25 | 체크포인터가 없을 때의 오류, 승인을 받을 도구 고르기 |
| 정리 | 26~28 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 주문까지 맡기려는 챗봇 (3쪽)

쇼핑몰 "우리 문구"의 챗봇은 상품 가격과 수령 창구의 운영 시간을 알려 줘요. 담당자는 "스프링노트 두 개 주문해 주세요"라는 요청도 챗봇으로 받고 싶어 해요. 그런데 가격을 잘못 안내했다면 다시 알려 주면 되지만, 주문은 도구를 실행하는 순간 9,000원짜리로 저장돼요. 재고가 없거나 모델이 수량을 잘못 골랐어도 그대로 저장되니, 나중에 사람이 찾아서 취소해야 해요.

1강처럼 `create_agent()`에 주문 도구를 넣으면 모델이 도구를 고르자마자 실행돼요. 프롬프트에 "주문 전에 확인을 받아요"라고 적어도 모델이 지키지 않을 때가 있어요. 뒤의 실습 5에서도 모델은 해요체로 답하라는 지시를 어겨요. 그래서 승인 전에는 주문 도구가 실행되지 않도록 코드로 막아요.

### 배우는 내용 (3, 14쪽)

에이전트에 호출 횟수 제한과 사람 승인을 더해요. LangChain에서는 두 기능을 미들웨어(middleware)로 넣어요. 미들웨어는 모델을 호출하기 전이나 도구를 실행하기 전처럼 정해진 단계에 끼워 넣는 코드예요. 도구와 프롬프트는 그대로 두고 `middleware=[…]` 목록에만 추가하면 돼요. 주문 요청은 아래 순서로 처리해요.

```mermaid
flowchart TB
    Q["고객의 요청"] --> M["모델 호출"]
    M -->|"조회 도구"| T["도구 실행"]
    M -->|"place_order"| H["멈추고<br/>관리자에게 묻기"]:::hot
    H -->|"승인"| T
    H -->|"거절한 이유"| M
    T -->|"도구 결과"| M
    M -->|"도구가 더 필요 없음"| A["고객에게 답하기"]
```

### 필요한 이유 (3, 16~17, 23쪽)

| 일어날 수 있는 일 | 1강의 에이전트 | 이번에 만드는 에이전트 |
| --- | --- | --- |
| 모델이 도구를 끝없이 골라요 | 기본값으로는 모델을 5,000번 호출한 뒤에야 멈췄어요 | 도구는 두 번, 모델은 다섯 번에서 멈춰요 |
| 모델이 주문 도구를 골라요 | 바로 실행해서 저장해요 | 관리자가 승인한 주문만 저장해요 |
| 필요한 도구가 이미 MCP 서버에 있어요 | 같은 함수를 다시 작성해요 | 서버에서 불러와 그대로 써요 |

5,000번은 [1강](../158-why-framework)에서 도구만 계속 고르는 가짜 모델로 확인한 값이에요. 호출할 때마다 요금을 내는 모델이었다면 질문 하나에 5,000번 치 요금을 냈을 거예요.

### 함수를 도구로 만들기 (4~6쪽)

함수 위에 `@tool`을 붙이면 LangChain의 도구 객체가 돼요. 이름은 함수 이름에서, 설명은 docstring에서, 인자의 이름과 타입은 타입 힌트에서 가져와요. 모델은 이 세 가지만 보고 도구를 고르니, docstring에는 언제 쓰는 도구이고 인자에 무엇을 넣어야 하는지 적어요. `#` 주석은 모델에게 전달되지 않아요.

도구 객체를 함수처럼 `get_price("스프링노트")`로 호출하면 `TypeError`가 나요. 모델이 고른 인자는 딕셔너리로 오기 때문에, 도구도 `get_price.invoke({"product": "스프링노트"})`처럼 딕셔너리를 받아요. 에이전트에 연결하기 전에 `invoke`로 먼저 실행해 보면, 답이 이상할 때 도구가 틀렸는지 모델이 틀렸는지 구분하기 쉬워요.

### 메시지 기록 읽기 (7~9쪽)

에이전트의 결과에는 마지막 답뿐 아니라 주고받은 메시지가 모두 들어 있어요. "스프링노트랑 볼펜 하나씩이면 얼마예요?"라고 물으면 `ai` 메시지 하나에 `get_price` 호출이 두 개 담겨요. 도구를 실행한 결과가 `tool` 메시지 두 개로 쌓이고, 모델이 한 번 더 호출돼 "총 9500원이에요"라고 답해요. `ai` 메시지의 수를 세면 모델을 몇 번 호출했는지 알 수 있어요. 여기서는 두 번이에요.

두 가격은 도구가 조회했지만 더하기는 모델이 했어요. 이번에는 맞았어도 모델의 계산은 틀릴 수 있으니, 고객에게 청구할 합계는 `place_order`처럼 도구 안에서 계산해요.

### MCP 서버의 도구 불러오기 (10~13쪽)

`MCPAdapter`는 MCP 서버의 도구를 LangChain 도구로 바꿔 줘요. 서버 파일의 `Path`를 넘기면 그 파일을 따로 실행해 stdio로 연결하고, `"http://…/mcp"` 같은 주소를 넘기면 이미 실행 중인 서버에 연결해요. 서버 코드에서 인자에 정해 둔 조건도 함께 불러와요. 쇼핑몰 서버는 수량을 `Field(ge=1, le=20)`으로 제한했고, 불러온 도구를 출력하면 이 조건이 `"maximum": 20, "minimum": 1`로 나와요. 모델은 이 범위를 보고 인자를 골라요. 그래도 범위를 벗어난 값을 보내면 서버가 거절해요. 도구 설명도 모델에게 그대로 전달되니, 도구 호출과 MCP 5강에서 확인한 대로 출처를 아는 서버만 연결해요.

`langchain.mcp`는 아직 베타라서 이름이나 사용법이 바뀔 수 있어요([공식 문서](https://docs.langchain.com/oss/python/langchain/mcp)). 설치할 때 버전을 고정하고, 새 버전으로 올리기 전에 이 문서를 확인해요.

### 호출 횟수 제한하기 (14~17쪽)

`ToolCallLimitMiddleware(run_limit=2)`를 넣으면 질문 하나를 처리하는 동안 도구를 두 번까지만 실행해요. 한도를 넘었을 때의 동작은 `exit_behavior`로 정해요. 상품 세 개의 가격을 한꺼번에 묻고 `end`와 `continue`를 비교했어요.

| `exit_behavior` | 실행한 도구 | 고객이 받은 답 |
| --- | ---: | --- |
| `"end"` | 0개 | 한도를 넘었다는 미들웨어의 영어 안내 |
| `"continue"` | 2개 | 형광펜과 스프링노트의 가격, 볼펜 가격은 확인할 수 없다는 안내 |

`end`로 정하면 한꺼번에 고른 호출 중 하나라도 한도를 넘었을 때 나머지도 실행하지 않고 끝내요. 비용은 더 들지 않지만 고객에게 보여 줄 안내를 따로 준비해야 해요. `continue`로 정하면 한도 안의 호출은 실행하고, 그 결과로 모델이 답을 써요. 그런데 이번 답에는 "(도구 호출 제한 발생)"처럼 고객이 알 필요 없는 말도 들어갔어요. `continue`를 쓴다면 답을 내보내기 전에 이런 문구를 걸러 내세요.

`continue`에서는 한도를 넘은 뒤에도 모델이 도구를 계속 고를 수 있어요. 도구는 더 실행되지 않아도 모델 호출은 계속 늘어나니, `ModelCallLimitMiddleware(run_limit=5)`로 모델 호출도 다섯 번에서 끊어요.

### 주문 전에 승인받기 (18~23쪽)

`HumanInTheLoopMiddleware(interrupt_on={"place_order": True})`를 넣으면 모델이 `place_order`를 골랐을 때 실행하지 않고 멈춰요. 목록에 없는 `get_price` 같은 도구는 묻지 않고 실행해요.

```mermaid
sequenceDiagram
    participant P as 내 프로그램
    participant A as 에이전트
    participant S as 쇼핑몰 서버
    P->>A: "스프링노트 두 개 주문해 주세요."
    Note over A: place_order 앞에서 멈추고 상태 저장
    A-->>P: __interrupt__ (도구 이름, 인자)
    Note over P: 관리자가 승인을 선택
    P->>A: Command(resume=승인), 같은 thread_id
    A->>S: place_order(스프링노트, 2)
    S-->>A: A1, 9,000원
    A-->>P: 주문이 완료됐다는 답
```

에이전트가 멈추면 결과에 `__interrupt__`가 생겨요. 실행하려던 도구의 이름과 인자가 그 안에 있으니, 관리자에게 보여 줄 승인 화면도 이 값으로 만들어요. 관리자가 결정하면 `Command(resume=…)`에 그 결정을 담아 에이전트를 다시 실행해요.

어디서 멈췄는지는 체크포인터라는 객체에 저장해요. 저장한 대화는 `thread_id`로 찾으니, 멈출 때와 이어 갈 때 같은 값을 넘겨야 해요. 체크포인터는 [5강](../162-langgraph-state)에서 직접 만든 그래프에도 붙여 봐요.

| 결정 | 하는 일 | 쓰는 경우 |
| --- | --- | --- |
| `approve` | 모델이 고른 인자로 실행해요 | 주문 내용이 맞을 때 |
| `edit` | 인자를 고쳐서 실행해요 | 고객은 세 개라고 했는데 모델이 두 개로 골랐을 때 |
| `reject` | 실행하지 않고 이유를 모델에게 알려요 | 재고가 없을 때 |
| `respond` | 실행하지 않고 사람이 쓴 글을 도구 결과로 넘겨요 | 상담원에게 질문하는 도구처럼 사람의 답이 곧 결과일 때 |

같은 주문을 두 번 요청해 첫 번째는 승인하고 두 번째는 거절했더니, `orders.json`에는 승인한 A1만 저장됐어요. 거절하며 적은 "지금은 재고가 떨어졌어요"는 모델에게 전달됐고, 모델은 이 이유로 고객에게 답했어요.

### 실무에서 쓰는 방식 (24~25쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `InMemorySaver`로 멈춘 상태를 메모리에 저장하기 | PostgreSQL 같은 데이터베이스에 저장하기 | 서버를 다시 켜면 승인을 기다리던 주문이 모두 사라져요 | [6강](../163-langgraph-interrupt)에서 `PostgresSaver`로 바꿔요 |
| 호출할 때마다 새 번호로 주문 저장하기 | 요청마다 [멱등 키](../178-retry-idempotency)를 보내 같은 주문을 한 번만 저장하기 | 응답이 끊겨 다시 요청하면 같은 주문이 두 건 생겨요 | `orders.json`을 지우지 않고 `approval.py`를 한 번 더 실행해 보세요 |
| 코드에 적어 둔 결정으로 승인하기 | 로그인한 관리자인지 확인하고, 누가 언제 정했는지 기록하기 | 잘못 나간 주문을 누가 승인했는지 찾을 수 없어요 | 결정을 출력하는 줄에 시각을 더해 보세요 |
| 질문 하나에 도구를 두 번까지만 쓰기 | `thread_limit`으로 대화 전체의 횟수도 제한하기 | 한 고객이 질문을 계속 보내면 그때마다 도구를 두 번까지 또 실행해요 | `limits.py`의 `run_limit`을 3으로 바꿔 세 가격이 모두 나오는지 보세요 |

- LangChain 문서에서는 운영 환경이라면 승인을 기다리는 상태를 데이터베이스에 저장하는 체크포인터를 쓰라고 해요([사람 승인 문서](https://docs.langchain.com/oss/python/langchain/human-in-the-loop)).
- `thread_limit`을 쓰려면 앞에서 센 횟수를 저장할 체크포인터도 넣어야 해요. `exit_behavior`를 `"error"`로 정하면 한도를 넘었을 때 예외가 나요([미들웨어 문서](https://docs.langchain.com/oss/python/langchain/middleware/built-in)).
- 한 사람이 많은 주문을 승인하면 내용을 읽지 않고 누르기 쉬워요. 금액이나 수량이 기준을 넘는 주문만 승인받게 하고, 나머지는 재고와 한도를 코드로 검사해요.
- 이 강의에서 다루지 않은 것: 승인 화면과 알림 만들기, 오래된 요청의 만료 처리, 개인정보를 가리거나 대화를 요약하는 미들웨어.

### 장단점 (25쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 프롬프트에 규칙 적기 | 코드를 바꾸지 않고 문장만 고치면 돼요 | 모델이 지키지 않을 수 있어요 |
| 호출 횟수 제한 | 호출이 끝없이 반복돼 요금이 쌓이는 일을 막아요 | 한도를 너무 작게 정하면 평범한 질문에도 다 답하지 못해요 |
| 사람 승인 | 잘못된 주문을 저장하기 전에 막아요 | 고객이 관리자의 확인을 기다려야 하고, 멈춘 상태를 저장할 곳이 필요해요 |

### 선택 기준 (25쪽)

- 가격, 운영 시간, 주문 조회처럼 읽기만 하는 도구는 승인 없이 실행하고 횟수만 제한해요.
- 주문, 결제, 환불, 삭제처럼 데이터나 돈이 바뀌는 도구는 승인을 받아요. 서버가 붙인 `read_only_hint`는 참고만 하고, 도구가 실제로 하는 일을 보고 정해요.
- 분류한 다음 늘 같은 순서로 처리하는 일이라면 에이전트 대신 [5강](../162-langgraph-state)의 그래프로 순서를 정해요.

## 실습

1강의 `shop_tools.py`와 파일 이름이 같고 내용이 다르니 새 폴더에서 시작해요. 다른 프로젝트 안에 있다면 홈 폴더로 나온 뒤 만들어요.

```bash
cd ~ && uv init --no-package langchain-agent
cd langchain-agent
uv add "langchain[mcp]==1.7.0" "langchain-ollama==1.2.0" "mcp==2.4.0"
```

`langchain[mcp]`의 대괄호는 MCP에 필요한 패키지도 함께 설치한다는 뜻이에요. `mcp`는 `shop_server.py`에서 써요. 모델은 1강과 같은 `qwen3:4b-instruct-2507-q4_K_M`이니 Ollama를 켜 둬요.

이 강의의 [src](./src) 폴더에 있는 파이썬 파일 일곱 개를 받아 `langchain-agent` 폴더에 바로 넣어요. `pyproject.toml`이 있는 위치예요. `mcp_agent.py`와 `approval.py`는 명령을 실행한 폴더에서 `shop_server.py`를 찾으니, 명령도 모두 이 폴더에서 실행해요.

`shop_server.py`는 도구 호출과 MCP 3강의 서버에서 주문 번호를 정하는 방법만 바꿨어요. 3강의 서버는 저장된 주문 수에 1을 더해서, A1을 취소하고 A2만 남으면 새 주문도 A2가 돼 기존 주문을 덮어써요. 이번 서버는 저장된 주문 번호 중 가장 큰 수에 1을 더해서 이런 일이 생기지 않아요.

### 1. 도구 만들고 확인하기 (4~6쪽)

[src/shop_tools.py](./src/shop_tools.py)는 1강의 두 함수에 `@tool`을 붙인 파일이에요.

```python
@tool
def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요.

    Args:
        product: 상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요.
    """
```

[src/show_tools.py](./src/show_tools.py)는 도구의 이름, 설명, 인자를 출력해요. `uv run show_tools.py`로 실행하면 타입 힌트 `str`이 `"type": "string"`으로 바뀐 것을 볼 수 있어요. 마지막 줄은 모델을 거치지 않고 `invoke`로 도구만 실행한 결과예요.

```
이름: get_price
설명: 상품 이름을 받아 가격을 알려 줘요.
입력: {"product": {"title": "Product", "type": "string"}}

이름: get_hours
설명: 요일 종류를 받아 수령 창구 운영 시간을 알려 줘요.
입력: {"day": {"title": "Day", "type": "string"}}

직접 호출해 보기: 스프링노트은(는) 4500원이에요.
```

### 2. 에이전트에 도구 연결하기 (7~9쪽)

[src/agent.py](./src/agent.py)는 도구 두 개와 `system_prompt`를 넘겨 에이전트를 만들어요. `system_prompt`는 모델을 호출할 때마다 맨 앞에 붙는 규칙이에요.

```python
agent = create_agent(
    model,
    tools=[get_price, get_hours],
    system_prompt="당신은 '우리 문구'의 안내 도우미예요. 도구로 확인한 내용만 해요체로 답해요.",
)
```

`uv run agent.py`를 실행한 결과예요. 첫 번째 `[ai]` 줄에 `get_price` 호출이 두 개 있고, `id`는 실행할 때마다 달라요.

```
[human] 스프링노트랑 볼펜 하나씩이면 얼마예요?
[ai] [{'name': 'get_price', 'args': {'product': '스프링노트'}, 'id': '0743d10b-9fdf-406f-9a6d-ef8ba1ae3468', 'type': 'tool_call'}, {'name': 'get_price', 'args': {'product': '볼펜'}, 'id': '5fbb1124-258d-4465-8d32-d5107de18fc1', 'type': 'tool_call'}]
[tool] 스프링노트은(는) 4500원이에요.
[tool] 볼펜은(는) 5000원이에요.
[ai] 스프링노트 하나와 볼펜 하나를 함께 구매하면 총 9500원이에요.
```

### 3. MCP 서버의 도구 불러오기 (10~13쪽)

[src/mcp_agent.py](./src/mcp_agent.py)는 쇼핑몰 서버를 실행하고 그 도구를 에이전트에 연결해요.

```python
async with MCPAdapter(Path("shop_server.py")) as adapter:
    tools = await adapter.list_tools()
agent = create_agent(model, tools=tools, system_prompt="…")
result = await agent.ainvoke({"messages": [...]})
```

`uv run mcp_agent.py`를 실행하면 맨 위에 ``LangChainBetaWarning: `langchain.mcp` is in beta.``로 시작하는 경고가 나와요. 오류가 아니니 그대로 진행해요. 경고 아래에는 이 결과가 나와요.

```
불러온 도구: ['get_price', 'get_hours', 'place_order', 'find_order']
[human] 수령 창구는 주말에 몇 시에 열어요?
[ai] [{'name': 'get_hours', 'args': {'day': '주말'}, 'id': '0c42a1a4-adfa-4ce9-a804-ed6c01201ec2', 'type': 'tool_call'}]
[tool] 오전 10시부터 오후 8시까지
[ai] 주말 수령 창구는 오전 10시부터 오후 8시까지 운영이에요!
```

- 서버 코드의 `Literal["평일", "주말"]`도 인자의 조건으로 전달돼요. 모델은 이 두 값 중에서 "주말"을 골랐어요.
- MCP 도구는 비동기 함수예요. 그래서 에이전트도 `invoke` 대신 `await agent.ainvoke(…)`로 실행해요. 도구는 실행할 때마다 서버에 다시 연결하니 `async with`가 끝난 뒤에도 쓸 수 있어요.

인터넷에는 `MultiServerMCPClient`를 쓰는 예제가 많아요. 옛 패키지 `langchain-mcp-adapters`의 코드인데, 이 패키지의 저장소에는 더는 관리하지 않는다고 적혀 있어요(2026-12-22 확인). 아래 두 줄을 바꾸면 나머지 에이전트 코드는 그대로 쓸 수 있어요. 자세한 내용은 [옮기는 방법 문서](https://docs.langchain.com/oss/python/migrate/langchain-mcp-adapters)에 있어요.

| 옛 예제 | 이 강의 |
| --- | --- |
| `client = MultiServerMCPClient({"shop": {"transport": "stdio", …}})` | `async with MCPAdapter(Path("shop_server.py")) as adapter:` |
| `tools = await client.get_tools()` | `tools = await adapter.list_tools()` |

### 4. 호출 횟수 제한하기 (14~17쪽)

[src/limits.py](./src/limits.py)는 상품 세 개의 가격을 물으면서 `exit_behavior`만 바꿔 두 번 실행해요.

```python
middleware=[
    ToolCallLimitMiddleware(run_limit=2, exit_behavior=behavior),  # 도구는 한 번 실행에 두 번까지
    ModelCallLimitMiddleware(run_limit=5),  # 모델은 다섯 번까지
],
```

`uv run limits.py`를 실행한 결과예요. `end`의 마지막 `[ai]` 줄은 모델이 쓴 답이 아니라 미들웨어가 넣은 안내예요.

```
== exit_behavior=end ==
[tool] Tool call limit exceeded. Do not make additional tool calls.
[tool] Execution stopped before this tool call could run because another tool call in the same batch exceeded the limit.
[tool] Execution stopped before this tool call could run because another tool call in the same batch exceeded the limit.
[ai] Tool call limit reached: run limit exceeded (3/2 calls).

== exit_behavior=continue ==
[tool] Tool call limit exceeded. Do not make additional tool calls.
[tool] 형광펜은(는) 4000원이에요.
[tool] 스프링노트은(는) 4500원이에요.
[ai] 형광펜: 4000원  
스프링노트: 4500원  
볼펜: 가격을 확인할 수 없습니다. (도구 호출 제한 발생)
```

### 5. 승인한 주문만 저장하기 (18~23쪽)

[src/approval.py](./src/approval.py)는 쇼핑몰 서버의 도구 네 개 중 `place_order`만 승인을 받게 해요.

```python
agent = create_agent(
    model,
    tools=tools,
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})],
    checkpointer=InMemorySaver(),  # 어디서 멈췄는지 여기에 저장해요.
)
result = await agent.ainvoke({"messages": [...]}, config)
request = result["__interrupt__"][0].value["action_requests"][0]
result = await agent.ainvoke(Command(resume={"decisions": [decision]}), config)
```

실제 서비스에서 버튼으로 받을 결정을 여기서는 `DECISIONS` 목록에 적어 뒀어요. 첫 번째 주문은 승인하고 두 번째는 거절해요. 이전에 저장한 주문이 있으면 번호가 그다음부터 붙으니 `orders.json`을 지우고 실행해요.

```bash
rm -f orders.json
uv run approval.py
```

```
== 주문 1 ==
멈춤: place_order {'product': '스프링노트', 'qty': 2}
관리자 결정: approve
[tool] {"order_id":"A1","product":"스프링노트","qty":2,"total":9000}
[ai] 주문이 완료되었습니다!  
주문 번호: A1  
상품: 스프링노트 2개  
합계: 9000원

== 주문 2 ==
멈춤: place_order {'product': '스프링노트', 'qty': 2}
관리자 결정: reject
[tool] User rejected the tool call for `place_order` with reason: 지금은 재고가 떨어졌어요.
[ai] 죄송해요. 현재 스프링노트의 재고가 부족해서 주문을 처리할 수 없어요. 다른 상품이나 개수를 확인해 보시겠어요?
```

- `cat orders.json`으로 확인하면 `A1` 하나만 있어요. 두 번째 주문은 `place_order`가 실행되지 않아 저장되지 않았어요.
- `decisions`에는 `action_requests`와 같은 개수의 결정을 같은 순서로 넣어요. 고객이 "스프링노트 두 개랑 형광펜 한 개요"라고 해서 모델이 주문 두 개를 한꺼번에 골랐다면 결정도 두 개예요. 하나만 보내면 `ValueError`가 나고 두 주문 모두 실행되지 않아요.
- 주문 1의 답은 "완료되었습니다"라고 해서 `system_prompt`의 해요체 규칙을 어겼어요. 말투를 자동으로 검사하는 함수는 [7강](../164-langsmith)에서 만들어요.

`orders.json`을 지우지 않고 `uv run approval.py`를 한 번 더 실행해 보세요. 똑같은 주문이 A2로 또 저장돼요. 응답이 끊겨 같은 요청을 다시 보낼 때도 이런 중복이 생겨요. 중복을 막는 멱등 키는 [6강](../163-langgraph-interrupt)에서 환불에 적용해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `@tool` | 함수를 도구 객체로 바꾸기 |
| `도구.name`, `도구.description`, `도구.args` | 모델에게 전달되는 이름, 설명, 인자 보기 |
| `도구.invoke({"인자": 값})` | 모델 없이 도구 실행하기 |
| `create_agent(model, tools=[…], system_prompt=…, middleware=[…], checkpointer=…)` | 에이전트 만들기 |
| `MCPAdapter(Path("서버.py"))`, `await adapter.list_tools()` | MCP 서버에 연결하고 도구 불러오기 |
| `await agent.ainvoke(…)` | 에이전트를 비동기로 실행하기 |
| `ToolCallLimitMiddleware(run_limit=2)`, `ModelCallLimitMiddleware(run_limit=5)` | 도구와 모델의 호출 횟수 제한하기 |
| `HumanInTheLoopMiddleware(interrupt_on={"도구 이름": True})` | 도구를 실행하기 전에 멈추기 |
| `result["__interrupt__"]`, `Command(resume={"decisions": [...]})` | 멈춘 내용 보기, 결정을 넘겨 이어 가기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'fastmcp'` | `[mcp]`를 빼고 `langchain`만 설치했어요 | `uv add "langchain[mcp]==1.7.0"`을 실행해요 |
| `FileNotFoundError: Script not found: …/shop_server.py` | 다른 폴더에서 실행했거나 서버 파일이 없어요 | `shop_server.py`가 있는 `langchain-agent` 폴더에서 실행해요 |
| `mcp.shared.exceptions.ConnectionClosedError: Connection closed` | 서버 파일에서 오류가 나 바로 종료됐어요 | `uv run shop_server.py`를 직접 실행해 오류를 확인해요. 아무것도 출력하지 않고 기다리면 정상이니 `Ctrl+C`로 꺼요 |
| `TypeError: 'StructuredTool' object is not callable` | 도구 객체를 함수처럼 호출했어요 | `도구.invoke({"product": "스프링노트"})`로 바꿔요 |
| `RuntimeError: Cannot use Command(resume=...) without checkpointer` | 멈춘 상태를 저장할 체크포인터가 없어요 | `create_agent(…, checkpointer=InMemorySaver())` |
| 승인했는데 주문이 저장되지 않고, `approval.py`가 `IndexError: list index out of range`로 멈춰요 | 이어 갈 때 `thread_id`가 달라서 새 대화가 시작됐어요 | 멈출 때 쓴 `config`를 그대로 넘겨요 |
| `ValueError: Number of human decisions (1) does not match number of hanging tool calls (2).` | 멈춘 도구는 두 개인데 결정을 하나만 보냈어요 | `action_requests`와 같은 개수, 같은 순서로 보내요 |
| 승인 없이 주문이 저장돼요 | `interrupt_on`에 적은 이름이 도구 이름과 달라요 | `[t.name for t in tools]`로 이름을 확인해요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
uv run --with "langchain[mcp]==1.7.0" --with langchain-ollama==1.2.0 --with mcp==2.4.0 tools/gen_responses.py
python3 tools/gen.py slides && python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides langchain-agent-slides.html
node ../tools/export.js slides langchain-agent-slides.pdf
```

- 출력은 2027-01-02에 GitHub Actions의 리눅스 서버(CPU 4개)에서 Ollama 0.40.25로 받았어요. `temperature=0`, `seed=7`이어도 답이 늘 같지는 않아요. 같은 날 `approval.py`를 두 번 실행했을 때 승인한 뒤의 답이 한 번은 "9000원", 한 번은 "9,000원"이었어요.
- 모델을 쓰지 않는 출력(도구 객체의 오류, MCP 도구의 인자, 체크포인터 오류, 고를 수 있는 결정, `__interrupt__` 값, 베타 경고)은 같은 명령으로 `tools/gen_slides_extra.py`를 실행해 `tools/out/161-07.txt`~`161-12.txt`에 저장해요. `161-11`만 모델을 한 번 호출하고, 승인 전에 멈춰서 주문은 저장되지 않아요.
- `langchain.mcp`는 `langchain[mcp]` 1.4.0부터 있어요. 1.7.0을 설치하면 `mcp` 2.4.0과 `fastmcp` 4.2.11이 함께 설치돼요(2026-12-22 확인).
- 서버가 여러 개면 `MCPAdapter`가 도구 이름 앞에 서버 이름을 붙여요(`shop_get_price`). `interrupt_on`에도 그 이름을 적어요.
- 문제 해결의 오류 문구는 2026-12-21과 12-22에 실제로 확인했어요.
- 근거(2027년 1월 3일에 확인): LangChain의 [사람 승인](https://docs.langchain.com/oss/python/langchain/human-in-the-loop), [기본 미들웨어](https://docs.langchain.com/oss/python/langchain/middleware/built-in), [MCP](https://docs.langchain.com/oss/python/langchain/mcp).

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기 →](../162-langgraph-state)

<!-- /curriculum:nav -->
