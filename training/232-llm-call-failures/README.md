# LLM API와 프롬프팅 7강 · 모델 호출이 실패할 때

> 리뷰 300건을 모델에 한꺼번에 보내면 290건이 429로 돌아와요. 기다리면 풀리는 오류만 간격을 늘려 다시 보내고, 한도에 맞춰 속도를 정하고, 200으로 온 잘린 답도 찾아내요. 끝난 답은 하나씩 저장해서 중간에 멈춰도 이어서 해요. 모델 대신 연습용 서버를 켜서 실습하니 API 키와 요금이 필요 없어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/232-llm-call-failures/llm-call-failures-slides.html) · [PDF 받기](https://axroadmap.com/decks/232-llm-call-failures/llm-call-failures-slides.pdf) | [LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션](../143-prompt-eval-injection) | [로컬 모델 골라 쓰기 1강 · 모델 종류와 멀티모달](../184-model-types) |

<!-- /curriculum:top -->

## 학습 목표

- 모델 API의 오류를 다시 보낼 것과 요청을 고쳐야 할 것으로 나눠요.
- 연결, 응답, 작업 전체의 제한 시간을 따로 정해요.
- `retry-after`를 지키면서 무작위 시간을 더해 다시 보내고, 끝낼 조건을 정해요.
- 한도와 응답 시간으로 동시에 보낼 수를 계산하고, 요청을 시작하는 속도를 맞춰요.
- 200으로 온 답이 잘렸거나 거절당했는지 확인하고, 끝난 것부터 저장해 이어서 실행해요.
- 고객마다 하루에 쓸 토큰을 정하고, 문의가 동시에 와도 한도를 넘지 않게 해요.

## 시작하기 전에

- [5강](../142-structured-output)의 Pydantic 검사와 [6강](../143-prompt-eval-injection)의 리뷰 분류를 들었으면 따라 할 수 있어요.
- `async`와 `await`, `asyncio.gather`, `httpx2`는 [FastAPI 15강](../205-fastapi-concurrency)에서, 재시도와 `ON CONFLICT`는 [FastAPI 10강](../178-retry-idempotency)에서 배웠어요. 세마포어는 [FastAPI 19강](../209-fastapi-deploy-ready)에 처음 나와요.
- 8번 실습에만 Ollama와 `qwen3:4b-instruct-2507-q4_K_M`이 필요해요. 없으면 건너뛰어도 돼요.
- 결과는 파이썬에 들어 있는 SQLite에 저장해요. 파일 하나를 데이터베이스로 쓰는 도구라 서버를 켜지 않아요.
- 답을 조금씩 받는 스트리밍의 오류 처리와 다른 모델로 넘기는 방법은 다루지 않아요. 다른 모델로 넘기기는 [LLM 운영 5강](../174-versioning-deploy)에 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 한꺼번에 보낸 300건 | 3~5 | 저장한 답이 없는 이유, 한도 세 가지, 실패를 처리하는 파일 |
| 2 · 실패를 나누고 제한 시간 정하기 | 6~10 | 상태 코드, 다시 보낼 오류, 기다려도 풀리지 않는 429, read와 전체 시간 |
| 3 · 간격을 늘려 다시 보내기 | 11~16 | `send`, 다시 몰리는 요청, 무작위로 기다리기, 끝내는 조건, SDK와 겹친 재시도 |
| 4 · 한도에 맞춰 보내기 | 17~20 | 동시에 보내는 수 비교, 세마포어, `Pace`, 토큰 한도 |
| 5 · 200을 확인하고 하나씩 저장하기 | 21~26 | 쓸 수 없는 답 세 가지, `read_answer`, 이어서 실행하기, Ollama로 바꾸기 |
| 6 · 고객별 하루 한도와 실무 기준 | 27~31 | 동시에 온 문의 30건, 먼저 더하고 정산하기, 실무에서 쓰는 방식, 고르는 기준 |
| 정리 | 32~34 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 리뷰 300건 가운데 290건이 거절당한 상황 (3~4쪽)

쇼핑몰 "우리 문구"가 그동안 쌓인 리뷰를 좋음, 나쁨, 섞임으로 분류하려고 해요. 몇 건만 보낼 때는 문제가 없었는데, `asyncio.gather`로 300건을 한꺼번에 보내자 429 오류로 멈췄어요. 답을 받은 요청은 10건뿐이었어요. 모든 답이 온 다음에 저장하는 코드라 그 10건도 남지 않았어요.

모델 서버는 정해진 시간에 받을 요청 수와 토큰 수를 제한하고, 넘으면 429를 보내요. 동시에 처리할 수를 따로 정해 둔 곳도 있어요. 연습용 서버의 한도는 1초에 요청 20건, 1초에 입력 토큰 3,000개, 동시에 10건이에요. 실제 서비스는 보통 1분을 기준으로 정하지만 실습 시간을 줄이려고 1초로 바꿨어요.

### 배우는 내용 (5쪽)

모델 호출이 실패했을 때 무엇을 다시 보내고 무엇을 멈출지 정해서, 리뷰 300건을 끝까지 처리하는 프로그램을 만들어요. 리뷰 한 건은 아래 순서로 지나가요.

```mermaid
flowchart TB
    R["리뷰 1건"] --> P["보낼 차례 기다리기<br/>Pace, 세마포어"]
    P --> S["요청 보내기<br/>제한 시간"]:::hot
    S -->|"200"| V["답 확인하기"]
    S -->|"429, 5xx<br/>시간 초과"| W["간격을 늘려<br/>기다리기"]
    W -->|"네 번까지"| S
    V -->|"쓸 수 있는 답"| D[("results.db")]
```

400이나 401처럼 요청을 고쳐야 하는 오류는 다시 보내지 않아요. 답이 중간에 잘렸으면 답의 최대 길이를 늘려 한 번 더 보내고, 거절한 답이나 모양이 틀린 답은 사람이 확인하게 남겨요.

### 필요한 이유 (12~13, 17쪽)

다시 보내는 코드만 넣어서는 해결되지 않아요. 리뷰 100건을 한꺼번에 보내고 1초, 2초, 4초씩 똑같이 기다렸다 다시 보냈더니, 거절당한 요청이 또 같은 순간에 도착했어요. 기다리는 시간을 무작위로 바꾸자 실패가 60건에서 0건으로 줄었어요. 세 번 실행한 가운데 값이에요.

리뷰를 200건으로 늘리고 동시에 보내는 수를 바꿔 가며 다시 쟀어요. 표에도 세 번 가운데 값을 적었어요.

| 동시에 보낸 수 | 걸린 시간 | 보낸 요청 | 429 | 실패한 리뷰 |
| --- | ---: | ---: | ---: | ---: |
| 3건 | 24.8초 | 213번 | 0번 | 0건 |
| 6건 | 15.1초 | 212번 | 0번 | 0건 |
| 20건 | 11.9초 | 278번 | 71번 | 2건 |
| 200건 | 11.7초 | 653번 | 476번 | 30건 |
| 8건, 1초에 18건씩 | 12.4초 | 213번 | 0번 | 0건 |

200건을 한꺼번에 보내면 요청을 세 배 넘게 보내고도 30건이 실패해요. 한도에 맞춰 보낸 마지막 줄은 비슷한 시간에 모두 끝났어요.

### 실패를 나누고 제한 시간 정하기 (6~10쪽)

| 받은 결과 | 원인 | 할 일 |
| --- | --- | --- |
| 400, 413 | 요청의 형식이나 크기가 틀렸어요 | 그 요청을 고쳐요 |
| 401, 402, 403, 404 | 키, 결제, 권한, 모델 이름에 문제가 있어요 | 나머지도 모두 실패하니 작업을 멈춰요 |
| 408, 409, 429, 500 이상, 시간 초과 | 서버가 바쁘거나 응답이 늦어요 | 기다렸다 다시 보내요 |

529는 Anthropic이 서버가 몰렸을 때 보내는 코드이고, OpenAI는 같은 상황에 503을 보내요. 429 가운데에는 남은 금액이나 지출 한도 때문에 온 것도 있어요. 이런 429는 기다려도 풀리지 않으니 `x-should-retry` 헤더와 오류 본문의 `code`를 확인해요. Anthropic은 콘솔에서 직접 정한 지출 한도에 닿으면 400을 보내니, 400이 이어질 때도 본문을 읽어 보세요.

응답이 늦을 때를 대비해 제한 시간도 정해요. `httpx2.Timeout`의 read는 다음 조각이 올 때까지 기다리는 시간이에요. 0.5초마다 답을 조금씩 보내는 서버에 요청했더니, read를 3초로 정했는데도 끊기지 않고 6.3초가 걸렸어요. 다시 보내는 시간까지 모두 더한 제한은 `asyncio.timeout`으로 따로 정해요.

### 간격을 늘려 다시 보내기 (11~16쪽)

실패할 때마다 기다리는 시간의 상한을 두 배로 늘리고, 0초부터 상한 사이에서 무작위로 골라요. 이 무작위 값을 지터(jitter)라고 해요. 서버가 `retry-after` 헤더로 몇 초 뒤에 다시 보내라고 알려 주면, 그 시간에 지터를 더해 기다려요. 같은 순간에 거절당한 요청은 모두 같은 `retry-after`를 받기 때문에, 헤더만 지키면 또 함께 도착해요.

끝내는 조건도 필요해요. 실습 코드는 네 번을 보냈거나, `retry-after`가 20초보다 길거나, 리뷰 한 건에 30초를 넘게 쓰면 실패로 끝내요. 네 번, 20초, 30초는 이 강의에서 고른 값이에요.

Anthropic과 OpenAI의 파이썬 SDK는 실패하면 기본으로 두 번 더 보내요. 여기에 내 재시도 네 번을 겹치면 요청 하나가 3 × 4 = 12번으로 늘어요. SDK를 쓸 때는 `max_retries=0`으로 끄거나, 내 반복문을 지우고 SDK에 맡겨요.

### 한도에 맞춰 보내기 (17~20쪽)

동시에 보낼 수는 한도와 답 하나에 걸리는 시간을 곱해서 시작해요. 1초에 20건이 한도이고 답 하나에 0.3초가 걸리면 6건이에요. 이 수를 `asyncio.Semaphore`에 넣어요.

세마포어만 쓰면 답이 빨라졌을 때 한도를 넘어요. 여덟 건씩 보내는데 답 하나가 0.1초 만에 끝나면 1초에 80건을 시작하게 돼요. 그래서 요청을 시작하는 간격을 벌리는 `Pace`도 함께 써요. 긴 글을 보낼 때는 토큰 한도에 먼저 걸리니, 요청 한 건의 토큰 수를 재서 두 한도를 모두 계산해 봐요.

### 200을 확인하고 하나씩 저장하기 (21~26쪽)

상태 코드가 200이어도 쓸 수 없는 답이 있어요. OpenAI 형식에서는 `finish_reason`이 `length`이면 길이 제한에 걸려 잘린 답이고, `refusal`에 글이 있거나 `finish_reason`이 `content_filter`이면 거절한 답이에요. Anthropic의 API는 같은 내용을 `stop_reason`으로 알려 줘요. 이 두 가지를 먼저 확인하고, 5강에서 배운 Pydantic으로 모양을 검사해요.

잘린 답은 길이를 늘려 한 번만 더 받고, 거절한 답과 모양이 틀린 답은 사람이 확인하게 남겨요. 답이 끝날 때마다 `results.db`에 저장하면, 101건에서 멈춘 작업을 다시 실행했을 때 나머지 199건만 보내요. 프롬프트를 고쳤으면 작업 이름 `JOB`의 버전도 바꿔야 300건을 새로 분류해요.

### 고객별 하루 한도 정하기 (27~29쪽)

고객이 직접 쓰는 챗봇은 한 사람이 문의를 끝없이 보내면 요금도 끝없이 늘어요. 하루 한도를 3,000토큰으로 정하고, 한 고객이 문의 30건을 동시에 보내는 상황을 두 가지 코드로 비교했어요.

| 코드 | 답한 문의 | 쓴 토큰 |
| --- | ---: | ---: |
| 쓴 양을 확인하고, 답을 받은 뒤 더하기 | 30건 | 5,520개 |
| 예상한 양을 먼저 더하고, 답을 받은 뒤 정산하기 | 9건 | 1,656개 |

첫 번째 코드에서는 답이 오기 전이라 30건이 모두 0을 보고 통과했어요. 두 번째 코드는 SQL 한 문장에서 확인과 더하기를 함께 해서 한도를 넘지 않아요. 답을 받으면 실제로 쓴 양으로 바꾸고, 시간 초과로 끊은 요청은 서버가 답을 만들었을 수도 있으니 예상한 양을 그대로 남겨요.

### 실무에서 쓰는 방식 (30쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 프로그램 하나에서 속도 맞추기 | 여러 서버가 Redis나 게이트웨이에서 한도를 함께 세기 | 서버를 네 개로 늘리면 요청도 네 배로 나가요 | 터미널 두 개에서 `try_limits.py`를 함께 실행해 429가 나오는지 보세요 |
| 리뷰마다 네 번 다시 보내기 | 실패가 이어지면 잠시 모두 멈추는 서킷 브레이커 | 장애가 나면 300건이 모두 네 번씩 실패해요 | `MODEL=always-529 uv run classify.py 20`으로 요청이 몇 번 가는지 세어 보세요 |
| 실패를 화면에 출력하기 | 429 비율, 걸린 시간, 토큰을 기록하고 알림 보내기 | 아침에야 밤 작업이 실패한 것을 알아요 | [LLM 운영 2강](../171-tracing-logs)의 기록에 `status`를 추가해 보세요 |
| 고객별 하루 토큰 한도 | 회사 전체의 지출 한도와 알림 | 새 계정을 계속 만드는 사람은 막지 못해요 | `reserve("회사 전체", need)`를 한 번 더 불러 보세요 |

- 급하지 않은 큰 작업은 배치 API에 맡겨요. 요청을 모아 보내면 24시간 안에 나눠 처리하고, 사용량도 평소 한도와 따로 계산해요. 24시간이 지나도록 끝나지 않은 요청은 만료돼요. 결과의 순서는 바뀔 수 있어서 `custom_id`로 짝을 맞춰요.
- 여러 서비스가 모델을 쓰면 게이트웨이를 둬요. 모든 모델 요청이 거쳐 가는 서버이고, 키와 한도, 재시도, 기록을 한곳에서 관리해요. 이 서버가 멈추면 모든 서비스가 모델을 쓰지 못하니 서버를 두 개 이상 켜요.
- 근거: [Anthropic의 오류](https://platform.claude.com/docs/en/api/errors)와 [한도](https://platform.claude.com/docs/en/api/rate-limits) 문서, [OpenAI의 오류](https://developers.openai.com/api/docs/guides/error-codes)와 [한도](https://developers.openai.com/api/docs/guides/rate-limits) 문서, [OWASP의 제한 없는 사용](https://genai.owasp.org/llm2026/llm062026-unbounded-consumption/), [AWS의 재시도와 지터](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter).
- 이 강의에서 다루지 않은 것: 서킷 브레이커 만들기, 스트리밍 중간에 난 오류, 배치 API와 게이트웨이의 설치와 사용.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 한꺼번에 보내기 | 코드가 가장 짧고, 몇 건일 때는 빨라요 | 한도를 넘으면 대부분 실패하고 요청만 늘어요 |
| SDK에 맡기기 | 재시도와 대기를 직접 만들지 않아도 돼요 | 동시에 보낼 수, 저장, 고객별 한도는 따로 만들어야 해요 |
| 오늘 만든 방식 | 한도 안에서 보내고, 멈춰도 이어서 해요 | 파일과 정할 값이 늘고, 한도가 바뀌면 값도 고쳐야 해요 |

### 선택 기준 (31쪽)

- 고객이 화면에서 기다리면 한두 번만 다시 보내고, 안 되면 바로 안내를 보여 줘요.
- 몇백에서 몇천 건을 오늘 안에 끝내려면 오늘 만든 프로그램처럼 속도를 맞추고 끝난 것부터 저장해요.
- 내일 받아도 되는 수만 건은 배치 API에 맡겨요.
- 하루에 몇 건만 부르는 개인용 도구라면 SDK의 기본 재시도와 제한 시간만 정해도 충분해요.

## 실습

완성한 코드는 [완성 파일](./project/)에 있어요. 걸린 시간과 429를 받은 횟수는 실행할 때마다 조금씩 달라요.

### 1. 연습용 서버 켜기

[시작 파일](./start/)을 받아 새 폴더에 풀어요.

```bash
mkdir -p ~/practice/review-job
unzip -o ~/Downloads/232-llm-call-failures-start.zip -d ~/practice/review-job
cd ~/practice/review-job
uv sync
uv run model_server.py
```

Windows Git Bash에서는 `unzip` 줄을 `/c/Windows/System32/tar.exe -xf ~/Downloads/232-llm-call-failures-start.zip -C ~/practice/review-job`으로 바꿔요. 서버는 아무것도 출력하지 않고 요청을 기다려요. 이 터미널은 켜 두고, 두 번째 터미널에서 `cd ~/practice/review-job`으로 이동해 나머지를 실행해요.

### 2. 300건을 한꺼번에 보내기 (3쪽)

```bash
uv run rush.py
```

```
상태 코드마다 받은 응답: {429: 290, 200: 10}
```

이 줄 아래에 오류가 길게 나오고, 폴더에 `answers.json`이 생기지 않아요.

### 3. 오류와 늦은 응답 보기 (6~10쪽)

`uv run try_errors.py`를 실행하고, 429가 온 세 줄의 이유를 비교해 보세요. `uv run try_timeout.py`에서는 `always-drip`이 read 3초를 정해도 6초 넘게 걸리고, 전체 4초를 정하면 `TimeoutError`로 끝나요.

### 4. 다시 보내기 (11~16쪽)

`call.py`의 맨 위에 `import asyncio`와 `import random`을 추가하고, `TIMEOUT = None` 줄을 아래 두 줄로 바꿔요.

```python
TIMEOUT = httpx2.Timeout(READ, connect=2)
TRIES, MAX_WAIT, MAX_AFTER = 4, 8, 20
```

`async def send` 함수를 모두 지우고 그 자리에 함수 네 개를 적어요.

```python
def worth_retry(response):
    """다시 보내 볼 만한 응답이면 True를 반환해요."""
    asked = response.headers.get("x-should-retry")
    if asked in ("true", "false"):
        return asked == "true"
    return response.status_code in (408, 409, 429) or response.status_code >= 500


def read_after(response):
    """retry-after 헤더에 적힌 초예요. 없거나 숫자가 아니면 0이에요."""
    try:
        return max(0, float(response.headers.get("retry-after", 0)))
    except ValueError:
        return 0


def wait_time(n, after=0):
    """n번째 실패 뒤에 기다릴 초예요. 서버가 알려 준 시간에 무작위 시간을 더해요."""
    return after + random.uniform(0, min(MAX_WAIT, 2 ** (n - 1)))


async def send(client, payload, pace=None):
    """성공하면 응답 본문을 반환하고, 끝내 실패하면 CallFailed를 내요."""
    for n in range(1, TRIES + 1):
        if pace:
            await pace.wait()
        after = 0
        try:
            response = await client.post("/chat/completions", json=payload)
        except httpx2.TransportError as error:
            seen[type(error).__name__] += 1
            problem = CallFailed(None, type(error).__name__)
        else:
            status = response.status_code
            seen[status] += 1
            if status == 200:
                return response.json()
            retry = worth_retry(response)
            fatal = status in (401, 402, 403, 404) or (status == 429 and not retry)
            problem = CallFailed(status, response.text[:200], fatal)
            after = read_after(response)
            if not retry or after > MAX_AFTER:
                raise problem
        if n < TRIES:
            await asyncio.sleep(wait_time(n, after))
    raise problem
```

`fatal`은 다른 리뷰를 보내도 똑같이 실패할 오류라는 표시예요. 기다리는 시간이 똑같을 때와 무작위일 때를 비교하고, SDK와 재시도를 겹치면 몇 번 보내는지도 세어 봐요.

```bash
uv run try_herd.py
uv run try_layers.py
```

```
모두 1, 2, 4초: 성공 39건, 실패 61건, 429 295번, 13.3초
0초부터 1, 2, 4초 사이: 성공 100건, 실패 0건, 429 149번, 8.0초
리뷰 1건에 요청 12번, 마지막 상태 529
```

### 5. 한도에 맞춰 보내기 (17~19쪽)

`pace.py`를 새로 만들어요.

```python
"""요청을 시작하는 간격을 벌려요."""

import asyncio
import time


class Pace:
    """per_second=15면 1초에 15건까지만 시작해요."""

    def __init__(self, per_second):
        self.gap = 1 / per_second
        self.next = 0

    async def wait(self):
        start = max(time.monotonic(), self.next)
        self.next = start + self.gap
        await asyncio.sleep(start - time.monotonic())
```

`uv run try_limits.py`를 실행하면 1분 반쯤 걸려요. 17쪽의 표와 비교하고, 파일 아래쪽의 `(3, 6, 20, 200)`에 `10`을 넣어 429가 언제부터 나오는지 찾아보세요.

### 6. 200인 답 확인하기 (21~23쪽)

`uv run try_answers.py`를 실행해 잘린 답, 거절한 답, 모양이 틀린 답을 비교해요. 세 답 모두 상태 코드는 200이에요. 완성 파일의 `verdict.py`를 복사하고, `read_answer`에서 `length`를 확인하는 두 줄이 `model_validate_json`보다 위에 있는지 확인하세요.

### 7. 저장하고 이어서 하기 (24~26쪽)

완성 파일의 `store.py`와 `classify.py`를 복사해요. 실행하고 7초쯤 지나면 `Ctrl+C`를 눌러 멈춘 다음, 같은 명령을 한 번 더 실행해요.

```bash
uv run classify.py
uv run classify.py
```

```
전체 300건, 이미 끝난 0건, 보낼 300건
^C
멈췄어요. 저장한 결과 101건
전체 300건, 이미 끝난 101건, 보낼 199건
15.0초, 받은 응답: {200: 202, 529: 7, 500: 9, 'ReadTimeout': 3}
저장하지 못한 리뷰 0건 []
 116건 완료 섞임
  96건 완료 좋음
  84건 완료 나쁨
   2건 확인 필요(거절)
   2건 확인 필요(모양이 틀림)
```

키가 틀렸을 때는 300건을 모두 보내지 않고 멈춰요. `classify.py`의 `v1`을 `test`로 바꾸고 `MODEL_KEY=wrong-key uv run classify.py`를 실행하면 401을 8번만 받고 끝나요. 확인했으면 `v1`로 되돌려요.

### 8. 진짜 모델로 바꾸기 (26쪽)

Ollama가 켜져 있으면 주소와 모델 이름만 바꿔 리뷰 다섯 건을 보내요. 응답을 120초까지 기다리고 한 번에 하나씩 보내게 정했어요.

```bash
MODEL_URL=http://127.0.0.1:11434/v1 MODEL=qwen3:4b-instruct-2507-q4_K_M MODEL_SECONDS=120 AT_ONCE=1 uv run classify.py 5
```

클라우드 모델을 쓰게 되면 주소와 함께 `MODEL_KEY`를 환경 변수로 넘겨요. 키를 코드나 Git에 적지 마세요. OpenAI의 Chat Completions는 답의 최대 길이를 `max_completion_tokens`로 받으니, `ask.py`의 이름도 쓰는 API의 문서에 맞춰요.

### 9. 고객별 하루 한도 (27~29쪽)

완성 파일의 `quota.py`와 `chat.py`를 복사하고 `uv run try_quota.py`로 문의 30건을 동시에 보내요.

```
확인한 뒤 나중에 더하기: 답 30건, 거절 0건, 쓴 토큰 5,520개
먼저 더하고 정산하기: 답 9건, 거절 21건, 쓴 토큰 1,656개
```

`chat.py`의 `MAX_TOKENS`를 1000으로 바꾸고 다시 실행해 보세요. 답은 그대로인데 예상한 양이 커져서 통과하는 문의가 2건으로 줄어요.

### 10. 테스트하기

완성 파일의 `test_call.py`, `test_verdict.py`, `test_quota.py`를 복사하고 `uv run pytest`를 실행하면 `27 passed`가 나와요. 가짜 응답을 쓰는 테스트라서 서버가 꺼져 있어도 통과해요.

### 변형: 고객이 기다리는 화면

상품 화면에 "리뷰 한 줄 요약"을 넣는다고 해 볼게요. 고객은 3초 넘게 기다리지 않아요. `TRIES`, `READ`, 전체 제한 시간을 몇으로 정할지 적어 보세요. 정한 횟수만큼 모두 실패했을 때 화면에 무엇을 보여 줄지도 정해 보세요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `httpx2.Timeout(3, connect=2)` | 연결은 2초, 다음 조각은 3초까지 기다리기 |
| `asyncio.timeout(30)` | 다시 보내는 시간까지 모두 30초로 제한하기 |
| `random.uniform(0, 4)` | 0초부터 4초 사이에서 무작위로 고르기 |
| `asyncio.Semaphore(8)` | 동시에 처리하는 요청을 8건으로 제한하기 |
| `choice["finish_reason"]` | 답이 끝난 이유 확인하기 |
| `sqlite3.connect("results.db", autocommit=True)` | SQLite 파일 열기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ConnectError: All connection attempts failed` | 연습용 서버가 꺼져 있어요 | 첫 번째 터미널에서 `uv run model_server.py`를 실행해요 |
| `ModuleNotFoundError: No module named 'pace'` | 아직 만들지 않은 파일을 쓰는 실습이에요 | 5번 실습의 `pace.py`부터 만들어요 |
| 429가 계속 나와요 | 동시에 보내는 수나 속도가 한도보다 커요 | `AT_ONCE`와 `PER_SECOND`를 줄여요 |
| 429가 며칠째 풀리지 않아요 | 남은 금액이나 지출 한도 때문이에요 | 오류 본문의 `code`를 보고 콘솔에서 고쳐요 |
| `ReadTimeout`만 나와요 | 모델이 `MODEL_SECONDS`초 안에 답하지 못해요 | 평소 걸리는 시간을 재서 값을 늘려요 |
| 프롬프트를 고쳤는데 “보낼 0건”이 나와요 | 끝난 리뷰로 보고 건너뛰었어요 | `JOB`의 `v1`을 `v2`로 바꿔요 |
| `database is locked` | 다른 프로그램이 같은 SQLite 파일에 쓰고 있어요 | `classify.py`를 한 번에 하나만 실행해요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
python3 tools/make_reviews.py
PYTHON=~/practice/review-job/.venv/bin/python python3 tools/demo.py
python3 tools/gen.py slides && python3 tools/practice.py
node ../tools/build_player.js slides llm-call-failures-slides.html
```

- `demo.py`는 `project/`를 임시 폴더에 복사해 연습용 서버를 켜고 모든 명령을 실행해요. 8분쯤 걸려요. 시간을 재는 실험은 세 번 실행하고, 표에는 항목마다 가운데 값을 넣었어요.
- 버전: Python 3.15.3, FastAPI 0.170.8, httpx2 2.18.4, Pydantic 2.14.4, SQLite 3.46.1, Ollama 0.40.25. 2026년 12월 31일에 Linux에서 실행했어요. Mac과 Windows에서는 실행해 보지 못했어요.
- `model_server.py`의 한도, 응답 시간(0.2~0.4초), 오류 비율(500과 529가 2%씩, 10초 응답 1%), 거절과 틀린 모양은 이 강의에서 정한 규칙이에요. 실제 서비스의 값이 아니에요. 오류 본문은 OpenAI의 모양을 따르고, 529는 Anthropic 문서에서 가져왔어요. OpenAI의 `refusal`은 실제 모델이 보내는 자리와 같지만 문구는 지어냈어요.
- 서버가 거절한 요청은 한도에서 빼지 않아요. OpenAI 문서는 실패한 요청도 분당 한도에 들어갈 수 있다고 하니, 실제로는 재시도의 부담이 더 커요.
- Ollama 실행은 다른 작업과 함께 쓰는 CPU 컴퓨터에서 해서 걸린 시간을 적지 않았어요.
- 근거(2026년 12월 31일에 확인): Anthropic의 [오류](https://platform.claude.com/docs/en/api/errors), [한도](https://platform.claude.com/docs/en/api/rate-limits), [답이 끝난 이유](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons), [배치](https://platform.claude.com/docs/en/build-with-claude/batch-processing), [파이썬 SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python). OpenAI의 [오류](https://developers.openai.com/api/docs/guides/error-codes), [한도](https://developers.openai.com/api/docs/guides/rate-limits), [배치](https://developers.openai.com/api/docs/guides/batch), [파이썬 SDK](https://developers.openai.com/api/reference/python). [httpx2의 제한 시간](https://pydantic.dev/docs/httpx2/advanced/timeouts/), [Ollama의 OpenAI 호환](https://docs.ollama.com/api/openai-compatibility), [LiteLLM 게이트웨이](https://docs.litellm.ai/docs/simple_proxy/), [AWS의 지터 실험](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/).

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션](../143-prompt-eval-injection) · [커리큘럼](../README.md) · [다음: 로컬 모델 골라 쓰기 1강 · 모델 종류와 멀티모달 →](../184-model-types)

<!-- /curriculum:nav -->
