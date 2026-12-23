## 프레임워크를 쓰면 무엇을 덜 짜고, 무엇은 그대로 짤까요?

[도구 호출 API로 직접 짜기](/ax/tool-calling/)의 루프는 30줄 남짓이었어요. 그런데 운영에 올리려면 대화 기록 저장, 승인에서 멈췄다 이어 가기, 서버 재시작 뒤 복구, 단계별 추적이 따라와요. [채용 공고 모음](/library/jobs/)에도 LangChain, LangGraph가 요건이나 우대 조건으로 나와요. 아래 도해에서 우리 업무에 필요한 기능을 골라, 직접 짤 때와 프레임워크를 쓸 때 각각 무엇을 짜야 하는지 비교해 보세요.

<!-- visual -->

기능을 하나씩 켜 보면 프레임워크가 대신해 주는 일과 그래도 내가 짜야 하는 일이 나뉘어요. LangGraph가 승인 대기 상태를 저장해 줘도, **같은 접수를 두 번 보내지 않는 멱등성 키와 승인 뒤 요청이 바뀌었는지 보는 버전 확인은 여전히 내 코드예요.** 프레임워크는 루프와 상태 저장을 덜어 주지만, 업무 규칙과 권한은 덜어 주지 않아요.

이 강의는 세 도구가 각각 무엇을 하는지 공식 문서로 확인하고, [워크플로우 설계](/ax/workflow/)에서 직접 만든 승인 흐름과 어떻게 대응하는지, 언제 직접 API로 남을지 정해요. 코드는 2026-12-22에 `langchain` 1.7.0, `langgraph` 1.3.5, `langsmith` 0.18.2로 돌렸어요.

---

## 1. 세 도구가 하는 일

| 도구 | 한 줄로 | 공식 문서에서 확인한 핵심 | 이 과정의 비교 대상 |
| :--- | :--- | :--- | :--- |
| LangChain | 모델·도구·에이전트를 같은 인터페이스로 묶는 라이브러리 | `create_agent`로 에이전트를 만들고, 미들웨어(middleware, 모델 호출과 도구 호출 앞뒤에 끼우는 처리)로 승인·요약·호출 횟수 제한을 더해요. 문서는 "LangChain의 에이전트는 LangGraph 위에 만들어졌다"고 적어요 | [도구 호출 API로 직접 짜기](/ax/tool-calling/)의 루프 |
| LangGraph | 오래 걸리고 상태가 있는 에이전트를 위한 낮은 수준의 실행 틀 | 상태(state), 노드, 엣지로 그래프를 짜고, 체크포인터(checkpointer)로 단계마다 상태를 저장해요. `interrupt()`로 멈추고 `Command(resume=...)`로 이어 가요. 문서는 "LangGraph는 LangChain이 없어도 된다"고 적어요 | [워크플로우 설계](/ax/workflow/)의 상태 머신과 체크포인트 |
| LangSmith | 추적과 평가를 하는 플랫폼 | 요청 한 번의 모든 단계를 트레이스(trace)로 남기고, 데이터셋에 평가자를 돌려 실험을 비교해요. 공식 안내는 "어떤 프레임워크나 라이브러리와도 쓸 수 있다"고 적고, OpenTelemetry로도 트레이스를 받아요 | [AX 서비스 운영](/ax/operations/)의 OTel 추적, [평가 설계 심화](/ax/evaluation/)의 평가셋 |

### 2025년 10월 1.0에서 바뀐 것

LangChain과 LangGraph는 2025-10-17에 PyPI에 1.0을 올렸어요. LangChain 1.0 안내 문서에 따르면 `langchain.agents.create_agent`가 예전 `langgraph.prebuilt.create_react_agent`를 대신하고, 예전 체인(chains)·검색기·허브 같은 기능은 `langchain-classic` 패키지로 옮겨졌어요. 인터넷의 예전 튜토리얼 코드가 그대로 돌지 않을 수 있다는 뜻이에요. 버전을 고정하고, 올릴 때는 평가셋으로 전후를 비교해요.

---

## 2. 프레임워크를 들일 때 자주 생기는 실패 다섯 가지

