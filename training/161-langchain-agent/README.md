# LangChain과 LangGraph 4강 · 에이전트와 도구

> 1강에서 `create_agent()`로 도구 고르기 반복을 한 줄로 줄였어요. 이번에는 그 에이전트를 실제로 쓸 만하게 만들어요. `@tool`로 도구를 만들고, 3과목에서 만든 카페 MCP 서버의 도구를 그대로 불러와 쓰고, 미들웨어로 도구 호출 횟수를 막고, 주문 같은 쓰기 도구는 사람이 승인해야 실행되게 해요. 3과목 5강에서 "쓰기 도구는 사람이 확인한다"고 말로 정한 규칙이 여기서 코드가 돼요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/161-langchain-agent/langchain-agent-slides.html) · [PDF 받기](https://axroadmap.com/decks/161-langchain-agent/langchain-agent-slides.pdf) | [LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) | [LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langchain-mcp-adapters` 0.3.2로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- `@tool`로 도구를 만들고, 이름, 설명, 입력 스키마가 어디서 오는지 확인해요.
- `create_agent()`에 도구와 `system_prompt`를 주고, 메시지 기록에서 모델이 도구를 고른 과정을 읽어요.
- `MultiServerMCPClient`로 MCP 서버의 도구를 LangChain 도구로 불러와 에이전트에 줘요.
- `ToolCallLimitMiddleware`, `ModelCallLimitMiddleware`로 에이전트가 멈추지 않고 도는 일을 막아요.
- `HumanInTheLoopMiddleware`로 쓰기 도구 앞에서 멈추고, 승인이나 거절로 이어 가요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 도구 호출과 반복, 도구 설명이 되는 docstring | 도구 호출과 MCP 1강 |
| 데코레이터, `async`와 `await` | 도구 호출과 MCP 2강 |
| 카페 MCP 서버(`cafe_server.py`), `place_order`가 쓰는 `orders.json` | 도구 호출과 MCP 3강 |
| 쓰기 도구는 사람이 확인하기 | 도구 호출과 MCP 5강 |
| `create_agent`, 메시지 종류 | 1강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3 | 1강 에이전트에 빠진 세 가지 |
| 2 · `@tool` | 4~6 | 도구 객체, 이름·설명·입력, `invoke`로 부르기 |
| 3 · 에이전트 | 7~9 | `system_prompt`, 한 번에 도구 두 개, 메시지 기록 읽기 |
| 4 · MCP 도구 불러오기 | 10~13 | `MultiServerMCPClient`와 `ainvoke`, 불러온 도구 네 개, 따라온 스키마, 버전이 달라도 되는 까닭 |
| 5 · 횟수 제한 | 14~17 | 미들웨어가 끼는 자리, `run_limit`, `end`와 `continue` |
| 6 · 사람 승인 | 18~23 | `interrupt_on`과 체크포인터, `__interrupt__` 값, 결정 네 가지, 승인과 거절, `orders.json` 확인 |
| 7 · 오류와 실제 상황 | 24~25 | 체크포인터 없이 이어 가기, 승인을 걸 도구 고르기 |
| 정리 | 26~28 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **도구(tool) 객체**: `@tool`을 붙이면 함수가 이름(`name`), 설명(`description`), 입력 스키마(`args`)를 가진 객체가 돼요. 3과목 1강에서 `convert_function_to_tool`로 손수 만들던 설명을 LangChain이 만들어 줘요.
- **미들웨어(middleware)**: 에이전트 반복의 앞뒤에 끼워 넣는 부품이에요. 모델을 부르기 전, 도구를 실행하기 전 같은 자리에서 검사하고, 막고, 멈춰요. 에이전트 코드를 고치지 않고 `middleware=[…]` 목록에 넣기만 해요.
- **멈춤(interrupt)과 이어 가기**: 사람 승인 미들웨어는 도구를 실행하기 직전에 에이전트를 멈추고 결과에 `__interrupt__`를 담아 돌려줘요. 사람이 정하면 `Command(resume=…)`로 멈춘 자리부터 이어 가요. 멈춘 자리를 기억하려면 체크포인터가 있어야 해요. 체크포인터는 5강에서 자세히 봐요.

| 3과목 (직접) | LangChain |
| --- | --- |
| `Client(…)`로 `list_tools()`, `call_tool()` 뒤 Ollama 도구 모양으로 바꾸기 | `await MultiServerMCPClient(…).get_tools()` |
| `while` 반복, 횟수 세는 변수 | `ToolCallLimitMiddleware(run_limit=…)` |
| "쓰기 도구는 사람이 확인한다"(규칙) | `HumanInTheLoopMiddleware(interrupt_on={"place_order": True})` |

## 실습

이 강의도 프로젝트를 새로 만들어요. 3과목에서 쓰던 `llm-cafe`에는 `mcp` 2.4.0이 있어서, 거기에 설치하면 오류 없이 옛 어댑터 0.3.1이 깔리고 3번 실습이 `ImportError`로 멈춰요. `cafe_tools.py`는 1강 파일과 이름이 같아서, 한 폴더에 넣으면 1강의 `raw_loop.py`도 안 돌아요. 다른 프로젝트 폴더 안에 있다면 홈 폴더로 나온 뒤 만들어요.

```bash
cd ~
uv init --no-package langchain-agent
cd langchain-agent
uv add "langchain==1.7.0" "langchain-ollama==1.2.0" "langchain-mcp-adapters==0.3.2"
```

이 강의 폴더의 [src](./src)에 든 파이썬 파일 일곱 개를 `langchain-agent` 폴더에 바로 넣어요. 3강과 달리 `src` 폴더를 따로 두지 않아요. `mcp_agent.py`와 `approval.py`가 지금 폴더에서 `cafe_server.py`를 찾으니, 명령은 모두 `langchain-agent` 폴더에서 쳐요.

`cafe_server.py`는 3과목 3강 서버에서 주문 번호 짓는 법만 바꿨어요. 3과목 3강 서버는 저장된 주문 수에 1을 더해요. 3과목 5강처럼 A1을 취소해 A2만 남은 `orders.json`이 있으면 새 주문도 A2가 되어 남은 주문을 덮어써요. 그래서 남은 번호 가운데 가장 큰 수에 1을 더해요.

### 1. `@tool`로 도구 만들기

[src/cafe_tools.py](./src/cafe_tools.py)는 1강의 두 함수에 `@tool`만 붙였어요.

```python
from langchain.tools import tool


@tool
def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요.

    Args:
        menu: 메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요.
    """
```

[src/show_tools.py](./src/show_tools.py)로 도구 객체 안을 들여다봐요.

```bash
uv run show_tools.py
```

```
이름: get_price
설명: 메뉴 이름을 받아 가격을 알려 줘요.
입력: {"menu": {"title": "Menu", "type": "string"}}

이름: get_hours
설명: 요일 종류를 받아 영업시간을 알려 줘요.
입력: {"day": {"title": "Day", "type": "string"}}

직접 불러 보기: 라떼은(는) 4500원이에요.
```

- 이름은 함수 이름, 설명은 docstring, 입력은 타입 힌트에서 와요. 3과목 1강과 같은 규칙이에요.
- 도구 객체는 함수처럼 바로 부르지 않고 `invoke({"menu": …})`로 불러요. 모델이 고른 인자가 딕셔너리로 오기 때문이에요.

### 2. 에이전트에 도구 주기

[src/agent.py](./src/agent.py)예요.

```python
agent = create_agent(
    model,
    tools=[get_price, get_hours],
    system_prompt="당신은 '우리 카페'의 안내 도우미예요. 도구로 확인한 내용만 해요체로 답해요.",
)
```

```bash
uv run agent.py
```

```
[human] 라떼랑 레몬 에이드 하나씩이면 얼마예요?
[ai] [{'name': 'get_price', 'args': {'menu': '라떼'}, 'id': '906fab1c-946a-4ea7-af3e-f9b138a595c9', 'type': 'tool_call'}, {'name': 'get_price', 'args': {'menu': '레몬 에이드'}, 'id': '5fa5d150-2857-4ff7-960d-f02707f90c1e', 'type': 'tool_call'}]
[tool] 라떼은(는) 4500원이에요.
[tool] 레몬 에이드은(는) 5000원이에요.
[ai] 라떼 1개는 4500원이고, 레몬 에이드 1개는 5000원이에요.  
총 금액은 4500 + 5000 = 9500원이에요.
```

모델이 첫 `[ai]` 줄에서 `get_price`를 두 번 한꺼번에 골랐어요. 두 결과(`[tool]` 두 줄)를 받은 뒤 마지막 `[ai]` 줄에서 더했어요. 3과목 1강에서 `while`로 짠 반복을 `create_agent`가 대신 돌았어요.

### 3. MCP 서버 도구 불러오기

[src/mcp_agent.py](./src/mcp_agent.py)는 3과목 3강의 카페 서버를 띄우고 그 도구를 에이전트에 줘요.

```python
SERVERS = {
    "cafe": {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", "--quiet", "--with", "mcp==2.4.0", "cafe_server.py"],
    }
}


async def main() -> None:
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()
    agent = create_agent(model, tools=tools, system_prompt="…")
    result = await agent.ainvoke({"messages": [...]})
```

```bash
uv run mcp_agent.py
```

```
불러온 도구: ['get_price', 'get_hours', 'place_order', 'find_order']
[human] 주말에는 몇 시에 열어요?
[ai] [{'name': 'get_hours', 'args': {'day': '주말'}, 'id': '113ae602-a61f-44cf-9849-bc42258b4b50', 'type': 'tool_call'}]
[tool] 오전 10시부터 오후 8시까지
[ai] 주말에는 오전 10시부터 오후 8시까지 열어요!
```

- 서버의 도구 네 개가 그대로 LangChain 도구가 됐어요. `get_hours`의 `Literal["평일", "주말"]`도 스키마에 따라와서 모델이 "주말"로 골랐어요.
- MCP 함수가 `await`로 부르는 함수라서 에이전트도 `invoke` 대신 `ainvoke`로 불러요.
- 서버는 `uv run --with mcp==2.4.0`으로 따로 띄워요. 이 프로젝트에 설치된 `langchain-mcp-adapters` 0.3.2는 `mcp` 1.x만 받아서, 3과목의 `mcp` 2.4.0과 한 프로젝트에 같이 설치할 수 없어요. 서버와 클라이언트는 서로 다른 프로그램이니 각자 자기 버전을 쓰면 돼요. 어댑터 쪽 `mcp` 1.x는 3과목 2강의 2026-07-28판 봉투 대신 옛 2025-11-25판 방식으로 인사하고, `mcp` 2.4.0 서버가 그 판에 맞춰 답해요.
- `--quiet`는 uv가 설치 과정을 찍지 않게 해요. stdio 서버의 화면 출력은 클라이언트와 주고받는 통로라서 조용한 편이 좋아요.

### 4. 도구 호출 횟수 막기

[src/limits.py](./src/limits.py)는 도구 호출을 한 번 실행에 두 번까지로 막고, 같은 질문을 두 방식으로 물어요.

```python
middleware=[
    ToolCallLimitMiddleware(run_limit=2, exit_behavior=behavior),  # 도구는 한 번에 두 번까지
    ModelCallLimitMiddleware(run_limit=5),  # 모델은 다섯 번까지
],
```

```bash
uv run limits.py
```

```
== exit_behavior=end ==
[tool] Tool call limit exceeded. Do not make additional tool calls.
[tool] Execution stopped before this tool call could run because another tool call in the same batch exceeded the limit.
[tool] Execution stopped before this tool call could run because another tool call in the same batch exceeded the limit.
[ai] Tool call limit reached: run limit exceeded (3/2 calls).

== exit_behavior=continue ==
[tool] Tool call limit exceeded. Do not make additional tool calls.
[tool] 아메리카노은(는) 4000원이에요.
[tool] 라떼은(는) 4500원이에요.
[ai] 아메리카노: 4000원  
라떼: 4500원  
레몬 에이드: 가격을 확인할 수 없습니다. 다시 요청해 주시겠어요?
```

- 모델이 세 메뉴 가격을 한꺼번에 골라서 세 번째 호출이 한도를 넘었어요.
- `end`는 그 자리에서 실행을 끝내요. 같이 고른 나머지 두 호출도 실행하지 않고, 마지막 줄은 모델이 아니라 미들웨어가 쓴 안내예요.
- `continue`는 한도 안의 두 호출은 실행하고, 넘은 호출에만 "한도 초과"를 돌려줘요. 모델은 받은 두 가격만 답하고 레몬 에이드는 모른다고 했어요.
- 실제 서비스에서는 비용 때문에 둘 다 걸어 둬요. 모델이 같은 도구를 끝없이 부르는 일은 작은 모델에서 자주 생겨요.

### 5. 주문은 사람이 승인하기

[src/approval.py](./src/approval.py)는 MCP 서버의 `place_order`만 사람 승인을 거치게 해요.

```python
agent = create_agent(
    model,
    tools=tools,
    system_prompt="…",
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"place_order": True})],
    checkpointer=InMemorySaver(),  # 멈춘 자리를 기억해 두는 곳이에요.
)

result = await agent.ainvoke({"messages": [...]}, config)
request = result["__interrupt__"][0].value["action_requests"][0]

result = await agent.ainvoke(Command(resume={"decisions": [decision]}), config)
```

- `interrupt_on`에 없는 도구(`get_price` 등)는 묻지 않고 실행해요.
- `config`의 `thread_id`는 "어느 대화를 이어 가는지"를 가리키는 이름이에요. 멈출 때와 이어 갈 때 같은 값을 줘요.
- 실제 화면이라면 버튼으로 받을 결정을 이 예제에서는 `DECISIONS` 목록에 미리 적어 뒀어요. 첫 주문은 승인, 둘째는 거절이에요.

```bash
uv run approval.py
```

```
== 주문 1 ==
멈춤: place_order {'menu': '라떼', 'qty': 2}
사장님 결정: approve
[tool] {"order_id":"A1","menu":"라떼","qty":2,"total":9000}
[ai] 주문이 완료되었습니다!  
주문 번호: A1  
메뉴: 라떼 2잔  
합계: 9000원  

주문 확인이 완료되었습니다. 😊

== 주문 2 ==
멈춤: place_order {'menu': '라떼', 'qty': 2}
사장님 결정: reject
[tool] User rejected the tool call for `place_order` with reason: 지금은 재료가 떨어졌어요.
[ai] 재료가 부족해서 라떼를 주문할 수 없네요. 다른 메뉴로 변경해도 돼요? 아메리카노나 레몬 에이드이면 도와드릴게요!
```

승인한 주문만 서버에 저장됐는지 `orders.json`을 열어 봐요.

```
{
  "A1": {
    "order_id": "A1",
    "menu": "라떼",
    "qty": 2,
    "total": 9000
  }
}
```

- 승인한 첫 주문은 실행돼서 `A1`이 저장됐어요. 거절한 둘째 주문은 실행되지 않았고, 모델은 거절 이유를 받아 손님에게 다른 메뉴를 권했어요.
- 첫 답이 "완료되었습니다"로 해요체를 벗어나고 이모지까지 붙었어요. 도구가 돌려준 JSON을 읽고 답을 만들면서 말투가 흔들렸어요. 6과목에서 이런 답을 자동으로 잡는 검사를 만들어요.
- 결정은 `approve`, `reject` 말고도 인자를 고쳐서 실행하는 `edit`, 도구를 실행하지 않고 사장님이 직접 답을 주는 `respond`가 있어요(langchain 1.7.0). 손님이 "세 잔"을 말했는데 모델이 두 잔으로 고른 경우 사장님이 고쳐서 승인하는 식이에요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `@tool` | 함수를 도구 객체로 만들기 |
| `도구.name`, `도구.description`, `도구.args`, `도구.invoke({…})` | 도구 정보 보기, 직접 부르기 |
| `create_agent(model, tools=[…], system_prompt=…, middleware=[…], checkpointer=…)` | 에이전트 만들기 |
| `await MultiServerMCPClient({이름: 설정}).get_tools()` | MCP 서버 도구 불러오기 |
| `await agent.ainvoke(…)` | 비동기로 실행 |
| `ToolCallLimitMiddleware(run_limit=2, exit_behavior="end")` | 도구 호출 횟수 제한 |
| `ModelCallLimitMiddleware(run_limit=5)` | 모델 호출 횟수 제한 |
| `HumanInTheLoopMiddleware(interrupt_on={"도구 이름": True})` | 도구 실행 전 사람 승인 |
| `result["__interrupt__"]`, `Command(resume={"decisions": [...]})` | 멈춘 내용 보기, 이어 가기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `Because langchain-mcp-adapters>=0.3.2 depends on mcp>=1.24.0,<2.0.0 … your requirements are unsatisfiable.` | 어댑터와 `mcp` 2.x를 한 프로젝트에 설치하려 했어요 | 서버는 `uv run --with mcp==2.4.0`으로 따로 띄우고, 이 프로젝트에는 `mcp`를 직접 설치하지 않아요 |
| `ImportError: cannot import name 'RequestContext' from 'mcp.shared.context'` | `mcp` 2.x가 있는 프로젝트에 설치해서 옛 어댑터(0.3.1)가 깔렸어요 | 새 프로젝트 `langchain-agent`에서 해요. 쓰던 프로젝트를 고치려면 `uv remove mcp`를 치고 `uv add "langchain-mcp-adapters==0.3.2"`를 쳐요. 이러면 `mcp`가 1.x로 내려가서 3과목 코드는 그 프로젝트에서 안 돌아요 |
| `mcp.shared.exceptions.McpError: Connection closed` | 서버가 뜨자마자 꺼졌어요. 파일 이름이 틀렸거나, 서버 쪽 패키지 설치가 실패했어요 | 터미널에서 `uv run --with mcp==2.4.0 cafe_server.py`를 직접 실행해 오류를 봐요 |
| `RuntimeError: Cannot use Command(resume=...) without checkpointer` | 체크포인터 없이 이어 가려고 했어요 | `create_agent(…, checkpointer=InMemorySaver())` |
| 이어 갔더니 처음부터 다시 물어요 | 멈출 때와 이어 갈 때 `thread_id`가 달라요 | 같은 `config`를 넘겨요 |
| 승인 없이 주문이 실행돼요 | `interrupt_on`의 이름이 도구 이름과 달라요 | `[t.name for t in tools]`로 이름을 확인해요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-mcp-adapters==0.3.2 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 161-langchain-agent
```

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`이에요. 같은 날 같은 설정으로 두 번 돌렸을 때 `agent.py`의 마지막 답 줄바꿈이 달랐어요. `temperature=0`, `seed=7`이어도 글자 하나까지 같다고 약속하지 않아요.
- 작업 컴퓨터는 프록시 설정이 있어야 uv가 패키지를 받아요. MCP stdio 클라이언트는 서버에 `PATH`, `HOME` 같은 몇 개 환경 변수만 넘겨서, `gen_responses.py`는 실행용 복사본에만 `"env"`를 붙여 돌려요. 수강생 컴퓨터에서는 필요 없어요. 수강생이 회사 프록시 뒤에 있으면 같은 이유로 `Connection closed`가 날 수 있어요.
- `langchain-mcp-adapters` 0.3.2(2026-12-21 최신)는 `mcp<2`를 요구해요. 클라이언트 쪽 `mcp`는 1.30.0으로 설치됐고, `mcp` 2.4.0 서버와 연결해 도구 목록과 호출이 모두 됐어요. `ClientSession.initialize()`로 확인한 연결 판은 `2025-11-25`예요. 어댑터가 `mcp` 2.x를 받게 되면 서버 띄우는 줄을 `uv run cafe_server.py`로 줄여요.
- `mcp` 2.4.0이 있는 프로젝트에 버전 없이 `uv add langchain-mcp-adapters`를 치면 0.3.1이 깔리는 것과, 두 명령으로 0.3.2와 `mcp` 1.30.0으로 바뀌는 것은 2026-12-22에 가짜 모델로 확인했어요.
- 문제 해결의 오류 네 줄은 2026-12-21에 실제로 낸 문구예요. 의존성 충돌 문구는 `uv pip compile`로 냈어요.
- 3과목 5강의 도구 오염(tool poisoning) 이야기는 여기서도 그대로예요. 불러온 MCP 도구의 설명은 모델에 그대로 들어가니, 믿는 서버만 연결해요.
- 그 밖의 미들웨어(개인정보 가리기 `PIIMiddleware`, 요약, 모델 바꾸기)는 6과목에서 다뤄요.

슬라이드에만 쓰는 출력(`StructuredTool`과 함수처럼 부를 때의 오류, 불러온 MCP 도구의 스키마, 체크포인터 없이 이어 갈 때의 오류, `interrupt_on`이 붙이는 결정 목록, 멈췄을 때의 `__interrupt__` 값, 어댑터와 `mcp` 2.4.0의 의존성 충돌)은 `tools/gen_slides_extra.py`가 `tools/out/161-07.txt`~`161-12.txt`로 받아요. 주문은 승인 전에 멈춰서 `orders.json`은 생기지 않아요. 작업 컴퓨터에서는 `MCP_PYTHON`에 `mcp` 2.4.0이 설치된 가상 환경의 파이썬을 줘서 서버를 띄웠어요. 의존성 충돌 문구는 uv 0.11.32의 `uv pip compile`로 받았어요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langchain-mcp-adapters==0.3.2 tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langchain-agent-slides.html
node ../tools/export.js slides langchain-agent-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기 →](../162-langgraph-state)

<!-- /curriculum:nav -->
