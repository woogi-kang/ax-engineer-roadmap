# LangChain과 LangGraph 7강 · LangSmith로 추적하고 평가하기

> 그래프가 어느 단계에서 무엇을 읽고 답했는지, 시간과 토큰을 얼마나 썼는지 기록해요. 정답을 붙인 리뷰 여덟 개로 채점하고, 기록에 남은 전화번호를 가려요. 모두 내 컴퓨터에서 먼저 해 보니 LangSmith 계정은 없어도 돼요. 같은 데이터와 코드로 LangSmith에 보내는 방법도 함께 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/164-langsmith/langsmith-slides.html) · [PDF 받기](https://axroadmap.com/decks/164-langsmith/langsmith-slides.pdf) | [LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기](../163-langgraph-interrupt) | [AI 에이전트와 하네스 1강 · 워크플로와 에이전트](../165-workflow-vs-agent) |

<!-- /curriculum:top -->

> 모델의 답은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 받은 결과예요. 걸린 시간과 답은 컴퓨터에 따라 달라요. LangSmith 계정이 있어야 나오는 화면과 결과는 싣지 않았어요.

## 학습 목표

- LangChain의 콜백으로 실행 기록을 모으고, 단계마다 걸린 시간과 토큰을 읽어요.
- 실행 기록에서 느린 단계를 찾고, 모델이 어떤 프롬프트를 읽었는지 확인해요.
- 정답을 붙인 데이터셋과 평가 함수로 그래프를 채점하고, 프롬프트를 고치기 전과 후의 점수를 비교해요.
- 같은 데이터셋과 평가 함수를 LangSmith의 `evaluate()`에 넘기는 코드를 읽어요.
- 실행 기록에 남은 전화번호를 찾고, 회사 밖으로 보내기 전에 가려요.

## 시작하기 전에

| 알아야 할 것 | 배운 강의 |
| --- | --- |
| 리뷰 답글 그래프(`review_graph.py`) | [5강](../162-langgraph-state) |
| `.env`에 비밀 값을 두고 `.gitignore`에 적기 | 터미널과 Git 5강 |
| 평가 질문 모음과 점수 | [RAG 7강](../151-rag-eval) |
| 클래스와 상속 | 파이썬 15강 |

6강까지 쓴 `langchain-agent` 폴더에서 계속해요. 이 강의 폴더의 [src](./src)에 있는 파이썬 파일 열 개를 그 폴더에 복사해요. `review_graph.py`는 5강과 같은 파일이라 덮어써도 돼요. 더 설치할 것은 없어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 결과만 보고 알 수 없는 것 | 3~5 | 신고받은 답글만 봐서는 알 수 없는 것, LangSmith가 하는 일, 기록을 모으는 원리 |
| 2 · 실행 기록 모으기 | 6~10 | 기록기를 만들어 그래프에 넘기고, 단계마다 걸린 시간과 토큰 읽기 |
| 3 · LangSmith로 보내기 | 11 | `.env`에 환경 변수 네 개를 적어 같은 기록을 LangSmith로 보내기 |
| 4 · 데이터셋으로 채점하기 | 12~15 | 리뷰 여덟 개에 정답을 붙여 채점하고, 틀린 리뷰 세 개에서 고칠 곳 찾기 |
| 5 · LangSmith로 평가하기 | 16~17 | 같은 데이터셋과 평가 함수를 `client.evaluate()`에 넘기는 코드 읽기 |
| 6 · 개인정보 가리기 | 18~20 | 기록에 전화번호가 남는 곳 찾기, `create_anonymizer`로 가리기, 가려지지 않는 번호 |
| 7 · 고치고 다시 재기 | 21~22 | 프롬프트에 예시를 넣고 다시 채점하기, 회사 밖으로 보낼 기록 정하기 |
| 정리 | 23~25 | 오류별 해결 방법, 상황별로 쓸 코드, 한 장 요약 |

## 핵심 개념

### 약속한 문자가 오지 않는다는 신고가 들어온 상황 (3쪽)

배송이 늦었다는 리뷰를 쓴 고객이 "우리 문구" 고객센터에 연락했어요. 답글에는 문자로 안내한다고 적혀 있는데 며칠째 문자가 오지 않는다고 했어요. 찾아보니 5강의 그래프가 "출고 후 24시간 내에 바로 문자로 안내드릴게요"라고, 쇼핑몰에서 정한 적 없는 약속을 적었어요. 일주일을 기다렸다는 불만뿐인 리뷰를 칭찬과 불만이 함께 있다는 뜻의 "섞임"으로 분류한 것도 이상했어요.

그런데 그래프를 다시 실행해도 리뷰와 분류, 답글만 나와서, 분류가 틀려 답글도 이상해진 것인지 답글을 쓰는 프롬프트가 잘못된 것인지 알 수 없어요.

### 배우는 내용 (4~5쪽)

LangSmith는 그래프가 실행한 단계마다 입력, 출력, 시간, 토큰을 모아서 보여 주고, 정답을 붙인 데이터로 채점해 주는 서비스예요. 계정이 필요하기 때문에, 이 강의에서는 기록기와 채점 코드를 직접 만들어 내 컴퓨터에서 먼저 실행해요.

```mermaid
flowchart TB
    G["graph.invoke()"] -->|"시작과 끝을 알림"| T["기록기"]:::hot
    T --> L["내 컴퓨터<br/>LocalTracer"]
    T --> S["LangSmith<br/>LangChainTracer"]:::off
```

LangChain은 노드나 모델 호출이 시작하고 끝날 때마다 정해 둔 함수를 호출하는데, 이런 함수를 콜백이라고 해요. 기록기는 콜백 함수를 모아 둔 객체라서, 그래프 코드는 고치지 않고 기록기만 넘기면 돼요.

### 필요한 이유 (8~9, 21쪽)

리뷰 두 개를 처리한 결과는 둘 다 답글 하나예요. 하지만 실행 기록을 보면 모델을 호출한 횟수도, 오래 걸린 단계도 달라요.

| 리뷰 | 모델 호출 | 전체 시간 | 가장 오래 걸린 단계 |
| --- | ---: | ---: | --- |
| 상담원이 친절해요! | 1번 | 5,089ms | 분류(5,087ms) |
| 주문하고 일주일을 기다렸어요. | 2번 | 9,166ms | 답글 쓰기(7,025ms) |

두 번째 리뷰를 빨리 처리하려면 분류보다 답글을 쓰는 단계를 먼저 줄여야 해요.

프롬프트를 고칠 때는 점수도 필요해요. 분류 프롬프트에 예시 한 줄을 넣고 같은 리뷰 여덟 개로 다시 채점했더니, 맞힌 분류가 6개에서 8개로 늘었어요. 점수를 재지 않으면 고친 프롬프트가 정말 나아졌는지 짐작만 하게 돼요.

### 실행 기록 읽기 (6~10쪽)

`graph.invoke()`를 한 번 호출하면 실행 기록(trace)이 하나 생겨요. 노드를 실행하거나 모델을 호출한 단계마다 기록이 하나씩 남는데, LangSmith에서는 이 단계 하나를 실행(run)이라고 해요. 노드 안에서 모델을 호출하면 모델의 실행이 노드의 실행 안에 들어가서, 출력하면 들여 쓴 트리 모양이 돼요.

| 확인할 것 | 실행 기록에서 볼 곳 |
| --- | --- |
| 느린 단계 | 같은 깊이의 실행 가운데 시간이 가장 긴 것 |
| 모델을 호출한 횟수 | 종류가 `llm`인 실행의 수 |
| 모델이 읽은 프롬프트 | 그 실행의 `inputs` |
| 요금을 계산할 토큰 수 | `llm` 실행에 적힌 입력 토큰과 출력 토큰 |

신고받은 답글이라면 `apologize` 안에 있는 모델 호출의 `inputs`부터 읽어요. 프롬프트에는 "고칠 점 하나를 약속하는 답글을 써 주세요"라는 요청과 "출고가 늦어질 때는 문자로 바로 알려 드릴게요"라는 예시가 있어요. 쇼핑몰이 지킬 수 있는 약속이 무엇인지는 적혀 있지 않아서, 분류가 맞았더라도 모델이 예시와 비슷한 약속을 지어낼 수 있어요.

시간은 여러 번 재고 판단해요. 같은 리뷰를 두 번 보냈더니 모델 호출에 처음에는 5,083ms, 나중에는 2,082ms가 걸렸어요. 모델을 준비하거나 다른 요청이 끝나기를 기다린 시간도 함께 기록되기 때문이에요.

### 데이터셋으로 채점하기 (12~17쪽)

데이터셋은 그래프에 넣을 값(`inputs`)과 정답(`outputs`)을 묶은 목록이에요. 평가 함수는 그래프의 출력과 정답을 받아서 맞으면 `True`를 반환해요. 이 강의에서는 분류가 맞는지 확인하는 `label_match`와, 답글이 해요체인지 확인하는 `polite_reply`를 써요.

평가 함수는 적어 둔 것만 확인해요. "가격을 조금 더 공정하게 조정해 드리겠습니다"라는 답글은 말투에서 틀렸지만, 같은 약속을 해요체로 썼다면 통과했을 거예요.

같은 데이터셋과 평가 함수를 LangSmith의 `client.evaluate()`에 넘기면, 채점할 때마다 결과가 LangSmith에 저장돼요. LangSmith에서는 채점 한 번을 실험이라고 하는데, 고치기 전과 후의 실험을 나란히 놓고 리뷰마다 점수를 비교해요.

### 전화번호를 가리고 보내기 (18~20, 22쪽)

실행 기록에는 고객이 쓴 글과 모델의 답이 그대로 남아요. 전화번호를 적은 예약 문의 하나를 기록했더니 번호가 고객의 글에 한 번, 모델의 답에 두 번, 모두 세 번 남았어요. LangSmith로 보내기 전에 번호를 가리거나 입력과 출력을 빼요.

| 보내는 방법 | 고객의 글 | 시간, 모델 이름, 토큰 |
| --- | --- | --- |
| `LANGSMITH_TRACING=true`만 켜기 | 전화번호까지 그대로 보내요 | 보내요 |
| `Client(anonymizer=…)`로 기록기 만들기 | 정규식으로 찾은 번호만 가려서 보내요 | 보내요 |
| `LANGSMITH_HIDE_INPUTS`, `LANGSMITH_HIDE_OUTPUTS` 켜기 | 모델의 답과 함께 모두 빼고 보내요 | 보내요 |
| `LocalTracer`만 쓰기 | 보내지 않고 내 컴퓨터에만 둬요 | 보내지 않아요 |

### 실무에서 쓰는 방식

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 전화번호만 가리기 | 이메일, 주소, 이름 가운데 더 가릴 것 정하기 | 가리지 않은 개인정보가 회사 밖에 저장돼요 | `pii_trace.py`의 번호를 `010 1234 5678`로 바꾸고 저장된 파일을 열어 보세요 |
| 모든 요청의 기록 보내기 | 요청 가운데 일부만 골라 기록 보내기 | 요청이 늘면 저장할 기록도 그만큼 늘어요 | 계정이 있으면 `LANGSMITH_TRACING_SAMPLING_RATE=0.5`로 정하고 기록 수를 세어 보세요 |
| 직접 만든 리뷰 여덟 개로 채점하기 | 신고받은 실제 리뷰에서 개인정보를 지우고 데이터셋에 추가하기 | 점수는 만점인데 실제 리뷰는 계속 틀리게 분류해요 | 모델이 틀리는 리뷰를 하나 찾아 `dataset.py`에 추가해 보세요 |
| 생각날 때 직접 채점하기 | 프롬프트를 고친 PR마다 자동으로 채점하기 | 채점을 빠뜨리면 점수가 떨어진 프롬프트가 배포돼요 | `local_eval.py`에서 점수가 기준보다 낮으면 `sys.exit(1)`로 끝내 보세요 |

기록을 보낼 비율은 [`LANGSMITH_TRACING_SAMPLING_RATE`에 0부터 1 사이로 적어요](https://docs.langchain.com/langsmith/sample-traces). 0.1이면 열 건 가운데 한 건쯤 남기 때문에, 신고받은 요청의 기록이 없을 수도 있어요. 평소에는 일부만 남기고, 문제를 찾는 동안에는 비율을 올려요.

`create_anonymizer`는 기본으로 [열 단계 안쪽까지만 확인해요](https://docs.langchain.com/langsmith/mask-inputs-outputs). 그보다 깊이 들어 있는 글은 가리지 않으니, 상태에 목록이나 딕셔너리가 여러 겹 들어 있으면 가린 결과를 직접 열어 봐요. 자동 채점은 [LLM 운영 3강](../172-eval-ci)에서, 개인정보를 모델에도 보내지 않는 방법은 [LLM 운영 4강](../173-guardrails)에서 배워요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 직접 만든 `LocalTracer` | 계정이 필요 없고, 기록이 내 컴퓨터에만 남아요 | 검색, 비교, 공유 기능을 직접 만들어야 해요 |
| LangSmith | 환경 변수만 추가하면 되고, 기록과 채점 결과를 팀이 함께 봐요 | 고객의 글이 회사 밖에 저장되고, 사용량에 따라 요금이 들 수 있어요 |
| OpenTelemetry([LLM 운영 2강](../171-tracing-logs)) | 모델 호출과 함께 DB, 웹 서버의 시간도 재요 | 무엇을 기록할지 코드에 직접 적고, 기록을 볼 화면도 따로 준비해야 해요 |

OpenTelemetry는 서버와 DB를 포함한 서비스 전체의 실행 기록을 모으는 공개 표준이에요.

### 선택 기준

- 개발하면서 한두 번 확인할 때는 `LocalTracer`처럼 터미널에 출력해도 충분해요.
- LangChain이나 LangGraph로 만든 서비스를 여러 사람이 함께 고치고, 기록을 회사 밖에 저장해도 되면 LangSmith를 검토해요.
- 고객의 글을 회사 밖으로 보낼 수 없으면 내 컴퓨터나 회사 서버에만 기록을 저장해요.
- 모델보다 DB나 다른 서버가 느린 것 같으면 OpenTelemetry로 요청 하나가 끝날 때까지 걸린 시간을 모두 재요.

운영하면서 오류와 비용을 비교하고 되돌릴 기준을 정하는 방법은 [AX 서비스 운영](https://axroadmap.com/ax/operations/) 글에서 다뤄요.

## 실습

### 1. 실행 기록 모으기 (6~10쪽)

[src/tracing.py](./src/tracing.py)의 `LocalTracer`는 LangChain의 `BaseTracer`를 상속해요. `graph.invoke()`가 끝날 때마다 `_persist_run`이 호출되고, 기록을 `traces` 목록에 추가해요.

```python
class LocalTracer(BaseTracer):
    """LangSmith가 화면에 보여 주는 실행 기록을 내 컴퓨터에 모아요."""

    def __init__(self, anonymizer=None) -> None:
        super().__init__()
        self.traces = []
        self.anonymizer = anonymizer

    def _persist_run(self, run) -> None:  # 맨 바깥 실행 하나가 끝날 때마다 호출돼요.
        self.traces.append(run)
```

[src/trace_graph.py](./src/trace_graph.py)는 리뷰 두 개를 `graph.invoke({"review": review}, {"callbacks": [tracer]})`로 실행하고, 모은 기록을 출력해요.

```bash
uv run trace_graph.py
```

```
== 실행 기록 1: 상담원이 친절해요!
LangGraph [chain] 5089ms
  classify [chain] 5087ms
    RunnableSequence [chain] 5086ms
      ChatOllama [llm] 5083ms 토큰 63+13
      PydanticOutputParser [parser] 0ms
    route [chain] 0ms
  thank [chain] 0ms

== 실행 기록 2: 주문하고 일주일을 기다렸어요.
LangGraph [chain] 9166ms
  classify [chain] 2139ms
    RunnableSequence [chain] 2139ms
      ChatOllama [llm] 2138ms 토큰 66+14
      PydanticOutputParser [parser] 0ms
    route [chain] 0ms
  apologize [chain] 7025ms
    ChatOllama [llm] 7025ms 토큰 126+41
```

들여 쓴 줄은 위 줄 안에서 실행됐다는 뜻이에요. 대괄호 안은 종류예요. `chain`은 노드나 여러 단계를 묶은 것이고, `llm`은 모델 호출, `parser`는 모델의 답을 읽어 객체로 바꾸는 단계예요. `토큰 126+41`은 입력 126개와 출력 41개라는 뜻이고, `route`는 다음 노드를 고르는 함수예요. 좋은 리뷰는 `thank`에서 정해 둔 인사말을 쓰기 때문에 모델을 한 번만 호출했어요.

### 2. LangSmith로 보내기 (11쪽)

계정이 없으면 읽고 넘어가도 돼요. 계정이 있으면 키를 적기 전에 `.env`가 Git에 올라가지 않게 막아요.

```bash
echo ".env" >> .gitignore
```

[LangSmith](https://smith.langchain.com)에서 API 키를 만들고, `langchain-agent` 폴더의 `.env`에 적어요. `git status`의 목록에 `.env`가 없는지 확인해요.

```bash
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=발급받은_키
LANGSMITH_PROJECT=shop-review
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

`uv run --env-file .env trace_graph.py`를 실행하면 `shop-review` 프로젝트에 실습 1과 같은 기록 두 개가 생겨요. 유럽이나 아시아 지역에 만든 계정은 [`LANGSMITH_ENDPOINT`의 주소가 달라요](https://docs.langchain.com/langsmith/observability-quickstart).

공식 문서에는 `LANGSMITH_AGENT_ID`와 `LANGSMITH_AGENT_ENVIRONMENT`로 보내는 방법도 있어요. 이 둘을 `LANGSMITH_PROJECT`와 함께 적으면 보낼 곳이 둘이 되어 [기록을 보내지 않아요](https://docs.langchain.com/langsmith/log-traces-to-agent).

키 없이 `LANGSMITH_TRACING=true`만 켜도 그래프는 끝까지 실행되고, 기록을 보내지 못했다는 메시지만 나와요. 아래 메시지에서 주소와 뒷부분은 `…`로 줄였어요.

```
Failed to multipart ingest runs: langsmith.utils.LangSmithAuthError: Authentication failed for …/runs/multipart. HTTPError('401 Client Error: Unauthorized for url: …/runs/multipart', …
```

### 3. 리뷰 여덟 개로 채점하기 (12~15쪽)

[src/dataset.py](./src/dataset.py)에는 리뷰 여덟 개와 사람이 정한 분류가 있어요. [src/evaluators.py](./src/evaluators.py)에는 평가 함수 두 개가 있어요. LangSmith가 인자 이름을 보고 값을 넣기 때문에 `outputs`와 `reference_outputs`라는 이름은 바꾸면 안 돼요.

```python
def label_match(outputs: dict, reference_outputs: dict) -> bool:
    """분류가 기대한 답과 같은지 봐요."""
    return outputs["label"] == reference_outputs["label"]
```

[src/local_eval.py](./src/local_eval.py)는 리뷰마다 그래프를 실행하고 평가 함수 두 개로 채점해요.

```bash
uv run local_eval.py
```

```
O O  상담원이 친절해요!  → 좋음
X O  주문하고 일주일을 기다렸어요.  → 섞임
O O  스프링노트는 튼튼한데 배송이 너무 느려요.  → 섞임
O O  스탬프가 귀여워서 또 샀어요.  → 좋음
O O  설명서가 없어서 불편했지만 바인더 품질은 최고예요.  → 섞임
O X  가격이 좀 비싸네요.  → 나쁨
      답글: 가격이 비싸다는 점에 대해 진심으로 사과해요. 가격을 조금 더 공정하게 조정해 드리겠습니다.
O O  포장 테이프가 너무 많아서 뜯기가 힘들었어요.  → 나쁨
X O  색은 예쁜데 잉크가 너무 번져요.  → 나쁨

label_match: 6/8
polite_reply: 7/8
```

줄마다 첫 번째 O나 X는 분류, 두 번째는 말투를 채점한 결과예요. 일주일을 기다렸다는 리뷰와 잉크가 번진다는 리뷰는 나쁨과 섞임을 서로 바꿔 분류했어요.

### 4. 프롬프트를 고치고 다시 채점하기 (21쪽)

`review_graph.py`의 `classify`에서 첫 줄 끝의 `\n\n`을 `\n`으로 줄이고, 그 아래에 섞임 예시를 추가해요.

```python
        "쇼핑몰 리뷰를 좋음, 나쁨, 섞임 중 하나로 분류해요. 칭찬과 불만이 같이 있으면 섞임이에요.\n"
        "예: 배송은 빠른데 상담원이 불친절해요. → 섞임\n\n"
```

`uv run local_eval.py`를 다시 실행하면 분류와 말투 점수가 함께 나와요. 아래는 그 가운데 분류만 따로 채점한 결과예요.

```
O  상담원이 친절해요!  → 좋음
O  주문하고 일주일을 기다렸어요.  → 나쁨
O  스프링노트는 튼튼한데 배송이 너무 느려요.  → 섞임
O  스탬프가 귀여워서 또 샀어요.  → 좋음
O  설명서가 없어서 불편했지만 바인더 품질은 최고예요.  → 섞임
O  가격이 좀 비싸네요.  → 나쁨
O  포장 테이프가 너무 많아서 뜯기가 힘들었어요.  → 나쁨
O  색은 예쁜데 잉크가 너무 번져요.  → 섞임

label_match: 8/8
```

틀렸던 두 리뷰를 맞혔고, 나머지 여섯 개도 그대로 맞았어요. 데이터셋에 있는 리뷰를 예시로 쓰면 정답을 미리 알려 주는 셈이라, 예시에는 데이터셋에 없는 문장을 썼어요. 그래도 여덟 개를 모두 맞혔다고 처음 보는 리뷰까지 모두 맞히는 것은 아니에요.

### 5. LangSmith로 평가하는 코드 읽기 (16~17쪽)

[src/ls_eval.py](./src/ls_eval.py)는 실습 3의 데이터셋과 평가 함수를 LangSmith에 넘겨요. 계정이 있으면 `uv run --env-file .env ls_eval.py`로 실행해요.

```python
results = client.evaluate(target, data=NAME, evaluators=[label_match, polite_reply], experiment_prefix="review-graph")
```

그래프는 내 컴퓨터에서 실행되고, 리뷰마다 점수와 실행 기록이 LangSmith에 저장돼요. 프롬프트를 고치고 한 번 더 실행하면 실험이 하나 더 생겨서, 두 결과를 리뷰마다 비교해요.

### 6. 전화번호 가리기 (18~20, 22쪽)

[src/pii_trace.py](./src/pii_trace.py)는 전화번호가 있는 예약 문의를 두 번 기록해서, 한 번은 그대로, 한 번은 `create_anonymizer`로 가려서 파일에 저장해요. 찾을 번호의 모양은 정규식으로 적는데, `\d{4}`는 숫자 네 개라는 뜻이에요.

```python
hide_phone = create_anonymizer([{"pattern": r"010-\d{4}-\d{4}", "replace": "<전화번호>"}])
```

```bash
uv run pii_trace.py
```

```
== traces_plain.jsonl: 전화번호 3번, <전화번호> 0번
== traces_hidden.jsonl: 전화번호 0번, <전화번호> 3번
```

가리는 함수를 `LocalTracer`에 넣으면 내 컴퓨터의 파일에서만 번호가 가려져요. 환경 변수를 켜면 추가되는 LangSmith 기록기는 번호를 그대로 보내요. 그래서 LangSmith로 보낼 때는 [src/pii_langsmith.py](./src/pii_langsmith.py)처럼 같은 함수를 `Client`에 넣고, 그 `Client`로 기록기를 만들어요.

```python
    client = Client(anonymizer=hide_phone)
    tracer = LangChainTracer(client=client)
    reply = model.invoke(MESSAGES, {"callbacks": [tracer]})
```

[src/pii_check.py](./src/pii_check.py)를 실행하면 기록을 LangSmith 대신 내 컴퓨터로 보내서, 번호가 몇 번 들어 있는지 확인해요. 계정이 없어도 실행할 수 있고, 회사 밖으로 나가는 기록은 없어요.

```bash
uv run pii_check.py
```

```
환경 변수로 저절로 붙은 기록기가 보낸 것: 전화번호 3번, <전화번호> 0번
가리는 클라이언트가 보낸 것: 전화번호 0번, <전화번호> 3번
```

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `graph.invoke(입력, {"callbacks": [기록기]})` | 그래프를 실행하면서 기록 모으기 |
| `class 기록기(BaseTracer)`와 `_persist_run(self, run)` | 기록기 직접 만들기 |
| `run.name`, `run.run_type`, `run.inputs`, `run.outputs`, `run.child_runs` | 실행 하나의 이름, 종류, 입력, 출력, 안쪽 실행 |
| `uv run --env-file .env 파일.py` | `.env`의 환경 변수를 읽어 실행하기 |
| `client.create_examples(dataset_name=…, examples=…)` | LangSmith 데이터셋에 예제 올리기 |
| `client.evaluate(target, data=이름, evaluators=[…])` | LangSmith로 평가하기 |
| `create_anonymizer([{"pattern": 정규식, "replace": 바꿀 글}])` | 개인정보를 가리는 함수 만들기 |
| `LANGSMITH_HIDE_INPUTS=true`, `LANGSMITH_HIDE_OUTPUTS=true` | 입력과 출력을 빼고 보내기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `Failed to multipart ingest runs: Connection error caused failure to POST …` | 회사 방화벽이 LangSmith 주소를 막았어요 | 네트워크 담당자에게 요청하고, 그동안은 `LocalTracer`를 써요 |
| `LangSmithAuthError: Authentication failed for …` | `LANGSMITH_API_KEY`가 없거나 틀렸어요 | `.env`의 키를 확인하고, 보내지 않으려면 `LANGSMITH_TRACING=false`로 바꿔요 |
| LangSmith 화면에 기록이 없어요 | `.env`를 읽지 않았거나 `LANGSMITH_AGENT_ID`를 프로젝트와 함께 적었어요 | `--env-file .env`로 실행하고, `LANGSMITH_AGENT_ID`는 지워요 |
| 다른 프로젝트에 기록이 쌓여요 | `LANGSMITH_PROJECT`가 없어서 기본 프로젝트로 갔어요 | `.env`에 프로젝트 이름을 적어요 |
| 평가 함수에서 `KeyError: 'reply'`가 나요 | 그래프 출력에 평가 함수가 찾는 키가 없어요 | `target()`이 반환하는 딕셔너리의 키를 확인해요 |
| 내 파일에서는 가려졌는데 LangSmith에는 번호가 보여요 | 환경 변수로 추가된 기록기가 가리지 않고 보냈어요 | `pii_langsmith.py`처럼 `Client(anonymizer=…)`로 기록기를 만들어요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
python3 tools/gen_practice.py
python3 tools/gen.py slides && python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides langsmith-slides.html
```

- 모델의 답과 시간, 점수, `pii_check.py`의 결과는 2027년 1월 2일에 GitHub Actions의 리눅스 서버(CPU 4개, Python 3.13)에서 `langchain` 1.7.0, `langchain-ollama` 1.2.0으로 받았어요. 결과는 `tools/out`에 있어요. `gen_slides_extra.py`는 이미 있는 파일을 건너뛰어요.
- 계정이 없어서 LangSmith에 기록을 저장해 보지 못했어요. 키 없이 켰을 때 401로 거절당하는 것까지 확인했어요. `164-05.txt`는 2026년 12월 23일에 받은 메시지이고, 2027년 1월 2일에도 같은 `LangSmithAuthError`가 나왔어요. 방화벽 메시지는 LangSmith로 나가는 연결이 막힌 컴퓨터에서 받았어요.
- 계정이 생기면 `ls_eval.py`의 출력과 화면(실행 기록, 실험 결과, 두 실험 비교)을 README와 덱에 추가해요. LLM에게 채점을 맡기는 방법, 프롬프트 관리(Prompt Hub), 온라인 평가는 다루지 않아요.
- 첫 장의 출력은 5강의 `162-langgraph-state/tools/out/162-01.txt`예요.
- 근거(2027년 1월 3일 확인): LangSmith의 [가리기](https://docs.langchain.com/langsmith/mask-inputs-outputs), [일부만 보내기](https://docs.langchain.com/langsmith/sample-traces), [에이전트로 보내기](https://docs.langchain.com/langsmith/log-traces-to-agent), [빠른 시작](https://docs.langchain.com/langsmith/observability-quickstart).

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 6강 · LangGraph 2: 멈추고 이어 가기](../163-langgraph-interrupt) · [커리큘럼](../README.md) · [다음: AI 에이전트와 하네스 1강 · 워크플로와 에이전트 →](../165-workflow-vs-agent)

<!-- /curriculum:nav -->