1. **실제로 보낸 프롬프트를 아무도 몰라요** · Anthropic의 「효과적인 에이전트 만들기」 글은 프레임워크가 그 아래 프롬프트와 응답을 가려 디버깅을 어렵게 할 수 있으니, 쓴다면 내부 코드를 이해하라고 적어요. 오안내가 났을 때 모델에 무엇이 들어갔는지 볼 수 없으면 고칠 곳을 못 찾아요. 추적을 먼저 켜요.
2. **메모리 저장소로 운영해요** · LangGraph 문서는 `InMemorySaver`가 메모리에만 저장해서 프로세스가 다시 시작되면 사라진다고 적어요. 승인을 기다리던 대리 접수 `R05`가 배포 한 번에 없어져요. 운영에서는 `PostgresSaver` 같은 영속 체크포인터를 써요.
3. **재개할 때 앞 코드가 다시 돌아요** · LangGraph 문서는 `interrupt()`로 멈췄다가 재개하면 그 노드가 처음부터 다시 실행된다고 경고해요. `interrupt()` 앞에 반품 접수 호출을 두면 승인할 때 접수가 한 번 더 나가요. 쓰기 작업은 승인 뒤의 별도 노드에 두고, 그래도 멱등성 키를 붙여요.
4. **같은 스레드 번호를 안 써요** · 단기 메모리와 멈춘 지점은 `thread_id` 단위로 저장돼요. 재개 요청에 다른 `thread_id`를 넣으면 저장된 상태가 없는 새 스레드로 시작해요. 4절 코드에서는 `KeyError: 'ticket_id'`가 나고, 원래 `R05`는 계속 승인 대기로 남아요.
5. **트레이스에 고객 원문이 밖으로 나가요** · 트레이스에는 입력과 출력이 그대로 담겨요. 관리형 LangSmith로 보내면 [기업 환경과 보안](/ax/enterprise/)에서 막았던 계좌번호가 섞인 문의가 외부로 나갈 수 있어요. LangSmith 문서는 클라우드, 하이브리드, 자체 호스팅(self-hosted, 자사 인프라에서 운영) 세 가지를 안내하고, 자체 호스팅은 Enterprise 플랜 추가 기능이에요. 무엇을 남길지와 어디에 둘지를 먼저 정해요. 값을 빼거나 가리는 방법은 6절에 있어요.

---

## 3. 직접 짠 도구 루프를 `create_agent`로 옮기면

[도구 호출 API로 직접 짜기](/ax/tool-calling/)의 루프를 LangChain의 `create_agent`로 옮겨 봐요. 아래 코드와 출력은 2026-12-22에 `langchain` 1.7.0으로 돌렸어요. API 키가 없어도 돌아가게 모델 자리에는 정해 둔 답을 내는 가짜를 넣었어요.

연습 폴더를 만들고 두 패키지를 넣어요.

```bash
uv init framework-lab
cd framework-lab
uv add langchain==1.7.0 langgraph==1.3.5
```

가짜 모델은 `scripted_model.py`로 저장해요.

```python
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self  # 정해 둔 답만 내니 도구 정의는 보지 않아요

def call(name: str, **args) -> AIMessage:
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": f"call-{name}"}])

def scripted(*answers) -> ScriptedModel:
    return ScriptedModel(messages=iter(answers))
```

에이전트는 같은 폴더에 `returns_agent.py`로 저장하고 `uv run returns_agent.py`로 돌려요.

```python
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.messages import AIMessage
from langchain.tools import ToolRuntime, tool
from scripted_model import call, scripted

ORDERS = {"O-22": ("C-100", ["C"]), "O-99": ("C-200", ["Z"])}  # 주문 주인, 반품 ID
PICKUPS = {"C": ("C-100", "7월 4일 오후 1시~4시"), "Z": ("C-200", "수거 완료")}

@dataclass
class Login:
    customer_id: str  # 앱이 로그인 정보에서 꺼낸 값

def read(table: dict, key: str, login: Login):
    owner, value = table[key]
    if owner != login.customer_id:
        raise PermissionError("forbidden")  # 모델에게 돌려주지 않고 멈춰요
    return value

@tool
def list_returns(order_id: str, runtime: ToolRuntime[Login]) -> list[str]:
    """주문 한 건에 걸린 반품 ID 목록을 조회해요. 읽기 전용이에요."""
    return read(ORDERS, order_id, runtime.context)

@tool
def get_pickup_status(return_id: str, runtime: ToolRuntime[Login]) -> str:
    """반품 ID로 수거 일정을 조회해요. 읽기 전용이에요."""
    return read(PICKUPS, return_id, runtime.context)

model = scripted(
    call("list_returns", order_id="O-22"),
    call("get_pickup_status", return_id="C"),
    AIMessage("반품 C는 7월 4일 오후 1시~4시에 수거해요."),
)
agent = create_agent(
    model=model,  # 실제로는 "anthropic:모델 이름"처럼 적어요
    tools=[list_returns, get_pickup_status],
    context_schema=Login,
    middleware=[ModelCallLimitMiddleware(run_limit=4, exit_behavior="error")],
)
question = {"messages": [{"role": "user", "content": "O-22 반품은 언제 수거해요?"}]}
result = agent.invoke(question, context=Login("C-100"))
for message in result["messages"]:
    print(message.type, "|", message.text or message.tool_calls)
```

