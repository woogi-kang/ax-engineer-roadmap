# LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기

> 5강의 답글 그래프는 모델이 쓴 답글을 바로 내보냈고, 둘째 답글은 말투가 흔들렸어요. 이번에는 답글을 게시하기 전에 그래프를 멈추고 사장님이 승인, 고치기, 거절 중 하나를 고르게 해요. `interrupt()`로 멈추고 `Command(resume=…)`로 이어 가요. 멈춘 상태를 PostgreSQL에 저장해서, 프로그램을 끝냈다가 나중에 다른 프로그램에서 이어 가는 것도 해요. 마지막으로 이어 갈 때 노드가 처음부터 다시 실행되는 함정을 직접 겪어 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/163-langgraph-interrupt/langgraph-interrupt-slides.html) · [PDF 받기](https://axroadmap.com/decks/163-langgraph-interrupt/langgraph-interrupt-slides.pdf) | [LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) | [LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기](../164-langsmith) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langgraph` 1.3.5, `langgraph-checkpoint-postgres` 3.3.0으로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 노드 안에서 `interrupt()`로 그래프를 멈추고, 사람에게 보여 줄 내용을 넘겨요.
- `Command(resume=값)`으로 멈춘 자리부터 이어 가고, 그 값으로 승인, 고치기, 거절을 나눠요.
- `get_state()`로 저장된 상태와 다음에 실행할 노드를 확인해요.
- `PostgresSaver`로 상태를 DB에 저장하고, 다른 프로그램에서 같은 `thread_id`로 이어 가요.
- 이어 가면 멈춘 노드가 처음부터 다시 실행된다는 것을 알고, 되돌릴 수 없는 일은 다른 노드로 나누고 멱등 키를 함께 보내요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `docker start`, `docker exec … psql` | Docker와 데이터베이스 6강 |
| pgvector `vdb` 컨테이너(비밀번호 `cafe1234`) | RAG 4강 |
| `HumanInTheLoopMiddleware`, `Command(resume=…)` | 4강 |
| 상태, 노드, 조건부 엣지, 체크포인터, `thread_id` | 5강 |
| 멱등 키 | FastAPI 10강 |

4강과 5강에서 쓰던 `langchain-agent` 폴더에서 이어 해요. DB를 켜고 저장용 패키지를 더해요.

```bash
cd ~/langchain-agent
docker start vdb
uv add "langgraph-checkpoint-postgres==3.3.0" "psycopg[binary]"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 5강 답글의 말투 문제, 사장님이 고를 노드, 멈추고 이어 가는 큰 그림 |
| 2 · 멈추기 | 6~9 | 노드 셋과 `build(checkpointer)`, `interrupt()`, `__interrupt__`의 값, `get_state()`의 `values`와 `next` |
| 3 · 이어 가기 | 10~12 | `Command(resume=…)`와 결정마다 돌려주는 값, 승인과 고치기, 거절과 `posted.json` |
| 4 · DB에 저장 | 13~16 | 새 프로그램에서 비는 메모리 체크포인터, `PostgresSaver`와 `setup()`, 다른 프로그램에서 이어 가기, 저장 표 네 개 |
| 5 · 다시 실행 함정 | 17~19 | 멈춘 노드를 첫 줄부터 다시 실행, 알림 두 번, 노드 나누기와 멱등 키 |
| 6 · 비교와 오류 | 20~22 | 4강 미들웨어와 비교, 멈춘 적 없는 `thread_id`의 `KeyError`, DB 연결 실패 |
| 7 · 실제 상황 | 23~24 | 환불 요청마다 `thread_id`, 다른 프로그램의 승인함에서 하나만 승인 |
| 정리 | 25~27 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **`interrupt(값)`**: 노드 안에서 부르면 그래프가 그 자리에서 멈추고, 결과의 `__interrupt__`에 `값`을 담아 돌려줘요. 체크포인터가 그때까지의 상태를 저장해요.
- **`Command(resume=값)`**: 같은 `thread_id`로 이 값을 넘기면 멈췄던 노드가 다시 실행되고, 이번에는 `interrupt()`가 멈추지 않고 `값`을 돌려줘요.
- **다시 실행**: 이어 갈 때는 멈춘 줄부터가 아니라 멈춘 노드의 첫 줄부터 다시 실행해요. `interrupt()` 앞에 있는 코드는 두 번 실행돼요.

```mermaid
sequenceDiagram
    participant P as 내 프로그램
    participant N as 멈추는 노드
    participant S as 체크포인터
    P->>N: invoke(리뷰, thread_id)
    Note over N: 첫 줄부터 실행
    N->>S: interrupt()에서 멈추고 상태와 다음 노드 저장
    S-->>P: __interrupt__에 담긴 값
    Note over P,S: 몇 시간이 지나도, 프로그램을 껐다 켜도 저장된 채로 기다려요
    P->>S: invoke(Command(resume=결정), 같은 thread_id)
    S->>N: 저장한 상태를 꺼내 줘요
    Note over N: 첫 줄부터 다시 실행
    N-->>P: interrupt()가 결정을 돌려주고 끝까지 가요
```

| 4강 `HumanInTheLoopMiddleware` | 이번 강의 `interrupt()` |
| --- | --- |
| 에이전트가 도구를 실행하기 직전에 멈춰요 | 내가 정한 노드의 정한 줄에서 멈춰요 |
| 결정은 `approve`, `edit`, `reject`로 정해져 있어요 | 넘기는 값과 받는 값을 내가 정해요 |
| 안에서는 `interrupt()`를 써요 | 직접 써요 |

### 더 깊이 보기

[워크플로우 설계](https://axroadmap.com/ax/workflow/) 글에서는 응답이 끊겨도 같은 반품이 두 번 접수되지 않게 하고, 중간에 실패한 작업을 취소하는 순서를 정해요.

## 실습

이 강의 폴더의 [src](./src)에 든 파이썬 파일 열 개를 `langchain-agent` 폴더에 바로 넣고, 명령도 모두 거기서 쳐요.

### 1. 답글 승인 그래프

[src/reply_graph.py](./src/reply_graph.py)는 답글 쓰기(`draft`) → 사장님 확인(`review_by_owner`) → 게시(`post`) 순서예요. 게시는 `posted.json`에 한 줄 더하는 것으로 대신해요.

```python
def review_by_owner(state: ReplyState) -> dict:
    # 여기서 그래프가 멈춰요. 넘긴 딕셔너리가 사장님 화면에 보일 내용이에요.
    decision = interrupt({"review": state["review"], "draft": state["reply"]})
    # 이어 갈 때 Command(resume=…)로 넘긴 값이 decision이 돼요.
    if decision["action"] == "edit":
        return {"reply": decision["reply"], "approved": True}
    return {"approved": decision["action"] == "approve"}


def after_review(state: ReplyState) -> str:
    if state["approved"]:
        return "post"
    return END
```

`build(checkpointer)`는 체크포인터를 받아 그래프를 만들어요. 2절은 메모리에, 3절은 DB에 저장하려고 함수로 나눴어요.

### 2. 멈추고 이어 가기

[src/run_memory.py](./src/run_memory.py)는 리뷰 세 개를 각각 승인, 고치기, 거절해요.

```python
result = graph.invoke({"review": review}, config)
print("멈춤:", result["__interrupt__"][0].value["draft"])
print("다음 노드:", graph.get_state(config).next)

result = graph.invoke(Command(resume=decision), config)
```

```bash
uv run run_memory.py
```

```
== 리뷰 1: 주문하고 20분을 기다렸어요.
멈춤: 20분을 기다리게 해서 죄송해요.  
다음엔 빠르게 준비해 드릴게요.
다음 노드: ('review_by_owner',)
결정: approve → 승인
최종 답글: 20분을 기다리게 해서 죄송해요.  
다음엔 빠르게 준비해 드릴게요.

== 리뷰 2: 라떼는 고소한데 자리가 너무 좁아요.
멈춤: 고소한 라떼가 정말 기분 좋네요. 자리가 좁아서 불편하셨다니 죄송해요.
다음 노드: ('review_by_owner',)
결정: edit → 승인
최종 답글: 자리가 좁아 불편하셨죠, 죄송해요. 다음 달부터 2층 자리를 넓혀요.

== 리뷰 3: 화장실이 지저분했어요.
멈춤: 화장실이 지저분했어요. 죄송해요.
다음 노드: ('review_by_owner',)
결정: reject → 게시 안 함
최종 답글: 화장실이 지저분했어요. 죄송해요.
```

- 세 번 모두 `review_by_owner`에서 멈췄어요. `get_state(config).next`가 "다음에 실행할 노드"를 알려 줘요.
- 둘째 초안은 리뷰를 따라 하듯 라떼 칭찬으로 시작해서, 사장님이 고친 답글로 바꿨어요. 셋째 초안은 리뷰 문장을 그대로 되풀이해서 거절했어요.

`posted.json`에는 승인한 첫째 답글과 고친 둘째 답글, 두 개만 있어요. `run_memory.py`를 여러 번 돌리면 두 개씩 계속 쌓여요. 처음부터 보려면 `posted.json`을 지우고 다시 돌려요.

### 3. DB에 저장하고 다른 프로그램에서 이어 가기

[src/forget.py](./src/forget.py)는 새 프로그램에서 2절의 `review-1`을 찾아요.

```bash
uv run forget.py
```

```
values: {}
next: ()
```

메모리 체크포인터는 프로그램이 끝나면 사라져요. 사장님이 몇 시간 뒤에 승인한다면 상태를 DB에 둬야 해요. [src/pg_start.py](./src/pg_start.py)는 멈출 때까지만 실행하고 끝나요.

```python
DB = "postgresql://postgres:cafe1234@localhost:5432/postgres"
config = {"configurable": {"thread_id": "review-42"}}

with PostgresSaver.from_conn_string(DB) as saver:
    saver.setup()  # 처음 한 번 저장용 표를 만들어요. 이미 있으면 그냥 지나가요.
    graph = build(saver)
    result = graph.invoke({"review": "주문하고 20분을 기다렸어요."}, config)
```

```bash
uv run pg_start.py
```

```
멈춤: 20분을 기다리게 해서 죄송해요.  
다음엔 빠르게 준비해 드릴게요.
프로그램을 끝내요. 승인은 나중에 pg_resume.py로 해요.
```

[src/pg_resume.py](./src/pg_resume.py)는 새 프로그램에서 같은 `thread_id`로 저장된 상태를 꺼내 보고, `Command(resume={"action": "approve"})`로 이어 가요.

```bash
uv run pg_resume.py
```

```
DB에서 꺼낸 상태: 주문하고 20분을 기다렸어요. / ('review_by_owner',)
승인 뒤 다음 노드: ()
게시한 답글: 20분을 기다리게 해서 죄송해요.  
다음엔 빠르게 준비해 드릴게요.
```

새 프로그램인데도 리뷰와 다음 노드를 DB에서 꺼냈어요. 승인 뒤에는 다음 노드가 빈 튜플이라 그래프가 끝났어요. 저장된 표를 열어 봐요.

```bash
docker exec -it vdb psql -U postgres -c 'SELECT thread_id, count(*) FROM checkpoints GROUP BY thread_id;'
```

```
 thread_id | count 
-----------+-------
 review-42 |     5
(1 row)
```

- `setup()`은 `checkpoint`로 시작하는 표 네 개를 만들어요(`\dt checkpoint*`로 봐요). `checkpoints`에 상태가, `checkpoint_writes`와 `checkpoint_blobs`에 노드가 쓴 값이 들어가요.
- `review-42` 한 대화에 상태가 다섯 번 저장됐어요. 멈추기 전과 이어 간 뒤를 합친 수예요. 대화가 많아지면 오래된 기록을 지우는 일도 필요해요.
- RAG 과목의 `chunks`, 3강의 `lc_chunks`와 같은 DB에 표만 더 생겼어요. 실제 서비스에서는 저장용 DB나 스키마를 따로 둬요.

### 4. 이어 가면 노드가 다시 실행돼요

[src/pitfall.py](./src/pitfall.py)는 사장님께 알림 문자를 보내고 기다리는 그래프를 두 가지로 만들어요. 모델은 쓰지 않아요.

```python
def notify_and_wait(state: State) -> dict:
    print("  사장님께 알림 문자를 보냈어요.")  # 멈추기 전에 한 일
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}
```

둘째 그래프는 알림(`notify`)과 기다리기(`wait`)를 다른 노드로 나눴어요.

```bash
uv run pitfall.py
```

```
== 알림과 멈춤을 한 노드에
처음 실행:
  사장님께 알림 문자를 보냈어요.
