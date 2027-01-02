# LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기

> 리뷰를 분류한 다음, 좋은 리뷰에는 정해 둔 인사를 달고 불만이 있는 리뷰에는 모델이 사과하는 답글을 쓰게 해요. 처리 순서를 모델에게 맡기지 않고 LangGraph의 그래프로 직접 정해요. 고객마다 대화를 따로 저장하고 이어 가는 주문 도우미도 만들어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/162-langgraph-state/langgraph-state-slides.html) · [PDF 받기](https://axroadmap.com/decks/162-langgraph-state/langgraph-state-slides.pdf) | [LangChain과 LangGraph 4강 · 에이전트와 도구](../161-langchain-agent) | [LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기](../163-langgraph-interrupt) |

<!-- /curriculum:top -->

> 실행 결과는 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langgraph` 1.3.5로 받았어요. 모델이 쓴 문장과 분류 결과는 컴퓨터와 버전에 따라 조금 다를 수 있어요.

## 학습 목표

- 단계 사이에 주고받을 값을 상태로 정하고, 할 일을 노드로 나눠요.
- 노드를 엣지로 잇고, 상태의 값에 따라 다음 노드가 달라지는 분기를 만들어요.
- `stream()`으로 노드마다 바뀐 값을 확인해서 어느 단계가 틀렸는지 찾아요.
- 체크포인터와 `thread_id`로 대화를 저장하고 고객마다 나눠요.
- 일에 맞춰 `create_agent()`와 `StateGraph` 중에서 골라요.

## 시작하기 전에

| 이 강의에서 쓰는 것 | 배운 강의 |
| --- | --- |
| 함수와 딕셔너리, 타입 힌트 | [파이썬 8강](../19-python-functions), [FastAPI 1강](../129-python-errors-files) |
| 리뷰를 좋음, 나쁨, 섞임으로 분류하는 프롬프트 | [LLM API와 프롬프팅 4강](../141-prompt-four-parts) |
| `with_structured_output`과 `Literal` | [LangChain과 LangGraph 2강](../159-langchain-basics) |
| `create_agent`, 체크포인터, `thread_id` | [LangChain과 LangGraph 4강](../161-langchain-agent) |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 순서가 정해진 일 | 3~5 | 모델이 순서를 정하는 4강의 에이전트, 순서가 정해진 리뷰 답글, 상태가 바뀌는 과정 |
| 2 · 상태와 노드 | 6~9 | `TypedDict`로 상태 정하기, 바꿀 값만 반환하는 노드, 실행이 끝난 뒤의 상태 |
| 3 · 엣지와 분기 | 10~13 | 노드 잇기, 조건부 엣지, 리뷰 세 개의 실행 결과, 그래프를 그림으로 확인하기 |
| 4 · 한 걸음씩 보기 | 14~15 | 노드마다 바뀐 값 받기, `updates`와 `values` 비교 |
| 5 · 대화 기억 | 16~19 | `MessagesState`, 체크포인터와 `thread_id`, 대화 두 개의 기록 비교 |
| 6 · 비교와 오류 | 20~23 | `create_agent`와 비교, 이름을 잘못 적었을 때의 결과, `ValueError` 두 가지 |
| 7 · 실제 상황 | 24~25 | 고객 문의를 주문, 환불, 기타 담당에게 보내기 |
| 정리 | 26~28 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 리뷰마다 해야 할 일이 다른 고객센터 (3~4쪽)

"우리 문구" 고객센터에는 리뷰와 문의가 매일 들어와요. 좋은 리뷰에는 정해 둔 감사 인사를 바로 달고, 불만이 있는 리뷰에는 내용을 읽고 사과하는 답글을 써요. 환불 문의라면 주문 번호와 사진부터 받아야 해요. 상담원은 늘 이 순서대로 처리하지만, 4강의 에이전트에 맡기면 순서가 지켜진다는 보장이 없어요. `create_agent()`에서는 다음에 할 일을 모델이 매번 고르기 때문에, 분류를 건너뛰거나 좋은 리뷰에도 답글을 새로 쓸 수 있어요.

리뷰 답글처럼 순서가 정해진 일은 코드로 순서를 적는 편이 안전해요. 모델은 리뷰를 분류할 때와 사과 답글을 쓸 때만 호출해요.

### 배우는 내용 (5쪽)

LangGraph는 여러 단계로 나뉜 일을 그래프로 만들어 실행하는 라이브러리예요. 그래프를 만들 때는 상태, 노드, 엣지를 정해요.

- **상태(state)**: 단계 사이에 주고받는 값을 담은 딕셔너리예요.
- **노드(node)**: 상태를 읽고 일을 한 다음, 바꿀 값을 반환하는 함수예요.
- **엣지(edge)**: 한 노드가 끝나면 어느 노드로 갈지 적어 둔 연결이에요.

리뷰 답글 그래프에서는 분류가 끝난 뒤 두 노드 중 하나로 가요.

```mermaid
flowchart TB
    S["START<br/>리뷰 넣기"] --> C["classify<br/>모델이 분류하기"]:::hot
    C -->|"좋음"| T["thank<br/>정해 둔 인사"]
    C -->|"나쁨, 섞임"| A["apologize<br/>모델이 사과 쓰기"]
    T --> E["END<br/>완성된 상태"]
    A --> E
```

### 필요한 이유 (4, 8, 20쪽)

| 비교하는 것 | `create_agent()` | 직접 만든 그래프 |
| --- | --- | --- |
| 다음에 할 일을 정하는 쪽 | 모델이 실행할 때마다 골라요 | 개발자가 엣지로 적어 둬요 |
| 리뷰 하나에 모델을 호출하는 횟수 | 모델이 도구를 몇 번 고르느냐에 따라 달라져요 | 좋은 리뷰는 한 번, 나머지는 두 번이에요 |
| 답이 틀렸을 때 확인할 곳 | 메시지 기록에서 모델이 고른 도구를 찾아요 | 노드마다 바뀐 값을 차례로 확인해요 |

리뷰 100건 중 70건이 좋은 리뷰라면 분류에 100번, 사과 답글에 30번, 모두 130번 호출해요. 모든 답글을 모델에게 맡기면 200번으로 늘어요.

### 상태를 정하고 노드 만들기 (6~9쪽)

상태에 들어갈 키는 `TypedDict`로 적어요. `TypedDict`는 딕셔너리에 어떤 키가 있고 값의 타입이 무엇인지 적어 두는 파이썬 클래스예요. 2강에서 쓴 Pydantic 모델과 비슷하게 생겼지만, 값을 검사하지 않아서 `label`에 숫자를 넣어도 오류가 나지 않아요.

```python
class ReviewState(TypedDict):
    review: str
    label: str
    reply: str
```

노드는 상태 전체를 받고 바꿀 키만 반환해요. `classify`는 `{"label": "좋음"}`만 반환하고, LangGraph가 이 값을 원래 상태에 합쳐요. 그래서 처음에 넣은 `review`는 그대로 남아요. `classify`와 `apologize`는 모델을 호출하고, `thank`는 정해 둔 문장만 반환해요.

### 엣지로 잇고 분기하기 (10~13쪽)

항상 같은 노드로 가면 `add_edge()`를, 상태에 따라 달라지면 `add_conditional_edges()`를 써요. 그래프의 시작과 끝은 `START`와 `END`로 적어요.

```python
def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thank"
    return "apologize"


builder.add_conditional_edges("classify", route, ["thank", "apologize"])
```

`route()`가 반환한 이름이 다음 노드가 돼요. 세 번째 인자에는 `route()`가 반환할 수 있는 이름을 모두 적어요. 이 목록에 없는 이름을 반환하면 노드를 만들어 두었어도 `KeyError`가 나요. 목록을 생략하면 이름을 잘못 적어도 경고만 나오고 답글 없이 끝나요. 실수를 빨리 찾으려면 목록을 적어 두세요.

### 노드마다 바뀐 값 확인하기 (12, 14~15, 25쪽)

`invoke()`로 실행하면 모든 노드가 끝난 뒤의 상태를 한 번에 받아요. `stream(…, stream_mode="updates")`로 실행하면 노드가 하나 끝날 때마다 그 노드가 반환한 값을 받아요. 고객 화면에 "분류하는 중"처럼 진행 상황을 보여 주거나, 결과가 이상할 때 어느 단계부터 틀렸는지 찾을 때 써요.

"주문하고 일주일을 기다렸어요."라는 리뷰에는 칭찬이 없는데 모델은 "섞임"으로 분류했어요. 나쁨과 섞임은 모두 `apologize`로 가기 때문에 답글만 보면 이 실수를 알 수 없어요. 하지만 나중에 `label`로 나쁨 리뷰가 몇 건인지 세면 실제보다 적게 나와요. 마지막 답뿐 아니라 중간 단계의 값도 확인해야 하는 이유예요.

### 대화를 저장하고 나누기 (16~19쪽)

대화를 담을 때는 LangGraph에 있는 `MessagesState`를 상태로 써요. 키는 `messages` 하나예요. `label`에는 마지막 값만 남지만, `messages`에는 노드가 반환한 메시지가 목록 끝에 추가돼요.

그래프의 상태는 실행이 끝나면 사라져요. 체크포인터를 붙이면 노드가 끝날 때마다 상태를 저장하고, 같은 `thread_id`로 다시 실행하면 저장한 상태에서 이어 가요. `chat-1`에서 스프링노트와 지우개를 주문한 뒤 "방금 뭐 주문했죠?"라고 묻자 주문한 상품을 맞게 답했어요. `chat-2`에서 같은 질문을 하면 저장된 대화가 없어서 "아직 주문하신 내용이 없어요."라고 답해요.

기록이 없을 때 할 말은 시스템 프롬프트에 미리 적어 뒀어요. 적어 두지 않으면 모델이 하지 않은 주문을 지어낼 수 있어요.

### 실무에서 쓰는 방식 (12, 17쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `chat-1`처럼 짧은 `thread_id`를 코드에 적기 | 서버가 추측하기 어려운 값으로 만들고, 로그인한 고객의 대화인지 확인하기 | 누군가 `chat-2`처럼 번호만 바꿔 보내면 다른 고객의 대화를 읽을 수 있어요 | `uuid.uuid4()`로 만든 값을 `thread_id`로 써 보세요 |
| `InMemorySaver`로 메모리에 저장하기 | 데이터베이스에 저장하고, 오래된 기록을 지우는 기한 정하기 | 서버를 다시 켜면 모든 대화가 사라져요 | `memory_chat.py`의 `chat-1` 질문 두 개를 프로그램 두 개로 나눠 실행해 보세요 |
| 모델이 쓴 답글을 바로 출력하기 | 게시하기 전에 사람이 확인하기 | 회사가 정하지 않은 약속이 공개돼요 | 실습 1과 3에서 나온 답글의 약속을 비교해 보세요 |

- LangGraph 문서는 운영 환경에서 데이터베이스에 저장하는 체크포인터를 쓰라고 해요. 기록이 계속 쌓이면 느려지고 저장 비용이 늘 수 있으니 오래된 기록은 정리하라고도 안내해요([상태 저장 문서](https://docs.langchain.com/oss/python/langgraph/persistence)). 저장된 대화에는 고객이 적은 개인정보도 남으니 보관 기간을 함께 정해요.
- 상태에는 리뷰 원문과 분류 결과처럼 여러 단계에서 쓰는 값만 넣어요. 프롬프트 문장은 노드 안에서 만들어요. 그러면 문장을 고쳐도 `ReviewState`는 바꾸지 않아도 돼요([그래프 설계 문서](https://docs.langchain.com/oss/python/langgraph/thinking-in-langgraph)).
- 사람이 확인하는 단계와 데이터베이스에 저장하는 방법은 [6강](../163-langgraph-interrupt)에서 만들어요.
- 이 강의에서 다루지 않은 것: 노드를 동시에 실행하기, 그래프 안에 그래프 넣기, 저장한 대화를 정리하는 프로그램.

### 장단점 (20쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 파이썬 함수와 `if`로 작성하기 | 새로 배울 것이 없고 코드가 짧아요 | 상태를 저장하고 이어서 실행하는 기능이 필요해지면 직접 만들어야 해요 |
| `create_agent()` | 도구만 연결하면 되고, 예상하지 못한 질문에도 대응해요 | 순서와 호출 횟수를 미리 알기 어려워요 |
| `StateGraph` | 순서가 코드에 있고, 단계마다 확인하고 저장할 수 있어요 | 정해 두지 않은 경우는 처리하지 못하고, 분류가 틀리면 그다음 단계도 틀려요 |

### 선택 기준 (20쪽)

- 환불처럼 확인, 계산, 기록의 순서가 정해져 있으면 `StateGraph`로 만들어요.
- 질문에 따라 필요한 도구와 순서가 달라지면 `create_agent()`를 써요. `create_agent()`도 내부에서는 모델 노드와 도구 노드를 오가는 그래프예요(3쪽).
- 두세 단계이고 상태를 저장할 필요가 없으면 파이썬 함수만으로 충분해요.

## 실습

4강의 `langchain-agent` 폴더에서 이어서 해요. 이 강의의 [src](./src) 폴더에 있는 파이썬 파일 다섯 개를 그 폴더에 바로 넣고 명령도 거기서 실행해요. `langgraph`는 `langchain`과 함께 설치돼 있어요.

4강을 건너뛰었다면 폴더부터 만들어요.

```bash
cd ~ && uv init --no-package langchain-agent
cd langchain-agent
uv add "langchain==1.7.0" "langchain-ollama==1.2.0"
```

### 1. 리뷰 답글 그래프 실행하기 (6~12쪽)

[src/review_graph.py](./src/review_graph.py)에서는 앞에서 본 상태, 노드, `route()`를 아래처럼 연결해요.

```python
builder = StateGraph(ReviewState)
builder.add_node("classify", classify)
builder.add_node("thank", thank)
builder.add_node("apologize", apologize)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, ["thank", "apologize"])
builder.add_edge("thank", END)
builder.add_edge("apologize", END)
graph = builder.compile()
```

```bash
uv run review_graph.py
```

```
리뷰: 상담원이 친절해요!
분류: 좋음
답글: 좋은 리뷰 감사해요! 다음에도 예쁜 문구로 보답할게요.