```
human | O-22 반품은 언제 수거해요?
ai | [{'name': 'list_returns', 'args': {'order_id': 'O-22'}, 'id': 'call-list_returns', 'type': 'tool_call'}]
tool | ["C"]
ai | [{'name': 'get_pickup_status', 'args': {'return_id': 'C'}, 'id': 'call-get_pickup_status', 'type': 'tool_call'}]
tool | 7월 4일 오후 1시~4시
ai | 반품 C는 7월 4일 오후 1시~4시에 수거해요.
```

`for`와 `messages.append`가 사라졌어요. 앞 강의의 코드와 하나씩 견줘 봐요.

| 앞 강의에서 짠 것 | `create_agent`로 옮기면 |
| :--- | :--- |
| 응답과 도구 결과를 `messages`에 이어 붙이기 | 대신해요. 오간 메시지는 `result["messages"]`에 모두 남아요 |
| `tool_use_id`로 결과 짝 맞추기 | 대신해요 |
| 도구 정의 쓰기 | 함수의 설명 문장과 인자 형식에서 만들어요. 설명을 자세히 쓰는 일은 그대로예요 |
| 루프 상한 `MAX_STEPS` | `ModelCallLimitMiddleware`에 횟수를 적어요 |
| 고객 번호 넘기기, 주문 주인 확인 | 직접 짜요. `context`는 값을 나르는 길이고, 대조는 `read()`가 해요 |
| `stop_reason`으로 잘린 답 거르기 | 직접 짜요. 잘린 응답도 마지막 메시지로 그대로 돌아와요 |

마지막 두 줄은 옮긴 뒤에도 그대로 있어야 해요. `context=Login("C-200")`으로 바꿔 돌리면 `read()`가 `PermissionError: forbidden`으로 멈춰요. 고객 번호는 `runtime`으로 들어와서 모델이 보는 도구 정의에는 `order_id`만 나와요. Anthropic 모델을 쓴다면 답을 내보내기 전에 `result["messages"][-1].response_metadata["stop_reason"]`이 `end_turn`인지도 봐요.

횟수 제한은 두 가지를 구분해요. `ToolCallLimitMiddleware`는 기본값으로 두면 넘친 도구 호출만 막고 모델은 계속 불러요. 모델 호출을 멈추려면 `ModelCallLimitMiddleware`를 써요. 이것도 기본값이면 `Model call limits exceeded: run limit (4/4)`라는 글을 마지막 답으로 돌려줘요. 고객에게 그대로 나가지 않게 위 코드처럼 `exit_behavior="error"`로 두고 인계로 넘겨요.

### 쓰기 도구는 사람이 고르게 해요

상태를 바꾸는 도구에는 `HumanInTheLoopMiddleware`를 붙여요. 문서는 사람 승인에 체크포인터가 꼭 필요하다고 적어요. 안에서는 4절에서 볼 LangGraph의 interrupt를 써요. `approval_agent.py`로 저장해 돌려요.

```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.messages import AIMessage
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from scripted_model import call, scripted

cancelled = []

@tool
def cancel_return(return_id: str) -> str:
    """반품 한 건을 취소해요. 상태를 바꾸는 도구예요."""
    cancelled.append(return_id)
    return f"{return_id} 취소됨"

agent = create_agent(
    model=scripted(call("cancel_return", return_id="A"), AIMessage("담당자가 확인한 뒤 다시 안내할게요.")),
    tools=[cancel_return],
    middleware=[HumanInTheLoopMiddleware(
        interrupt_on={"cancel_return": {"allowed_decisions": ["approve", "reject"]}},
    )],
    checkpointer=InMemorySaver(),
)
config = {"configurable": {"thread_id": "R05"}}
paused = agent.invoke({"messages": [{"role": "user", "content": "셔츠 하나만 취소해 주세요"}]}, config)
request = paused["__interrupt__"][0].value["action_requests"][0]
print(request["name"], request["args"], cancelled)

decision = {"type": "reject", "message": "A와 B 중 어느 건인지 고객에게 먼저 물어봐 주세요."}
done = agent.invoke(Command(resume={"decisions": [decision]}), config)
print(done["messages"][-2].text)
print(done["messages"][-1].text, cancelled)
```

```
cancel_return {'return_id': 'A'} []
User rejected the tool call for `cancel_return` with reason: A와 B 중 어느 건인지 고객에게 먼저 물어봐 주세요.
담당자가 확인한 뒤 다시 안내할게요. []
```

모델은 `A`를 취소하겠다고 했지만 담당자가 거절해서 `cancelled`는 끝까지 비어 있어요. 거절한 까닭은 도구 결과 자리에 들어가 모델이 읽어요. 고를 수 있는 결정은 네 가지예요. `approve`는 그대로 실행하고, `edit`는 인자를 고쳐 실행해요. `reject`는 실행하지 않고 거절했다고 알려요. `respond`는 실행하지 않고 사람이 쓴 글을 도구 결과로 넣어요. `respond`로 넣은 글은 성공한 결과로 표시되니, 쓰기 도구를 막을 때는 `reject`를 써요.

