# LLM 운영 5강 · 버전과 배포

> 어제 잘 되던 서비스가 오늘 이상하다면, 먼저 물어야 할 것은 "무엇이 바뀌었나"예요. 코드는 그대로인데 모델 파일이 새로 받아졌을 수도 있고, 누가 프롬프트를 고쳤을 수도 있어요. 이 강의에서는 모델과 프롬프트의 판을 한 파일에 적어 고정하고, 설치된 모델이 평가했던 그 파일인지 확인해요. 모델이 없거나 느릴 때 다른 길로 넘기는 대비책을 만들고, 새 프롬프트를 고객 일부에게만 먼저 내보냈다가, 문제가 있으면 서버를 켜 둔 채 숫자 하나로 되돌리는 방법까지 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/174-versioning-deploy/versioning-deploy-slides.html) · [PDF 받기](https://axroadmap.com/decks/174-versioning-deploy/versioning-deploy-slides.pdf) | [LLM 운영 4강 · 가드레일과 보안](../173-guardrails) | [AI 에이전트 실무 1강 · 담당자에게 묻고 일 적기](../210-work-interview) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), langchain 1.7.0, langchain-ollama 1.2.0으로 실제로 받은 결과예요. 모델 ID와 시간은 컴퓨터마다 달라요.

## 학습 목표

- 모델 이름, 모델 ID, 프롬프트 판을 설정 파일 한곳에 적고, 기록에도 남겨요.
- 설치된 모델의 ID를 확인해서, 평가하지 않은 모델 파일로 서비스가 뜨지 않게 해요.
- 모델이 없거나 정한 시간 안에 답하지 못하면 다음 모델로, 그것도 안 되면 정해 둔 문장으로 넘겨요.
- LangChain의 `with_fallbacks()`로 다음 모델에 넘기는 대비책을 한 줄로 붙여요.
- 새 판을 고객 일부에게만 먼저 내보내고(카나리), 판별로 결과를 비교하고, 켜 둔 채 비율을 0으로 바꿔 되돌려요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 프롬프트 파일, 리뷰 평가셋, 통과 기준 | 3강 |
| 요청마다 JSON 한 줄 기록 | 2강 |
| `init_chat_model` | LangChain과 LangGraph 1강 |
| `try`/`except` | FastAPI 1강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 이름은 같은데 파일이 다른 모델, 바뀔 수 있는 것 네 가지, 큰 그림 |
| 2 · 판 고정 | 6~9 | `config.py`, `ollama list`의 이름과 ID, `check_pins.py`, 0과 1로 끝나는 확인 |
| 3 · 대비책 | 10~13 | `ask_with_fallback()`, 없는 모델과 시간 초과, 정해 둔 문장, `with_fallbacks()` |
| 4 · 나눠 내보내기 | 14~18 | 카나리, `zlib.crc32`로 고객을 칸에 묶기, 판별 기록, 비율 0으로 되돌리기, 판별로 비교할 숫자 |
| 5 · LLM 운영 정리 | 19~20 | 다섯 강의를 요청 하나의 길 위에, 내보내기 전 확인 일곱 가지 |
| 정리 | 21~23 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

- **판(version)**: 결과를 바꾸는 것마다 판이 있어요. 모델(이름과 파일), 프롬프트, 설정 값(`temperature` 등), 그리고 RAG라면 자료와 임베딩 모델이에요. 하나라도 바뀌면 3강의 평가를 다시 돌려요.
- **이름과 ID**: `qwen3:4b-instruct-2507-q4_K_M`은 이름표예요. 같은 이름표에 다른 파일이 붙을 수 있어요. `ollama list`의 ID는 파일 내용에서 만든 값이라서, 파일이 다르면 ID도 달라요. 클라우드 API도 판이 붙은 정확한 모델 이름을 쓰고, 늘 최신을 가리키는 별명은 운영에서 피해요.
- **대비책(fallback)**: 첫 길이 막히면 정해 둔 다음 길로 가요. 마지막 길은 모델이 아닌 정해 둔 문장으로 둬서 고객이 오류 화면을 보지 않게 해요.
- **카나리 배포**: 새 판을 고객 일부(처음에는 5~10%)에게만 먼저 줘요. 문제가 없으면 비율을 늘리고, 문제가 있으면 0으로 내려요. 광산에서 위험을 먼저 알려 주던 카나리 새에서 온 이름이에요.

| 바뀌는 것 | 고정하는 곳 | 기록에 남기는 값 |
| --- | --- | --- |
| 모델 | `config.py`의 이름과 ID | `model` |
| 프롬프트 | `prompts/` 파일과 판 이름 | `prompt` |
| 설정 값 | 코드의 `options` | 필요하면 `temperature` |
| 라이브러리 | `uv.lock` | 배포 기록 |

### 더 깊이 보기

[AX 서비스 운영](https://axroadmap.com/ax/operations/) 글에서는 새 버전을 일부 고객에게 먼저 보낼 때의 기준 숫자와, 오류가 늘면 자동으로 멈추는 스위치를 다뤄요.

## 실습

이 강의 폴더의 [src](./src)를 통째로 복사해 새 프로젝트 폴더로 써요. `prompts/`와 `data/reviews.json`은 3강과 같아요. 강의 폴더에서 아래 명령을 차례로 쳐요. 사이트에서 zip으로 받았다면 zip을 푼 폴더에서 쳐요.

```bash
cp -r src ~/llm-deploy
cd ~/llm-deploy
uv init --bare
uv add ollama langchain langchain-ollama
```

### 1. 판 고정하기

[src/config.py](./src/config.py)에 서비스가 쓰는 판을 모아요.

```python
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
MODEL_ID = "7d17a4cf14ec"  # ollama list의 ID. 내 컴퓨터 값으로 바꿔요
BACKUP_MODEL = MODEL  # 큰 모델이 안 될 때 쓸 모델

STABLE_PROMPT = "v1"  # 지금 모두가 쓰는 판
CANARY_PROMPT = "v2"  # 일부 고객에게 먼저 내보내는 새 판
```

먼저 내 컴퓨터의 모델 ID를 봐요.

```bash
ollama list
```

`ID` 칸의 값을 `MODEL_ID`에 적어요. [src/check_pins.py](./src/check_pins.py)는 서비스를 띄우기 전에 설치된 모델이 그 ID인지 확인해요. `ollama.list()`는 설치된 모델 목록을 주고, `digest`의 앞 12글자가 `ollama list`의 ID예요.

```bash
uv run check_pins.py
echo $?
```

```
설정: qwen3:4b-instruct-2507-q4_K_M 7d17a4cf14ec
설치: qwen3:4b-instruct-2507-q4_K_M 7d17a4cf14ec
확인: 평가했던 그 모델 파일이에요.
$ echo $?
0
```

이번에는 `MODEL_ID`를 다른 값으로 바꿔 돌려요. 다른 컴퓨터에서 같은 이름으로 받은 모델 파일이 다르다고 가정한 거예요.

```
설정: qwen3:4b-instruct-2507-q4_K_M a80c4f17acd5
설치: qwen3:4b-instruct-2507-q4_K_M 7d17a4cf14ec
멈춤: 이름은 같은데 모델 파일이 달라요. 평가를 다시 돌린 뒤 MODEL_ID를 바꿔요.
$ echo $?
1
```

- 이름이 같아도 ID가 다르면 멈추고 1로 끝나요. 3강의 GitHub Actions나 배포 스크립트에서 이 파일을 먼저 돌리면, 평가하지 않은 모델로 서비스가 뜨지 않아요.
- 이 강의의 응답을 받은 컴퓨터는 모델 파일을 Ollama 라이브러리가 아닌 곳에서 받아서, 여러분의 ID와 다를 거예요. 바로 그 경우를 잡으려는 확인이에요.
- 모델을 새로 받았다면 3강의 평가를 돌려 통과한 뒤에 `MODEL_ID`를 바꿔요.

### 2. 막히면 다음 길로

[src/fallback.py](./src/fallback.py)는 (모델, 기다릴 초) 목록을 차례로 시도해요. `ollama.Client(timeout=초)`는 그 시간 안에 답이 없으면 시간 초과 오류를 내요. 모든 길이 막히면 정해 둔 문장을 돌려줘요.

```python
def ask_with_fallback(plans: list) -> str:
    start = time.perf_counter()
    for model, timeout in plans:
        try:
            client = ollama.Client(timeout=timeout)
            response = client.chat(model=model, messages=QUESTION, options={"temperature": 0, "seed": 7})
            seconds = time.perf_counter() - start
            return f"  [{model}, {seconds:.1f}초] {response.message.content}"
        except (ollama.ResponseError, httpx.TransportError, ConnectionError) as error:
            print(f"  {model} 실패: {type(error).__name__}")
    seconds = time.perf_counter() - start
    return f"  [정해 둔 문장, {seconds:.1f}초] {LAST_REPLY}"
```

- `except (A, B, C)`는 괄호 안의 오류를 모두 받아요. 모델을 부르다 막히는 경우를 셋으로 나눠 적었어요. 다른 오류(코드 실수)는 받지 않아서 그대로 드러나요.

| 오류 | 나는 때 |
| --- | --- |
| `ollama.ResponseError` | 서버가 오류로 답했을 때. 없는 모델이면 404예요 |
| `httpx.TransportError` | 시간 초과이거나, 답을 받는 도중에 연결이 끊겼을 때 |
| `ConnectionError` | 서버가 꺼져 있어서 연결하지 못했을 때 |

- 성공하면 `return`으로 바로 함수를 끝내요. 반복이 끝까지 돌았다면 모든 길이 실패한 거예요.

```bash
uv run fallback.py
```

```
== 큰 모델이 없을 때
  qwen3:14b 실패: ResponseError
  [qwen3:4b-instruct-2507-q4_K_M, 4.0초] 비가 내리는 날, 따뜻한 커피와 함께 따뜻한 인사로 마음을 감싸드려요. ☕🌧️
== 모델이 0.5초 안에 답하지 못할 때
  qwen3:4b-instruct-2507-q4_K_M 실패: ReadTimeout
  [정해 둔 문장, 0.5초] 지금 답이 늦어지고 있어요. 잠시 뒤 다시 물어봐 주세요.
```

- 받지 않은 큰 모델(`qwen3:14b`)은 404로 바로 실패하고, 작은 모델이 답했어요. 실제로는 첫 길이 클라우드 모델이고, 키 문제나 서비스 장애로 실패하면 작은 모델이나 다른 회사 모델로 넘기는 모양이에요.
- 0.5초 안에 답이 없으면 기다리지 않고 정해 둔 문장을 줬어요. 고객은 오류 대신 안내를 받아요.
- 대비책으로 넘어간 횟수도 2강처럼 기록해요. 넘어가는 일이 잦으면 첫 길에 문제가 있다는 신호예요.

서버가 아예 꺼졌을 때도 확인해요. Ollama를 끄는 대신, 아무것도 떠 있지 않은 주소를 `OLLAMA_HOST`로 이번 한 번만 알려 줘요.

```bash
OLLAMA_HOST=127.0.0.1:11999 uv run fallback.py
```

```
== 큰 모델이 없을 때
  qwen3:14b 실패: ConnectionError
  qwen3:4b-instruct-2507-q4_K_M 실패: ConnectionError
  [정해 둔 문장, 0.0초] 지금 답이 늦어지고 있어요. 잠시 뒤 다시 물어봐 주세요.
== 모델이 0.5초 안에 답하지 못할 때
  qwen3:4b-instruct-2507-q4_K_M 실패: ConnectionError
  [정해 둔 문장, 0.0초] 지금 답이 늦어지고 있어요. 잠시 뒤 다시 물어봐 주세요.
```

- 두 모델이 같은 서버에 있어서 서버가 꺼지면 둘 다 실패해요. 마지막 길을 모델로 두지 않은 까닭이에요. `except`에서 `ConnectionError`를 빼면 여기서 프로그램이 멈춰요.

LangChain에서는 모델에 `with_fallbacks()`를 붙여요. [src/fallback_lc.py](./src/fallback_lc.py)

```python
main = init_chat_model("ollama:qwen3:14b", temperature=0, seed=7)
backup = init_chat_model(f"ollama:{BACKUP_MODEL}", temperature=0, seed=7)
model = main.with_fallbacks([backup])
```

```bash
uv run fallback_lc.py
```

```
qwen3:4b-instruct-2507-q4_K_M → 비가 내리는 날, 따뜻한 커피와 함께 따뜻한 인사로 마음을 감싸드려요. ☕🌧️
```

- 큰 모델이 실패했다는 말은 따로 찍히지 않고, 답을 낸 모델 이름만 `response_metadata`에 남았어요. 어느 쪽이 답했는지 꼭 기록해야 나중에 품질 차이를 찾을 수 있어요.
- `with_fallbacks()`는 에이전트(`create_agent`)나 체인에 넣는 모델에도 그대로 붙여요.
- `fallback.py`와 다른 점이 둘 있어요. 따로 정하지 않으면 오류 종류를 가리지 않고 다음 모델로 넘어가요. 그리고 정해 둔 문장이 없어서, 모든 모델이 실패하면 오류가 그대로 나요. 고객에게 내보낼 때는 `model.invoke()`를 `try`로 감싸고 `except`에서 정해 둔 문장을 돌려줘요.

### 3. 일부에게만 먼저 내보내기

3강에서 v2 프롬프트가 평가를 통과했어요. 그래도 평가셋 10개가 고객의 모든 리뷰를 대신하지는 못해요. [src/canary.py](./src/canary.py)는 고객 번호로 판을 정해요.

```python
def pick_version(customer_id: str) -> str:
    # 같은 고객은 늘 같은 판을 받아요. hash()는 실행마다 달라서 crc32를 써요.
    bucket = zlib.crc32(customer_id.encode()) % 100
    if bucket < load_percent():
        return CANARY_PROMPT
    return STABLE_PROMPT
```

- `zlib.crc32()`는 같은 글자에 늘 같은 숫자를 줘요. `% 100`으로 0~99 중 한 칸에 고객을 넣고, 그 칸이 비율보다 작으면 새 판을 줘요.
- 무작위로 고르면 같은 고객이 요청마다 다른 판을 받아 답이 오락가락해요. 고객을 판에 묶어야 비교도 깔끔해요.
- 기록 한 줄마다 `prompt`와 `model`을 남겨요. 판별로 모아 셈할 수 있어요.

새 판을 받는 고객 비율은 `config.py`가 아니라 [src/canary.json](./src/canary.json)에 따로 적고, 요청마다 다시 읽어요. 실제로는 5~10에서 시작해요.

```json
{"percent": 50}
```

```python
def load_percent() -> int:
    # 요청마다 다시 읽어요. 프로그램을 켜 둔 채 숫자를 바꿔도 다음 요청부터 따라가요.
    try:
        return int(json.loads(PERCENT_FILE.read_text(encoding="utf-8"))["percent"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0  # 파일이 없거나 깨지면 모두 지금 판을 받아요
```

- `config.py`에 적은 값은 프로그램이 켜질 때 한 번만 읽혀요. 켜 둔 서버는 `config.py`를 고쳐도 옛 숫자를 계속 써요. 급할 때 바꿀 값은 이렇게 따로 둬요.
- 급하게 고치다 따옴표 하나를 빠뜨려도 0으로 쳐요. 고객은 모두 지금 판을 받아요.

```bash
uv run canary.py
```

```
{"customer": "C-001", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-002", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-003", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-004", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-005", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-006", "prompt": "v2", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-007", "prompt": "v2", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-008", "prompt": "v2", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-009", "prompt": "v2", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-010", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}

v1: 고객 6명, 맞힘 6
v2: 고객 4명, 맞힘 4
```

고객이 10명뿐이라 수업에서는 50%로 나눴어요. 6명이 v1, 4명이 v2를 받았고 모두 맞혔어요. M1 Max에서는 v1을 받은 C-003이 틀려 6명 중 5명이었어요(2026-12-23). 이제 문제가 생겼다고 가정하고 되돌려요. `canary.json`의 50을 0으로 바꾸고 `uv run canary.py`를 다시 쳐요.

```
{"customer": "C-001", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-002", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-003", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-004", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-005", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-006", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-007", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
{"customer": "C-008", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": false}
{"customer": "C-009", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": false}
{"customer": "C-010", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}

v1: 고객 10명, 맞힘 8
v2: 고객 0명, 맞힘 0
```

- 숫자 하나로 모든 고객이 v1으로 돌아왔어요.
- 같은 고객 C-008, C-009가 v2에서는 맞고 v1에서는 틀렸어요. 둘 다 칭찬과 불만이 섞인 리뷰예요. 3강 평가에서 본 차이가 실제 고객 요청에서도 나온 거예요. M1 Max에서는 C-003까지 셋이 틀려 `v1: 고객 10명, 맞힘 7`이었어요. C-003의 리뷰도 칭찬과 불만이 섞여 있어요.
- 여기서는 정답이 있는 평가셋이라 `correct`를 셀 수 있어요. 실제 고객 요청에는 정답이 없어서 오류율, 2강의 검사에서 나온 문제 수, 고객 신고, 사람이 고친 횟수를 판별로 비교해요.

`canary.py`는 열 명을 보내고 끝나지만, 서버는 계속 켜져 있어요. 켜 둔 채로도 되돌아오는지 봐요. [src/watch_canary.py](./src/watch_canary.py)는 서버처럼 켜 두고 2초마다 고객 열 명의 판을 다시 골라요. 모델은 부르지 않아요. `canary.json`을 50으로 돌려놓고 켜요.

```bash
uv run watch_canary.py
```

창은 그대로 두고, 에디터에서 `canary.json`의 50을 0으로 바꿔 저장해요. 다 봤으면 `Ctrl+C`로 꺼요.

```
비율 50%, v2를 받는 고객 4명
비율 50%, v2를 받는 고객 4명
비율 0%, v2를 받는 고객 0명
비율 0%, v2를 받는 고객 0명
```

- 프로그램을 다시 켜지 않았는데 저장한 다음 줄부터 0명이에요. 코드를 고치거나 다시 배포하지 않아도 돼요.
- 서버가 여러 대면 파일도 서버마다 따로 있어요. 그때는 모든 서버가 함께 읽는 DB나 설정 서비스에 이 숫자를 두고, `load_percent()`만 거기서 읽게 바꿔요.

### 4. 내 서비스에 붙여 보기

이 과목의 과제예요. 앞 과목에서 만든 RAG나 에이전트 하나를 골라, 고객에게 내보내기 전에 아래 일곱 줄을 채워 봐요. 비어 있는 줄은 오른쪽 강의로 돌아가서 붙여요.

| 확인할 것 | 강의 |
| --- | :---: |
| 호출마다 토큰 수와 시간을 남겨요 | 1강 |
| 한 달 예산을 어림하고 사용 한도를 걸었어요 | 1강 |
| 요청마다 기록 한 줄과 추적 번호가 있어요 | 2강 |
| 기록에 고객 글과 키가 없어요 | 2강, 4강 |
| 프롬프트를 바꾸면 평가가 저절로 돌아요 | 3강 |
| 고객 번호와 권한은 서버가 정해요 | 4강 |
| 판이 고정돼 있고, 켜 둔 채 되돌릴 숫자가 있어요 | 5강 |

## 명령어 요약

| 코드·명령 | 하는 일 |
| --- | --- |
| `ollama list` | 설치된 모델과 ID |
| `ollama.list().models`, `model.digest[:12]` | 파이썬에서 ID 읽기 |
| `ollama.Client(timeout=초)` | 그 시간까지만 기다려요 |
| `except (ollama.ResponseError, httpx.TransportError, ConnectionError)` | 없는 모델, 시간 초과와 끊긴 연결, 꺼진 서버를 받아요 |
| `model.with_fallbacks([다른 모델])` | LangChain 대비책 |
| `response.response_metadata["model"]` | 실제로 답한 모델 |
| `zlib.crc32(글자.encode()) % 100` | 고객을 0~99 칸에 고르게 나눠요 |
| `load_percent()` | `canary.json`의 비율을 요청마다 다시 읽어요 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `멈춤: 이름은 같은데 모델 파일이 달라요.` | `MODEL_ID`가 내 컴퓨터 값이 아니에요 | `ollama list`의 ID를 적어요. 새로 받은 모델이면 3강 평가부터 돌려요 |
| 대비책이 아니라 프로그램이 멈춰요 | `except`에 그 오류 종류가 없어요 | 오류 이름을 확인해 넣어요. `except Exception`처럼 다 받으면 코드 실수도 숨어요 |
| 시간 초과인데 첫 요청만 늘 걸려요 | 모델을 메모리에 올리는 시간이에요 | 서비스를 띄울 때 한 번 미리 불러 두거나, 첫 요청만 시간을 넉넉히 줘요 |
| 같은 고객이 요청마다 다른 판을 받아요 | `random`이나 `hash()`로 골랐어요 | `zlib.crc32()`처럼 늘 같은 값을 주는 함수를 써요 |
| 비율을 바꿨는데 켜 둔 서버가 그대로예요 | 비율을 `config.py`처럼 켜질 때 한 번만 읽는 곳에 뒀어요 | `load_percent()`처럼 요청마다 다시 읽어요 |
| 되돌렸는데 일부 고객이 아직 새 판이에요 | 서버 여러 대 중 일부만 설정을 다시 읽었어요 | 설정을 한곳(DB 등)에서 읽고, 모든 서버의 기록에서 `prompt` 값을 확인해요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama --with langchain --with langchain-ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 174-versioning-deploy
```

슬라이드에만 쓰는 출력(`ollama list`, 고객마다 `zlib.crc32` 칸 번호)은 `tools/gen_slides_extra.py`가 `tools/out/174-07.txt`, `174-08.txt`로 받아요. 모델에 묻지는 않아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides versioning-deploy-slides.html
node ../tools/export.js slides versioning-deploy-slides.pdf
```

`blindcheck.py`는 브라우저 없이 글자 겹침을 어림으로 봐요.

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. `gen_responses.py`는 `src`를 임시 폴더에 복사해서 돌리고, 174-02는 `config.py`의 `MODEL_ID`를, 174-06은 `canary.json`의 비율을 바꿔요. 비율을 `config.py`에서 `canary.json`으로 옮긴 것은 2026-12-22이고, 옮긴 뒤에도 174-05와 174-06이 똑같이 나오는 것을 가짜 Ollama 서버로 확인했어요. `watch_canary.py` 출력(174-09)은 손으로 받았어요. 켜 두고 3초 뒤에 50을 0으로 바꿨어요. 2026-12-23에는 M1 Max의 진짜 모델로 모두 다시 돌렸어요. 나눈 고객과 되돌린 결과는 같았고, 켜 둔 `watch_canary.py`도 저장한 뒤 0명으로 바뀌었어요.
- 174-02의 `a80c4f17acd5`는 수업용으로 지은 값이에요. 응답을 받은 컴퓨터의 모델은 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M` GGUF로 만들어서 ID가 `7d17a4cf14ec`예요. 수강생이 Ollama 라이브러리에서 받으면 ID가 다를 수 있어서, 1절 첫 실행에서 바로 "멈춤"이 나올 수 있어요. 그대로 수업 장면으로 써요. Ollama 라이브러리에서 받은 M1 Max의 ID는 `0edcdef34593`이었고, 첫 실행에서 바로 멈췄어요(2026-12-23).
- 응답을 받은 컴퓨터에는 다른 크기의 모델이 없어서, 큰 모델 자리에 받지 않은 `qwen3:14b`를 두고 404로 실패시켰어요. 키 없이 클라우드 모델을 첫 길로 두는 예는 쓰지 않았어요.
- 스트리밍 없이 부르면 답 전체가 끝날 때까지 기다려요. 0.5초 안에 한 문장을 다 쓰지 못해서 실패해요. M1 Max에서도 한 문장에 0.7초쯤 걸려 세 번 모두 실패했어요(2026-12-23). 컴퓨터가 더 빨라 성공한다면 값을 더 줄여 다시 받아요.
- 블루그린 배포, 기능 플래그 서비스, A/B 실험의 통계(표본 크기, 유의성)는 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM 운영 4강 · 가드레일과 보안](../173-guardrails) · [커리큘럼](../README.md) · [다음: AI 에이전트 실무 1강 · 담당자에게 묻고 일 적기 →](../210-work-interview)

<!-- /curriculum:nav -->
