# LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기

> 4강의 `create_agent()`는 "모델이 도구를 고르고, 실행하고, 다시 묻는" 정해진 반복이에요. 일의 순서를 내가 정하고 싶을 때는 LangGraph로 그 흐름을 직접 그려요. 이 강의에서는 리뷰를 분류한 뒤 좋은 리뷰에는 정해 둔 인사를, 나쁘거나 섞인 리뷰에는 모델이 쓴 사과 답글을 다는 그래프를 만들어요. 그리고 체크포인터로 대화를 기억하는 주문 도우미를 만들어, 손님 자리마다 기록이 따로 쌓이는 것을 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/162-langgraph-state/langgraph-state-slides.html) · [PDF 받기](https://axroadmap.com/decks/162-langgraph-state/langgraph-state-slides.pdf) | [LangChain과 LangGraph 4강 · 에이전트와 도구](../161-langchain-agent) | [LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기](../163-langgraph-interrupt) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langgraph` 1.3.5로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 상태(state), 노드(node), 엣지(edge)로 일의 흐름을 그래프로 그려요.
- `add_conditional_edges()`로 상태 값에 따라 다음 노드를 골라요.
- `stream(stream_mode="updates")`로 노드마다 상태가 어떻게 바뀌는지 봐요.
- `MessagesState`와 체크포인터로 대화를 기억하고, `thread_id`로 대화를 나눠요.
- `create_agent()`를 쓸 때와 그래프를 직접 그릴 때를 구분해 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 함수 | 파이썬 8강 |
| 타입 힌트 | FastAPI 1강 |
| 리뷰 분류(좋음·나쁨·섞임), 예시를 넣은 프롬프트 | LLM API와 프롬프팅 4강 |
| `with_structured_output`, `Literal` | 2강 |
| `create_agent`, `checkpointer`, `thread_id` | 4강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 4강 에이전트 안의 그래프, 순서가 정해진 리뷰 답글, 상태가 노드를 지나는 큰 그림 |
| 2 · 상태와 노드 | 6~9 | `TypedDict` 상태, 바꾼 키만 돌려주는 노드, 모델을 부르지 않는 노드, `invoke`가 돌려준 상태 |
| 3 · 엣지와 분기 | 10~13 | `add_node`와 `add_edge`, 고르는 함수와 `add_conditional_edges`, 리뷰 세 개 실행, `draw_mermaid()` |
| 4 · 한 걸음씩 보기 | 14~15 | `stream_mode="updates"`, `"values"`와 비교 |
| 5 · 대화 기억 | 16~19 | `MessagesState`, `InMemorySaver`와 `thread_id`, 자리마다 다른 기록, 쌓인 메시지 |
| 6 · 비교와 오류 | 20~23 | `create_agent`와 비교, 틀린 키 `lable`, `KeyError: 'thanks'`, START 엣지와 `thread_id` 빠짐 |
| 7 · 실제 상황 | 24~25 | 문의를 담당 노드로 나누기, 분류가 틀려 엉뚱한 담당으로 간 문의 |
| 정리 | 26~28 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **상태(state)**: 그래프가 처음부터 끝까지 들고 다니는 딕셔너리예요. 어떤 키가 있는지 `TypedDict`로 정해 둬요. `TypedDict`는 이 강의에서 처음 써요. "이 딕셔너리에는 이 키들이 이런 타입으로 있다"고 적어 두는 클래스예요. Pydantic 모델과 모양은 비슷하지만 값을 검사하지는 않아요.
- **노드(node)**: 상태를 받아 바꿀 키만 딕셔너리로 돌려주는 함수예요. 돌려준 값이 상태에 합쳐져요.
- **엣지(edge)**: 다음에 어느 노드로 갈지 정하는 화살표예요. `START`에서 시작해 `END`에서 끝나요. 조건부 엣지는 함수가 돌려준 노드 이름으로 가요.
- **체크포인터(checkpointer)**: 노드가 끝날 때마다 상태를 저장해 두는 곳이에요. 같은 `thread_id`로 다시 부르면 저장된 상태에서 이어 가요. `InMemorySaver`는 프로그램이 끝나면 사라지고, 6강에서 PostgreSQL에 저장해요.

| `create_agent()` | `StateGraph` 직접 그리기 |
| --- | --- |
| 모델이 다음 할 일을 정해요 | 내가 순서와 분기를 정해요 |
| 도구가 많고 순서가 그때그때 다를 때 | 순서가 정해진 업무, 꼭 거쳐야 하는 단계가 있을 때 |
| 4강 | 이번 강의 |

`create_agent()`도 안에서는 이런 그래프로 만들어져 있어요. 모델 노드와 도구 노드가 조건부 엣지로 오가는 그래프예요.

## 실습

4강에서 만든 `langchain-agent` 폴더에서 이어 해요. 이 강의 폴더의 [src](./src)에 든 파이썬 파일 다섯 개를 그 폴더에 바로 넣고, 명령도 모두 거기서 쳐요. `langgraph`는 `langchain`을 설치할 때 같이 설치돼서 더 넣을 것이 없어요.

4강을 건너뛰었다면 폴더부터 만들어요.

```bash
cd ~
uv init --no-package langchain-agent
cd langchain-agent
uv add "langchain==1.7.0" "langchain-ollama==1.2.0"
```

### 1. 리뷰 답글 그래프

[src/review_graph.py](./src/review_graph.py)예요. 먼저 상태를 정해요.

```python
class ReviewState(TypedDict):
    review: str
    label: str
    reply: str
```

노드 셋은 모두 상태를 받아 바꾼 키만 돌려줘요.

```python
def classify(state: ReviewState) -> dict:
    result = classifier.invoke(...)  # Label(label="좋음" | "나쁨" | "섞임")
    return {"label": result.label}


def thank(state: ReviewState) -> dict:
    return {"reply": "좋은 리뷰 감사해요! 다음에도 맛있는 커피로 보답할게요."}


def apologize(state: ReviewState) -> dict:
    reply = model.invoke([...])  # 해요체 두 문장 사과 답글
    return {"reply": reply.content}
```

`route()`가 분류 결과를 보고 다음 노드 이름을 돌려줘요. 좋은 리뷰에는 모델을 부르지 않아요.

```python
def route(state: ReviewState) -> str:
    if state["label"] == "좋음":
        return "thank"
    return "apologize"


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

`add_conditional_edges()`의 셋째 칸 `["thank", "apologize"]`는 `route()`가 돌려줘도 되는 이름이에요.

- 여기에 없는 이름을 돌려주면 `KeyError`가 나요. 노드를 `add_node()`로 넣어 뒀어도 마찬가지예요. 그래서 노드를 새로 만들면 `add_node()`와 이 목록에 같은 이름을 적어요.
- 목록을 빼면 이름에 오타가 나도 그래프가 멈추지 않아요. 경고 한 줄만 찍히고 답글 없이 끝나요.
- 2절에서 보는 그림의 점선도 이 목록으로 그려요.

```bash
uv run review_graph.py
```

```
리뷰: 직원분이 친절해요!
분류: 좋음
답글: 좋은 리뷰 감사해요! 다음에도 맛있는 커피로 보답할게요.

리뷰: 주문하고 20분을 기다렸어요.
분류: 나쁨
답글: 주문 후 20분을 기다리게 해서 죄송해요.  
주문 후 10분 이내로 응답하도록 하겠습니다.

리뷰: 라떼는 고소한데 자리가 너무 좁아요.
분류: 섞임
답글: 자리가 좁아서 불편을 드려 죄송해요.  
다음엔 공간을 넓히고 고객의 편안함을 우선시할게요.
```

- 세 리뷰가 각각 맞는 길로 갔어요. 첫 리뷰는 모델을 한 번(분류)만, 나머지는 두 번(분류, 답글) 불렀어요.
- 사과 답글 프롬프트에는 예시 답글 하나를 넣었어요. 예시 없이는 세 문장짜리 "~습니다" 답글이 나왔어요. 예시를 넣은 뒤에도 둘째 답글의 끝 문장은 "하겠습니다"로 해요체를 벗어났어요. 모델이 쓴 답글을 바로 올리지 말고 사람이 보거나(6강) 검사하는(LLM 운영 과목) 단계를 두는 까닭이에요.

### 2. 그래프 그림 보기

[src/draw.py](./src/draw.py)는 만든 그래프를 Mermaid 그림 글자로 찍어요.

```bash
uv run draw.py
```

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

출력을 [Mermaid 편집기](https://mermaid.live)에 붙이면 그림으로 보여요. 실선은 늘 가는 길, 점선은 조건에 따라 고르는 길이에요.

### 3. 노드마다 한 걸음씩 보기

[src/steps.py](./src/steps.py)는 `invoke()` 대신 `stream()`으로 노드가 끝날 때마다 바뀐 내용을 받아요.

```python
for update in graph.stream({"review": "주문하고 20분을 기다렸어요."}, stream_mode="updates"):
    for node, change in update.items():
        print(f"[{node}]", change)
```

```bash
uv run steps.py
```

```
[classify] {'label': '나쁨'}
[apologize] {'reply': '주문 후 20분을 기다리게 해서 죄송해요.  \n주문 후 10분 이내로 응답하도록 하겠습니다.'}
```

노드가 돌려준 딕셔너리가 그대로 보여요. 화면에 "분류 중… 답글 쓰는 중…"을 보여 줄 때 이 값을 써요.

### 4. 대화를 기억하는 주문 도우미

[src/memory_chat.py](./src/memory_chat.py)는 메시지 목록을 상태로 쓰는 `MessagesState`와 체크포인터로 대화를 기억해요.

```python
def chat(state: MessagesState) -> dict:
    reply = model.invoke([SYSTEM] + state["messages"])
    return {"messages": [reply]}  # 덮어쓰지 않고 목록 끝에 붙어요.


builder = StateGraph(MessagesState)
builder.add_node("chat", chat)
builder.add_edge(START, "chat")
graph = builder.compile(checkpointer=InMemorySaver())
```

손님 자리(`table-1`, `table-2`)를 `thread_id`로 써요.

```python
config = {"configurable": {"thread_id": thread_id}}
result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)
```

```bash
uv run memory_chat.py
```

```
[table-1] 손님: 라떼 한 잔이랑 스콘 하나 주세요.
[table-1] 도우미: 라떼 한 잔과 스콘 하나 준비했어요.  (기록 2개)
[table-1] 손님: 방금 뭐 시켰죠?
[table-1] 도우미: 방금 라떼 한 잔과 스콘 하나 시켰어요.  (기록 4개)
[table-2] 손님: 방금 뭐 시켰죠?
[table-2] 도우미: 아직 주문하신 내용이 없어요.  (기록 2개)
```

- `table-1`은 두 번째 질문에서 기록이 4개로 늘었고, 앞의 주문을 기억했어요. 매번 새 메시지 하나만 넘겼는데, 체크포인터가 저장해 둔 앞의 대화가 합쳐졌어요.
- `table-2`는 같은 질문인데 기록이 2개뿐이에요. 다른 대화라서 `table-1`의 주문을 모르고, 시스템 프롬프트에 정해 둔 문장으로 답했어요.
- `MessagesState`의 `messages`는 돌려준 값을 덮어쓰지 않고 끝에 붙이도록 정해져 있어요. 1절의 `label`, `reply`는 돌려준 값으로 덮어써요.
- 자리 이름만 쓰면 손님이 바뀌어도 같은 대화가 이어져서, 다음 손님에게 앞 손님의 주문을 말해요. 실제 가게에 붙일 때는 `table-1-주문번호`처럼 손님마다 새 `thread_id`를 써요.
- 처음 만든 시스템 프롬프트에는 기록이 없을 때의 문장이 없었어요. 그때 `table-2`는 "방금 라떼를 시켰어요"라고 지어냈어요. 기록이 비어 있어도 모델은 그럴듯하게 답하니, 없을 때 할 말을 정해 둬요.

### 5. 문의를 담당 노드로 나누기

[src/desk_graph.py](./src/desk_graph.py)는 배운 것을 섞은 카페 문의 창구예요. 분류 노드 하나가 손님 문의를 주문, 환불, 기타로 나누고, 담당 노드 셋이 정해 둔 문장으로 답해요. 모델은 분류할 때 한 번만 불러요.

```python
class Topic(BaseModel):
    topic: Literal["주문", "환불", "기타"]


