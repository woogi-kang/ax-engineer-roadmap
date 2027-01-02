# LLM 운영 5강 · 버전과 배포

> 모델과 프롬프트의 버전을 파일에 적고, 평가하지 않은 모델은 배포되지 않게 막아요. 모델이 없거나 답이 늦으면 다음 모델에 요청하고, 모두 실패하면 미리 정해 둔 문장으로 답해요. 새 프롬프트는 일부 고객에게 먼저 쓰고, 문제가 생기면 서버를 켜 둔 채 숫자 하나로 되돌려요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/174-versioning-deploy/versioning-deploy-slides.html) · [PDF 받기](https://axroadmap.com/decks/174-versioning-deploy/versioning-deploy-slides.pdf) | [LLM 운영 4강 · 가드레일과 보안](../173-guardrails) | [AI 에이전트 실무 1강 · 담당자에게 묻고 일 적기](../210-work-interview) |

<!-- /curriculum:top -->

## 학습 목표

- 답을 바꾸는 모델, 프롬프트, 설정 값, 라이브러리의 버전을 어디에 적을지 정해요.
- 설치된 모델의 ID를 확인해서, 평가하지 않은 모델이면 배포를 멈춰요.
- 모델이 실패하거나 정한 시간 안에 답하지 못하면 다음 모델로 넘기고, 모두 실패하면 정해 둔 문장으로 답해요.
- 새 버전을 일부 고객에게 먼저 쓰고, 같은 고객은 항상 같은 버전을 쓰게 해요.
- 버전마다 결과를 비교하고, 서버를 다시 켜지 않고 이전 버전으로 되돌려요.

## 시작하기 전에

- 프롬프트 v1과 v2, 리뷰 평가셋, 종료 코드는 [3강](../172-eval-ci)에서, 요청마다 남기는 로그는 [2강](../171-tracing-logs)에서 만들었어요. `init_chat_model`은 [LangChain과 LangGraph 1강](../158-why-framework)에서 배웠어요.
- Ollama에 `qwen3:4b-instruct-2507-q4_K_M`이 있어야 해요. 버전을 고르는 실습 `watch_canary.py`는 모델을 쓰지 않아요.
- 출력은 따로 적지 않았으면 2027년 1월 2일에 CPU 4개짜리 리눅스 서버에서 Ollama 0.40.25, langchain 1.7.0, langchain-ollama 1.2.0으로 받았어요. 모델 ID와 걸린 시간은 컴퓨터마다 달라요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 바뀐 것 찾기 | 3~5 | 이름은 같은데 ID가 다른 모델, 답을 바꾸는 네 가지, 요청이 지나가는 순서 |
| 2 · 버전 고정하기 | 6~9 | `config.py`와 `canary.json`, `ollama list`의 ID, 배포 전에 실행하는 `check_pins.py` |
| 3 · 대비책 만들기 | 10~13 | 모델을 차례로 시도하는 `ask_with_fallback()`, 모델이 없을 때와 답이 늦을 때의 실행 결과, 모델 없이 보낼 안내 문장, LangChain의 `with_fallbacks()` |
| 4 · 일부에게 먼저 배포하기 | 14~18 | `zlib.crc32`로 고객마다 번호 정하기, 새 버전의 비율을 50과 0으로 정한 결과, 정답이 없을 때 비교할 숫자 |
| 5 · LLM 운영 정리 | 19~20 | 요청 하나로 이어 보는 다섯 강의, 공개하기 전에 확인할 일곱 가지 |
| 정리 | 21~23 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 평가를 통과한 프롬프트가 놓친 불만 (3, 14쪽)

"우리 문구"는 리뷰를 좋음, 나쁨, 섞임으로 나누고, 상담원은 나쁨부터 읽고 답해요. 새 프롬프트 v2는 3강의 평가에서 리뷰 10개 가운데 9개를 맞혀 통과했고, 모든 고객의 리뷰에 한꺼번에 적용됐어요. 며칠 뒤 상담원이 배송이 늦다는 불만을 놓쳤다는 것을 알았어요. v1이 나쁨으로 맞히던 "주문하고 일주일을 기다렸어요."를 v2가 섞임으로 분류하고 있었어요.

되돌리는 일도 오래 걸렸어요. 프롬프트 버전이 코드에 적혀 있어서, v1로 돌아가려면 코드를 고치고 다시 배포해야 했어요. 게다가 새로 늘린 서버에는 이름만 같고 내용은 다른 모델 파일이 설치되어 있어서, 프롬프트와 모델 가운데 무엇 때문에 답이 달라졌는지도 바로 가려내지 못했어요.

### 배우는 내용 (5쪽)

평가한 버전만 배포하고, 새 버전은 일부 고객에게 먼저 쓰고, 모델이 답하지 못할 때 대신 보낼 답을 준비해요. 파란색으로 표시한 두 곳이 이번에 만들 중심 코드예요.

```mermaid
flowchart TB
    K["check_pins.py<br/>배포 전에 확인"] -->|"모델 ID가 다름"| X["배포 중단"]
    K -->|"모델 ID가 같음"| V["고객마다<br/>버전 고르기"]:::hot
    V --> M["모델 호출"]
    M -->|"답"| L["버전과 모델을<br/>로그에 기록"]
    M -->|"실패, 시간 초과"| F["다음 모델이나<br/>안내 문장"]:::hot
    F --> L
```

새 버전을 일부에게만 먼저 쓰고 결과를 확인한 다음 넓히는 방법을 카나리 배포라고 해요. 광산에서 위험한 공기를 먼저 알아채려고 카나리라는 새를 데려간 데서 나온 이름이에요.

### 필요한 이유 (14~17쪽)

새 프롬프트에 문제가 있으면, 어떻게 배포했는지에 따라 문제를 겪는 고객의 수와 되돌리는 방법이 달라져요.

| 비교할 것 | 모든 고객에게 한꺼번에 적용 | 10%에게 먼저 적용 |
| --- | --- | --- |
| 문제를 겪는 고객 | 모든 고객 | 열 명 가운데 한 명쯤 |
| 비교할 기록 | 배포하기 전의 기록이라 요일이나 행사의 영향이 섞여요 | 같은 시간에 이전 버전을 쓴 고객의 기록이 있어요 |
| 되돌리는 방법 | 코드를 고치고 다시 배포해요 | 비율을 0으로 바꾸면 다음 요청부터 적용돼요 |

### 버전 적어 두기 (3~9쪽)

코드를 고치지 않아도 모델의 답은 달라질 수 있어요. 답을 바꾸는 것은 네 가지이고, 각각 버전을 적을 곳과 로그에 남길 값을 정해 둬요.

| 답을 바꾸는 것 | 버전을 적는 곳 | 로그에 남길 값 |
| --- | --- | --- |
| 모델 파일 | `config.py`의 모델 이름과 ID | `model` |
| 프롬프트 | `prompts/` 폴더의 파일 이름 | `prompt` |
| 설정 값 | 코드의 `options` | `temperature` |
| 라이브러리 | `uv.lock` | 배포한 커밋 |

`ollama list`의 ID는 파일 내용으로 만든 값이에요. 이름이 같은 `qwen3:4b-instruct-2507-q4_K_M`도 받은 곳에 따라 ID가 `7d17a4cf14ec`인 파일과 `0edcdef34593`인 파일이 있었어요. 그래서 배포하기 전에 `check_pins.py`로 ID를 비교하고, 다르면 종료 코드 1로 끝내요. 새 모델은 3강의 평가를 통과한 다음 `MODEL_ID`에 적어요. ID부터 바꾸면 평가하지 않은 모델이 확인을 통과해요.

### 모델이 답하지 못할 때 (10~13쪽)

첫 번째 모델이 실패했을 때 쓸 다음 방법을 대비책(fallback)이라고 해요. 모델 이름과 기다릴 시간을 차례로 적고, 마지막에는 모델이 필요 없는 안내 문장을 둬요. 모델을 여러 개 적어도 같은 서버에 있으면 함께 멈추기 때문이에요. 실습에서 Ollama가 꺼진 것처럼 실행했을 때도 두 모델이 모두 실패해서, 안내 문장이 없었다면 고객에게 보낼 답이 없었을 거예요.

모델을 차례로 시도하니 기다리는 시간도 더해져요. 첫 번째 모델을 60초, 두 번째 모델을 60초 기다리면 고객은 길게는 2분 뒤에 안내 문장을 봐요. 고객이 기다릴 수 있는 시간을 먼저 정하고 모델마다 나눠요. 잠깐 기다렸다가 같은 모델로 다시 보내는 방법은 [LLM API와 프롬프팅 7강](../232-llm-call-failures)에서 다뤘어요.

### 고객을 나누고 숫자 하나로 되돌리기 (14~17쪽)

고객 ID를 `zlib.crc32()`에 넣으면 항상 같은 숫자가 나와요. 이 숫자를 100으로 나눈 나머지를 고객의 번호로 쓰고, 번호가 비율보다 작으면 새 버전을 줘요. 요청마다 무작위로 고르면 같은 고객의 비슷한 리뷰가 서로 다르게 분류되기도 해요.

비율은 `canary.json`에 적고 요청마다 다시 읽어요. 고객 열 명의 리뷰를 비율 50과 0으로 분류한 결과예요.

| 비율 | v1을 쓴 고객 | v2를 쓴 고객 | 리뷰를 잘못 분류한 고객 |
| ---: | --- | --- | --- |
| 50 | 6명 가운데 5명의 리뷰를 맞힘 | 4명의 리뷰를 모두 맞힘 | C-003 |
| 0 | 10명 가운데 8명의 리뷰를 맞힘 | 없음 | C-003, C-008 |

C-008의 "색은 예쁜데 잉크가 너무 번져요."는 v2가 섞임으로 맞혔는데, v1로 되돌리자 틀렸어요. 되돌리면 새 버전에서 좋아진 점도 함께 사라지니, 그다음에는 문제가 된 리뷰를 평가셋에 추가하고 프롬프트를 고쳐 다시 시도해요.

### 정답이 없는 요청 비교하기 (18쪽)

실제 고객의 리뷰에는 정답이 없어서 맞힌 수를 셀 수 없어요. 오류율, 2강의 `problems`에 남은 문제, 답이 틀렸다는 고객의 신고, 상담원이 분류를 고친 횟수, 토큰과 응답 시간을 버전마다 비교해요. 비율을 늘릴 기준과 되돌릴 기준은 배포하기 전에 정해요.

### 실무에서 쓰는 방식

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| `check_pins.py`를 직접 실행 | 배포 과정의 첫 단계에 넣고, 실패하면 배포를 멈춰요 | 확인을 잊은 서버 한 대만 다른 답을 해요 | `uv run check_pins.py && uv run canary.py`를 실행해서, ID가 다를 때도 `canary.py`가 실행되는지 보기 |
| 실패를 화면에만 출력하는 `fallback.py` | 답한 모델을 로그에 남기고, 대비책으로 넘어간 비율이 늘면 알림을 보내요 | 며칠째 대비책으로 둔 모델이 답하고 있어도 아무도 몰라요 | `fallback.py`에서 답한 모델과 걸린 시간을 JSON 한 줄로 출력하기 |
| 고객 10명의 결과를 눈으로 비교 | 비교할 숫자와 기간, 되돌릴 기준을 미리 정하고 버전마다 따로 계산해요 | 전체 평균에 가려 새 버전의 오류를 놓쳐요 | 고객의 5%가 쓰는 새 버전만 오류율이 20%라면 전체 오류율은 얼마나 늘어나는지 계산하기 |
| 서버마다 따로 있는 `canary.json` | 모든 서버가 함께 읽는 DB나 설정 서비스에 비율을 두고, 바꾼 사람과 시각을 남겨요 | 서버 한 대에서 비율을 바꾸지 않으면 일부 고객은 새 버전을 계속 써요 | 아래 "변형: 서버가 세 대일 때" 해 보기 |

- 모델과 프롬프트는 함께 바꾸지 않고 하나씩 배포해요. Google의 [카나리 배포 안내](https://sre.google/workbook/canarying-releases/)에서도 여러 카나리를 겹치면 어느 변경 때문에 결과가 달라졌는지 알기 어려우니 한 번에 하나만 하라고 권해요.
- 클라우드 모델은 파일 ID 대신 모델 이름으로 버전을 정해요. Anthropic의 모델은 Claude 4.6부터 [이름 하나가 버전 하나](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions)를 가리켜요. 4.5의 짧은 별명은 날짜가 붙은 버전 가운데 가장 최근 것으로 연결되니, 버전을 고정하려면 날짜가 붙은 이름을 적어요. 모델마다 종료되는 날짜가 있으니 다음 모델을 평가할 일정도 잡아요.
- 되돌릴 때 쓸 이전 프롬프트 파일과 모델은, 모든 고객이 새 버전을 쓰고 문제가 없다고 확인할 때까지 지우지 않아요.
- 서버를 두 벌 두고 한 번에 바꾸는 블루그린 배포, 기능을 켜고 끄는 기능 플래그 서비스, 두 버전의 차이가 우연인지 따지는 통계는 다루지 않아요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 모든 고객에게 한꺼번에 배포하기 | 따로 만들 코드가 없고, 모두 같은 버전을 써요 | 문제가 생기면 모든 고객이 겪어요 |
| 카나리 배포 | 적은 고객만 겪고, 두 버전을 같은 시간에 비교해요 | 한동안 버전 두 개를 관리하고, 고객이 적으면 차이를 알기 어려워요 |
| 대비책 두기 | 모델이 멈춰도 고객에게 답해요 | 대신 답하는 모델도 평가해야 하고, 기다리는 시간이 길어질 수 있어요 |

### 선택 기준

- 프롬프트나 모델을 바꿀 서비스라면 버전을 적고 배포 전에 확인하는 일부터 시작해요. 코드가 짧아서 혼자 만드는 서비스에도 부담이 없어요.
- 고객이 화면 앞에서 기다리면 대비책과 안내 문장을 만들어요. 밤에 실행하는 리뷰 분류라면 대비책 없이 나중에 다시 실행해도 돼요.
- 답이 틀리면 고객에게 바로 피해가 가고 하루 요청이 수백 건을 넘으면 카나리 배포를 써요. 직원 몇 명만 쓰는 도구라면 먼저 써 볼 사람을 정해 확인받는 것으로 충분해요.

### 더 깊이 보기

[AX 서비스 운영](https://axroadmap.com/ax/operations/) 글에서는 새 버전의 비율을 늘리는 기준과, 오류가 늘면 자동으로 멈추는 방법을 다뤄요.

## 실습

강의 폴더의 [src](./src)를 복사해서 써요. 사이트에서 zip으로 받았다면 압축을 푼 폴더에서 실행해요. `prompts/`의 v1과 v2, `data/reviews.json`은 3강과 같아요.

```bash
cp -r src ~/llm-deploy
cd ~/llm-deploy
uv init --bare
uv add ollama langchain langchain-ollama
```

### 1. 모델 파일 확인하기 (6~9쪽)

[config.py](./src/config.py)에는 서비스가 쓰는 버전이 있어요. `MODEL_ID`는 평가에 쓴 모델 파일의 ID예요.

```python
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
MODEL_ID = "7d17a4cf14ec"  # 평가한 모델 파일의 ID
BACKUP_MODEL = MODEL  # 큰 모델이 실패하면 쓸 모델

STABLE_PROMPT = "v1"  # 지금 쓰는 버전
CANARY_PROMPT = "v2"  # 일부 고객에게 먼저 쓸 새 버전
```

[check_pins.py](./src/check_pins.py)는 `ollama.list()`로 설치된 모델을 확인해요. `digest`의 앞 12글자가 `ollama list`에 나오는 ID예요.

```bash
ollama list
uv run check_pins.py
echo $?
```

```
설정: qwen3:4b-instruct-2507-q4_K_M 7d17a4cf14ec
설치: qwen3:4b-instruct-2507-q4_K_M 0edcdef34593
멈춤: 이름은 같은데 모델 파일이 달라요. 평가를 다시 돌린 뒤 MODEL_ID를 바꿔요.
$ echo $?
1
```

이름은 같은데 ID가 달라서 종료 코드 1로 끝났어요. 배포 스크립트는 이 번호를 보고 멈춰요. Ollama 라이브러리에서 모델을 받았다면 여러분의 화면도 이렇게 나와요.

3강의 `run_eval.py`를 내 컴퓨터에서 실행해 v1과 v2의 점수를 확인해요. 점수가 기준인 80% 이상이면 `MODEL_ID`를 내 `ollama list`의 ID로 바꾸고 `check_pins.py`를 다시 실행해요. 위의 서버에서는 `0edcdef34593`으로 바꿨어요.

```
설정: qwen3:4b-instruct-2507-q4_K_M 0edcdef34593
설치: qwen3:4b-instruct-2507-q4_K_M 0edcdef34593
확인: 평가했던 그 모델 파일이에요.
$ echo $?
0
```

두 줄의 ID가 같아져서 종료 코드 0으로 끝났고, 배포 스크립트도 다음 단계로 넘어가요.

### 2. 다음 모델과 안내 문장으로 넘기기 (10~13쪽)

[fallback.py](./src/fallback.py)는 모델과 기다릴 시간의 목록을 차례로 시도해요.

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

| 오류 | 나는 때 |
| --- | --- |
| `ollama.ResponseError` | 서버가 오류로 답했을 때. 없는 모델이면 404예요 |
| `httpx.TransportError` | 시간을 넘겼거나, 답을 받는 도중에 연결이 끊겼을 때 |
| `ConnectionError` | 서버가 꺼져 있어서 연결하지 못했을 때 |

`except`에는 이 세 가지만 적어요. 그래야 코드를 잘못 써서 난 오류가 모델 장애처럼 넘어가지 않아요.

```bash
uv run fallback.py
```

```
== 큰 모델이 없을 때
  qwen3:14b 실패: ResponseError
  [qwen3:4b-instruct-2507-q4_K_M, 8.0초] 비가 오는 날, 따뜻한 마음을 담아 보내드리는 인사말입니다: "비가 오는 날에도 따뜻한 마음으로 찾아주셔서 감사합니다. 오늘도 건강하고 행복한 하루 되세요!"
== 모델이 0.5초 안에 답하지 못할 때
  qwen3:4b-instruct-2507-q4_K_M 실패: ReadTimeout
  [정해 둔 문장, 0.5초] 지금 답이 늦어지고 있어요. 잠시 뒤 다시 물어봐 주세요.
```

내려받지 않은 `qwen3:14b`는 바로 실패했고, 다음에 적은 모델이 8.0초 만에 답했어요. 같은 서버에서도 걸린 시간은 실행할 때마다 달라서 3.8초에 끝나기도 했어요. 아래쪽에서는 0.5초 안에 답이 완성되지 않아 안내 문장이 나왔어요. 컴퓨터가 빨라서 답이 나오면 `0.5`를 더 줄여 보세요.

Ollama 서버가 꺼졌을 때는 어떻게 답하는지도 확인해요. 서버를 끄는 대신, 아무 프로그램도 쓰지 않는 주소를 이번 실행에만 지정해요.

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

서버에 연결하지 못하니 모델을 둘 적어도 모두 실패했고, 두 경우 모두 안내 문장으로 답했어요.

LangChain에서는 `with_fallbacks()`로 모델에 다음 모델을 연결해요. [fallback_lc.py](./src/fallback_lc.py)를 `uv run fallback_lc.py`로 실행해요.

```python
main = init_chat_model("ollama:qwen3:14b", temperature=0, seed=7)
backup = init_chat_model(f"ollama:{BACKUP_MODEL}", temperature=0, seed=7)
model = main.with_fallbacks([backup])
```

```
qwen3:4b-instruct-2507-q4_K_M → 비가 오는 날, 따뜻한 마음을 담아 보낼게요. "오늘도 건강하고 행복한 하루 되세요, 비 오는 날에도 따뜻한 마음으로 지나가 주세요!"
```

첫 번째 모델이 실패했다는 기록은 나오지 않으니, 어느 모델이 답했는지 `response.response_metadata["model"]`에서 확인해 로그에 남겨요. 따로 정하지 않으면 어떤 오류가 나더라도 다음 모델로 넘어가고, 모두 실패하면 예외가 나요. 그래서 `model.invoke()`를 `try`로 감싸고 `except`에서 안내 문장을 반환해요.

### 3. 일부 고객에게 먼저 쓰기 (14~17쪽)

[canary.py](./src/canary.py)는 고객 ID로 버전을 정해요. 비율은 [canary.json](./src/canary.json)에 `{"percent": 50}`으로 적혀 있어요.

```python
def load_percent() -> int:
    # 요청마다 다시 읽어요. 프로그램을 켜 둔 채 숫자를 바꿔도 다음 요청부터 적용돼요.
    try:
        return int(json.loads(PERCENT_FILE.read_text(encoding="utf-8"))["percent"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0  # 파일이 없거나 깨지면 모두 지금 버전을 써요


def pick_version(customer_id: str) -> str:
    # 같은 고객은 항상 같은 버전을 써요. hash()는 실행할 때마다 달라서 crc32를 써요.
    bucket = zlib.crc32(customer_id.encode()) % 100
    if bucket < load_percent():
        return CANARY_PROMPT
    return STABLE_PROMPT
```

`config.py`의 값은 프로그램을 켤 때 한 번만 읽어요. 그래서 급하게 바꿀 비율은 `canary.json`에 따로 두고 요청마다 읽어요. `uv run canary.py`를 실행하면 고객 열 명의 리뷰를 분류하고 한 줄씩 기록해요. 여기에는 두 버전의 줄을 하나씩만 옮겼어요.

```
{"customer": "C-003", "prompt": "v1", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": false}
{"customer": "C-008", "prompt": "v2", "model": "qwen3:4b-instruct-2507-q4_K_M", "correct": true}
…
v1: 고객 6명, 맞힘 5
v2: 고객 4명, 맞힘 4
```

고객 열 명의 결과만 보고 어느 버전이 나은지 정하기는 일러요. 이제 v2에 문제가 생겼다고 가정하고 `canary.json`의 50을 0으로 바꿔서 다시 실행해요. 마지막 두 줄이 아래처럼 나오고, C-003과 C-008의 `correct`가 `false`예요.

```
v1: 고객 10명, 맞힘 8
v2: 고객 0명, 맞힘 0
```

프로그램을 켜 둔 채로도 되돌릴 수 있는지 확인해요. `canary.json`을 50으로 돌려놓고, 2초마다 고객 열 명의 버전을 다시 고르는 [watch_canary.py](./src/watch_canary.py)를 켜요. 터미널은 그대로 두고 에디터에서 50을 0으로 바꿔 저장해요.

```bash
uv run watch_canary.py
```

```
비율 50%, v2를 받는 고객 4명
비율 0%, v2를 받는 고객 0명
비율 0%, v2를 받는 고객 0명
```

프로그램을 다시 켜지 않았는데도 저장한 다음 줄부터 0명이 됐어요. 확인했으면 `Ctrl+C`로 꺼요.

### 변형: 서버가 세 대일 때

서버 세 대가 각자 `canary.json`을 읽으면 세 파일을 모두 바꿔야 해요. SQLite에 `percent`, `changed_by`, `changed_at` 컬럼을 가진 테이블을 만들고, `load_percent()`가 가장 최근 행을 읽게 고쳐 보세요. 데이터베이스에 연결하지 못하면 0을 쓸지, 마지막으로 읽은 값을 쓸지도 정하고 이유를 적어 보세요.

### 과제: 내 서비스 점검하기 (20쪽)

앞 과목에서 만든 RAG나 에이전트 하나를 골라 아래 일곱 가지를 확인해요. 이미 되어 있으면 파일 이름을 적고, 비어 있으면 오른쪽의 강의를 보고 추가해요.

| 확인할 것 | 강의 |
| --- | :---: |
| 호출마다 토큰 수와 걸린 시간을 기록해요 | [1강](../170-llm-cost) |
| 한 달 비용을 계산하고 사용 한도를 정했어요 | 1강 |
| 요청마다 로그 한 줄과 추적 번호가 남아요 | [2강](../171-tracing-logs) |
| 로그에 고객의 글과 API 키가 없어요 | 2강, [4강](../173-guardrails) |
| 프롬프트를 바꾼 PR마다 평가가 실행돼요 | [3강](../172-eval-ci) |
| 고객 번호와 권한은 서버가 정해요 | 4강 |
| 버전을 적어 두었고, 배포 없이 되돌릴 수 있어요 | 5강 |

## 명령어 요약

| 코드와 명령 | 하는 일 |
| --- | --- |
| `ollama list` | 설치된 모델의 이름과 ID 보기 |
| `model.digest[:12]` | `ollama.list()`의 결과에서 ID 읽기 |
| `ollama.Client(timeout=초)` | 답을 기다릴 시간 정하기 |
| `model.with_fallbacks([다른 모델])` | LangChain에서 다음 모델 연결하기 |
| `response.response_metadata["model"]` | 실제로 답한 모델 확인하기 |
| `zlib.crc32(글자.encode()) % 100` | 고객마다 늘 같은 번호(0~99) 정하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `멈춤: 이름은 같은데 모델 파일이 달라요.` | `MODEL_ID`와 설치된 모델의 ID가 달라요 | 3강의 평가를 통과한 다음 `ollama list`의 ID를 적어요 |
| 대비책이 있는데 프로그램이 멈춰요 | `except`에 적지 않은 오류가 났어요 | 오류 이름을 확인해서 추가해요. `except Exception`은 코드의 실수까지 숨겨요 |
| 첫 요청만 시간을 넘겨요 | 모델을 메모리에 올리는 시간이에요 | 서비스를 시작할 때 모델을 한 번 미리 호출해요 |
| 같은 고객의 버전이 요청마다 바뀌어요 | `random`이나 `hash()`로 골랐어요 | `zlib.crc32()`처럼 같은 글자에 항상 같은 값을 반환하는 함수를 써요 |
| 비율을 바꿨는데 켜 둔 서버가 그대로예요 | 프로그램을 켤 때 한 번만 읽고 있어요 | `load_percent()`처럼 요청마다 다시 읽어요 |
| 되돌렸는데 일부 고객이 아직 새 버전이에요 | 서버마다 비율을 따로 읽어요 | 비율을 한곳에 두고, 모든 서버의 로그에서 `prompt`를 확인해요 |

## 강사용

<details>
<summary>출력을 다시 받는 방법과 파일 구조</summary>

```bash
uv run --with ollama --with langchain --with langchain-ollama tools/gen_responses.py
uv run tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides versioning-deploy-slides.html
node ../tools/export.js slides versioning-deploy-slides.pdf
```

- `7d17a4cf14ec`는 2026년 12월에 쓴 컴퓨터의 모델로, Docker Hub의 `ai/qwen3:4b-instruct-2507-q4_K_M` 파일로 만들었어요. `0edcdef34593`는 Ollama 라이브러리에서 받은 모델의 ID예요. 2026년 12월 23일의 M1 Max와 2027년 1월 2일의 서버에서 똑같이 나왔어요.
- ID가 같은 출력(`174-02.txt`)은 `gen_responses.py`가 `MODEL_ID`를 설치된 모델의 ID로 바꿔서 받아요. 서버가 꺼졌을 때의 출력은 `OLLAMA_HOST`를 쓰지 않는 포트로 바꿔 따로 받았고 `tools/out`에는 없어요. 3.8초가 걸린 실행도 `fallback.py`를 따로 실행한 결과예요.
- `watch_canary.py`의 출력(`174-09.txt`)은 켜 둔 채 50을 0으로 바꿔 받아요. `gen_slides_extra.py`는 모델을 호출하지 않아요.
- 큰 모델 자리에는 내려받지 않은 `qwen3:14b`를 적어 404 오류를 냈어요. `practice.json`은 직접 고쳐요.
- "주문하고 일주일을 기다렸어요."를 v2가 틀린 것은 [3강의 평가 결과](../172-eval-ci/tools/out)에서 가져왔어요. 이 강의의 비율 50에서는 C-002가 v1을 써서 나오지 않아요. 비율을 100으로 바꾸면 확인할 수 있어요.
- 근거(2027년 1월 3일에 확인): Google SRE 워크북의 [카나리 배포](https://sre.google/workbook/canarying-releases/), Anthropic의 [모델 ID와 버전](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions).

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM 운영 4강 · 가드레일과 보안](../173-guardrails) · [커리큘럼](../README.md) · [다음: AI 에이전트 실무 1강 · 담당자에게 묻고 일 적기 →](../210-work-interview)

<!-- /curriculum:nav -->
