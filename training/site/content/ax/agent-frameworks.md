## 프레임워크를 쓰면 무엇을 덜 짜고, 무엇은 그대로 짤까요?

[도구 호출 API로 직접 짜기](/ax/tool-calling/)의 루프는 30줄 남짓이었어요. 그런데 운영에 올리려면 대화 기록 저장, 승인에서 멈췄다 이어 가기, 서버 재시작 뒤 복구, 단계별 추적이 따라와요. [채용 공고 모음](/library/jobs/)에도 LangChain, LangGraph가 요건이나 우대 조건으로 나와요. 아래 도해에서 우리 업무에 필요한 기능을 골라, 직접 짤 때와 프레임워크를 쓸 때 각각 무엇을 짜야 하는지 비교해 보세요.

<!-- visual -->

기능을 하나씩 켜 보면 프레임워크가 대신해 주는 일과 그래도 내가 짜야 하는 일이 나뉘어요. LangGraph가 승인 대기 상태를 저장해 줘도, **같은 접수를 두 번 보내지 않는 멱등성 키와 승인 뒤 요청이 바뀌었는지 보는 버전 확인은 여전히 내 코드예요.** 프레임워크는 루프와 상태 저장을 덜어 주지만, 업무 규칙과 권한은 덜어 주지 않아요.

이 강의는 세 도구가 각각 무엇을 하는지 공식 문서로 확인하고, [워크플로우 설계](/ax/workflow/)에서 직접 만든 승인 흐름과 어떻게 대응하는지, 언제 직접 API로 남을지 정해요. 버전은 2026-12-19에 PyPI에서 확인한 값이에요(`langchain` 1.7.0, `langgraph` 1.3.5, `langsmith` 0.18.0).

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
4. **같은 스레드 번호를 안 써요** · 단기 메모리와 멈춘 지점은 `thread_id` 단위로 저장돼요. 재개 요청에 다른 `thread_id`를 넣으면 새 대화로 시작해요.
5. **트레이스에 고객 원문이 밖으로 나가요** · 트레이스에는 입력과 출력이 그대로 담겨요. 관리형 LangSmith로 보내면 [기업 환경과 보안](/ax/enterprise/)에서 막았던 계좌번호가 섞인 문의가 외부로 나갈 수 있어요. LangSmith 문서는 클라우드, 하이브리드, 자체 호스팅(self-hosted, 자사 인프라에서 운영) 세 가지를 안내하고, 자체 호스팅은 Enterprise 플랜 추가 기능이에요. 무엇을 남길지와 어디에 둘지를 먼저 정해요.

---

## 3. 직접 짠 승인 흐름을 LangGraph로 옮기면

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

LangChain의 `create_agent`를 쓴다면 `HumanInTheLoopMiddleware`에 `interrupt_on`으로 멈출 도구와 허용할 결정(`approve`, `edit`, `reject`)을 적고 체크포인터를 함께 넘겨요. 문서는 사람 승인에 체크포인터가 꼭 필요하다고 적어요. 안에서는 같은 interrupt를 써요.

---

## 4. 상태와 메모리: 무엇을 얼마나 오래 기억할까

LangGraph 문서는 메모리를 두 가지로 나눠요.

| 종류 | 범위 | LangGraph에서 | 운영에서 정할 것 |
| :--- | :--- | :--- | :--- |
| 단기 메모리 | 한 대화(스레드) 안 | 체크포인터가 스레드마다 메시지와 상태를 저장해요. 메시지 목록은 `add_messages` 리듀서(reducer, 새 값을 기존 상태에 합치는 규칙)로 이어 붙여요 | 대화가 길어지면 자르기(`trim_messages`)나 요약(`SummarizationMiddleware`). 승인 범위, 금지 행동, 아직 안 끝난 ID는 자르지 않아요 |
| 장기 메모리 | 여러 대화에 걸쳐 | 스토어(Store)에 네임스페이스(사용자별로 나눈 저장 구역, 예: 고객 번호와 메모리 종류)와 키로 저장하고 검색해요. 의미 검색을 하려면 임베딩 설정이 필요해요 | 저장 목적, 출처, 정정·삭제 방법, 열람 권한 |