진짜 모델로 돌리는 과정은 [LangChain과 LangGraph 4강](/chapters/161-langchain-agent/)에서 이어져요.

---

## 4. 직접 짠 승인 흐름을 LangGraph로 옮기면

[워크플로우 설계](/ax/workflow/)의 대리 반품 접수를 LangGraph로 쓰면 아래처럼 돼요. 모양은 LangGraph의 그래프 API, 체크포인트, interrupt 문서를 따랐어요. 아래 코드와 출력은 2026-12-22에 `langgraph` 1.3.5로 돌려서 옮겼어요. 맨 위의 `order_versions`, `read_request_version()`, `submit_return()`은 주문 시스템과 접수 API 자리에 둔 가짜예요. 실제로는 사내 DB나 API를 부르고, 접수는 「워크플로우 설계」의 `submit_action()`처럼 멱등성 키로 한 번만 해요.

```python
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

# 주문 시스템과 접수 API를 흉내 낸 부분이에요. 실제로는 DB나 사내 API를 불러요.
order_versions = {"R05": 1}
receipts = {}

def read_request_version(ticket_id: str) -> int:
    return order_versions[ticket_id]

def submit_return(action_key: str, ticket_id: str) -> str:
    return receipts.setdefault(action_key, "B-71")  # 같은 키로 다시 불러도 접수는 하나예요

class State(TypedDict):
    ticket_id: str
    action_key: str      # 멱등성 키 K1
    request_version: int
    decision: dict
    receipt: str

def ask_approval(state: State):
    # 재개하면 이 노드가 처음부터 다시 돌아요. 여기에는 쓰기 작업을 두지 않아요.
    decision = interrupt({"ticket_id": state["ticket_id"], "version": state["request_version"]})
    return {"decision": decision}

def route(state: State):
    return "submit" if state["decision"].get("approved") else END

def submit(state: State):
    # state["request_version"]은 그래프를 시작할 때 저장한 값이에요. 기다리는 동안 바뀐 것을 몰라요.
    # 접수 직전에 주문 시스템에서 버전을 다시 읽어, 승인한 버전과 같은지 직접 확인해요.
    approved = state["decision"]["version"]
    current = read_request_version(state["ticket_id"])
    if approved != current:
        raise ValueError(f"stale approval: approved={approved}, current={current}")
    return {"receipt": submit_return(state["action_key"], state["ticket_id"])}

builder = StateGraph(State)
builder.add_node("ask_approval", ask_approval)
builder.add_node("submit", submit)
builder.add_edge(START, "ask_approval")
builder.add_conditional_edges("ask_approval", route)
builder.add_edge("submit", END)
graph = builder.compile(checkpointer=InMemorySaver())  # 운영에서는 영속 체크포인터

config = {"configurable": {"thread_id": "R05"}}
request = {"ticket_id": "R05", "action_key": "K1", "request_version": 1, "decision": {}, "receipt": ""}
first = graph.invoke(request, config)
print(first["__interrupt__"][0].value)  # 담당자에게 보여 줄 승인 요청

done = graph.invoke(Command(resume={"approved": True, "version": 1}), config)
print(done["receipt"])
```

```
{'ticket_id': 'R05', 'version': 1}
B-71
```

### 기다리는 동안 요청이 바뀌면

승인은 며칠 뒤에 올 수 있어요. 그사이 고객이 주소를 바꾸면 주문 시스템의 버전은 2가 돼요. 하지만 체크포인트에 저장된 `state["request_version"]`은 그래프를 시작할 때 넣은 1 그대로예요. 위 코드에서 마지막 두 줄을 아래처럼 바꿔 돌리면 버전 1 승인이 접수 직전에 막혀요.

```python
order_versions["R05"] = 2  # 기다리는 동안 고객이 주소를 바꿨어요
done = graph.invoke(Command(resume={"approved": True, "version": 1}), config)
```

오류 출력의 끝부분이에요. `receipts`는 빈 채로 남아요.

```
ValueError: stale approval: approved=1, current=2
```

`submit`에서 승인 버전을 `state["request_version"]`과 비교하면 1과 1이라 검사를 통과하고, 버전 1에 한 승인으로 버전 2 요청이 접수돼요. LangGraph의 interrupt 문서도 오래 멈춘 뒤에는 쓰기 작업 전에 바깥 상태를 다시 읽으라고 적어요(확인일 2026-12-22). 막힌 뒤에는 `request_version`을 2로 넣어 그래프를 처음부터 다시 실행하고, 바뀐 내용으로 승인을 새로 받아요.