def pick_desk(state: AskState) -> str:
    if state["topic"] == "주문":
        return "order_desk"
    if state["topic"] == "환불":
        return "refund_desk"
    return "other_desk"


builder.add_conditional_edges("sort_question", pick_desk,
                              ["order_desk", "refund_desk", "other_desk"])
```

```bash
uv run desk_graph.py
```

```
문의: 아이스 라떼 두 잔 포장돼요?
[sort_question] {'topic': '주문'}
[order_desk] {'answer': '주문 담당: 메뉴와 수량을 확인하고 주문을 받을게요.'}

문의: 어제 산 케이크가 상해서 돈을 돌려받고 싶어요.
[sort_question] {'topic': '환불'}
[refund_desk] {'answer': '환불 담당: 영수증 사진을 보내 주시면 사장님이 확인해요.'}

문의: 가게 앞에 주차할 수 있나요?
[sort_question] {'topic': '주문'}
[order_desk] {'answer': '주문 담당: 메뉴와 수량을 확인하고 주문을 받을게요.'}
```

- 주차 문의는 기타로 가야 하는데 주문 담당이 답했어요. `pick_desk()`는 받은 값대로 길을 골랐고, 모델의 분류가 틀렸어요. 내 컴퓨터에서는 기타로 맞게 나올 수도 있어요. M1 Max에서 돌렸을 때 그랬어요(2026-12-23).
- 분류 프롬프트에는 셋을 나누는 기준도 예시도 없어요. 예시를 더하면 나아지는지는 7강처럼 여러 문의로 다시 재 봐야 알아요.

이제 담당을 하나 더해 봐요. 분실물 문의를 받는 `lost_desk`예요. `desk_graph.py`에서 이 순서로 고쳐요.

1. `Topic`을 `Literal["주문", "환불", "분실물", "기타"]`로 바꾸고, 분류 프롬프트도 "주문, 환불, 분실물, 기타 중 하나로"로 고쳐요.
2. 답 문장을 돌려주는 `lost_desk()` 함수를 만들어요.
3. `pick_desk()`에 `topic`이 분실물이면 `"lost_desk"`를 돌려주는 두 줄을 더해요.
4. `add_node()`, 셋째 칸 목록, `END`로 가는 `add_edge()`에 `"lost_desk"`를 적어요.

모델을 부르기 전에 그림부터 확인해요.

```bash
uv run python -c "from desk_graph import graph; print(graph.get_graph().draw_mermaid())"
```

`sort_question -.->`로 시작하는 점선이 네 줄이고 그 가운데 `lost_desk`가 있으면 길이 맞아요. 그다음 문의 목록에 `"어제 우산을 두고 갔어요."`를 더해 돌려 봐요. 모델이 분실물로 나누는지는 출력의 `[sort_question]` 줄에서 봐요.

<details>
<summary>2~4번을 고친 모습</summary>

```python
def lost_desk(state: AskState) -> dict:
    return {"answer": "분실물 담당: 두고 가신 날짜와 물건을 알려 주세요."}


