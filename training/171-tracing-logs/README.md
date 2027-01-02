# LLM 운영 2강 · 추적과 로그

> 요청 하나를 임베딩, 검색, 모델 호출, 답 검사로 나누고, OpenTelemetry로 단계마다 시간을 재서 느린 곳과 실패한 곳을 찾아요. 요청이 끝날 때마다 JSON 한 줄을 남겨 실패율도 계산해요. 질문을 기록하지 않아도 오류 문장에 고객의 전화번호가 남는 경우를 직접 보고 막아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/171-tracing-logs/tracing-logs-slides.html) · [PDF 받기](https://axroadmap.com/decks/171-tracing-logs/tracing-logs-slides.pdf) | [LLM 운영 1강 · 비용과 토큰](../170-llm-cost) | [LLM 운영 3강 · 평가를 자동으로](../172-eval-ci) |

<!-- /curriculum:top -->

실습의 출력은 CPU 4개짜리 리눅스 서버에서 Ollama 0.40.25, Qwen3 4B Instruct 2507(Q4_K_M), `qwen3-embedding:0.6b`, `opentelemetry-sdk` 1.46.2로 받은 결과예요. 시간은 컴퓨터마다 크게 달라요.

## 학습 목표

- 요청 하나를 구간(span)으로 나눠 재고, 어느 단계가 느린지 찾아요.
- 실패한 요청도 기록이 남도록 `try`/`except`로 감싸고, 실패한 구간에 오류를 표시해요.
- 요청마다 요청 번호, 상태, 걸린 시간, 토큰 수를 JSON 한 줄로 남겨요.
- 기록을 모아 실패율과 가운데 값을 계산하고, 실패한 요청의 추적을 번호로 찾아가요.
- 질문의 내용과 오류 문장에 섞인 개인정보가 기록에 남지 않게 해요.

## 시작하기 전에

| 필요한 내용 | 배운 강의 |
| --- | --- |
| 파일 끝에 이어 쓰기(`"a"`)와 `try`/`except` | [FastAPI 1강](../129-python-errors-files) |
| pgvector 컨테이너 `vdb`와 매뉴얼 조각 18개가 든 `chunks` 테이블 | [RAG 4강](../148-pgvector) |
| 찾은 조각으로 답하는 `answer()`, `build_prompt()`, `check()` | [RAG 5강](../149-rag-answer) |
| 실행 기록 보기와 전화번호 가리기 | [LangChain과 LangGraph 7강](../164-langsmith) |
| 토큰 수와 비용 | [1강](../170-llm-cost) |

Ollama와 데이터베이스 컨테이너를 켜 두고 시작해요. 모델은 RAG 과목에서 쓰던 두 개를 그대로 써요. 이미 받아 둔 모델이면 `ollama pull`은 금방 끝나요.

```bash
docker start vdb
ollama pull qwen3:4b-instruct-2507-q4_K_M
ollama pull qwen3-embedding:0.6b
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 전체 시간만 적힌 로그로 알 수 없는 것, 추적과 로그의 차이, 오늘 남길 기록의 전체 순서 |
| 2 · 구간 재기 | 6~12 | `telemetry.py`로 준비하기, 부모와 자식 구간, 10,546ms 가운데 10,449ms를 쓴 모델 호출, 구간에 토큰 수 남기기, 두 질문의 시간 비교, 실패한 구간 표시하기, `try`가 없을 때 사라지는 기록 |
| 3 · 요청 기록 | 13~16 | 요청마다 JSON 한 줄 추가하기, 세 요청의 기록 읽기, 기록하지 않을 값, 로그와 추적을 잇는 번호 |
| 4 · 기록 읽기 | 17~19 | `analyze.py`로 기록 읽기, 실패율과 가장 느린 요청, 평균 대신 가운데 값을 보는 이유 |
| 5 · 실제 상황 | 20~21 | 추적 화면으로 보내기, LangSmith와 OpenTelemetry 비교 |
| 정리 | 22~24 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### "답이 너무 늦어요"라는 문의를 받은 날 (3쪽)

고객이 "우리 문구"의 안내 봇에 송장 번호를 어디서 보는지 물었는데, 답이 나올 때까지 10초가 넘게 걸렸다고 해요. 로그에서 그 요청을 찾아보니 `"latency_ms": 10546`이 적혀 있어요. 정말 늦기는 했는데, 왜 늦었는지는 나와 있지 않아요.

개발자 한 명은 매뉴얼이 늘어서 데이터베이스 검색이 느려졌다고 보고, 다른 한 명은 모델이 느리다고 봐요. 단계마다 걸린 시간을 남기지 않아서 누구 말이 맞는지 확인할 수 없어요. 이대로 검색부터 고치면, 며칠을 쓰고도 같은 문의를 또 받을 수 있어요.

### 배우는 내용 (4~5쪽)

**추적**(trace)은 요청 하나를 처리한 과정을 단계별로 남긴 기록이에요. 단계 하나하나를 **구간**(span)이라고 해요. 구간마다 이름, 시작한 시각과 끝난 시각, 성공했는지를 남기고, 토큰 수 같은 값도 덧붙일 수 있어요. **로그**(log)는 요청이 끝날 때 남기는 한 줄이에요. 추적으로는 요청 하나를 자세히 보고, 로그로는 많은 요청을 모아 계산해요. 로그에서 문제가 있는 줄을 찾으면 그 줄에 적힌 번호로 추적을 찾아가요.

```mermaid
flowchart TB
    Q["고객 질문"] --> T
    subgraph T["추적: rag.answer 구간"]
        E["embed<br/>임베딩"] --> D["db.search<br/>검색"] --> M["llm.generate<br/>모델 호출"]:::hot --> V["validate<br/>답 검사"]
    end
    T --> L["로그 한 줄<br/>requests.jsonl"]
    L --> A["실패율, 느린 요청<br/>계산하기"]
```

구간은 OpenTelemetry로 만들어요. OpenTelemetry는 언어나 서비스가 달라도 추적과 로그를 같은 방식으로 남기려고 만든 오픈 소스 표준이에요.

### 필요한 이유 (8쪽)

그 요청을 구간으로 나눠서 재 두었다면 단계마다 걸린 시간이 이렇게 남아요.

| 단계 | 구간 이름 | 걸린 시간 |
| --- | --- | ---: |
| 질문을 벡터로 바꾸기 | `embed` | 94ms |
| 데이터베이스에서 조각 찾기 | `db.search` | 2ms |
| 모델 호출 | `llm.generate` | 10,449ms |
| 답 검사 | `validate` | 0ms |

전체 10,546ms의 99%가 모델을 호출한 시간이라서, 검색은 아무리 고쳐도 2ms밖에 줄지 않아요. 이 요청에는 모델을 메모리에 올리는 시간도 들어 있어요. 모델을 올려 둔 채 같은 질문을 다시 보내니 2,214ms에 끝났어요. 모델을 올리는 시간이 빠졌고, [1강](../170-llm-cost)에서 본 것처럼 이미 읽은 입력도 캐시에서 다시 썼기 때문이에요. 그러니 이 봇은 모델이 메모리에서 내려가지 않게 하고, 답 길이와 캐시부터 살펴보면 돼요.

### 구간으로 나눠 재기 (6~10쪽)

`with tracer.start_as_current_span("embed"):` 블록에 들어갈 때 구간이 시작되고 나올 때 끝나요. 이 블록 안에서 시작한 구간은 바깥 구간의 자식이 돼요. 그래서 `rag.answer` 블록 안에 네 단계를 넣으면 요청 하나의 추적이 만들어져요.

시간과 함께 볼 값은 `span.set_attribute("tokens.output", 28)`처럼 이름을 붙여 남겨요. 이 값을 속성이라고 해요. 위의 요청은 출력이 28토큰뿐이니 답이 길어서 늦은 것은 아니에요. 똑같이 10초가 걸렸어도 500토큰을 썼다면 답 길이부터 줄여야 해요.

끝난 구간을 받아서 다른 곳으로 보내는 객체를 exporter라고 해요. 실습에서는 구간을 파이썬 리스트에 모으는 exporter를 쓰고, 회사에서는 추적 화면으로 보내는 exporter를 추가해요. 보내는 곳을 바꿔도 구간을 재는 코드는 고치지 않아요.

### 실패한 요청도 남기기 (11~14쪽)

`try`/`except` 없이 내려받지 않은 모델을 호출했더니 프로그램이 오류로 멈추고 기록 파일도 생기지 않았어요. 오류가 난 줄에서 끝나는 바람에, 그 아래에 있는 기록하는 줄까지 가지 못했기 때문이에요. 그래서 `traced_rag.py`에서는 네 단계를 `try` 안에서 실행해요. 오류가 나면 `except`에서 맨 위 구간에 실패했다고 표시하고, 성공했을 때와 똑같이 로그 한 줄을 남겨요.

로그에는 요청 번호와 추적 번호를 함께 적어요. 실패한 줄을 찾으면 그 번호로 추적을 열어서 어느 단계에서 멈췄는지 봐요. 고객에게 보여 주는 오류 안내에도 요청 번호를 넣으면, 고객이 알려 준 번호로 바로 찾을 수 있어요.

### 기록하지 않을 값 정하기 (15쪽)

| 기록하는 값 | 기록하지 않는 값 |
| --- | --- |
| 요청 번호, 추적 번호, 모델 이름 | 질문과 답의 내용 |
| 걸린 시간, 단계별 시간, 토큰 수 | 전화번호, 이름, 주소 |
| 상태, 오류의 종류와 짧은 문장 | API 키, 비밀번호 |
| 출처 id, 검사에서 찾은 문제 | 고객의 글이 섞인 오류 문장 |

로그는 오래 보관하면서 개발자와 운영 담당자가 함께 보고, 외부 로그 서비스에 저장하기도 해요. 그래서 질문은 내용을 빼고 글자 수만 `question_chars`로 남겨요.

질문을 기록하지 않아도 고객의 글이 오류 문장에 섞여 남을 수 있어요. 모델의 답이 약속한 모양과 다르면 Pydantic은 오류 문장에 그 답을 옮겨 적고, OpenTelemetry는 `with` 블록을 빠져나온 오류의 문장을 구간에 자동으로 남겨요. 그래서 `traced_rag.py`의 `parse()`에서 Pydantic 오류를 잡아, 오류의 종류만 적은 `ValueError`로 바꿔요. 바꾸기 전과 후에 무엇이 남는지는 실습 1에서 비교해요.

### 모은 기록 읽기 (17~19쪽)

실습에서 보낸 세 요청은 10,546ms, 5,700ms, 107ms가 걸렸고, 107ms는 실패한 요청이에요. 성공한 두 요청의 평균은 8,123ms인데 실패한 요청까지 넣으면 5,451ms로 내려가요. 금방 끝나는 실패가 늘었을 뿐인데 서비스가 빨라진 것처럼 보일 수 있어요. 그래서 실패는 실패율로 따로 세고, 시간은 성공한 요청만으로 계산해요.

평균은 아주 느린 요청 하나에도 크게 움직여요. 요청이 쌓이면 빠른 순서로 정렬했을 때 중간에 있는 **가운데 값**과 95% 위치에 있는 값(p95)을 함께 봐요. 가운데 값으로는 보통 고객이 기다린 시간을, p95로는 늦게 받은 고객이 기다린 시간을 알 수 있어요.

### 실무에서 쓰는 방식 (15, 20쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 구간을 파이썬 리스트에 모으기 | Jaeger나 Grafana Tempo 같은 추적 저장소로 보내요 | 프로그램이 꺼지면 추적도 사라져요 | 실습 3에서 exporter 추가하기 |
| 코드에서 오류 문장 바꾸기 | 저장하기 전에 거치는 수집기(Collector)에서 허용한 속성만 남겨요 | 누군가 속성 하나를 잘못 추가하면 개인정보가 저장돼요 | 실습 1에서 `broken_answer.py`로 전화번호가 남는지 보기 |
| `analyze.py`를 손으로 실행 | 실패율과 p95가 기준을 넘으면 알림을 보내요 | 고객이 문의할 때까지 장애를 몰라요 | 실습 2의 결과를 보고 알림을 보낼 기준 적어 보기 |
| 계속 쌓이는 `requests.jsonl` | 보관 기간과 볼 수 있는 사람을 정하고, 기간이 지나면 지워요 | 몇 년 전 기록까지 한꺼번에 새어 나갈 수 있어요 | 기록하는 값마다 어디에 쓰는지 적어 보기 |

- **개인정보의 책임**: 어떤 값이 개인정보인지는 OpenTelemetry가 판단해 주지 않으니 직접 정해야 해요. [공식 문서](https://opentelemetry.io/docs/security/handling-sensitive-data/)는 꼭 필요하지 않으면 개인정보를 모으지 말고, 가져다 쓰는 라이브러리가 남기는 값도 직접 확인하라고 안내해요. 고객 번호를 해시로 바꿔서 남기는 방법도 안전하지 않을 수 있어요. 번호의 범위가 좁으면 가능한 번호를 모두 해시로 바꿔 비교하는 방법으로 원래 번호를 알아낼 수 있어요.
- **추적을 얼마나 남길지**: 요청이 적을 때는 모두 남겨요. 아주 많아지면 저장 비용을 줄이려고 일부만 남기는데, 이것을 [샘플링](https://opentelemetry.io/docs/concepts/sampling/)이라고 해요. 요청이 끝난 다음에 고르면(tail sampling) 오류가 나거나 느렸던 추적은 모두 남길 수 있어요. 대신 고를 때까지 구간을 모아 둘 서버가 필요해요.
- **보관 기간**: 며칠 동안 보관할지는 회사의 개인정보 처리 기준과 적용되는 법에 따라 달라요. 담당 부서에 확인해서 정해요.
- **여기서 다루지 않는 것**: Jaeger와 수집기 설치, 샘플링 설정, 알림을 보내는 코드. 개인정보를 가리는 코드는 [4강](../173-guardrails)에서 만들어요.

추적으로 오류와 비용을 비교하고 자동 답변을 멈출 기준을 정하는 방법은 [AX 서비스 운영](https://axroadmap.com/ax/operations/)에서 이어서 볼 수 있어요.

### 장단점 (21쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 로그 한 줄(JSON) | 코드가 짧고, 요청이 많아도 실패율과 시간을 계산하기 쉬워요 | 어느 단계가 느렸는지는 나오지 않아요 |
| OpenTelemetry 추적 | 웹 서버, 데이터베이스, 모델에서 걸린 시간을 추적 하나로 이어서 봐요 | 준비하는 코드가 늘고, 추적을 저장할 서버도 운영해야 해요 |
| LangSmith | 프롬프트와 답을 단계별로 읽기 좋아요 | 고객의 글이 외부 서비스에 저장될 수 있어서 가리고 보내야 해요 |

### 선택 기준

- 단계가 하나뿐인 작은 기능은 로그 한 줄로 시작해요. 상태, 걸린 시간, 토큰 수, 요청 번호는 처음부터 남겨요.
- RAG나 에이전트처럼 여러 단계를 거치면 추적도 남겨요. 늦거나 실패했을 때 어느 단계를 고칠지 바로 찾을 수 있어요.
- 프롬프트와 답을 읽으면서 고치는 개발 단계에서는 LangSmith가 편해요. 실제 고객의 요청을 보낸다면 개인정보부터 가려요.
- 요청 하나를 여러 서비스가 나눠 처리한다면 모두 OpenTelemetry로 재요. 나중에 추적 화면을 다른 제품으로 바꿔도 재는 코드를 다시 쓰지 않아요.

## 실습

이 강의 폴더의 [src](./src)를 복사해서 새 프로젝트 폴더로 써요. `rag.py`는 RAG 5강과 같고, `search.py`는 RAG 5강 파일에서 따로 실행해 보는 부분만 뺐어요. 아래 명령은 강의 폴더에서 차례로 입력하고, 사이트에서 zip으로 받았다면 압축을 푼 폴더에서 입력해요.

```bash
cp -r src ~/tracing-logs
cd ~/tracing-logs
uv init --bare
uv add ollama "psycopg[binary]" pgvector pydantic opentelemetry-sdk
```

### 1. 구간으로 나눠 재기 (6~16쪽)

[src/telemetry.py](./src/telemetry.py)에는 OpenTelemetry를 준비하는 코드가 있어요. 끝난 구간은 `MemoryExporter`의 리스트에 모이고, `show_trace()`를 호출하면 요청 하나의 구간을 들여 써서 출력해요. [src/traced_rag.py](./src/traced_rag.py)의 `answer()`에서는 RAG 5강과 같은 순서로 답을 만들면서 네 단계를 구간으로 감싸요.

```python
with tracer.start_as_current_span("rag.answer") as root:
    root.set_attribute("request.id", request_id)
    try:
        with tracer.start_as_current_span("embed"):
            vector = ollama.embed(...)
        with tracer.start_as_current_span("db.search") as span:
            rows = conn.execute(...).fetchall()
            span.set_attribute("rows", len(rows))
        with tracer.start_as_current_span("llm.generate") as span:
            response = ollama.chat(...)
            span.set_attribute("tokens.input", response.prompt_eval_count)
            span.set_attribute("tokens.output", response.eval_count)
        with tracer.start_as_current_span("validate") as span:
            ...
    except Exception as error:  # 실패해도 기록은 남겨요
        root.record_exception(error)
        root.set_status(trace.Status(trace.StatusCode.ERROR, type(error).__name__))
```

질문 두 개를 보내고, 내려받지 않은 모델 이름으로 한 번 더 보내요.

```bash
uv run traced_rag.py
```

```
== 송장 번호는 어디서 봐요?
rag.answer 10,546ms  request.id=90ce5399
  embed 94ms  
  db.search 2ms  rows=3
  llm.generate 10,449ms  tokens.input=319, tokens.output=28
  validate 0ms  problems=0
{"request_id": "90ce5399", "question_chars": 14, "model": "qwen3:4b-instruct-2507-q4_K_M", "status": "ok", "sources": ["shipping.md#1"], "problems": [], "tokens_in": 319, "tokens_out": 28, "latency_ms": 10546, "trace_id": "ee28939ecb39"}

== 선물 포장도 해 주나요?
rag.answer 5,700ms  request.id=a7c2fd01
  embed 126ms  
  db.search 1ms  rows=3
  llm.generate 5,573ms  tokens.input=341, tokens.output=30
  validate 0ms  problems=0
{"request_id": "a7c2fd01", "question_chars": 13, "model": "qwen3:4b-instruct-2507-q4_K_M", "status": "ok", "sources": [], "problems": [], "tokens_in": 341, "tokens_out": 30, "latency_ms": 5700, "trace_id": "ec8f1eba7f38"}

== 받지 않은 모델로 보낸 요청
rag.answer 107ms  request.id=54639cf9  [오류] ResponseError
  embed 101ms  
  db.search 1ms  rows=3
  llm.generate 4ms    [오류] ResponseError: model 'qwen3:14b' not found (status code: 404)
{"request_id": "54639cf9", "question_chars": 15, "model": "qwen3:14b", "status": "error", "error": "ResponseError: model 'qwen3:14b' not found (status code: 404)", "latency_ms": 107, "trace_id": "ed18c8e1d395"}
```

- 들여 쓴 네 줄이 `rag.answer`의 자식 구간이에요. 두 번째 질문은 매뉴얼에 답이 없어서 `sources`가 비어 있어요.
- 세 번째 요청은 `llm.generate`에서 실패했어요. 그 줄과 맨 위 줄에 `[오류]`가 붙고, JSON에는 `status: error`와 오류 내용이 남았어요. 임베딩과 검색은 이미 실행된 뒤라서, 유료 임베딩을 쓴다면 실패한 요청에도 요금이 나와요.
- 한 번 더 실행해서 첫 요청의 `llm.generate`가 얼마나 줄어드는지 비교해 보세요.

모델이 답을 끝내지 못한 요청도 기록으로 알아볼 수 있어요. 아래는 M1 Max에서 다른 질문을 보냈을 때의 기록이에요. 모델이 같은 글자를 되풀이하다가 500토큰 상한에 걸렸어요.

```
rag.answer 10,287ms  request.id=df869071
  embed 37ms  
  db.search 14ms  rows=3
  llm.generate 10,235ms  tokens.input=315, tokens.output=500
  validate 0ms  problems=1
```

`tokens.output`이 상한인 500과 같으면 답이 중간에 잘린 거예요. 잘린 답은 JSON 모양이 깨져 있어서 읽지 않아요. 고객에게는 매뉴얼에 없다는 안내를 보내고, `problems`에 이유를 남겨요.

이제 오류 문장으로 전화번호가 남는 경우를 확인해요. [src/broken_answer.py](./src/broken_answer.py)는 `sources`가 빠진 답을 직접 만들어서 두 가지 방법으로 읽어요. 모델은 호출하지 않아요.

```bash
uv run broken_answer.py
```

```
== Answer.model_validate_json()
ValidationError: 1 validation error for Answer
sources
  Field required [type=missing, input_value={'answer': '010-1234-5678로 연락드릴게요'}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.14/v/missing
전화번호가 구간에 남았어요

== parse()
ValueError: 답이 약속한 모양이 아니에요 (missing)
전화번호가 구간에 없어요
```

- 위쪽에서는 Pydantic의 오류 문장에 답이 들어 있어서 전화번호까지 구간에 남았어요. 아래쪽처럼 `parse()`로 읽으면 오류의 종류(`missing`)만 남아요.
- `parse()`에 있는 `raise … from None`은 원래 오류를 이어 붙이지 않는다는 뜻이에요. `from None`을 지우고 다시 실행하면, 구간에 저장되는 오류 기록에 원래 문장이 따라와서 전화번호가 다시 남아요. 확인한 다음 되돌려요.
- 잘못된 답의 내용이 꼭 필요하면 로그에 넣지 말고, 볼 수 있는 사람과 지울 날짜를 정한 곳에 따로 저장해요.

### 2. 기록 모아 읽기 (17~19쪽)

[src/analyze.py](./src/analyze.py)는 `requests.jsonl`을 읽어 실패율과 시간을 계산해요. `traced_rag.py`를 여러 번 실행했다면 요청 수와 시간이 아래와 달라요.

```bash
uv run analyze.py
```

```
요청 3개, 실패 1개 (33%)
가장 느린 요청 10,546ms, 가운데 5,700ms
출력 토큰 합계 58
실패 54639cf9 (trace ed18c8e1d395): ResponseError: model 'qwen3:14b' not found (status code: 404)
```

- 실패한 요청 번호 `54639cf9`를 실습 1의 출력에서 찾아보세요. 같은 번호가 적힌 `rag.answer` 아래에 `llm.generate`가 실패했다고 나와요.
- `check()`가 답에서 문제를 찾은 요청이 있으면 `확인 필요`로 시작하는 줄이 나와요. 이런 요청은 [RAG 7강](../151-rag-eval)의 평가 질문에 추가해요.
- 가운데 값 5,700ms는 실패한 요청까지 넣어 계산한 값이에요. 기록이 쌓이면 `latencies`를 만드는 줄의 `records`를 `ok`로 바꿔, 성공한 요청만으로 계산한 값과 비교해 보세요.
- 안내 봇에 알림을 만든다면 실패율과 걸린 시간이 각각 얼마를 넘을 때 보낼지 적어 보세요.

### 3. 추적 화면으로 보내는 코드 (20쪽)

추적 저장소로 보내려면 패키지를 하나 더 설치해요. 이름에 있는 OTLP는 OpenTelemetry의 기록을 네트워크로 보낼 때 쓰는 규칙이에요.

```bash
uv add opentelemetry-exporter-otlp-proto-http
```

`telemetry.py`의 `provider.add_span_processor(SimpleSpanProcessor(exporter))` 바로 아래에 세 줄을 추가해요.

```python
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
```

- `MemoryExporter`는 그대로 둬요. `show_trace()`가 그 안의 `spans` 리스트를 읽기 때문에, `OTLPSpanExporter`로 바꾸면 첫 요청에서 오류가 나요.
- `SimpleSpanProcessor`는 구간이 끝날 때마다 하나씩 보내고, 다 보낼 때까지 요청이 기다려요. 네트워크로 보낼 때는 모았다가 보내는 `BatchSpanProcessor`를 써요. [공식 문서](https://opentelemetry.io/docs/languages/python/exporters/)도 모아서 보내는 방법을 권해요.
- 주소를 정하지 않으면 내 컴퓨터의 `http://localhost:4318/v1/traces`로 보내요. 이 강의에서는 받는 프로그램을 설치하지 않아서, 실행이 끝날 때 몇 초 더 걸리고 `Transient error … Connection refused`가 나와요. 구간 출력과 `requests.jsonl`은 그대로 남아요.
- 추적 화면에서는 32자리 번호가 모두 있어야 찾을 수 있어요. 화면을 쓸 때는 `traced_rag.py`의 `[:12]`를 지워요.
- 웹 서버까지 이어서 보려면 요청을 받는 함수에서 가장 바깥 구간을 시작하고, 그 안에서 `answer()`를 호출해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `provider.add_span_processor(SimpleSpanProcessor(exporter))` | 끝난 구간을 받을 exporter 추가하기 |
| `tracer = trace.get_tracer("이름")` | 구간을 만드는 객체 가져오기 |
| `with tracer.start_as_current_span("이름") as span:` | 구간을 시작하고 블록이 끝날 때 마치기 |
| `span.set_attribute("이름", 값)` | 구간에 값 기록하기 |
| `span.record_exception(error)` | 구간에 오류 내용 기록하기 |
| `span.set_status(trace.Status(trace.StatusCode.ERROR, …))` | 구간을 실패로 표시하기 |
| `span.get_span_context().trace_id` | 추적 번호 |
| `json.dumps(기록, ensure_ascii=False)` | 한글을 그대로 둔 JSON 한 줄 만들기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `ollama._types.ResponseError: model 'qwen3:14b' not found (status code: 404)` | 내려받지 않은 모델 이름이에요 | `ollama list`로 이름을 확인해요. 운영에서는 [5강](../174-versioning-deploy)처럼 다른 모델로 넘겨요 |
| 구간이 하나도 나오지 않아요 | `set_tracer_provider()`보다 먼저 구간을 시작했거나 exporter를 추가하지 않았어요 | `telemetry.py`처럼 등록을 먼저 해요 |
| `AttributeError: 'OTLPSpanExporter' object has no attribute 'spans'` | `MemoryExporter`를 지우고 그 자리에 넣었어요 | `MemoryExporter`는 두고 `add_span_processor()`로 하나 더 추가해요 |
| 자식 구간이 맨 위에 따로 나와요 | `with` 블록 밖에서 구간을 시작했어요 | 단계 구간을 `rag.answer` 블록 안으로 들여 써요 |
| 실패한 요청의 기록이 없어요 | 오류가 나서 기록하는 줄까지 가지 못했어요 | `try`/`except`로 감싸고 기록은 그 뒤에서 남겨요 |
| `psycopg.OperationalError: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb`를 실행해요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
docker start vdb
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic --with opentelemetry-sdk tools/gen_responses.py
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides tracing-logs-slides.html
node ../tools/export.js slides tracing-logs-slides.pdf
```

- `gen_responses.py`는 README의 출력(`tools/out/171-01`, `02`, `04`)을, `gen_slides_extra.py`는 12쪽의 `try`/`except`가 없는 실행(`171-03`)을 받아요. 출력이 바뀌면 README, `gen.py`, `practice.json`, `quiz.json`의 숫자도 고쳐요. `blindcheck.py`는 브라우저 없이 글자가 겹치는지 대략 확인해요.
- 출력은 2027-01-02에 GitHub Actions의 리눅스 서버(CPU 4개)에서 Ollama 0.40.25와 `pgvector/pgvector:pg18` 컨테이너로 받았어요. 모델이 메모리에 올라간 다음 `traced_rag.py`를 다시 실행했을 때는 두 질문이 2,214ms와 2,338ms에 끝났어요. 두 번째 질문은 처음에도 모델이 올라가 있었는데 5,700ms에서 2,338ms로 줄었으니, 입력 캐시도 시간을 줄였다고 봤어요.
- 2026-12-23에는 예제를 바꾸기 전의 코드로 M1 Max에서 이 강의의 명령을 모두 실행했어요. 첫 요청은 986ms였고, 그때도 거의 전부가 `llm.generate`였어요. 500토큰에서 잘린 기록도 이때 "예약 당일에 취소하면 어떻게 돼요?"라고 물어서 받았고, 두 번 물어 두 번 모두 잘렸어요. 지금 매뉴얼에서는 다시 확인하지 않았어요.
- 평균 5,451ms와 8,123ms는 출력의 세 숫자로 계산했고, 8쪽의 막대도 출력의 숫자로 그렸어요.
- 개인정보, 샘플링, 모아 보내기에 관한 설명은 2027-01-03에 OpenTelemetry 공식 문서에서 확인했어요. Jaeger 이미지는 Docker 공식 이미지가 아니라 Jaeger 프로젝트가 올린 이미지라서, 실습에 넣는다면 pgvector처럼 CLAUDE.md에 예외로 적어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM 운영 1강 · 비용과 토큰](../170-llm-cost) · [커리큘럼](../README.md) · [다음: LLM 운영 3강 · 평가를 자동으로 →](../172-eval-ci)

<!-- /curriculum:nav -->