버전을 다시 읽은 뒤 접수하기 직전에 요청이 바뀔 수도 있어요. 이 틈까지 막으려면 승인한 버전을 접수하는 쪽에 함께 넘겨요. 그쪽에서 「워크플로우 설계」의 조건부 `UPDATE`처럼 버전이 같을 때만 접수하게 해요.

### 줄어드는 것과 남는 것

| 「워크플로우 설계」에서 직접 짠 것 | LangGraph에서 | 그래도 직접 짜는 것 |
| :--- | :--- | :--- |
| `PENDING_APPROVAL` 저장 후 중단 | `interrupt()`와 체크포인터 | 담당자 화면과 승인 기록(누가, 언제) |
| 재시작 뒤 상태 복구 | 영속 체크포인터와 같은 `thread_id` | 체크포인트 DB의 백업·보존 기간 |
| 동작 번호 `K1`로 중복 접수 막기 | 없음 | 멱등성 키와 서버 쪽 중복 검사 |
| 승인 뒤 요청 변경(`approved_version`) | 없음 | 접수 직전에 주문 시스템의 버전을 다시 읽어 승인한 버전과 비교 |
| 부분 실패 뒤 보상 | 없음(노드로 짤 수는 있어요) | 보상 함수와 그 멱등성 |

상태와 분기를 처음부터 만들어 보려면 [LangChain과 LangGraph 5강](/chapters/162-langgraph-state/)을, 멈췄다 이어 가는 예를 더 보려면 [6강](/chapters/163-langgraph-interrupt/)을 봐요.

---

## 5. 상태와 메모리: 무엇을 얼마나 오래 기억할까

LangGraph 문서는 메모리를 두 가지로 나눠요.

| 종류 | 범위 | LangGraph에서 | 운영에서 정할 것 |
| :--- | :--- | :--- | :--- |
| 단기 메모리 | 한 대화(스레드) 안 | 체크포인터가 스레드마다 메시지와 상태를 저장해요. 메시지 목록은 `add_messages` 리듀서(reducer, 새 값을 기존 상태에 합치는 규칙)로 이어 붙여요 | 대화가 길어지면 자르기(`trim_messages`)나 요약(`SummarizationMiddleware`). 승인 범위, 금지 행동, 아직 안 끝난 ID는 자르지 않아요 |
| 장기 메모리 | 여러 대화에 걸쳐 | 스토어(Store)에 네임스페이스(사용자별로 나눈 저장 구역, 예: 고객 번호와 메모리 종류)와 키로 저장하고 검색해요. 의미 검색을 하려면 임베딩 설정이 필요해요 | 저장 목적, 출처, 정정·삭제 방법, 열람 권한 |

[에이전트 시스템 문서](/roadmap/agent-systems/)는 업무 원본과 에이전트 메모리를 구분하고, 모델 요약을 검증 없이 장기 사실로 저장하지 말라고 해요. “이 고객은 늘 반품 배송비 면제”를 메모리에 남기면, 그 문장이 규정보다 먼저 답에 쓰여요. 면제 여부는 원천 시스템을 조회하고, 메모리에는 선호(예: 연락 시간대)처럼 틀려도 피해가 작은 것만 둬요. 메모리에 저장된 글도 사용자가 쓴 입력이라 [위협 모델과 권한 매트릭스](/ax/threat-model/)의 프롬프트 인젝션 대상이에요.

---

## 6. LangSmith로 추적하고 평가하기

### 추적 켜기

LangChain 에이전트는 환경 변수 두 개로 트레이스를 남겨요. LangChain을 쓰지 않는 코드는 함수에 `@traceable`을 붙이거나 공급사 클라이언트를 감싸요.

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY="발급받은 키"
```

```python
import anthropic
from langsmith import traceable
from langsmith.wrappers import wrap_anthropic

client = wrap_anthropic(anthropic.Anthropic())  # 모델 호출이 트레이스에 남아요

@traceable(run_type="tool")
def get_pickup_status(return_id: str) -> dict:
    ...
```

이대로 켜면 입력과 출력이 모두 LangSmith로 나가요. 글을 아예 보내지 않으려면 환경 변수 두 개를 더해요. 단계 이름, 걸린 시간, 오류 여부는 그대로 남아요.

```bash
export LANGSMITH_HIDE_INPUTS=true
export LANGSMITH_HIDE_OUTPUTS=true
```

문의 글은 보면서 계좌번호만 가리려면 규칙을 만들어 `Client`에 넘겨요.

```python
from langsmith import Client, traceable
from langsmith.anonymizer import create_anonymizer

hide_account = create_anonymizer([{"pattern": r"\d{2,6}-\d{2,6}-\d{2,6}", "replace": "<계좌번호>"}])
print(hide_account({"message": "환불은 110-234-567890으로 보내 주세요"}))

client = Client(anonymizer=hide_account)

