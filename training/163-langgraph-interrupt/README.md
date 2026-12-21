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
- 이어 가면 멈춘 노드가 처음부터 다시 실행된다는 것을 알고, 되돌릴 수 없는 일은 따로 떼어 놓아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `docker start`, `docker exec … psql` | Docker와 데이터베이스 6강 |
| pgvector `vdb` 컨테이너(비밀번호 `cafe1234`) | RAG 4강 |
| `HumanInTheLoopMiddleware`, `Command(resume=…)` | 4강 |
| 상태, 노드, 조건부 엣지, 체크포인터, `thread_id` | 5강 |

```bash
docker start vdb
uv add langgraph-checkpoint-postgres "psycopg[binary]"
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 5강 답글의 말투 문제, 사장님이 고를 노드, 멈추고 이어 가는 큰 그림 |
| 2 · 멈추기 | 6~9 | 노드 셋과 `build(checkpointer)`, `interrupt()`, `__interrupt__`의 값, `get_state()`의 `values`와 `next` |
| 3 · 이어 가기 | 10~12 | `Command(resume=…)`와 결정마다 돌려주는 값, 승인과 고치기, 거절과 `posted.json` |
| 4 · DB에 저장 | 13~16 | 새 프로그램에서 비는 메모리 체크포인터, `PostgresSaver`와 `setup()`, 다른 프로그램에서 이어 가기, 저장 표 네 개 |
| 5 · 다시 실행 함정 | 17~19 | 멈춘 노드를 첫 줄부터 다시 실행, 알림 두 번, 노드 나누기 |
| 6 · 비교와 오류 | 20~22 | 4강 미들웨어와 비교, 멈춘 적 없는 `thread_id`의 `KeyError`, DB 연결 실패 |
| 7 · 실제 상황 | 23~24 | 환불 요청마다 `thread_id`, 다른 프로그램의 승인함에서 하나만 승인 |
| 정리 | 25~27 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **`interrupt(값)`**: 노드 안에서 부르면 그래프가 그 자리에서 멈추고, 결과의 `__interrupt__`에 `값`을 담아 돌려줘요. 체크포인터가 그때까지의 상태를 저장해요.
- **`Command(resume=값)`**: 같은 `thread_id`로 이 값을 넘기면 멈췄던 노드가 다시 실행되고, 이번에는 `interrupt()`가 멈추지 않고 `값`을 돌려줘요.
- **다시 실행**: 이어 갈 때는 멈춘 줄부터가 아니라 멈춘 노드의 첫 줄부터 다시 실행해요. `interrupt()` 앞에 있는 코드는 두 번 실행돼요.

| 4강 `HumanInTheLoopMiddleware` | 이번 강의 `interrupt()` |
| --- | --- |
| 에이전트가 도구를 실행하기 직전에 멈춰요 | 내가 정한 노드의 정한 줄에서 멈춰요 |
| 결정은 `approve`, `edit`, `reject`로 정해져 있어요 | 넘기는 값과 받는 값을 내가 정해요 |
| 안에서는 `interrupt()`를 써요 | 직접 써요 |

## 실습

이 강의 폴더의 [src](./src)를 프로젝트 폴더에 복사해요.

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

`posted.json`에는 승인하거나 고친 두 개만 있어요.

```
[
  {
    "review": "주문하고 20분을 기다렸어요.",
    "reply": "20분을 기다리게 해서 죄송해요.  \n다음엔 빠르게 준비해 드릴게요."
  },
  {
    "review": "라떼는 고소한데 자리가 너무 좁아요.",
    "reply": "자리가 좁아 불편하셨죠, 죄송해요. 다음 달부터 2층 자리를 넓혀요."
  }
]
```

### 3. DB에 저장하고 다른 프로그램에서 이어 가기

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

[src/pg_resume.py](./src/pg_resume.py)는 새 프로그램에서 같은 `thread_id`로 상태를 꺼내 승인해요.

```python
with PostgresSaver.from_conn_string(DB) as saver:
    graph = build(saver)
    saved = graph.get_state(config)
    result = graph.invoke(Command(resume={"action": "approve"}), config)