이어 가기:
  사장님께 알림 문자를 보냈어요.

== 알림 노드를 따로
처음 실행:
  사장님께 알림 문자를 보냈어요.
이어 가기:
```

한 노드에 둔 그래프는 이어 갈 때 알림을 한 번 더 보냈어요. 어느 줄이 도는지 [src/which_line.py](./src/which_line.py)로 봐요. 첫째 그래프를 그대로 옮기고, 노드 안의 줄이 돌 때마다 VS Code에 보이는 줄 번호를 찍게 했어요.

```bash
uv run which_line.py
```

```
== 처음 실행
15번 줄
  사장님께 알림 문자를 보냈어요.
16번 줄
저장된 값: {'review': '주문하고 20분을 기다렸어요.'}
다음 노드: ('notify_and_wait',)

== 이어 가기
15번 줄
  사장님께 알림 문자를 보냈어요.
16번 줄
17번 줄
저장된 값: {'review': '주문하고 20분을 기다렸어요.', 'approved': True}
다음 노드: ()
```

1. 처음에는 15번 줄에서 문자를 보내고 16번 줄의 `interrupt()`에서 멈춰요. 17번 줄은 돌지 않아요.
2. 이때 체크포인터에는 리뷰와 다음 노드 이름, `interrupt()`에 넘긴 값이 남아요. 문자를 보냈다는 것이나 몇 번 줄에서 멈췄는지는 남지 않아요.
3. 그래서 이어 갈 때는 16번이 아니라 15번 줄부터 다시 돌아 문자가 또 가요.
4. 이번에는 16번 줄이 멈추지 않고 결정을 돌려줘요. 17번 줄까지 끝나야 `approved`가 저장되고 다음 노드가 비어요.

- 알림 노드를 따로 둔 그래프는 이어 갈 때 `wait`만 다시 실행해서 알림이 한 번이에요. 끝나고 상태까지 저장된 노드는 다시 실행하지 않아요.
- 문자 보내기, 결제, 주문 저장처럼 두 번 하면 안 되는 일은 `interrupt()` 앞에 두지 말고, 노드를 나눠 앞 노드에서 끝내거나 승인 뒤 노드로 옮겨요. 1절의 `draft`가 모델을 부르고 `review_by_owner`는 멈추기만 하는 것도 같은 까닭이에요. 둘을 한 노드에 두면 이어 갈 때 답글을 새로 써요.
- 노드를 나눠도 결제가 두 번 될 수 있어요. 결제한 뒤 상태를 저장하기 전에 프로그램이 꺼지면 그 노드를 다시 실행해요. 결제나 메일처럼 밖에 영향을 주는 일에는 멱등 키를 함께 보내요. 6절에서 그 상황을 직접 실행해요.

### 5. 환불 승인함

배운 것을 모아 봐요. [src/refund_start.py](./src/refund_start.py)는 환불 요청 세 건을 받아 모두 사장님 확인에서 멈추고 끝나요. 요청마다 `refund-1`, `refund-2`, `refund-3`처럼 `thread_id`를 따로 줘요. 돈이 오가는 `refund` 노드는 4절에서 본 대로 `interrupt()` 앞이 아니라 승인 뒤에 둬요. 모델은 쓰지 않아요.

[src/refund_inbox.py](./src/refund_inbox.py)는 나중에 따로 여는 승인함이에요. `get_state()`의 `next`가 남은 요청만 대기 중으로 찍고, `refund-2`를 승인해요.

```bash
uv run refund_start.py
uv run refund_inbox.py
```

```
멈춤 refund-1: 케이크 1조각 6,500원
멈춤 refund-2: 라떼 2잔 9,000원
멈춤 refund-3: 스콘 1개 3,500원
== 대기 중인 환불
대기 refund-1: 케이크 1조각 6,500원 ('ask_owner',)
대기 refund-2: 라떼 2잔 9,000원 ('ask_owner',)
대기 refund-3: 스콘 1개 3,500원 ('ask_owner',)
== refund-2 승인
  환불 처리: 라떼 2잔 9,000원