[에이전트 시스템 문서](/roadmap/agent-systems/)는 업무 원본과 에이전트 메모리를 구분하고, 모델 요약을 검증 없이 장기 사실로 저장하지 말라고 해요. “이 고객은 늘 반품 배송비 면제”를 메모리에 남기면, 그 문장이 규정보다 먼저 답에 쓰여요. 면제 여부는 원천 시스템을 조회하고, 메모리에는 선호(예: 연락 시간대)처럼 틀려도 피해가 작은 것만 둬요. 메모리에 저장된 글도 사용자가 쓴 입력이라 [위협 모델과 권한 매트릭스](/ax/threat-model/)의 프롬프트 인젝션 대상이에요.

---

## 5. LangSmith로 추적하고 평가하기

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

이미 OpenTelemetry로 추적하고 있다면 LangSmith 문서의 OTLP(OpenTelemetry 데이터를 보내는 표준 형식) 엔드포인트로 같은 트레이스를 보낼 수 있어요. 반대로 LangSmith 없이 [AX 서비스 운영](/ax/operations/)의 OTel 추적만 써도 돼요. 무엇을 쓰든 트레이스에 버전, 지연, 비용, 결과, 폴백 사유를 남기는 기준은 같아요.

### 평가 실험 돌리기

LangSmith 평가 문서는 데이터셋(입력과 기대 출력), 평가 대상 함수, 평가자(사람·코드·LLM 심판·두 결과 비교)를 넣어 `client.evaluate()`로 실험을 돌려요. 배포 전 데이터셋으로 하는 오프라인 평가와 운영 트레이스에 하는 온라인 평가를 나눠요. 코드 평가자는 아래 모양이에요.

```python
def no_wrong_auto_answer(inputs: dict, outputs: dict, reference_outputs: dict) -> bool:
    # 정답이 '검토'인데 '안내'로 자동 처리하면 실패예요
    return not (reference_outputs["expected"] == "검토" and outputs["label"] == "안내")
```

LLM 심판을 쓸 때는 [평가 설계 심화](/ax/evaluation/)의 규칙이 그대로예요. 사람 합의 표본과 먼저 비교해 일치도를 확인하기 전까지 심판 점수로 배포를 결정하지 않아요.

---

## 6. 직접 API로 남을까, 프레임워크로 갈까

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

이 강의에는 새 코드 랩이 없어요. 이 사이트에 프레임워크를 설치하지 않았으니, 직접 해 보려면 따로 만든 연습 폴더에서 `uv add langgraph`로 넣어요.

1. `labs/08-hitl-workflows/solution/workflow_engine.py`를 열고, 3절의 대응 표에서 “그래도 직접 짜는 것” 칸에 해당하는 함수를 찾아 이름을 적어요.
2. 3절의 그래프에서 `decision` 값으로 “반려”가 오면 어디로 가는지 따라가요. 반려 사유를 기록하는 노드를 더한다면 어디에 엣지를 걸지 그려요.
3. [고객 문의 처리 실습](/ax/projects/support/#practice)의 `tickets.csv`(문의 원문 `message`)와 `answers.csv`(정답 `expected`)로 LangSmith 데이터셋을 만든다고 가정하고, 5절의 `no_wrong_auto_answer` 말고 평가자 하나를 더 써요. 모델이 낸 근거 문장이 문의 원문에 그대로 있는지 보는 평가자예요.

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
- [LangGraph 개요](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangGraph 체크포인트와 스레드](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph interrupt](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [LangGraph 단기·장기 메모리](https://docs.langchain.com/oss/python/langgraph/add-memory)
- [LangSmith 추적 시작하기](https://docs.langchain.com/langsmith/observability-quickstart)
- [LangSmith 평가 개념](https://docs.langchain.com/langsmith/evaluation-concepts)
- [LangSmith OpenTelemetry 추적](https://docs.langchain.com/langsmith/trace-with-opentelemetry)
- [LangSmith 자체 호스팅](https://docs.langchain.com/langsmith/self-hosted)
- [Anthropic 「효과적인 에이전트 만들기」](https://www.anthropic.com/research/building-effective-agents)