```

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
docker exec -it vdb psql -U postgres -c '\dt checkpoint*' \
  -c 'SELECT thread_id, count(*) FROM checkpoints GROUP BY thread_id;'
```

```
                  List of tables
 Schema |         Name          | Type  |  Owner   
--------+-----------------------+-------+----------
 public | checkpoint_blobs      | table | postgres
 public | checkpoint_migrations | table | postgres
 public | checkpoint_writes     | table | postgres
 public | checkpoints           | table | postgres
(4 rows)

 thread_id | count 
-----------+-------
 review-42 |     5
(1 row)
```

- `setup()`이 표 네 개를 만들었어요. `checkpoints`에 상태가, `checkpoint_writes`와 `checkpoint_blobs`에 노드가 쓴 값이 들어가요.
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

- 한 노드에 둔 그래프는 이어 갈 때 알림을 한 번 더 보냈어요. 멈춘 노드를 첫 줄부터 다시 실행했기 때문이에요.
- 알림 노드를 따로 둔 그래프는 이어 갈 때 `wait`만 다시 실행해서 알림이 한 번이에요. 끝난 노드는 다시 실행하지 않아요.
- 문자 보내기, 결제, 주문 저장처럼 두 번 하면 안 되는 일은 `interrupt()` 앞에 두지 말고, 노드를 나눠 앞 노드에서 끝내거나 승인 뒤 노드로 옮겨요. 1절의 `draft`가 모델을 부르고 `review_by_owner`는 멈추기만 하는 것도 같은 까닭이에요. 둘을 한 노드에 두면 이어 갈 때 답글을 새로 써요.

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
| 이어 갈 때 문자·결제가 두 번 돼요 | `interrupt()` 앞의 코드가 다시 실행돼요 | 노드를 나눠요(4절) |
| 승인 화면에 낡은 초안이 보여요 | 같은 `thread_id`를 다른 리뷰에도 썼어요 | 리뷰마다 다른 `thread_id`를 써요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 163-langgraph-interrupt
```

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너와 `pgvector/pgvector:pg18` 컨테이너(PostgreSQL 18.7)에서 받았어요. 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`이에요.
- `gen_responses.py`는 시작할 때 `review-42` 기록을 지워서 저장 횟수가 늘 같게 나오게 해요. 수강생이 `pg_start.py`를 여러 번 돌리면 숫자가 커져요.
- 고친 답글 "다음 달부터 2층 자리를 넓혀요"는 예제로 지어낸 문장이에요.
- 문제 해결의 오류 문구는 같은 날 실제로 낸 문구예요.
- 한 노드에 `interrupt()`를 여러 번 쓰는 경우, 비동기 `AsyncPostgresSaver`, 오래된 기록 지우기, 시간 되돌리기(`get_state_history`)는 다루지 않아요. 실제 승인 화면은 FastAPI 과목 뒤 미니 프로젝트에서 붙여요.
- "현업에서는" 링크: /ax/workflow

슬라이드에만 쓰는 출력(`__interrupt__`와 `get_state()` 그대로 찍기, 새 프로그램의 빈 메모리 체크포인터, 오류 두 가지, 환불 승인함)은 `tools/gen_slides_extra.py`가 `tools/out/163-07.txt`~`163-13.txt`로 받아요. 이미 받은 칸은 건너뛰어요. 환불 예제는 `refund-1`~`refund-3` 기록만 쓰고 받은 뒤 지워서, 163-06의 표 출력이 그대로 나와요. DB 연결 실패(163-11)는 다른 사람이 쓰는 `vdb`를 끄지 않으려고 아무 서버도 없는 5433번 포트로 받았어요. 첫 장은 5강의 실제 출력(5강 폴더의 `tools/out/162-01.txt`)을 다시 써요. 슬라이드 원본은 `tools/gen.py`가 만들어요.

```bash
docker start vdb
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 --with langgraph-checkpoint-postgres==3.3.0 --with "psycopg[binary]" tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langgraph-interrupt-slides.html
node ../tools/export.js slides langgraph-interrupt-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 5강 · LangGraph 1: 상태와 분기](../162-langgraph-state) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기 →](../164-langsmith)

<!-- /curriculum:nav -->