@traceable(client=client)
def classify(message: str) -> dict:
    return {"label": "검토", "evidence": message}
```

```
{'message': '환불은 <계좌번호>으로 보내 주세요'}
```

이 컴퓨터에 띄운 가짜 수집 서버로 트레이스를 보내 봤어요(2026-12-22). 그냥 켰을 때는 계좌번호가 입력과 출력에 한 번씩 담겨 나갔어요. 환경 변수 두 개를 켜면 문의 글이 통째로 빠지고, 규칙을 넘기면 두 곳 모두 `<계좌번호>`로 바뀌어요. 이 규칙은 붙임표 없이 쓴 번호를 놓쳐요. 실제 문의에서 번호가 적힌 모양을 모아 규칙을 시험해요.

오류 글은 두 방법이 달랐어요. `raise ValueError("분류 실패: " + message)`처럼 오류에 문의를 넣으면, 규칙은 오류 글도 가렸지만 환경 변수 두 개만 켰을 때는 계좌번호가 그대로 나갔어요. 오류에는 문의 글 대신 문의 번호를 적어요.

이미 OpenTelemetry로 추적하고 있다면 LangSmith 문서의 OTLP(OpenTelemetry 데이터를 보내는 표준 형식) 엔드포인트로 같은 트레이스를 보낼 수 있어요. 반대로 LangSmith 없이 [AX 서비스 운영](/ax/operations/)의 OTel 추적만 써도 돼요. 무엇을 쓰든 트레이스에 버전, 지연, 비용, 결과, 폴백 사유를 남기는 기준은 같아요.

### 평가 실험 돌리기

LangSmith 평가 문서는 데이터셋(입력과 기대 출력), 평가 대상 함수, 평가자(사람·코드·LLM 심판·두 결과 비교)를 넣어 `client.evaluate()`로 실험을 돌려요. 배포 전 데이터셋으로 하는 오프라인 평가와 운영 트레이스에 하는 온라인 평가를 나눠요.

문의 두 건으로 분류기 두 버전을 견줘 봐요. 첫 버전은 “포장”이 들어 있으면 안내로 보내요. 두 번째 버전은 “찢어”나 “환불”이 있으면 먼저 검토로 보내요. 두 버전이 각각 어떤 문의에서 떨어질지 예상한 뒤, 3절의 연습 폴더에 `ls_eval.py`로 저장해 돌려 보세요. `langsmith`는 `langchain`을 넣을 때 함께 설치돼요.

```python
from datetime import datetime, timezone
from uuid import uuid4

from langsmith import Client
from langsmith.schemas import Example

DATASET = [
    {"inputs": {"message": "반품할 때 포장은 어떻게 하나요?"}, "outputs": {"expected": "안내"}},
    {"inputs": {"message": "포장이 찢어진 채 왔어요. 환불되나요?"}, "outputs": {"expected": "검토"}},
]

def first_version(inputs: dict) -> dict:
    return {"label": "안내" if "포장" in inputs["message"] else "검토"}

def second_version(inputs: dict) -> dict:
    risky = any(word in inputs["message"] for word in ("찢어", "환불"))
    return {"label": "검토"} if risky else first_version(inputs)

def no_wrong_auto_answer(inputs: dict, outputs: dict, reference_outputs: dict) -> bool:
    # 정답이 '검토'인데 '안내'로 자동 처리하면 실패예요
    return not (reference_outputs["expected"] == "검토" and outputs["label"] == "안내")

if __name__ == "__main__":
    client = Client(api_key="local")  # 계정이 있으면 Client()로 바꿔요
    now = datetime.now(timezone.utc)
    examples = [Example(id=uuid4(), dataset_id=uuid4(), created_at=now, **row) for row in DATASET]
    for target in (first_version, second_version):
        results = client.evaluate(target, data=examples, evaluators=[no_wrong_auto_answer], upload_runs=False)
        for row in results:
            score = row["evaluation_results"]["results"][0].score
            print(target.__name__, "통과" if score else "실패", row["run"].outputs["label"], row["example"].inputs["message"])