def pick_desk(state: AskState) -> str:
    if state["topic"] == "주문":
        return "order_desk"
    if state["topic"] == "환불":
        return "refund_desk"
    if state["topic"] == "분실물":
        return "lost_desk"
    return "other_desk"


builder.add_node("lost_desk", lost_desk)
builder.add_conditional_edges("sort_question", pick_desk,
                              ["order_desk", "refund_desk", "lost_desk", "other_desk"])
builder.add_edge("lost_desk", END)
```

</details>

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class 상태(TypedDict): …` | 상태 모양 정하기 |
| `builder = StateGraph(상태)` | 그래프 만들기 시작 |
| `builder.add_node("이름", 함수)` | 노드 넣기 |
| `builder.add_edge(START, "이름")`, `builder.add_edge("이름", END)` | 시작과 끝 잇기 |
| `builder.add_conditional_edges("이름", 고르는 함수, [갈 수 있는 노드들])` | 조건에 따라 가기 |
| `graph = builder.compile(checkpointer=…)` | 실행할 수 있게 묶기 |
| `graph.invoke(상태, config)`, `graph.stream(상태, stream_mode="updates")` | 실행, 노드마다 받기 |
| `graph.get_graph().draw_mermaid()` | 그림 글자로 보기 |
| `MessagesState`, `InMemorySaver()`, `{"configurable": {"thread_id": …}}` | 대화 상태, 기억, 대화 나누기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| 노드가 값을 돌려줬는데 상태에 없어요 | 돌려준 키 이름이 상태에 없는 이름이에요(`lable`). 뒤에서 그 키를 읽는 곳이 없으면 오류 없이 버려져요 | 상태의 키 이름과 맞춰요 |
| `KeyError: 'label'` | 앞 노드가 `lable`처럼 틀린 키를 돌려줘서 상태에 `label`이 없는데, 고르는 함수가 그 키를 읽었어요 | 고르는 함수가 아니라 앞 노드가 돌려준 키 이름을 상태 클래스와 맞춰요 |
| `KeyError: 'thanks'` | 고르는 함수가 `add_conditional_edges` 셋째 칸 목록에 없는 이름을 돌려줬어요. 노드를 넣었어도 목록에 빠져 있으면 나요 | 고르는 함수, 셋째 칸 목록, `add_node` 세 곳에 같은 이름을 적어요 |
| `wrote to unknown channel branch:to:thanks, ignoring it` 경고가 찍히고 `KeyError: 'reply'`가 나요 | 셋째 칸 목록 없이, 없는 노드 이름을 돌려줬어요. 그래프가 답글 노드를 건너뛰고 끝나서 결과에 `reply`가 없어요 | 셋째 칸 목록을 넣고 이름을 맞춰요 |
| `ValueError: Graph must have an entrypoint: add at least one edge from START to another node` | `START`에서 나가는 엣지가 없어요 | `builder.add_edge(START, "첫 노드")` |
| `ValueError: Checkpointer requires one or more of the following 'configurable' keys: thread_id, checkpoint_ns, checkpoint_id` | 체크포인터가 있는데 `thread_id` 없이 불렀어요 | `{"configurable": {"thread_id": …}}`를 넘겨요 |
| 대화를 기억하지 못해요 | 부를 때마다 `thread_id`가 달라요 | 같은 대화는 같은 `thread_id`로 불러요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 162-langgraph-state
```

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`이에요. 같은 날 같은 설정으로 다시 돌렸을 때 둘째 사과 답글이 해요체로 나온 적도 있어요. 답글 글자는 매번 달라질 수 있다고 미리 말해 둬요.
- 예시 없는 사과 프롬프트와 기록 없을 때 문장이 없던 시스템 프롬프트의 결과(4절 마지막 줄)는 같은 날 실제로 본 결과예요.
- 문제 해결의 오류 문구는 같은 날 실제로 낸 문구예요. 틀린 키(`lable`)는 오류 없이 버려지는 것을 확인했어요.
- 셋째 칸 목록에 이름을 빠뜨리거나 목록을 뺐을 때의 결과는 2026-12-22에 `langgraph` 1.3.5와 답을 고정한 가짜 모델로 확인했어요.
- `desk_graph.py`의 출력 칸은 `tools/out/162-12.txt`와 같은 2026-12-21 응답이에요. 2026-12-22에는 4강의 끝 폴더에 파일 다섯 개를 넣고 답을 고정한 가짜 모델로 모두 돌려 봤어요(Python 3.14, `langchain` 1.7.0, `langgraph` 1.3.5). `lost_desk`를 더한 모습도 같은 방법으로 확인했고, 2026-12-23에 M1 Max에서 진짜 모델로 두 번 돌렸을 때는 "어제 우산을 두고 갔어요."를 모두 분실물로 나눴어요.
- 리듀서(`Annotated[list, add]`), 병렬 노드, 하위 그래프, `Send`는 다루지 않아요. `MessagesState`가 덧붙이는 방식으로 정해져 있다는 것만 말해요.
- 그래프 그림을 PNG로 뽑는 `draw_mermaid_png()`는 바깥 서비스에 그림을 요청해서 쓰지 않았어요.