== 남은 환불
대기 refund-1: 케이크 1조각 6,500원 ('ask_owner',)
대기 refund-3: 스콘 1개 3,500원 ('ask_owner',)
```

이번에는 `refund_inbox.py`를 고쳐 `refund-3`을 거절해 봐요. `thread_id`와 `action`(`"reject"`)을 바꾸고, 앞줄의 제목도 맞춰요. "환불 처리" 줄 없이 남은 환불이 `refund-1` 하나면 맞게 고쳤어요.

### 6. 환불한 직후에 프로그램이 꺼지면

[src/crash_refund.py](./src/crash_refund.py)는 환불 노드가 결제 서버에 요청을 보낸 직후 프로그램을 일부러 종료해요. 결제 서버 대신 `paid.json`에 환불을 기록해요. 첫 실행은 도중에 꺼지고, 같은 명령을 다시 치면 이어 가요.

```bash
uv run crash_refund.py
uv run crash_refund.py
```

```
환불을 승인해요
  결제 서버: 라떼 2잔 9,000원 환불
  환불한 직후에 프로그램이 꺼졌어요
이어 가기. 다음 노드: ('refund',)
  결제 서버: 라떼 2잔 9,000원 환불
환불 기록: 2건
```

DB에는 `refund`가 끝났다는 기록이 없어서 다음 노드가 여전히 `refund`예요. 그래서 이어 갈 때 9,000원을 한 번 더 환불했어요. 이번에는 `USE_KEY`를 `True`로 바꾸고 두 번 실행해요. 환불을 요청할 때 `thread_id`를 멱등 키로 함께 보내고, 결제 서버는 이미 처리한 키면 다시 환불하지 않아요. 두 번째 실행의 출력이에요.

```
이어 가기. 다음 노드: ('refund',)
  결제 서버: crash-key는 이미 환불했어요