리뷰: 주문하고 일주일을 기다렸어요.
분류: 섞임
답글: 일주일을 기다리게 해서 죄송해요. 출고 후 24시간 내에 바로 문자로 안내드릴게요.

리뷰: 스프링노트는 튼튼한데 배송이 너무 느려요.
분류: 섞임
답글: 배송 지연에 대해 진심으로 사과해요. 다음 주부터 배송 예정일을 고객에게 사전에 안내해 드릴게요.
```

- 첫 번째 리뷰는 분류할 때만 모델을 호출했어요. 나머지는 분류와 답글에 한 번씩, 두 번 호출했어요.
- 두 번째 리뷰의 분류는 틀렸어요. 칭찬이 없으니 "나쁨"이어야 해요.
- 답글에는 "출고 후 24시간 내에 바로 문자로 안내", "다음 주부터 배송 예정일을 고객에게 사전에 안내"라는 약속이 있어요. 고칠 점을 하나 약속하라고 프롬프트에 적었더니 모델이 지어냈어요. 그대로 올리면 회사가 지켜야 할 약속이 돼요.

### 2. 그래프를 그림으로 확인하기 (13쪽)

`uv run draw.py`를 실행하면 그래프의 모양이 Mermaid 문법으로 출력돼요.

```
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	classify(classify)
	thank(thank)
	apologize(apologize)
	__end__([<p>__end__</p>]):::last
	__start__ --> classify;
	classify -.-> apologize;
	classify -.-> thank;
	apologize --> __end__;
	thank --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

