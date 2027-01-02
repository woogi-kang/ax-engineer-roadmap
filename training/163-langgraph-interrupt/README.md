# LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기

> 그래프를 중간에 멈춰 두고, 관리자가 승인, 고치기, 거절 가운데 하나를 고르면 이어서 실행해요. 멈춘 상태를 PostgreSQL에 저장하면 프로그램을 끝낸 뒤에 다른 프로그램에서도 이어 갈 수 있어요. 이어서 실행할 때 알림이 두 번 가고 환불이 두 번 되는 문제도 직접 겪어 보고 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/163-langgraph-interrupt/langgraph-interrupt-slides.html) · [PDF 받기](https://axroadmap.com/decks/163-langgraph-interrupt/langgraph-interrupt-slides.pdf) | [LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) | [LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기](../164-langsmith) |

<!-- /curriculum:top -->

> 모델의 답은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 받은 결과예요. 답은 버전과 컴퓨터에 따라 조금씩 달라요.

## 학습 목표

- 노드에서 `interrupt()`를 호출해 그래프를 멈추고, 관리자에게 보여 줄 내용을 넘겨요.
- `Command(resume=값)`으로 결정을 보내고, 승인, 고치기, 거절을 나눠 처리해요.
- `get_state()`로 저장된 상태와 다음에 실행할 노드를 확인해요.
- `PostgresSaver`로 상태를 DB에 저장하고, 다른 프로그램에서 같은 `thread_id`로 이어서 실행해요.
- 멈춘 노드가 첫 줄부터 다시 실행된다는 것을 알고, 노드 나누기와 멱등 키로 알림과 환불이 한 번만 되게 고쳐요.

## 시작하기 전에

| 알아야 할 것 | 배운 강의 |
| --- | --- |
| 상태, 노드, 조건부 엣지, 체크포인터, `thread_id` | [5강](../162-langgraph-state) |
| `HumanInTheLoopMiddleware`와 `Command(resume=…)` | [4강](../161-langchain-agent) |
| `docker start`, `docker exec … psql` | [Docker와 데이터베이스 6강](../34-docker-postgres) |
| `vdb` 컨테이너(비밀번호 `shop1234`) | [RAG 4강](../148-pgvector) |
| 멱등 키 | [FastAPI 10강](../178-retry-idempotency) |

4강과 5강에서 쓴 `langchain-agent` 폴더에서 계속해요. DB를 켜고, 상태를 PostgreSQL에 저장하는 패키지를 설치해요.

```bash
cd ~/langchain-agent
docker start vdb
uv add "langgraph-checkpoint-postgres==3.3.0" "psycopg[binary]"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 게시 전에 확인하기 | 3~5 | 모델이 지어낸 약속이 답글에 들어간 예, 관리자가 확인하는 노드를 넣을 자리 |
| 2 · 노드에서 멈추기 | 6~9 | `interrupt()`로 그래프 멈추기, 멈출 때 넘긴 값과 저장된 상태 꺼내 보기 |
| 3 · 이어서 실행하기 | 10~12 | `Command(resume=…)`로 승인, 고치기, 거절을 보내고 결과 비교하기 |
| 4 · 상태를 DB에 저장하기 | 13~16 | `PostgresSaver`로 바꿔 저장하고 다른 프로그램에서 승인하기, 저장된 테이블 보기 |
| 5 · 다시 실행되는 노드 | 17~19 | 알림이 두 번 가는 이유, 노드를 나누고 멱등 키를 보내 고치기 |
| 6 · 비교와 오류 | 20~22 | 4강의 미들웨어와 다른 점, `thread_id`를 잘못 적었을 때와 DB가 꺼졌을 때 나는 오류 |
| 7 · 환불 승인함 | 23~24 | 환불 신청 세 건을 받아 두고 그 가운데 하나만 승인하기 |
| 정리 | 25~27 | 오류별 해결 방법, 상황별로 쓸 코드, 한 장 요약 |

## 핵심 개념

### 승인을 기다리는 동안 서버가 꺼진 상황 (3~5쪽)

고객이 스프링노트 2개, 9,000원의 환불을 신청했어요. "우리 문구"에서는 관리자가 주문을 확인해야 환불이 나가는데, 몇 시간 뒤에야 확인하는 날도 있어요. 그사이 서버를 다시 시작하면 메모리에만 있던 신청은 사라져요. 환불을 마친 직후에 서버가 꺼져도 문제예요. 처리했다는 기록이 남지 않아서, 서버를 다시 켰을 때 같은 고객에게 9,000원을 한 번 더 환불할 수 있어요.

리뷰 답글도 사람이 확인하고 내보내야 해요. 5강의 그래프는 배송이 늦었다는 리뷰에 "출고 후 24시간 내에 바로 문자로 안내드릴게요"라고 답글을 썼는데, 쇼핑몰에서 정한 적 없는 약속이에요.

### 배우는 내용 (5쪽)

LangGraph의 `interrupt()`는 노드를 실행하다가 그래프를 멈추는 함수예요. 멈춘 상태를 저장해 두고, 나중에 사람이 결정을 보내면 이어서 실행해요. 이 강의에서는 리뷰 답글을 승인하는 그래프를 먼저 만들고, 같은 방법으로 환불 승인함을 만들어요. 승인함은 관리자의 결정을 기다리는 신청을 모아 보여 주는 프로그램이에요.

```mermaid
sequenceDiagram
    participant P as 프로그램
    participant N as 멈추는 노드
    participant S as 체크포인터
    P->>N: invoke(리뷰, thread_id)
    N->>S: interrupt()에서 멈추고 상태 저장
    S-->>P: __interrupt__에 담긴 리뷰와 초안
    Note over P,S: 프로그램을 끄고 기다려도 돼요
    P->>S: Command(resume=결정), 같은 thread_id
    S->>N: 저장한 상태로 노드를 다시 실행
    N-->>P: 결정을 받아 끝까지 실행
```

체크포인터는 그래프의 상태를 저장하는 곳이에요. `thread_id`는 저장한 상태를 찾는 이름이라서, 멈출 때와 이어서 실행할 때 같은 값을 써야 해요.

### 필요한 이유 (13, 18~19쪽)

실습 파일을 실행해 보면, 상태를 저장하는 곳과 노드를 나누는 방법에 따라 결과가 아래처럼 달라요.

| 상황 | 코드를 쓴 방법 | 결과 |
| --- | --- | --- |
| 새 프로그램에서 상태 찾기 | `InMemorySaver`로 메모리에 저장하기 | 저장된 상태가 없어요 |
| 새 프로그램에서 상태 찾기 | `PostgresSaver`로 DB에 저장하기 | 앞 프로그램이 저장한 상태를 찾아요 |
| 결정을 받고 이어서 실행하기 | 알림과 `interrupt()`를 한 노드에 두기 | 알림이 두 번 가요 |
| 결정을 받고 이어서 실행하기 | 알림 노드를 따로 두기 | 알림이 한 번 가요 |
| 환불 직후 꺼진 프로그램을 다시 실행하기 | 결제 서버에 환불만 요청하기 | 같은 환불을 두 번 처리해요 |
| 환불 직후 꺼진 프로그램을 다시 실행하기 | `thread_id`를 멱등 키로 함께 보내기 | 환불을 한 번만 처리해요 |

알림이나 환불이 두 번 나가도 오류 메시지는 나오지 않아서, 기록을 세어 보지 않으면 고객이 알려 줄 때까지 모를 수 있어요.

### 노드에서 멈추기 (6~9쪽)

`interrupt()`를 호출하면 그래프가 그 줄에서 멈춰요. 괄호 안에 넣은 값은 `invoke()`가 반환한 결과의 `__interrupt__`에 들어 있으니, 꺼내서 승인 화면에 보여 주면 돼요.

멈춘 뒤에 `get_state(config)`를 호출하면 저장된 상태가 나와요. `values`는 지금까지의 상태이고, `next`는 다음에 실행할 노드의 이름이에요. 그래프가 끝까지 실행됐으면 `next`가 빈 튜플이에요. 그래서 승인함에는 `next`가 비어 있지 않은 요청만 보여 줘요.

### 결정을 보내 이어서 실행하기 (10~12쪽)

같은 `thread_id`로 `Command(resume=값)`을 보내면, 멈췄던 `interrupt()`가 그 값을 반환해요. 값의 모양은 직접 정해요. 이 강의에서는 `{"action": "approve"}`처럼 딕셔너리에 결정을 적었어요.

| 관리자의 결정 | 보내는 값 | 이어서 하는 일 |
| --- | --- | --- |
| 승인 | `{"action": "approve"}` | `post`에서 초안을 게시해요 |
| 고치기 | `{"action": "edit", "reply": 고친 글}` | `post`에서 관리자가 고친 글을 게시해요 |
| 거절 | `{"action": "reject"}` | 게시하지 않고 끝나요 |

### 상태를 DB에 저장하기 (13~16쪽)

`InMemorySaver`는 실행 중인 프로그램의 메모리에 상태를 저장해서, 프로그램이 끝나면 함께 사라져요. 체크포인터를 `PostgresSaver`로 바꾸면 그래프 코드는 그대로 두고 상태만 DB에 저장해요. 그러면 서버를 다시 시작했거나 다른 프로그램에서 승인해도 멈춘 노드부터 이어 가요. LangGraph 문서도 운영 환경에서는 [프로그램이 꺼져도 상태가 남는 체크포인터를 쓰라고 안내해요](https://docs.langchain.com/oss/python/langgraph/interrupts).

### 다시 실행돼도 한 번만 처리하기 (17~19쪽)

이어서 실행할 때 LangGraph는 멈춘 줄이 아니라 멈춘 노드의 첫 줄부터 다시 실행해요. `interrupt()` 앞에 문자를 보내는 코드가 있으면 문자가 한 번 더 가요. 상태는 노드가 끝나야 저장되고, 노드의 어디까지 실행했는지는 기록하지 않기 때문이에요.

문자를 보내는 코드를 앞 노드로 옮기면, 이미 끝난 노드는 다시 실행하지 않으니 문자도 한 번만 가요. 환불처럼 승인받고 할 일은 멈춘 노드 다음에 둬요.

노드를 나눠도 환불이 두 번 될 때가 있어요. 환불한 직후, 노드가 끝났다고 저장하기 전에 프로그램이 꺼지면 환불 노드를 다시 실행하기 때문이에요. 이때 결제 서버에 멱등 키를 함께 보내면 같은 환불을 두 번 처리하지 않아요. 멱등 키는 같은 요청인지 알아보는 값이라서 다시 실행해도 바뀌지 않는 `thread_id`를 써요.

### 실무에서 쓰는 방식

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 환불을 `print`로 출력하기 | 결제 서버에 멱등 키를 함께 보내기 | 환불한 직후에 프로그램이 꺼지면 두 번 환불해요 | 실습 6에서 키가 있을 때와 없을 때를 비교해요 |
| 누가 승인했는지 남기지 않기 | 승인한 사람의 이름과 시각 기록하기 | 잘못 나간 환불을 누가 승인했는지 찾지 못해요 | 결정에 `"by": "admin"`을 추가하고 상태에 저장해 보세요 |
| 승인이 올 때까지 계속 기다리기 | 정한 기간이 지나면 담당자에게 알리기 | 관리자가 놓친 환불 신청이 며칠씩 남아 있어요 | `RefundState`에 `asked_at`을 추가해 승인함에서 며칠째인지 출력해 보세요 |
| 끝난 요청의 상태도 모두 남기기 | 보관 기간을 정하고 `saver.delete_thread(thread_id)`로 지우기 | 상태를 저장하는 테이블이 계속 커져요 | `review-42`를 지우고 실습 3의 `SELECT`를 다시 실행해 보세요 |

`interrupt()`에는 기한이 없어서, 오래 기다린 요청을 찾아 알리는 코드는 직접 만들어야 해요. 승인 버튼을 누른 사람에게 환불할 권한이 있는지도 서버에서 확인해야 하는데, 방법은 [LLM 운영 4강](../173-guardrails)에서 배워요.

새 버전을 배포하기 전에는 기다리는 요청이 있는지도 확인해요. 저장된 상태에는 다음에 실행할 노드의 이름이 있어서, 멈춰 있는 동안 [노드 이름을 바꾸거나 노드를 지우는 것은 LangGraph가 지원하지 않아요](https://docs.langchain.com/oss/python/langgraph/graph-api).

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 4강의 `HumanInTheLoopMiddleware` | 미들웨어를 한 줄 추가하면 도구를 실행하기 직전에 멈춰요 | 도구를 실행할 때만 멈추고, 정해진 모양으로 결정을 보내야 해요 |
| `interrupt()` | 원하는 노드에서 멈추고, 주고받는 값을 직접 정해요 | 노드가 첫 줄부터 다시 실행되니 두 번 하면 안 되는 일을 나눠 둬야 해요 |
| 환불 테이블에 `status` 열 두기 | 그래프 없이 SQL로 처리하고, 기다리는 요청을 찾기 쉬워요 | 승인한 뒤 어디부터 실행할지를 직접 코드로 써야 해요 |

### 선택 기준

- 에이전트가 고른 도구를 실행하기 전에만 확인하면 되는 경우에는 미들웨어로 충분해요.
- 초안 쓰기, 확인, 게시처럼 순서가 정해진 일의 중간에 사람이 결정해야 하면 `interrupt()`를 써요.
- 환불 신청을 받아 승인만 하고 모델은 쓰지 않는다면, 테이블의 `status` 열로 처리하는 편이 단순해요. 이 강의의 환불 승인함은 멈추고 이어서 실행하는 방법을 짧게 연습하려고 만든 예제예요.
- 금방 되돌릴 수 있는 일이면, 확인을 기다리지 말고 먼저 실행한 뒤 취소 버튼을 보여 주는 방법도 있어요.

여러 단계를 거치는 일이 중간에 실패했을 때 앞 단계를 되돌리는 방법은 [워크플로우 설계](https://axroadmap.com/ax/workflow/) 글에서 다뤄요.

## 실습

이 강의 폴더의 [src](./src)에 있는 파이썬 파일 열 개를 `langchain-agent` 폴더에 복사하고, 명령도 그 폴더에서 실행해요.

### 1. 답글을 승인하는 그래프 읽기 (6~7쪽)

[src/reply_graph.py](./src/reply_graph.py)에는 답글을 쓰는 `draft`, 관리자가 확인하는 `review_by_admin`, 게시하는 `post` 노드가 있어요. 실제로 게시하는 대신 `posted.json`에 답글을 추가해요.

```python
def review_by_admin(state: ReplyState) -> dict:
    # 그래프가 여기서 멈춰요. 관리자 화면에는 이 딕셔너리의 내용을 보여 줘요.
    decision = interrupt({"review": state["review"], "draft": state["reply"]})
    # 이어서 실행할 때 Command(resume=…)에 넣은 값이 decision에 들어와요.
    if decision["action"] == "edit":
        return {"reply": decision["reply"], "approved": True}
    return {"approved": decision["action"] == "approve"}
```

다음 노드는 `after_review`가 정해요. 승인하거나 고쳤으면 `"post"`를, 거절했으면 `END`를 반환해요. `build(checkpointer)` 함수는 체크포인터를 받아 그래프를 만들어요. 실습 2에서는 메모리에, 실습 3에서는 DB에 저장하는 체크포인터를 넘겨요.

### 2. 승인, 고치기, 거절 보내기 (8~12쪽)

[src/run_memory.py](./src/run_memory.py)는 리뷰 세 개를 넣어 멈춘 다음, `graph.invoke(Command(resume=decision), config)`로 승인, 고치기, 거절을 하나씩 보내요.

```bash
uv run run_memory.py
```

```
== 리뷰 1: 주문하고 일주일을 기다렸어요.
멈춤: 일주일을 기다리게 해서 죄송해요.  
빠르게 배송해드릴 수 있도록 노력하고 있어요.
다음 노드: ('review_by_admin',)
결정: approve → 승인
최종 답글: 일주일을 기다리게 해서 죄송해요.  
빠르게 배송해드릴 수 있도록 노력하고 있어요.

== 리뷰 2: 스프링노트는 튼튼한데 배송이 너무 느려요.
멈춤: 배송 지연에 대해 진심으로 죄송해요. 다음엔 빠르게 출고해서 보답드릴게요.
다음 노드: ('review_by_admin',)
결정: edit → 승인
최종 답글: 배송이 늦어 불편하셨죠, 죄송해요. 다음 달부터 출고를 하루 두 번으로 늘려요.

== 리뷰 3: 상자가 찌그러져서 왔어요.
멈춤: 상자 찌그러졌다는 점 정말 죄송해요. 재발 방지를 위해 개선해 드릴게요.
다음 노드: ('review_by_admin',)
결정: reject → 게시 안 함
최종 답글: 상자 찌그러졌다는 점 정말 죄송해요. 재발 방지를 위해 개선해 드릴게요.
```

두 번째 초안은 빠르게 출고하겠다고만 해서, 관리자가 출고를 하루 두 번으로 늘린다는 계획을 적어 고쳤어요. 세 번째 초안에는 교환이나 반품 안내가 없어서 거절했어요. 거절한 리뷰에도 "최종 답글"이 나오는 것은 상태에 남아 있는 글을 출력하기 때문이에요. 게시한 글을 모은 `posted.json`에는 첫 번째와 두 번째 답글만 있어요. 프로그램을 다시 실행하면 두 개가 또 추가되니, 처음부터 확인하려면 파일을 지우고 실행해요.

### 3. DB에 저장하고 다른 프로그램에서 승인하기 (13~16쪽)

[src/forget.py](./src/forget.py)는 새 프로그램에서 `review-1`의 상태를 찾아요. `uv run forget.py`를 실행하면 `values: {}`와 `next: ()`가 나와요. 실습 2의 프로그램이 끝나면서 저장한 상태도 사라졌기 때문이에요.

[src/pg_start.py](./src/pg_start.py)는 상태를 DB에 저장하고, 그래프가 멈추면 끝나요.

```python
DB = "postgresql://postgres:shop1234@localhost:5432/postgres"
config = {"configurable": {"thread_id": "review-42"}}

with PostgresSaver.from_conn_string(DB) as saver:
    saver.setup()  # 저장용 테이블을 처음 한 번 만들어요. 이미 있으면 그대로 둬요.
    graph = build(saver)
    result = graph.invoke({"review": "주문하고 일주일을 기다렸어요."}, config)
```

[src/pg_resume.py](./src/pg_resume.py)는 같은 `thread_id`로 상태를 읽고 승인을 보내요.

```bash
uv run pg_start.py
uv run pg_resume.py
```

```
멈춤: 일주일을 기다리게 해서 죄송해요.  
빠르게 배송해드릴 수 있도록 노력하고 있어요.
프로그램을 끝내요. 승인은 나중에 pg_resume.py로 해요.
DB에서 꺼낸 상태: 주문하고 일주일을 기다렸어요. / ('review_by_admin',)
승인 뒤 다음 노드: ()
게시한 답글: 일주일을 기다리게 해서 죄송해요.  
빠르게 배송해드릴 수 있도록 노력하고 있어요.
```

두 번째 프로그램에는 리뷰를 넣지 않았는데도 첫 번째 프로그램이 저장한 리뷰가 나왔어요. `draft`는 다시 실행하지 않아서 게시한 답글도 초안과 같아요. 상태가 몇 번 저장됐는지 DB에서 세어 봐요.

```bash
docker exec -it vdb psql -U postgres -c 'SELECT thread_id, count(*) FROM checkpoints GROUP BY thread_id;'
```

```
 thread_id | count 
-----------+-------
 review-42 |     5
(1 row)
```

멈추기 전과 이어서 실행한 뒤를 합쳐 다섯 번 저장됐어요. `pg_start.py`를 여러 번 실행했다면 숫자가 더 커요. 같은 방법으로 `\dt checkpoint*`를 실행하면 `setup()`이 만든 테이블 네 개가 나와요. 회사에서는 업무 데이터와 섞이지 않게 DB나 스키마를 따로 둬요.

### 4. 알림이 두 번 가는 노드 고치기 (17~19쪽)

[src/pitfall.py](./src/pitfall.py)는 관리자에게 알림을 보내고 결정을 기다리는 그래프를 두 가지로 만들어 비교해요. 첫 번째 그래프는 알림과 기다리기를 한 노드에 넣었어요.

```python
def notify_and_wait(state: State) -> dict:
    print("  관리자에게 알림 문자를 보냈어요.")  # 멈추기 전에 한 일
    decision = interrupt({"review": state["review"]})
    return {"approved": decision["action"] == "approve"}
```

```bash
uv run pitfall.py
```

```
== 알림과 멈춤을 한 노드에
처음 실행:
  관리자에게 알림 문자를 보냈어요.
이어 가기:
  관리자에게 알림 문자를 보냈어요.

== 알림 노드를 따로
처음 실행:
  관리자에게 알림 문자를 보냈어요.
이어 가기:
```

`notify`와 `wait`로 나눈 두 번째 그래프에서는 알림이 한 번만 갔어요. [src/which_line.py](./src/which_line.py)는 첫 번째 그래프에서 실행한 줄의 번호를 출력해요. `uv run which_line.py`를 실행하면 처음에는 15번 줄에서 문자를 보내고 16번 줄의 `interrupt()`에서 멈춰요. 이어서 실행할 때도 16번이 아니라 15번 줄부터 시작해요.

```
== 이어 가기
15번 줄
  관리자에게 알림 문자를 보냈어요.
16번 줄
17번 줄
저장된 값: {'review': '주문하고 일주일을 기다렸어요.', 'approved': True}
다음 노드: ()
```

멈췄을 때 저장된 값에는 리뷰만 있고, 문자를 보냈다는 기록은 없어요. 실습 1에서 `draft`와 `review_by_admin`을 나눈 이유도 같아요. 둘을 한 노드에 두면 이어서 실행할 때 모델이 답글을 새로 써서, 관리자가 승인한 글과 다른 글이 게시될 수 있어요.

### 5. 환불 승인함 만들기 (23~24쪽)

[src/refund_start.py](./src/refund_start.py)는 환불 신청 세 건을 받아 `ask_admin` 노드에서 멈추고 끝나요. 신청마다 `thread_id`를 다르게 정했어요. [src/refund_inbox.py](./src/refund_inbox.py)는 기다리는 신청을 모두 보여 주고 `refund-2`를 승인해요.

```bash
uv run refund_start.py
uv run refund_inbox.py
```

```
멈춤 refund-1: 스탬프 1개 6,500원
멈춤 refund-2: 스프링노트 2개 9,000원
멈춤 refund-3: 지우개 1개 3,500원
== 대기 중인 환불
대기 refund-1: 스탬프 1개 6,500원 ('ask_admin',)
대기 refund-2: 스프링노트 2개 9,000원 ('ask_admin',)
대기 refund-3: 지우개 1개 3,500원 ('ask_admin',)
== refund-2 승인
  환불 처리: 스프링노트 2개 9,000원
== 남은 환불
대기 refund-1: 스탬프 1개 6,500원 ('ask_admin',)
대기 refund-3: 지우개 1개 3,500원 ('ask_admin',)
```

`refund_inbox.py`를 고쳐 `refund-3`을 거절해 보세요. `thread_id`와 `action`, 그 앞에 출력하는 제목을 바꾸면 돼요. 맞게 고쳤으면 "환불 처리" 줄이 나오지 않고 `refund-1`만 남아요.

### 6. 환불 직후 프로그램이 꺼질 때 (19쪽)

[src/crash_refund.py](./src/crash_refund.py)는 환불을 요청한 직후 일부러 프로그램을 종료해요. 결제 서버가 없으니 환불은 `paid.json`에 기록해요. `uv run crash_refund.py`를 두 번 실행하면, 첫 번째에는 중간에 꺼지고 두 번째에는 저장된 상태부터 이어서 실행해요.

```
환불을 승인해요
  결제 서버: 스프링노트 2개 9,000원 환불
  환불한 직후에 프로그램이 꺼졌어요
이어 가기. 다음 노드: ('refund',)
  결제 서버: 스프링노트 2개 9,000원 환불
환불 기록: 2건
```

DB에는 `refund` 노드가 끝났다는 기록이 없어서, 9,000원을 두 번 환불했어요. `USE_KEY`를 `True`로 바꾸면 `thread_id`를 멱등 키로 함께 보내고, 결제 서버는 이미 처리한 키를 건너뛰어요. 다시 두 번 실행하면 두 번째 출력이 이렇게 달라져요.

```
이어 가기. 다음 노드: ('refund',)
  결제 서버: crash-key는 이미 환불했어요
환불 기록: 1건
```

`refund` 노드는 똑같이 두 번 실행됐지만 환불은 한 번만 처리했어요. 멱등 키를 노드 안에서 `uuid4()`로 만들면 실행할 때마다 값이 달라져서 두 번째 환불을 막지 못해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `interrupt(값)` | 노드에서 멈추고 관리자에게 보여 줄 값 넘기기 |
| `result["__interrupt__"][0].value` | 멈출 때 넘긴 값 꺼내기 |
| `graph.get_state(config)` | 저장된 상태(`values`)와 다음 노드(`next`) 확인하기 |
| `graph.invoke(Command(resume=값), config)` | 결정을 보내 이어서 실행하기 |
| `PostgresSaver.from_conn_string(DB)` | `with`와 함께 써서 DB에 저장하는 체크포인터 열기 |
| `saver.setup()` | 상태를 저장할 테이블 만들기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| 이어서 실행했는데 `KeyError: 'review'` | 저장된 적 없는 `thread_id`라서 첫 노드부터 실행했어요 | `get_state(config).next`를 확인하고, 멈출 때 쓴 `thread_id`로 바꿔요 |
| `psycopg.OperationalError: connection failed: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb`를 실행해요 |
| `psycopg.errors.UndefinedTable: relation "checkpoints" does not exist` | 상태를 저장할 테이블을 만들기 전에 승인부터 했어요 | `setup()`을 호출하는 `pg_start.py`나 `refund_start.py`를 먼저 실행해요 |
| 문자나 환불이 두 번 나가요 | `interrupt()` 앞의 코드를 다시 실행했거나, 저장하기 전에 프로그램이 꺼졌어요 | 노드를 나누고(실습 4) 멱등 키를 함께 보내요(실습 6) |
| 승인을 기다리던 리뷰가 사라졌어요 | 같은 `thread_id`로 다른 리뷰를 넣어서 상태를 덮어썼어요 | 리뷰마다 다른 `thread_id`를 써요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_responses.py
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_slides_extra.py
uv run --with langchain==1.7.0 tools/gen_practice.py
python3 tools/gen.py slides && python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides langgraph-interrupt-slides.html
```

- 모델의 답과 실습 1~6의 출력은 2027년 1월 2일에 GitHub Actions의 리눅스 서버(CPU 4개, Python 3.13)에서 `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langgraph-checkpoint-postgres` 3.3.0, `pgvector/pgvector:pg18` 컨테이너로 받았어요. 결과는 `tools/out`에 있어요.
- `163-11.txt`(DB 연결 실패)는 2026년 12월 21일에 서버가 없는 5433번 포트로 연결해서 받았어요. `gen_slides_extra.py`는 이미 있는 파일을 건너뛰니, 새로 받으려면 지우고 실행해요.
- 실습 6의 출력은 `gen_responses.py`로 받지 않아요. `crash_refund.py`를 두 번 실행하고, `USE_KEY`를 `True`로 바꿔 다시 두 번 실행해서 옮겨요.
- `crash_refund.py`의 `durability="sync"`는 다음 노드를 실행하기 전에 상태를 저장하는 설정이에요. 기본값 `async`는 다음 노드를 실행하는 동안 저장해서, 꺼진 시점에 따라 다음 노드가 `ask_admin`으로 남기도 해요.
- `gen_responses.py`는 시작할 때 `review-42`를 지워서 저장 횟수가 항상 5로 나와요. 환불 예제도 받은 뒤 `refund-1`부터 `refund-3`까지 지워요.
- 첫 장의 출력은 5강의 `162-langgraph-state/tools/out/162-01.txt`예요. "다음 달부터 출고를 하루 두 번으로 늘려요"는 예제로 지어낸 답글이에요.
- 한 노드에서 `interrupt()`를 여러 번 쓰는 방법, 비동기 `AsyncPostgresSaver`, 이전 상태로 되돌리기(`get_state_history`)는 다루지 않아요. 승인 화면도 만들지 않아요.
- 근거(2027년 1월 3일 확인): LangGraph의 [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), [Fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance), [Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers.md), [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)의 Graph migrations.

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기 →](../164-langsmith)

<!-- /curriculum:nav -->