환불 기록: 1건
```

`refund` 노드는 이번에도 두 번 실행됐지만 환불은 한 번이에요. 키는 다시 실행해도 같은 값이어야 해요. 5절의 승인함이라면 `refund-2`가 키가 돼요. 노드 안에서 `uuid4()`로 새로 만들면 실행할 때마다 값이 달라져서 결제 서버가 다른 요청으로 처리해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `interrupt(보여 줄 값)` | 노드 안에서 멈추기 |
| `result["__interrupt__"][0].value` | 멈추며 넘긴 값 보기 |
| `graph.get_state(config).next`, `.values` | 다음 노드, 저장된 상태 |
| `graph.invoke(Command(resume=값), config)` | 이어 가기 |
| `PostgresSaver.from_conn_string(DB)` | DB 체크포인터 열기 (`with`로 써요) |
| `saver.setup()` | 저장용 표 만들기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| 이어 갔더니 `KeyError: 'review'` | 멈춘 적 없는 `thread_id`로 이어 가서 그래프가 빈 상태로 처음부터 시작했어요 | 멈출 때 쓴 `thread_id`를 그대로 써요. `get_state(config).next`로 먼저 확인해요 |
| `psycopg.OperationalError: connection failed: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb` |
| `psycopg.errors.UndefinedTable: relation "checkpoints" does not exist` | 저장용 표를 만들기 전에 이어 가기나 승인함부터 돌렸어요 | `setup()`이 있는 `pg_start.py`나 `refund_start.py`를 먼저 돌려요 |
| 이어 갈 때 문자·결제가 두 번 돼요 | `interrupt()` 앞의 코드가 다시 실행됐거나, 결제한 뒤 저장하기 전에 프로그램이 꺼졌어요 | 노드를 나누고(4절) 멱등 키를 함께 보내요(6절) |
| 기다리던 리뷰가 오류 없이 승인 대기에서 사라졌어요 | 같은 `thread_id`로 다른 리뷰를 넣어서 앞 리뷰의 자리를 덮었어요 | 리뷰마다 다른 `thread_id`를 써요 |
| 새 초안을 쓰는 동안 승인 화면에 앞 초안이 보여요 | 이것도 같은 `thread_id`를 다시 써서예요. 새 초안이 나올 때까지 앞 리뷰의 `reply`가 상태에 남아 있어요 | 리뷰마다 다른 `thread_id`를 써요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 163-langgraph-interrupt
```

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너와 `pgvector/pgvector:pg18` 컨테이너(PostgreSQL 18.7)에서 받았어요. 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`이에요.
- `gen_responses.py`는 시작할 때 `review-42` 기록을 지워서 저장 횟수가 늘 같게 나오게 해요. 수강생이 `pg_start.py`를 여러 번 돌리면 숫자가 커져요. 고친 답글 "다음 달부터 2층 자리를 넓혀요"는 예제로 지어낸 문장이에요. 문제 해결의 오류 문구는 같은 날 실제로 낸 문구예요.
- 2026-12-22에는 5강의 끝 폴더에서 1절부터 5절까지 차례로 돌려 봤어요(Python 3.14, `langchain` 1.7.0, `langgraph` 1.3.5, `langgraph-checkpoint-postgres` 3.3.0, `psycopg` 3.3.10). 답을 고정한 가짜 모델과 따로 띄운 PostgreSQL 17.8을 썼고, `docker` 명령은 돌리지 않았어요. `which_line.py`의 출력과 `UndefinedTable`은 이때 받은 결과예요. 2026-12-23에 4강부터 새로 만든 폴더(`langgraph` 1.3.6)에서도 출력이 같았어요.
- 2026-12-23에 M1 Max에서 진짜 모델과 `pgvector/pgvector:pg18` 컨테이너로 1절부터 5절까지 다시 돌렸어요. 멈춘 자리와 결정별 게시 결과, 표 네 개, `review-42`의 저장 횟수 5가 모두 같았어요. 이 컴퓨터의 5432번에는 다른 PostgreSQL이 있어서 컨테이너를 54363번으로 띄우고 접속 주소도 바꿨어요.
- 6절은 2026-12-31에 `postgres:18`(18.7) 컨테이너와 `langgraph` 1.3.5, `langgraph-checkpoint-postgres` 3.3.0, `psycopg` 3.3.11로 실행했어요. `durability="sync"`를 빼면 기본값 `async`가 상태를 뒤에서 저장해서, 꺼지는 시점에 따라 다음 노드가 `ask_owner`로 남기도 했어요. 그때도 환불은 두 번 기록됐어요. 다시 실행되는 범위와 멱등 키는 LangGraph 문서의 [Fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)와 [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)에서 확인했어요(2026-12-31).
- 한 노드에 `interrupt()`를 여러 번 쓰는 경우, 비동기 `AsyncPostgresSaver`, 오래된 기록 지우기, 시간 되돌리기(`get_state_history`)는 다루지 않아요. 실제 승인 화면은 FastAPI 과목 뒤 미니 프로젝트에서 붙여요.

슬라이드와 3·5절에 쓰는 출력(`__interrupt__`와 `get_state()` 그대로 찍기, 새 프로그램의 빈 메모리 체크포인터, 오류 두 가지, 환불 승인함)은 `tools/gen_slides_extra.py`가 `src`의 파일을 돌려 `tools/out`의 `163-07.txt`부터 `163-13.txt`까지로 받아요. 이미 받은 칸은 건너뛰어요. 환불 예제는 `refund-1`, `refund-2`, `refund-3` 기록만 쓰고 받은 뒤 지워서, 163-06의 표 출력이 그대로 나와요. DB 연결 실패(163-11)는 다른 사람이 쓰는 `vdb`를 끄지 않으려고 아무 서버도 없는 5433번 포트로 받았어요. 첫 장은 5강의 실제 출력(5강 폴더의 `tools/out/162-01.txt`)을 다시 써요. 슬라이드 원본은 `tools/gen.py`가 만들어요.

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langgraph-interrupt-slides.html
node ../tools/export.js slides langgraph-interrupt-slides.pdf
uv run --with langchain==1.7.0 tools/gen_practice.py
```

- 실습 칸(`practice.json`)은 `tools/gen_practice.py`가 만들어요. 처음 코드, 틀린 답, 맞는 답을 진짜 `langgraph`와 5강의 흉내(`../162-langgraph-state/tools/mini_langgraph.py`)로 모두 돌려 출력이 같은지 봐요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기 →](../164-langsmith)

<!-- /curriculum:nav -->