```

```
first_version 통과 안내 반품할 때 포장은 어떻게 하나요?
first_version 실패 안내 포장이 찢어진 채 왔어요. 환불되나요?
second_version 통과 안내 반품할 때 포장은 어떻게 하나요?
second_version 통과 검토 포장이 찢어진 채 왔어요. 환불되나요?
```

실험 이름이 적힌 줄과 경고는 뺐어요. `upload_runs=False`로 두면 계정 없이 내 컴퓨터에서만 점수를 매겨요. 아직 베타 기능이에요. 이 평가자는 위험한 자동 처리만 봐요. “안내”가 정답인 문의를 모두 “검토”로 보내도 통과하니, 맞힌 비율을 보는 평가자를 함께 둬요.

계정이 있으면 데이터셋을 LangSmith에 올리고 `data`에 그 이름을 적어요. 그러면 버전마다 실험이 쌓여 화면에서 나란히 비교할 수 있어요. 이 강의에서는 계정 없이 할 수 있는 데까지만 돌렸어요. 데이터셋을 올리는 코드와 화면은 [LangChain과 LangGraph 7강](/chapters/164-langsmith/)에 있어요.

LLM 심판을 쓸 때는 [평가 설계 심화](/ax/evaluation/)의 규칙이 그대로예요. 사람 합의 표본과 먼저 비교해 일치도를 확인하기 전까지 심판 점수로 배포를 결정하지 않아요.

---

## 7. 직접 API로 남을까, 프레임워크로 갈까

| 상황 | 직접 API | LangChain `create_agent` | LangGraph |
| :--- | :--- | :--- | :--- |
| 도구 두세 개, 몇 단계로 끝나는 조회 | 맞아요. 코드가 짧고 보낸 내용이 다 보여요 | 미들웨어가 필요하면 검토 | 과해요 |
| 공급사를 바꿔 가며 비교 | 공급사마다 메시지 형식을 맞춰야 해요 | 모델 이름만 바꿔 같은 코드로 비교하기 쉬워요 | LangChain과 함께 써요 |
| 승인에서 멈췄다가 며칠 뒤 이어 감 | 상태 테이블과 재개 로직을 직접 짜요(「워크플로우 설계」) | `HumanInTheLoopMiddleware` + 체크포인터 | `interrupt()` + 영속 체크포인터 |
| 고정 단계와 에이전트 단계가 섞인 흐름 | 직접 짜면 분기가 늘어요 | 표현하기 어려워요 | 노드와 조건 엣지로 그대로 그려요 |
| 팀에 프레임워크를 아는 사람이 없음 | 맞아요 | 업그레이드 때 깨질 위험을 감당할 사람이 필요해요 | 같아요 |

LangChain 문서의 제품 안내는 빠르게 에이전트를 만들 때 LangChain, 실행 흐름을 세밀하게 다뤄야 할 때 LangGraph를 쓰라고 적어요. LangChain 창업자의 블로그 글(2025-04-20)도 기능이 필요 없거나 직접 만들고 싶다면 프레임워크가 필요 없을 수 있다고 적어요. 어느 쪽을 골랐든 선택 이유, 버전, 대신 짠 기능을 **프레임워크 선택 기록**에 남겨요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

1. 위 도해에서 우리 업무에 필요한 기능만 켜고, 표의 “직접 API로 짤 때” 칸과 “프레임워크를 쓸 때” 칸을 비교해요. 도해 아래 “어느 쪽이든 직접 짜는 것” 수도 적어요.
2. 아래 칸으로 **프레임워크 선택 기록**을 써요.
   - 업무와 단계 수, 승인 여부
   - 고른 방식(직접 API, LangChain, LangGraph, 섞어 쓰기)과 이유
   - 버전과 올릴 때 다시 돌릴 평가셋
   - 프레임워크가 해 주지 않아서 직접 짜는 것(멱등성 키, 버전 확인, 권한 검사 등)
   - 트레이스를 보낼 곳과 거기에 남기지 않을 값
3. 아래 두 상황에서 무엇이 잘못됐는지 한 줄로 적어요.
   - 승인 노드 안에서 `submit_return()`을 부른 뒤 `interrupt()`로 승인을 받았어요.
   - 고객별 장기 메모리에 “VIP라 배송비 면제”를 모델 요약으로 저장했어요.

<details>
<summary>풀이 확인하기</summary>

1. 답은 팀마다 달라요. “승인에서 멈췄다가 며칠 뒤 이어 가기”나 “서버가 다시 시작돼도 진행 상태 유지”를 켰다면 직접 API 칸에서 짤 양이 크게 늘어요. 그래도 멱등성 키와 버전 확인은 어느 쪽이든 직접 짜요.
2. 답은 팀마다 달라요. “대신 짠 기능” 칸이 비어 있다면 프레임워크가 무엇을 하지 않는지 아직 확인하지 않은 거예요.
3. 첫째, 재개하면 노드가 처음부터 다시 돌아서 접수가 두 번 나가요. 접수는 승인 뒤 별도 노드로 옮기고 멱등성 키를 붙여요. 둘째, 면제 여부는 원천 시스템의 사실이에요. 모델 요약을 장기 사실로 저장하면 규정과 어긋나도 계속 답에 쓰여요.

</details>

---

## Tier 2 · 엔지니어링 트랙

이 강의에는 새 코드 랩이 없어요. 이 사이트에 프레임워크를 설치하지 않았으니, 3절에서 만든 연습 폴더에서 해요.

1. `labs/08-hitl-workflows/solution/workflow_engine.py`를 열고, 4절의 대응 표에서 “그래도 직접 짜는 것” 칸에 해당하는 함수를 찾아 이름을 적어요.
2. 4절의 그래프에서 담당자가 `{"approved": False, "reason": "반품 기한 초과"}`로 반려하면 어디로 가는지 따라가요. 반려 사유를 기록하는 노드를 더한다면 어디에 엣지를 걸지 그려요.
3. [고객 문의 처리 실습](/ax/projects/support/#practice)의 `tickets.csv`(문의 원문 `message`)와 `answers.csv`(정답 `expected`)로 LangSmith 데이터셋을 만든다고 가정하고, 6절의 `no_wrong_auto_answer` 말고 평가자 하나를 더 써요. 모델이 낸 근거 문장이 문의 원문에 그대로 있는지 보는 평가자예요.

<details>
<summary>1번 풀이 예시</summary>

| 그래도 직접 짜는 것 | 랩 08의 함수 |
| :--- | :--- |
| 승인 기록(누가, 언제) | `record_decision()`이 담당자, 사유, 시각을 `approval_events`에 남겨요 |
| 멱등성 키와 중복 검사 | `submit_action()`이 같은 `action_key`의 기존 결과를 돌려줘요 |
| 승인한 버전 확인 | `resume_action()`이 승인한 버전과 지금 버전을 비교해요. 요청을 고치면 `update_request_payload()`가 버전을 올려요 |
| 보상과 그 멱등성 | `compensate()` |
| DB의 백업·보존 기간 | 함수가 없어요. 랩은 SQLite 파일 하나만 만들어요. 운영에서 따로 정해야 해요 |

</details>

<details>
<summary>2번 풀이 예시</summary>

`route`가 `END`를 돌려줘서 `submit`을 거치지 않고 끝나요. 마지막 줄을 아래처럼 바꿔 돌리면 확인할 수 있어요.

```python
done = graph.invoke(Command(resume={"approved": False, "reason": "반품 기한 초과"}), config)
print(repr(done["receipt"]), done["decision"], receipts)
```

```
'' {'approved': False, 'reason': '반품 기한 초과'} {}
```

접수는 나가지 않았지만 오류도 알림도 없이 조용히 끝나요. 반려를 기록하려면 `route`가 `END` 대신 새 노드의 이름을 돌려주게 하고, 그 노드에서 `END`로 엣지를 걸어요. 아래는 `route`를 바꾸고 `builder`를 만든 다음에 더할 줄이에요.

```python
rejections = []