출력한 글을 [Mermaid 편집기](https://mermaid.live)에 붙여 넣으면 그림으로 볼 수 있어요. 실선은 항상 가는 경로, 점선은 `route()`가 고르는 경로예요.

### 3. 노드마다 바뀐 값 보기 (14~15쪽)

[src/steps.py](./src/steps.py)는 두 번째 리뷰를 `stream()`으로 실행해요.

```python
for update in graph.stream({"review": "주문하고 일주일을 기다렸어요."}, stream_mode="updates"):
    for node, change in update.items():
        print(f"[{node}]", change)
```

```bash
uv run steps.py
```

```
[classify] {'label': '섞임'}
[apologize] {'reply': '일주일을 기다리게 해서 죄송해요. 출고 후 24시간 내에 배송을 완료해 드릴게요.'}
```

실습 1과 같은 리뷰인데 답글의 약속이 달라졌어요. 이번에는 24시간 안에 배송을 마치겠다고 했어요. 모델이 쓴 답글은 실행할 때마다 확인해야 해요.

### 4. 대화를 저장하는 주문 도우미 (16~19쪽)

[src/memory_chat.py](./src/memory_chat.py)에서는 메시지를 상태에 담고, `compile()`에 체크포인터를 넘겨요.

```python
def chat(state: MessagesState) -> dict:
    reply = model.invoke([SYSTEM] + state["messages"])
    return {"messages": [reply]}  # 앞의 메시지를 덮어쓰지 않고 뒤에 붙여요.


graph = builder.compile(checkpointer=InMemorySaver())
```

실행할 때마다 새 메시지 하나와 `thread_id`를 넘겨요.

```python
config = {"configurable": {"thread_id": thread_id}}
result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)
```

```bash
uv run memory_chat.py
```

```
[chat-1] 고객: 스프링노트 한 개랑 지우개 하나 주세요.
[chat-1] 도우미: 스프링노트 하나와 지우개 하나, 주문받았어요.  (기록 2개)
[chat-1] 고객: 방금 뭐 주문했죠?
[chat-1] 도우미: 스프링노트 하나와 지우개 하나예요.  (기록 4개)
[chat-2] 고객: 방금 뭐 주문했죠?
[chat-2] 도우미: 아직 주문하신 내용이 없어요.  (기록 2개)
```

`chat-1`에서는 두 번째 질문 뒤에 기록이 4개로 늘었고, `chat-2`는 기록 없이 시작해 2개가 됐어요. 고객이 새 상담을 시작하면 `thread_id`도 새로 만들어야 해요. 같은 값을 다시 쓰면 앞 고객의 주문이 다음 고객에게 보여요.

### 5. 문의를 담당별로 나누기 (24~25쪽)

[src/desk_graph.py](./src/desk_graph.py)에서는 모델이 문의를 주문, 환불, 기타로 분류하고, 담당 노드가 정해 둔 문장으로 답해요.

```bash
uv run desk_graph.py
```

```
문의: 줄 없는 스프링노트 두 개 살 수 있어요?
[sort_question] {'topic': '주문'}
[order_desk] {'answer': '주문 담당: 상품과 수량을 확인하고 주문을 받을게요.'}

문의: 어제 받은 스탬프가 깨져서 돈을 돌려받고 싶어요.
[sort_question] {'topic': '환불'}
[refund_desk] {'answer': '환불 담당: 주문 번호와 사진을 보내 주시면 관리자가 확인해요.'}

문의: 수령 창구 앞에 주차할 수 있나요?
[sort_question] {'topic': '기타'}
[other_desk] {'answer': '기타: 이용 안내 페이지를 보내 드릴게요.'}
```

세 문의가 모두 맞는 담당으로 갔어요. 담당이 틀렸다면 `[sort_question]` 줄부터 확인해요. `topic`이 틀렸으면 분류 프롬프트를, `topic`은 맞는데 다른 담당이 답했으면 `pick_desk()`를 고쳐요. 문의 세 개로는 얼마나 자주 틀리는지 알 수 없으니, [7강](../164-langsmith)에서 여러 리뷰를 모아 점수를 매겨요.

이제 분실물을 받는 `lost_desk`를 추가해 보세요.

1. `Topic`을 `Literal["주문", "환불", "분실물", "기타"]`로 바꾸고, 분류 프롬프트에도 분실물을 넣어요.
2. 답 문장을 반환하는 `lost_desk()` 함수를 만들어요.
3. `pick_desk()`에서 `topic`이 분실물이면 `"lost_desk"`를 반환해요.
4. `add_node()`, `add_conditional_edges()`의 목록, `END`로 가는 `add_edge()`에 `"lost_desk"`를 적어요.

모델을 호출하기 전에 그래프부터 확인해요. `sort_question -.->`로 시작하는 점선이 네 줄이고 그중에 `lost_desk`가 있으면 맞게 연결했어요.

```bash
uv run python -c "from desk_graph import graph; print(graph.get_graph().draw_mermaid())"
```

그다음 문의 목록에 `"수령 창구에 우산을 두고 왔어요."`를 넣고 실행해, `[sort_question]` 줄에 분실물이 나오는지 보세요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class 상태(TypedDict): …`, `StateGraph(상태)` | 상태의 키를 정하고 그래프 만들기 |
| `builder.add_node("이름", 함수)` | 노드 추가하기 |
| `builder.add_edge(START, "이름")`, `builder.add_edge("이름", END)` | 시작과 끝 연결하기 |
| `builder.add_conditional_edges("이름", 고르는 함수, [노드 이름])` | 상태에 따라 다음 노드 고르기 |
| `builder.compile(checkpointer=…)` | 실행할 수 있는 그래프로 묶기 |
| `graph.invoke(상태, config)` | 끝까지 실행하고 마지막 상태 받기 |
| `graph.stream(상태, stream_mode="updates")` | 노드가 끝날 때마다 바뀐 값 받기 |
| `{"configurable": {"thread_id": …}}` | 저장하고 이어 갈 대화 정하기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| 노드가 값을 반환했는데 상태에 없어요 | `lable`처럼 상태에 없는 키 이름을 반환하면 오류 없이 버려져요 | 상태 클래스의 키 이름과 맞춰요 |
| `KeyError: 'label'` | 앞 노드가 키 이름을 잘못 적어서 상태에 `label`이 없어요 | `route()`보다 앞에 있는 노드가 반환한 키를 확인해요 |
| `KeyError: 'thanks'` | `route()`가 `add_conditional_edges()`의 목록에 없는 이름을 반환했어요 | `route()`, 목록, `add_node()`의 이름을 맞춰요 |
| `wrote to unknown channel branch:to:thanks, ignoring it` 경고 | 목록을 생략했고, 없는 노드 이름을 반환했어요 | 목록을 적고 이름을 맞춰요 |
| `ValueError: Graph must have an entrypoint: …` | `START`에서 나가는 엣지가 없어요 | `builder.add_edge(START, "첫 노드")`를 추가해요 |
| `ValueError: Checkpointer requires one or more of the following 'configurable' keys: thread_id, …` | 체크포인터가 있는데 `thread_id`를 넘기지 않았어요 | `{"configurable": {"thread_id": …}}`를 두 번째 인자로 넘겨요 |
| 앞의 대화를 기억하지 못해요 | 실행할 때마다 `thread_id`가 달라요 | 같은 대화에는 같은 값을 넘겨요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
uv run --with langchain==1.7.0 tools/gen_practice.py
python3 tools/gen.py slides && python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides langgraph-state-slides.html
```

- 출력은 2027-01-02에 GitHub Actions의 리눅스 서버(CPU 4개)에서 Ollama 0.40.25로 받았어요. `temperature=0`, `seed=7`인데도 같은 날 "주문하고 일주일을 기다렸어요."의 답글이 두 가지로 나왔어요. 분류는 두 번 모두 섞임이었어요.
- `gen_slides_extra.py`는 이미 있는 `tools/out/162-05.txt`~`162-15.txt`를 건너뛰어요. 다시 받으려면 그 파일을 지우고 실행해요.
- `gen_practice.py`는 처음 코드, 틀린 답, 맞는 답을 실제 `langgraph`와 브라우저용 코드(`tools/mini_langgraph.py`)에서 모두 실행해 출력이 같은지 비교해요.
- 목록을 생략하거나 이름을 빠뜨렸을 때의 결과와 `lost_desk`를 추가한 그래프는 2026-12-22에 `langgraph` 1.3.5와 가짜 모델로 확인했어요.
- 상태를 합치는 방법을 직접 정하는 리듀서는 다루지 않아요. `messages`는 목록 끝에 추가되도록 정해져 있다고만 설명해요.
- 근거(2027년 1월 3일에 확인): LangGraph의 [상태 저장](https://docs.langchain.com/oss/python/langgraph/persistence), [그래프 설계](https://docs.langchain.com/oss/python/langgraph/thinking-in-langgraph).

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 4강 · 에이전트와 도구](../161-langchain-agent) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기 →](../163-langgraph-interrupt)

<!-- /curriculum:nav -->
