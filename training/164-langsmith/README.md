# LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기

> 에이전트와 그래프는 안에서 모델을 몇 번 부르고, 어느 노드에서 시간이 걸리고, 토큰을 얼마나 썼는지 겉으로 보이지 않아요. LangSmith는 이 실행 기록(trace)을 모아 보여 주고, 질문 모음(데이터셋)으로 평가를 돌려 주는 서비스예요. LangSmith를 쓰려면 계정과 API 키가 있어야 해서, 이 강의는 같은 일을 먼저 내 컴퓨터에서 해요. 실행 기록을 나무 모양으로 찍어 보고, 5강 리뷰 그래프를 평가 함수로 채점하고, 실행 기록에서 전화번호를 가려요. 계정이 있으면 같은 코드에 환경 변수만 더해 LangSmith 화면으로 보내요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/164-langsmith/langsmith-slides.html) · [PDF 받기](https://axroadmap.com/decks/164-langsmith/langsmith-slides.pdf) | [LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기](../163-langgraph-interrupt) | [AI 에이전트와 하네스 1강 · 워크플로와 에이전트](../165-workflow-vs-agent) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0, `langgraph` 1.3.5, `langsmith` 0.18.0으로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요. LangSmith 계정이 있어야 하는 두 칸(`⟦응답 대기: …⟧`)은 계정이 있는 컴퓨터에서 채워요.

## 학습 목표

- 실행 기록(trace)과 그 안의 실행(run)이 나무 모양으로 이어진다는 것을 보고, 시간과 토큰이 어디서 쓰였는지 읽어요.
- LangChain 콜백으로 실행 기록을 내 컴퓨터에 모아요.
- 데이터셋(입력과 기대하는 답)과 평가 함수로 그래프를 채점하고, 틀린 예를 찾아요.
- 같은 데이터셋과 평가 함수를 LangSmith `evaluate()`에 그대로 넘기는 방법을 말해요.
- 실행 기록에 개인정보가 남는 것을 확인하고, 보내기 전에 가려요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 환경 변수로 키를 넣고, 키를 코드와 Git에 남기지 않기 | LLM API와 프롬프팅 2강 |
| 평가 질문 모음, 규칙 검사와 점수 | RAG 7강 |
| 클래스와 상속 | 파이썬 15강 |
| 리뷰 답글 그래프(`review_graph.py`), `stream` | 5강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 결과만 보이는 그래프, LangSmith가 하는 일과 오늘 내 컴퓨터에서 할 일, 콜백 그림 |
| 2 · 실행 기록 | 6~10 | `BaseTracer`와 `_persist_run`, `callbacks`로 넘기기와 `show()`, 좋은 리뷰와 나쁜 리뷰의 실행 나무, 모델 호출 실행 하나의 칸 |
| 3 · LangSmith로 보내기 | 11 | 환경 변수 네 개와 `uv run --env-file .env` |
| 4 · 평가 | 12~15 | 데이터셋 모양, 평가 함수 둘, 내 컴퓨터에서 채점, 틀린 예 두 개 |
| 5 · LangSmith로 평가 | 16~17 | `create_dataset`, `client.evaluate`, 실험을 쌓아 비교하기 |
| 6 · 개인정보 가리기 | 18~20 | 기록에 전화번호가 남는 세 군데, `create_anonymizer`, 정규식이 못 가리는 모양 |
| 7 · 실제 상황 | 21~22 | 섞임 예시 한 줄을 더하고 다시 채점, 회사 밖으로 보낼 것 정하기 |
| 정리 | 23~25 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **실행 기록(trace)과 실행(run)**: `graph.invoke()` 한 번이 실행 기록 하나예요. 그 안에서 노드, 체인, 모델 호출, 파서가 각각 실행 하나가 되고, 부른 쪽 아래에 매달려 나무가 돼요. 실행마다 입력, 출력, 걸린 시간, 토큰 수가 남아요.
- **콜백(callback)**: LangChain 부품이 시작하고 끝날 때마다 불리는 함수 모음이에요. `{"callbacks": [기록기]}`로 넘기면 안쪽 부품까지 모두 기록기를 거쳐요. LangSmith도 이 콜백으로 기록을 모아요.
- **데이터셋과 평가 함수**: 데이터셋은 `inputs`(넣을 값)와 `outputs`(기대하는 답) 쌍의 목록이에요. 평가 함수는 실제 출력과 기대하는 답을 받아 맞으면 `True`를 돌려줘요. RAG 7강의 평가 질문 모음과 규칙 검사를 정해진 모양으로 바꾼 거예요.

| 내 컴퓨터 (이 강의) | LangSmith |
| --- | --- |
| `LocalTracer`로 모아 찍기 | 환경 변수만 켜면 화면에 나무로 보여요 |
| `local_eval.py`의 `for` 반복 | `client.evaluate(target, data=…, evaluators=[…])` |
| 결과를 터미널에서 읽기 | 실험마다 점수가 쌓이고, 두 실험을 나란히 비교해요 |
| `create_anonymizer`로 가린 뒤 파일에 저장 | `Client(anonymizer=…)`로 가린 뒤 보내요 |

## 실습

이 강의 폴더의 [src](./src)를 프로젝트 폴더에 복사해요. `review_graph.py`는 5강과 같아요.

### 1. 실행 기록 모으기

[src/tracing.py](./src/tracing.py)의 `LocalTracer`는 LangChain의 `BaseTracer`를 상속해서, 맨 바깥 실행이 끝날 때마다 기록을 목록에 모아요.

```python
class LocalTracer(BaseTracer):
    """LangSmith가 화면에 보여 주는 실행 기록을 내 컴퓨터에 모아요."""

    def __init__(self, anonymizer=None) -> None:
        super().__init__()
        self.traces = []
        self.anonymizer = anonymizer

    def _persist_run(self, run) -> None:  # 맨 바깥 실행 하나가 끝날 때마다 불려요.
        self.traces.append(run)
```

`show()`는 실행을 들여쓰기로 찍고, 모델 호출(`llm`)에는 입력과 출력 토큰 수를 붙여요. [src/trace_graph.py](./src/trace_graph.py)는 5강 그래프에 리뷰 두 개를 넣어요.

```python
tracer = LocalTracer()
for review in ["직원분이 친절해요!", "주문하고 20분을 기다렸어요."]:
    graph.invoke({"review": review}, {"callbacks": [tracer]})
```

```bash
uv run trace_graph.py
```

```
== 실행 기록 1: 직원분이 친절해요!
LangGraph [chain] 1607ms
  classify [chain] 1605ms
    RunnableSequence [chain] 1604ms
      ChatOllama [llm] 1602ms 토큰 63+14
      PydanticOutputParser [parser] 0ms
    route [chain] 0ms
  thank [chain] 0ms

== 실행 기록 2: 주문하고 20분을 기다렸어요.
LangGraph [chain] 5201ms
  classify [chain] 1590ms
    RunnableSequence [chain] 1589ms
      ChatOllama [llm] 1588ms 토큰 66+14
      PydanticOutputParser [parser] 0ms
    route [chain] 0ms
  apologize [chain] 3611ms
    ChatOllama [llm] 3610ms 토큰 129+32
```

- 맨 위 `LangGraph`가 실행 기록 하나이고, 그 아래 노드(`classify`, `thank`, `apologize`)와 조건부 엣지의 고르는 함수(`route`)가 매달려 있어요.
- `classify` 안을 보면 2강의 `with_structured_output`이 모델 호출(`ChatOllama`)과 파서(`PydanticOutputParser`) 두 단계로 되어 있어요.
- 좋은 리뷰는 모델 호출이 한 번, 나쁜 리뷰는 두 번이에요. 시간 대부분이 모델 호출에서 쓰였고, 답글 쓰기가 출력 토큰이 많아 더 오래 걸렸어요. 느린 곳을 찾을 때 이 나무부터 봐요.

### 2. LangSmith로 보내기

계정이 있으면 [LangSmith](https://smith.langchain.com)에서 API 키를 만들고, 코드는 그대로 둔 채 환경 변수 넷을 켜요. 가입과 요금 조건은 가입할 때 공식 페이지에서 확인해요. 키는 LLM API와 프롬프팅 2강처럼 `.env`에 두고 Git에 올리지 않아요.

```bash
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=발급받은_키
LANGSMITH_PROJECT=cafe-review
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

```bash
uv run --env-file .env trace_graph.py
```

LangSmith 화면의 `cafe-review` 프로젝트에 1절과 같은 나무가 두 개 생겨요. 실행을 누르면 모델에 들어간 프롬프트 글자와 답, 토큰 수, 걸린 시간이 보여요.

키 없이 `LANGSMITH_TRACING=true`만 켜면 프로그램은 돌지만, 기록을 보내지 못했다는 메시지가 찍혀요.

```
⟦응답 대기: 164-05⟧
```

### 3. 데이터셋과 평가 함수로 채점하기

[src/dataset.py](./src/dataset.py)는 리뷰 여덟 개와 기대하는 분류예요. LangSmith 데이터셋과 같은 모양이에요.

```python
DATASET = [
    {"inputs": {"review": "직원분이 친절해요!"}, "outputs": {"label": "좋음"}},
    ...
    {"inputs": {"review": "뷰는 예쁜데 커피가 너무 써요."}, "outputs": {"label": "섞임"}},
]
```

[src/evaluators.py](./src/evaluators.py)의 평가 함수 둘은 인자 이름으로 값을 받아요. LangSmith가 이름을 보고 실제 출력(`outputs`)과 기대하는 답(`reference_outputs`)을 넣어 줘요.

```python
def label_match(outputs: dict, reference_outputs: dict) -> bool:
    """분류가 기대한 답과 같은지 봐요."""
    return outputs["label"] == reference_outputs["label"]


def polite_reply(outputs: dict) -> bool:
    """답글이 해요체인지 봐요. "~습니다", "~니다"로 끝나는 문장이 있으면 실패예요."""
```

[src/local_eval.py](./src/local_eval.py)는 데이터셋을 하나씩 그래프에 넣고 두 함수로 채점해요.

```bash
uv run local_eval.py
```

```
O O  직원분이 친절해요!  → 좋음
O O  주문하고 20분을 기다렸어요.  → 나쁨
O O  라떼는 고소한데 자리가 너무 좁아요.  → 섞임
O O  케이크가 맛있어서 또 왔어요.  → 좋음
O O  빨대가 없어서 불편했지만 커피 맛은 최고예요.  → 섞임
O O  가격이 좀 비싸네요.  → 나쁨
O X  음악 소리가 너무 커서 대화가 힘들었어요.  → 나쁨
      답글: 음악 소리가 너무 커서 죄송해요.   지금부터 음악 볼륨을 조절해서 대화가 힘들지 않게 하겠습니다.
X O  뷰는 예쁜데 커피가 너무 써요.  → 나쁨

label_match: 7/8
polite_reply: 7/8
```

- 앞의 O·X가 분류, 뒤의 O·X가 말투예요. 말투가 틀린 예는 답글을 같이 찍어서 무엇이 틀렸는지 바로 보여요.
- "뷰는 예쁜데 커피가 너무 써요"는 칭찬과 불만이 같이 있는데 나쁨으로 분류했어요. 프롬프트의 섞임 기준을 고치거나 예시를 더하고 다시 돌려서 점수가 오르는지 봐요.
- 음악 리뷰의 답글은 끝 문장이 "하겠습니다"였어요. 5강에서 눈으로 본 말투 문제가 이제 숫자(7/8)로 남아요. 프롬프트를 고친 뒤 이 숫자가 내려가지 않는지 매번 확인해요. 6과목 3강에서 이 채점을 GitHub Actions로 자동으로 돌려요.

### 4. LangSmith로 평가하기

[src/ls_eval.py](./src/ls_eval.py)는 3절의 데이터셋과 평가 함수를 그대로 LangSmith에 넘겨요. 계정이 있을 때만 실행해요.

```python
client = Client()
NAME = "카페 리뷰 분류"

if not client.has_dataset(dataset_name=NAME):
    client.create_dataset(NAME)
    client.create_examples(dataset_name=NAME, examples=DATASET)


def target(inputs: dict) -> dict:
    return graph.invoke(inputs)


results = client.evaluate(target, data=NAME, evaluators=[label_match, polite_reply], experiment_prefix="review-graph")
```

```bash
uv run --env-file .env ls_eval.py
```

```
⟦응답 대기: 164-06⟧
```

LangSmith 화면의 데이터셋 페이지에 실험이 하나 생기고, 예마다 두 점수와 실행 기록이 붙어요. 프롬프트를 고쳐 한 번 더 돌리면 두 실험을 나란히 놓고 어느 예가 좋아지고 나빠졌는지 비교할 수 있어요.

### 5. 실행 기록에서 개인정보 가리기

실행 기록에는 모델에 들어간 글자와 답이 그대로 남아요. LangSmith로 보내면 그 글자가 회사 밖 서비스에 저장돼요. [src/pii_trace.py](./src/pii_trace.py)는 전화번호가 든 예약 문의를 두 번 기록해요. 한 번은 그대로, 한 번은 가리기 함수를 거쳐요.

```python
hide_phone = create_anonymizer([{"pattern": r"010-\d{4}-\d{4}", "replace": "<전화번호>"}])

for name, anonymizer in [("plain", None), ("hidden", hide_phone)]:
    tracer = LocalTracer(anonymizer=anonymizer)
    model.invoke([...], {"callbacks": [tracer]})
    save(tracer, Path(f"traces_{name}.jsonl"))
```

```bash
uv run pii_trace.py
```

```
== traces_plain.jsonl: 전화번호 3번, <전화번호> 0번
== traces_hidden.jsonl: 전화번호 0번, <전화번호> 3번
```

가리지 않은 기록에는 전화번호가 세 번 있어요. 질문에 한 번, 모델이 답에서 번호를 되풀이해서 답 글자와 메시지 안에 두 번이에요. 가린 기록의 입력 부분은 이렇게 저장됐어요.

```
{
  "prompts": [
    "System: 당신은 '우리 카페'의 예약 도우미예요. 해요체로 한 문장만 답해요.\nHuman: 내일 오후 2시에 케이크 하나 예약하고 싶어요. <전화번호>로 연락 주세요."
  ]
}
```

- `create_anonymizer`는 LangSmith 패키지에 들어 있는 함수예요. 딕셔너리 안쪽 글자까지 찾아 바꿔 줘서, 직접 만든 기록기에도 그대로 썼어요.
- LangSmith로 보낼 때는 `Client(anonymizer=hide_phone)`로 만든 클라이언트를 `LangChainTracer(client=client)`에 넣어 콜백으로 넘겨요. 입력이나 출력을 통째로 보내지 않으려면 환경 변수 `LANGSMITH_HIDE_INPUTS=true`, `LANGSMITH_HIDE_OUTPUTS=true`를 켜요.
- 정규식은 정해 둔 모양만 찾아요. "공일공 일이삼사…"처럼 쓰거나 이름, 주소는 이 함수로 못 가려요. 개인정보를 처음부터 모델에 넣지 않는 방법은 6과목 4강에서 다뤄요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `graph.invoke(입력, {"callbacks": [기록기]})` | 실행 기록 모으기 |
| `class 기록기(BaseTracer)`, `_persist_run(self, run)` | 직접 만드는 기록기 |
| `run.name`, `run.run_type`, `run.child_runs`, `run.inputs`, `run.outputs` | 실행 하나의 정보 |
| `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `LANGSMITH_ENDPOINT` | LangSmith로 보내는 환경 변수 |
| `def 평가(outputs, reference_outputs) -> bool` | 평가 함수 모양 |
| `client.create_dataset(이름)`, `client.create_examples(dataset_name=…, examples=…)` | LangSmith 데이터셋 만들기 |
| `client.evaluate(target, data=이름, evaluators=[…])` | LangSmith로 평가 |
| `create_anonymizer([{"pattern": 정규식, "replace": 바꿀 글자}])` | 가리기 함수 만들기 |
| `Client(anonymizer=…)`, `LANGSMITH_HIDE_INPUTS=true` | 보내기 전에 가리기, 입력 숨기기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `Failed to multipart ingest runs: Connection error caused failure to POST https://api.smith.langchain.com/runs/multipart in LangSmith API.` | 회사 방화벽이나 프록시가 LangSmith 주소를 막았어요 | 네트워크 담당자에게 주소를 열어 달라고 하거나, 그 동안은 내 컴퓨터 기록기로 봐요 |
| 화면에 기록이 안 생겨요 | `LANGSMITH_TRACING`이 꺼져 있거나 `.env`를 읽지 않았어요 | `uv run --env-file .env …`로 실행해요 |
| 기록은 생기는데 엉뚱한 프로젝트에 쌓여요 | `LANGSMITH_PROJECT`가 없어 기본 프로젝트로 갔어요 | 프로젝트 이름을 정해 둬요 |
| 평가 함수가 `KeyError`로 실패해요 | 그래프 출력에 평가 함수가 찾는 키가 없어요 | `target()`이 돌려주는 딕셔너리 키를 확인해요 |
| 전화번호가 가려지지 않아요 | 정규식과 글자 모양이 달라요(`010 1234 5678`) | 가릴 모양을 더하고, 가린 결과 파일을 직접 열어 확인해요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 164-langsmith
```

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`이에요. 평가 점수는 돌릴 때마다 조금씩 달라질 수 있어요. 같은 날 앞선 실행에서는 다섯 개짜리 데이터셋이 모두 통과해서, 틀리는 예가 나오도록 리뷰 세 개를 더했어요.
- 164-05, 164-06은 LangSmith 계정이 있는 컴퓨터에서 채워요. 작업 컴퓨터는 LangSmith 주소로 나가는 연결이 막혀 있어서, 키 없이 켰을 때의 메시지 대신 연결이 막혔을 때의 메시지만 확인했어요(문제 해결 첫 줄). 계정 화면 캡처 세 장(나무, 실험 결과, 두 실험 비교)도 그때 덱에 넣어요.
- 화면 이름, 요금, 무료 한도는 자주 바뀌어서 README에 적지 않았어요. 덱을 만들 때 공식 문서와 맞춰요.
- LLM이 채점하는 평가 함수(LLM-as-judge)는 RAG 7강에서 했으니 여기서는 규칙 검사 두 개만 써요. 프롬프트 관리(Prompt Hub), 사용자 피드백, 온라인 평가는 다루지 않아요.
- `LocalTracer`는 수업용으로 줄인 코드예요. 실제로는 LangSmith를 쓰거나, 6과목 2강의 추적과 로그로 이어 가요.
- "현업에서는" 링크: /ax/operations

슬라이드에만 쓰는 출력(모델 호출 실행 하나의 칸, 섞임 예시를 더한 뒤의 분류 채점, 전화번호가 남은 칸, 평가 함수의 `KeyError`)은 `tools/gen_slides_extra.py`가 `tools/out/164-07.txt`~`164-10.txt`로 받아요. 이미 받은 칸은 건너뛰어요. LangSmith 계정은 쓰지 않아요. 덱에는 LangSmith 화면과 164-05, 164-06의 결과를 넣지 않았고, 3·5파트는 코드와 흐름 그림만 보여 줘요. 계정이 생기면 그 장에 캡처를 더해요. 첫 장은 5강의 실제 출력(5강 폴더의 `tools/out/162-01.txt`)을 다시 써요. 슬라이드 원본은 `tools/gen.py`가 만들어요.

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langsmith-slides.html
node ../tools/export.js slides langsmith-slides.pdf
```

- 164-07의 걸린 시간 405672ms는 같은 Ollama에 다른 요청이 몰려 차례를 기다린 시간까지 들어간 실제 값이에요. 덱은 실행 기록의 시간에 기다린 시간도 들어간다는 예로 써요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기](../163-langgraph-interrupt) · [커리큘럼](../README.md) · [다음: AI 에이전트와 하네스 1강 · 워크플로와 에이전트 →](../165-workflow-vs-agent)

<!-- /curriculum:nav -->
