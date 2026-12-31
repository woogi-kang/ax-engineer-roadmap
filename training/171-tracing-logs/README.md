# LLM 운영 2강 · 추적과 로그

> 손님이 "답이 너무 늦어요"나 "엉뚱한 답이 나왔어요"라고 하면, 그 요청 한 번에 무슨 일이 있었는지 다시 볼 수 있어야 해요. 이 강의에서는 RAG 5강의 답하기를 단계(임베딩, 찾기, 모델, 검사)로 나눠 OpenTelemetry로 시간을 재고, 요청마다 한 줄짜리 JSON 기록을 남겨요. 그 기록으로 느린 단계와 실패 까닭을 찾고, 기록에 손님 글을 남기지 않는 방법도 함께 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/171-tracing-logs/tracing-logs-slides.html) · [PDF 받기](https://axroadmap.com/decks/171-tracing-logs/tracing-logs-slides.pdf) | [LLM 운영 1강 · 비용과 토큰](../170-llm-cost) | [LLM 운영 3강 · 평가를 자동으로](../172-eval-ci) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), 임베딩 `qwen3-embedding:0.6b`, `opentelemetry-sdk` 1.46.2로 실제로 받은 결과예요. 시간은 컴퓨터마다 크게 달라요.

## 학습 목표

- 요청 하나를 구간(span)으로 나눠 재고, 구간이 부모 아래 매달린 추적(trace)으로 읽어요.
- 요청마다 요청 번호, 상태, 걸린 시간, 토큰 수, 실패 까닭을 JSON 한 줄로 남겨요.
- 실패한 요청도 기록이 남게 `try`/`except`로 감싸고, 구간에 오류를 표시해요.
- 기록을 모아 실패율과 느린 요청을 셈해요.
- 기록에 질문 글자 대신 길이만 남기는 것처럼, 개인정보를 남기지 않는 기록을 설계해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `try`/`except`, 파일에 덧붙여 쓰기(`"a"`) | FastAPI 1강 |
| pgvector `vdb` 컨테이너, `chunks` 표 | RAG 4강 |
| `answer()`, `build_prompt()`, `check()` | RAG 5강 |
| 실행 기록 나무, 콜백, 전화번호 가리기 | LangChain과 LangGraph 7강 |
| 토큰 수와 비용 | 1강 |

```bash
docker start vdb
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 전체 시간만 남긴 기록 한 줄, 추적과 로그의 차이, 큰 그림 |
| 2 · 구간 재기 | 6~12 | `telemetry.py` 준비, 부모와 자식 구간, 4,143ms 중 4,103ms, `set_attribute`, 두 질문 비교, 오류 표시, `try`/`except`가 없을 때 |
| 3 · 요청 기록 | 13~16 | JSON 한 줄 덧붙이기, 세 줄의 기록, 남기지 않을 값, 요청 번호와 추적 번호 |
| 4 · 기록 읽기 | 17~19 | `analyze.py`, 실패율과 가장 느린 값, 평균과 가운데 값 |
| 5 · 실제 상황 | 20~21 | Jaeger·Grafana로 보내기, LangSmith와 비교 |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **구간(span)**: 일 하나의 시작과 끝이에요. 이름, 걸린 시간, 속성(토큰 수 같은 값), 상태(정상, 오류)를 가져요.
- **추적(trace)**: 요청 하나에 속한 구간들의 나무예요. 맨 위 구간 아래 단계 구간들이 매달려요. LangChain과 LangGraph 7강의 실행 기록과 같은 생각이에요.
- **로그(log)**: 요청이 끝났을 때 남기는 한 줄이에요. 추적이 "한 요청을 자세히" 보는 것이라면, 로그는 "많은 요청을 모아" 셈하는 데 써요. 둘은 요청 번호나 추적 번호로 이어요.
- **OpenTelemetry**: 구간과 추적을 만드는 표준 도구예요. 어느 회사 화면(Jaeger, Grafana, Datadog 등)으로 보낼지는 내보내는 부품(exporter)으로 정하고, 구간을 여는 코드는 그대로 둬요. LangSmith는 LLM에 맞춘 화면이고, OpenTelemetry는 서비스 전체(웹 서버, DB, LLM)를 같은 방식으로 재요.

| 남겨요 | 남기지 않아요 |
| --- | --- |
| 요청 번호, 추적 번호, 모델 이름 | 질문 글자, 답 글자 |
| 걸린 시간, 단계별 시간, 토큰 수 | 전화번호, 이름, 주소 |
| 상태, 실패 까닭(오류 종류와, 손님 글이 없는 짧은 문장) | API 키, 비밀번호 |
| 출처 id, 검사에서 나온 문제 | 손님을 알아볼 수 있는 값 |

### 더 깊이 보기

[AX 서비스 운영](https://axroadmap.com/ax/operations/) 글에서는 추적 기록으로 오류와 비용을 비교하고, 자동 답변을 멈출 기준을 정해요.

## 실습

이 강의 폴더의 [src](./src)를 통째로 복사해 새 프로젝트 폴더로 써요. `search.py`, `rag.py`는 RAG 5강과 같아요. 강의 폴더에서 아래 명령을 차례로 쳐요. 사이트에서 zip으로 받았다면 zip을 푼 폴더에서 쳐요.

```bash
cp -r src ~/tracing-logs
cd ~/tracing-logs
uv init --bare
uv add ollama "psycopg[binary]" pgvector pydantic opentelemetry-sdk
```

### 1. 구간으로 재기

[src/telemetry.py](./src/telemetry.py)는 OpenTelemetry를 준비해요. 끝난 구간을 `MemoryExporter`가 목록에 모으고, `show_trace()`가 한 요청의 구간을 들여 써서 찍어요. 실제 서비스에서는 Jaeger나 Grafana로 보내는 부품을 하나 더 붙여요(3절).

[src/traced_rag.py](./src/traced_rag.py)의 `answer()`는 RAG 5강의 `answer()`를 네 구간으로 나눠요.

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

- `with tracer.start_as_current_span("이름")` 안에서 연 구간은 바깥 구간의 자식이 돼요.
- `uuid.uuid4().hex[:8]`은 겹치지 않는 무작위 글자로 요청 번호를 만들어요.
- 요청이 끝나면 `requests.jsonl`에 한 줄을 덧붙여요. 질문은 글자 수(`question_chars`)만 남겨요.
- 모델은 가끔 같은 글자를 끝없이 되풀이해요. RAG 5강처럼 `num_predict`로 500토큰에서 자르고, 잘린 답은 읽지 않고 `problems`에 남겨요.

질문 둘과, 받지 않은 모델 이름으로 보낸 요청 하나를 실행해요.

```bash
uv run traced_rag.py
```

```
== 와이파이 비밀번호는 어디서 봐요?
rag.answer 4,143ms  request.id=a83d2069
  embed 35ms  
  db.search 5ms  rows=3
  llm.generate 4,103ms  tokens.input=305, tokens.output=33
  validate 0ms  problems=0
{"request_id": "a83d2069", "question_chars": 18, "model": "qwen3:4b-instruct-2507-q4_K_M", "status": "ok", "sources": ["seats.md#1"], "problems": [], "tokens_in": 305, "tokens_out": 33, "latency_ms": 4143, "trace_id": "10c3d7fdafa9"}

== 주차할 곳 있어요?
rag.answer 3,676ms  request.id=0e067b43
  embed 179ms  
  db.search 1ms  rows=3
  llm.generate 3,496ms  tokens.input=320, tokens.output=30
  validate 0ms  problems=0
{"request_id": "0e067b43", "question_chars": 10, "model": "qwen3:4b-instruct-2507-q4_K_M", "status": "ok", "sources": [], "problems": [], "tokens_in": 320, "tokens_out": 30, "latency_ms": 3676, "trace_id": "3a55216b682f"}

== 받지 않은 모델로 보낸 요청
rag.answer 174ms  request.id=75cc7de0  [오류] ResponseError
  embed 168ms  
  db.search 1ms  rows=3
  llm.generate 4ms    [오류] ResponseError: model 'qwen3:14b' not found (status code: 404)
{"request_id": "75cc7de0", "question_chars": 15, "model": "qwen3:14b", "status": "error", "error": "ResponseError: model 'qwen3:14b' not found (status code: 404)", "latency_ms": 174, "trace_id": "ec1e64547ac0"}
```

- 정상 요청은 4초 안팎인데, 거의 전부가 `llm.generate`예요. 찾기(`db.search`)는 몇 ms, 임베딩은 수십에서 수백 ms예요. "늦어요"를 고치려면 모델 쪽(답 길이, 모델 크기, 1강의 캐시)을 봐야 한다는 것이 숫자로 보여요.
- 세 번째 요청은 `llm.generate`에서 실패했어요. 구간과 맨 위 구간에 `[오류]`가 붙었고, JSON 줄에 `status: error`와 까닭이 남았어요. `try`/`except`로 감싸지 않았다면 프로그램이 멈추고 기록도 남지 않았을 거예요.
- 실패한 요청에서도 임베딩과 찾기는 돌았어요. 비용은 이미 썼다는 뜻이에요.
- 시간과 답은 컴퓨터마다 달라요. M1 Max에서는 첫 요청이 986ms였고, 답에 `sources:`라는 글자가 섞여 `problems`가 1이었어요(2026-12-23). 거의 전부가 `llm.generate`인 것은 같아요.

끝나지 않는 답도 기록에 남아요. `traced_rag.py`의 `answer()`에 "예약 당일에 취소하면 어떻게 돼요?"를 넣어 M1 Max에서 받은 결과예요. 다른 컴퓨터에서는 제대로 끝날 수도 있어요.

```
rag.answer 10,287ms  request.id=df869071
  embed 37ms  
  db.search 14ms  rows=3
  llm.generate 10,235ms  tokens.input=315, tokens.output=500
  validate 0ms  problems=1
{"request_id": "df869071", "question_chars": 19, "model": "qwen3:4b-instruct-2507-q4_K_M", "status": "ok", "sources": [], "problems": ["답이 끝나지 않아 500토큰에서 잘랐어요"], "tokens_in": 315, "tokens_out": 500, "latency_ms": 10286, "trace_id": "581bfe3dc6ee"}
```

- `tokens.output`이 딱 500이에요. 상한이 없었다면 모델이 계속 써서, 요청이 끝난 뒤에 남기는 이 줄도 없었을 거예요.

질문과 답 글자를 적지 않아도 오류 문장으로 새어 나갈 수 있어요. 모델이 약속한 모양과 다른 답을 주면 Pydantic은 오류 문장에 그 답을 옮겨 적고, `with` 블록은 오류 문장을 구간에 그대로 남겨요. [src/broken_answer.py](./src/broken_answer.py)로 확인해요. 모델은 부르지 않아요.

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

- `traced_rag.py`의 `parse()`는 Pydantic 오류를 잡아, 어떤 종류로 깨졌는지만 적은 `ValueError`로 바꿔요.
- `raise … from None`은 원래 오류를 붙이지 말라는 뜻이에요. `from None`을 빼면 오류 기록에 원래 문장이 따라와서 전화번호가 다시 남아요.
- 깨진 답의 글자가 꼭 필요하면 기록에 넣지 말고, 볼 수 있는 사람과 지울 날을 정한 곳에 따로 둬요.

### 2. 기록 모아 읽기

[src/analyze.py](./src/analyze.py)는 `requests.jsonl`을 읽어 셈해요.

```bash
uv run analyze.py
```

```
요청 3개, 실패 1개 (33%)
가장 느린 요청 4,143ms, 가운데 3,676ms
출력 토큰 합계 63
실패 75cc7de0 (trace ec1e64547ac0): ResponseError: model 'qwen3:14b' not found (status code: 404)
```

- 실패율, 가장 느린 요청, 가운데 값(절반이 이보다 빨라요)을 봐요. 평균은 아주 느린 몇 개에 끌려가서, 운영에서는 가운데 값과 느린 쪽 값을 함께 봐요.
- 실패한 요청은 요청 번호로 1절의 나무를 찾아가요. 나무 첫 줄에 `request.id=75cc7de0`이 찍혀 있어요. 로그로 "몇 개가 왜 실패했나"를 보고, 추적으로 "그 하나에서 무슨 일이 있었나"를 봐요.
- `check()`가 낸 문제가 있으면 "확인 필요"로 찍혀요. 이번 실행에서는 없었어요. M1 Max에서는 `확인 필요 dd5240a3: 답 글자에 sources가 섞였어요`가 찍혔어요. RAG 7강처럼 이런 요청을 모아 평가 질문으로 옮겨요.

### 3. 실제 서비스에서는

| 하고 싶은 것 | 이렇게 |
| --- | --- |
| 화면에서 추적 보기 | OTLP 내보내기를 하나 더 붙여 Jaeger, Grafana Tempo 등에 보내요. 코드는 아래에 있어요 |
| LLM 단계만 자세히 | LangChain과 LangGraph 7강의 LangSmith, 또는 OpenTelemetry를 받는 LLM 전용 도구 |
| 웹 서버까지 한 추적으로 | 요청을 받는 함수에서 맨 바깥 구간을 열고 그 안에서 `answer()`를 불러요. 안쪽 구간이 모두 같은 추적 번호를 받아요 |
| 기록 보관 | 기간을 정해 지우고, 접근할 수 있는 사람을 정해요 |

추적 화면으로 보내는 부품은 패키지를 하나 더 넣고 붙여요.

```bash
uv add opentelemetry-exporter-otlp-proto-http
```

`telemetry.py`의 `provider.add_span_processor(SimpleSpanProcessor(exporter))` 바로 아래에 세 줄을 더해요.

```python
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
```

- `MemoryExporter`는 지우지 않아요. `show_trace()`가 그 안의 `spans` 목록을 읽어요. `exporter = MemoryExporter()`를 `exporter = OTLPSpanExporter()`로 바꾸면 첫 요청에서 프로그램이 멈춰요.
- `SimpleSpanProcessor`는 구간이 끝날 때마다 하나씩 보내고, 다 보낼 때까지 요청이 기다려요. 목록에 담는 수업에서는 괜찮지만, 밖으로 보낼 때는 모아서 보내는 `BatchSpanProcessor`를 써요.
- 추적 화면에서는 추적 번호로 찾아요. 화면은 32자리 번호를 모두 넣어야 찾으니, 이때는 `traced_rag.py`에서 `[:12]`를 지우고 기록해요.
- 주소를 적지 않으면 내 컴퓨터의 `http://localhost:4318/v1/traces`로 보내요. 받는 프로그램이 없으면 끝날 때 몇 초 더 걸리면서 `Transient error … Connection refused`가 찍혀요. 구간 나무와 `requests.jsonl`은 그대로 나와요. Jaeger를 띄우는 실습은 이 강의에서 하지 않아요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `TracerProvider()`, `SimpleSpanProcessor(exporter)`, `trace.set_tracer_provider(…)` | 추적 준비 |
| `provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))` | 추적 화면으로 보내는 부품 하나 더 붙이기 |
| `tracer = trace.get_tracer("이름")` | 구간을 만들 도구 |
| `with tracer.start_as_current_span("이름") as span:` | 구간 열기 |
| `span.set_attribute("키", 값)` | 속성 붙이기 |
| `span.record_exception(error)`, `span.set_status(trace.Status(trace.StatusCode.ERROR, …))` | 오류 표시 |
| `span.get_span_context().trace_id` | 추적 번호 |
| `json.dumps(기록, ensure_ascii=False)` + `"a"`로 열기 | JSON 한 줄 덧붙이기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `ollama._types.ResponseError: model 'qwen3:14b' not found (status code: 404)` | 받지 않은 모델 이름이에요 | `ollama list`로 이름을 확인해요. 운영에서는 5강처럼 다른 모델로 넘겨요 |
| 구간이 하나도 안 찍혀요 | `set_tracer_provider()` 전에 구간을 열었거나 내보내기를 붙이지 않았어요 | `telemetry.py`처럼 준비를 먼저 하고 구간을 열어요 |
| `AttributeError: 'OTLPSpanExporter' object has no attribute 'spans'` | `MemoryExporter`를 지우고 그 자리에 넣었어요 | `MemoryExporter`는 두고 `add_span_processor()`로 하나 더 붙여요 |
| 자식 구간이 맨 위로 따로 나와요 | `with` 블록 밖에서 구간을 열었어요 | 단계 구간을 `rag.answer` 블록 안에서 열어요 |
| 실패한 요청의 기록이 없어요 | 예외가 나서 기록 줄까지 가지 못했어요 | `try`/`except`로 감싸고, 기록은 `except` 뒤에서 남겨요 |
| `psycopg.OperationalError: … Connection refused` | `vdb` 컨테이너가 꺼져 있어요 | `docker start vdb` |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
docker start vdb
uv run --with ollama --with "psycopg[binary]" --with pgvector --with pydantic --with opentelemetry-sdk tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 171-tracing-logs
```

슬라이드에만 쓰는 출력(`try`/`except` 없이 받지 않은 모델을 불렀을 때)은 `tools/gen_slides_extra.py`가 `tools/out/171-03.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요. 구간 막대 그림과 평균 2,664ms는 출력의 숫자로 그리고 셈한 값이에요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides tracing-logs-slides.html
node ../tools/export.js slides tracing-logs-slides.pdf
```

`blindcheck.py`는 브라우저 없이 글자 겹침을 어림으로 봐요.

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너와 `pgvector/pgvector:pg18` 컨테이너에서 받았어요. 앞선 시험에서는 첫 요청의 `embed`가 1,316ms였어요. 임베딩 모델을 메모리에 올리는 시간이에요.
- `rag.py`와 `traced_rag.py`에 500토큰 상한을 넣은 것은 2026-12-23이에요. 171-01의 두 답은 33토큰과 30토큰이라 상한에 걸리지 않아서 받은 그대로 둬요. 같은 날 M1 Max에서 `pgvector/pgvector:pg18` 컨테이너와 진짜 모델로 이 강의 명령을 모두 돌렸어요. 끝나지 않는 답은 두 번 물었고 두 번 모두 500토큰에서 잘렸어요. 컨테이너는 `localhost:54363`으로 띄우고 `search.py`의 포트만 바꿨어요.
- 처음에는 모델 이름을 "qwen3:없는-모델"로 줬는데 `invalid model name (status code: 400)`이 나왔어요. 실제로 자주 보는 "받지 않은 모델"(404)이 나오도록 `qwen3:14b`로 바꿨어요.
- Jaeger로 보내는 실습, 지표(metric), 로그 수집기(Loki 등)는 다루지 않아요. 덱에는 Jaeger 화면 그림을 한 장 넣을 수 있어요. Jaeger 이미지는 Docker 공식 이미지가 아니라 Jaeger 프로젝트가 올린 이미지라서, 실습에 넣는다면 pgvector처럼 CLAUDE.md에 예외로 밝혀요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM 운영 1강 · 비용과 토큰](../170-llm-cost) · [커리큘럼](../README.md) · [다음: LLM 운영 3강 · 평가를 자동으로 →](../172-eval-ci)

<!-- /curriculum:nav -->