def record_rejection(state: State):
    rejections.append((state["ticket_id"], state["decision"]["reason"]))  # 실제로는 DB에 남겨요
    return {}

def route(state: State):
    return "submit" if state["decision"].get("approved") else "record_rejection"

builder.add_node("record_rejection", record_rejection)
builder.add_edge("record_rejection", END)
```

다시 돌리면 `rejections`에 `('R05', '반품 기한 초과')`가 남아요. `resume`에 딕셔너리 대신 글자 `"반려"`만 넘기면 `AttributeError: 'str' object has no attribute 'get'`로 멈춰요. 승인 화면이 늘 같은 모양의 값을 보내게 해요.

</details>

<details>
<summary>3번 풀이 예시</summary>

```python
def evidence_in_message(inputs: dict, outputs: dict, reference_outputs: dict) -> bool:
    evidence = outputs.get("evidence", "")
    return bool(evidence) and evidence in inputs["message"]
```

[LLM 엔지니어링](/ax/models/)의 근거 원문 검사를 평가자로 옮긴 거예요.

</details>

---

## 공식 문서

- [LangChain 1.0 변경 안내](https://docs.langchain.com/oss/python/releases/langchain-v1)
- [LangChain 에이전트와 create_agent](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain 내장 미들웨어](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [LangChain 사람 승인(Human-in-the-loop)](https://docs.langchain.com/oss/python/langchain/human-in-the-loop)
- [LangGraph 개요](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangGraph 체크포인트와 스레드](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph interrupt](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [LangGraph 단기·장기 메모리](https://docs.langchain.com/oss/python/langgraph/add-memory)
- [LangSmith 추적 시작하기](https://docs.langchain.com/langsmith/observability-quickstart)
- [LangSmith 입력과 출력 가리기](https://docs.langchain.com/langsmith/mask-inputs-outputs)
- [LangSmith 평가 개념](https://docs.langchain.com/langsmith/evaluation-concepts)
- [LangSmith OpenTelemetry 추적](https://docs.langchain.com/langsmith/trace-with-opentelemetry)
- [LangSmith 자체 호스팅](https://docs.langchain.com/langsmith/self-hosted)
- [Anthropic 「효과적인 에이전트 만들기」](https://www.anthropic.com/research/building-effective-agents)