슬라이드에만 쓰는 출력(4강 에이전트의 그래프, `invoke`와 `stream`의 상태, 오류 다섯 가지, 문의 나누기, 상담 기록)은 `tools/gen_slides_extra.py`가 `tools/out/162-05.txt`~`162-15.txt`로 받아요. 이미 받은 칸은 건너뛰어요. 4강 에이전트 그래프는 4강 폴더의 `src/cafe_tools.py` 도구를 불러와 그리고, 문의 나누기는 `src/desk_graph.py`를 불러와 돌려요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langgraph-state-slides.html
node ../tools/export.js slides langgraph-state-slides.pdf
uv run --with langchain==1.7.0 tools/gen_practice.py
```

- 실습 칸(`practice.json`)은 `tools/gen_practice.py`가 만들어요. 처음 코드, 틀린 답, 맞는 답을 진짜 `langgraph`와 브라우저용 흉내(`tools/mini_langgraph.py`)로 모두 돌려 출력이 같은지 봐요. `langgraph` 버전을 올리면 다시 돌려요.
- 슬라이드 출력은 2026-12-21 같은 작업 컴퓨터에서 받았어요. 문의 나누기(162-12)에서 주차 문의가 주문으로 분류된 것은 실제 결과이고, 덱은 이 틀린 분류를 7강 평가로 잇는 장면으로 써요.
- `check.js`와 `boxcheck.js`를 돌리고 28장 그림을 모두 봤어요(2026-12-23, macOS). 글자가 상자를 넘거나 서로 겹친 곳은 없었어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 4강 · 에이전트와 도구](../161-langchain-agent) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기 →](../163-langgraph-interrupt)

<!-- /curriculum:nav -->
