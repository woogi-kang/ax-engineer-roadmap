# LLM API와 프롬프팅 2강 · 파이썬에서 모델 호출하기

> `ollama` 패키지로 모델에 질문을 보내고, 응답에서 답과 토큰 수, 걸린 시간을 꺼내요. 상품 이름만 바꿔 가며 같은 질문을 보내는 프로그램을 만들고, 서버가 꺼졌거나 모델 이름이 틀렸을 때는 안내 문장이 나오게 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/139-llm-first-call/llm-first-call-slides.html) · [PDF 받기](https://axroadmap.com/decks/139-llm-first-call/llm-first-call-slides.pdf) | [LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) | [LLM API와 프롬프팅 3강 · 대화 이어 가기](../140-llm-conversation) |

<!-- /curriculum:top -->

> 출력은 2027년 1월 2일에 CPU 4개짜리 Linux 서버에서 Ollama 0.40.25, `ollama` 패키지 0.6.5, `qwen3:4b-instruct-2507-q4_K_M`으로 받은 결과예요. 답과 걸린 시간은 컴퓨터마다 달라요.

## 학습 목표

- `uv add ollama`로 패키지를 설치하고 `ollama.chat()`으로 질문을 보내요.
- 누가 어떤 말을 했는지 `messages`에 적어 보내요.
- 응답에서 답, 읽은 토큰, 쓴 토큰, 걸린 시간을 꺼내요.
- `options`로 답을 고정하거나 답의 길이를 제한하고, 잘린 답을 `done_reason`으로 찾아요.
- 서버가 꺼졌을 때 나는 오류와 모델 이름이 틀렸을 때 나는 오류를 따로 처리해요.

## 시작하기 전에

| 필요한 것 | 배운 강의 |
| --- | --- |
| `uv init`, `uv add`, `uv run` | [터미널과 Git 10강](../09-python-uv) |
| 딕셔너리를 담은 리스트 | [파이썬 프로그래밍 4강](../15-python-dict) |
| 함수의 매개변수와 기본값 | [파이썬 프로그래밍 8강](../19-python-functions) |
| `try`와 `except`, 타입 힌트 | [FastAPI 1강](../129-python-errors-files) |
| 토큰과 `temperature`, `curl`로 보낸 요청 | [1강](../138-llm-how-it-works) |

Ollama 서버가 켜져 있고 `qwen3:4b-instruct-2507-q4_K_M`을 받아 둔 상태에서 시작해요. 준비하지 않았다면 [로컬 LLM 시작하기 1강](../180-why-local-llm)의 실습 1번과 2번을 먼저 해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 상품 세 개의 소개를 한 번에 받는 `ask.py`, 코드와 모델 사이에서 요청이 오가는 순서, 첫 예제 |
| 2 · 패키지와 서버 준비 | 6~7 | `ollama` 패키지 설치하기, `localhost:11434`에서 서버가 켜졌는지 확인하기 |
| 3 · messages에 질문 담기 | 8~9 | `role`과 `content`로 질문 적기, 다음 강의에서 쓸 `system`과 `assistant` |
| 4 · 응답에서 값 꺼내기 | 10~12 | 응답 전체 출력하기, 토큰 수와 걸린 시간 꺼내기, `response.content`라고 적으면 나는 오류 |
| 5 · options 정하기 | 13~14 | `temperature` 0과 1로 받은 이름 비교, `num_predict`로 답의 길이 제한하기 |
| 6 · 함수와 오류 처리 | 15~18 | `ask()` 함수 만들기, 모델 이름이 틀렸을 때, 서버가 꺼졌을 때, `python3`로 실행했을 때 |
| 7 · 업무에 적용하기 | 19~21 | 1강의 `curl` 요청과 비교하기, 토큰 합계 구하기, 클라우드 API와 다른 점 |
| 정리 | 22~24 | 막힐 때 보는 표, 상황별 코드, 한 장 요약 |

## 핵심 개념

### 상품 소개를 하나씩 붙여 넣던 관리자 (3쪽)

"우리 문구"의 관리자는 상품 목록에 넣을 한 줄 소개를 모델에 물어 가며 쓰고 있어요. 채팅창에서 형광펜의 소개를 받으면 답을 복사해 표에 붙이고, 상품 이름만 바인더로 바꿔 다시 물어요. 상품이 30개면 이 일을 30번 해야 하고, 그러다 하나를 빠뜨리기도 해요. 소개를 20자 안으로 줄이기로 하면 처음부터 다시 물어야 해요.

파이썬 코드에서 모델을 호출하면 상품 이름을 리스트에 적어 두고 반복문으로 물어보면 돼요. `ask.py`를 만들어 한 번 실행하면 상품 세 개의 소개가 차례로 나오고, 질문마다 토큰을 몇 개 썼고 몇 초가 걸렸는지도 함께 나와요.

### 배우는 내용 (4~5쪽)

`ollama`는 파이썬 코드에서 Ollama 서버에 요청을 보내는 패키지예요. `ollama.chat()`에 모델 이름과 질문을 넘기면 답과 토큰 수가 들어 있는 객체를 받아요.

```mermaid
sequenceDiagram
    participant A as ask.py
    participant P as ollama 패키지
    participant S as Ollama 서버<br/>localhost:11434
    A->>P: 모델 이름, messages
    P->>S: POST /api/chat
    S-->>P: 답이 담긴 JSON
    P-->>A: ChatResponse 객체
```

서버와 모델은 1강에서 쓴 것과 같고, `curl` 명령에 직접 적던 JSON만 패키지가 대신 만들어 보내요.

### 필요한 이유 (19~20쪽)

`curl`로도 모델을 호출할 수 있지만, 그 답을 프로그램에서 쓰려면 보낼 JSON 문자열을 직접 만들고 응답으로 온 JSON도 직접 읽어야 해요. 패키지를 쓰면 답을 `response.message.content`로 바로 꺼내요. 상품 이름에 큰따옴표가 들어 있어도 패키지가 JSON 형식에 맞게 바꿔서 보내요.

토큰 수와 걸린 시간도 숫자로 받아서 계산에 쓸 수 있어요. 상품 세 개의 소개를 받는 동안 114토큰을 읽고 47토큰을 썼고, 5.9초가 걸렸어요. 상품이 30개라면 그 열 배인 1분쯤 걸려요.

### messages에 질문 담기 (8~9쪽)

`messages`에는 주고받은 말을 순서대로 담은 리스트를 넘겨요. 말 하나가 딕셔너리 하나이고, `role`에는 누가 한 말인지, `content`에는 내용을 적어요.

```python
messages = [{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}]
```

사람이 한 말의 `role`은 `user`예요. 지금은 말이 하나뿐이지만, 대화가 이어지면 모델이 앞에서 한 답(`assistant`)과 대화 내내 지킬 규칙(`system`)도 이 리스트에 함께 담아 보내요. 두 역할은 [3강](../140-llm-conversation)에서 써요.

### 응답에서 값 꺼내기 (10~12쪽)

| 코드 | 들어 있는 값 | 실습에서 받은 값 |
| --- | --- | --- |
| `response.message.content` | 모델이 쓴 답 | "스프링노트는 학습, 일기, 노트 등…" |
| `response.prompt_eval_count` | 질문에서 읽은 토큰 수 | 23 |
| `response.eval_count` | 답으로 쓴 토큰 수 | 34 |
| `response.total_duration` | 걸린 시간(나노초) | 2456907836(약 2.5초) |
| `response.done_reason` | 답이 끝난 이유 | `stop`(답을 끝까지 썼어요) |

다른 값과 달리 답은 `message` 안에 들어 있어서, `response.content`라고 적으면 `AttributeError`가 나요.

오류 없이 답을 받았어도 내용은 확인해야 해요. 이 모델은 스프링노트를 "클라우드 기반 노트 툴"이라고 소개했어요. 우리가 파는 것은 용수철로 묶은 종이 공책인데, 질문에 그 말을 적지 않았어요. 상품 정보를 질문에 함께 적는 방법은 [4강](../141-prompt-four-parts)에서 배워요.

### options로 답 조절하기 (13~14쪽)

1강에서 `curl`에 적던 `temperature`와 `seed`를 `options` 딕셔너리에 적어요. 새 상품 이름을 세 번씩 물었더니 0에서는 모두 "스마일리우드"였고, 1에서는 "시원한바람"이 두 번, "스프링베리"가 한 번 나왔어요. 값을 올려도 답이 매번 달라지지는 않아요.

`num_predict`는 답으로 쓸 토큰 수를 제한해요. 10으로 정하자 "스프링노트는 개인의 지식"에서 답이 끊겼고, `done_reason`은 `length`였어요. 답이 지나치게 길어지는 것은 막지만 이렇게 잘린 답이 오기도 하니, 답을 쓰기 전에 `done_reason`을 확인해요.

### 함수로 묶고 오류 처리하기 (15~18쪽)

질문을 보내고 답을 꺼내는 코드를 `ask()` 함수로 묶어 두면, 반복문에서는 상품마다 `ask()`만 호출하면 돼요. 오류는 원인마다 할 일이 다르니 `except`도 따로 적어요.

| 상황 | 나는 오류 | 할 일 |
| --- | --- | --- |
| 서버가 꺼져 있어요 | `ConnectionError` | Ollama를 켜고 다시 실행해요 |
| 받지 않은 모델 이름이에요 | `ollama.ResponseError` (상태 코드 404) | `ollama list`에서 이름을 확인해요 |
| `python3 main.py`로 실행했어요 | `ModuleNotFoundError` | `uv run main.py`로 실행해요 |

앞의 두 오류가 나면 `ask()`는 안내 문장을 반환해요. 그래서 첫 상품에서 오류가 나도 프로그램이 멈추지 않고 나머지 상품까지 물어봐요. 세 번째는 `import` 줄에서 나는 오류라서 함수 안에서 처리할 수 없어요.

### 실무에서 쓰는 방식 (20~21쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 답이 올 때까지 계속 기다리기 | `ollama.Client(timeout=30)`처럼 제한 시간을 정해요 | 서버가 응답하지 않을 때 프로그램도 끝나지 않고 계속 기다려요 | `client = ollama.Client(timeout=0.1)`을 만들고 `client.chat(…)`으로 바꿔 어떤 오류가 나는지 보세요 |
| 기본 주소 `localhost:11434` 쓰기 | 서버 주소와 모델 이름을 환경 변수에서 읽어요 | 개발용 서버에서 운영용 서버로 옮길 때마다 코드를 고쳐야 해요 | `OLLAMA_HOST=http://localhost:11999 uv run ask.py`를 실행해 꺼진 서버의 안내가 나오는지 보세요 |
| 키가 필요 없는 로컬 모델 쓰기 | 클라우드 API의 키를 환경 변수로 넘기고 Git에 올리지 않아요 | 키가 공개되면 다른 사람이 쓴 요금까지 우리에게 청구돼요 | `.env`를 만들고 `.gitignore`에 적은 다음, `git status`에 나오지 않는지 확인하세요 |

`ollama` 패키지는 [제한 시간을 따로 정하지 않으면 끝없이 기다리고](https://github.com/ollama/ollama-python/blob/v0.6.5/ollama/_client.py), 주소를 적지 않으면 환경 변수 `OLLAMA_HOST`를 읽어요. 제한 시간을 넘기면 `httpx.ReadTimeout`이 나는데, `ask()`에 적은 두 `except`로는 이 오류를 처리하지 못해요. 시간이 초과된 요청을 다시 보내고 수백 건을 나눠 보내는 코드는 [7강](../232-llm-call-failures)에서 만들어요. `.env`에서 값을 읽는 코드는 [FastAPI 11강](../189-fastapi-structure)에서 배웠어요.

### 장단점 (19쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 터미널에서 `curl` | 따로 설치하지 않아도 되고, 주고받은 JSON을 그대로 볼 수 있어요 | 상품마다 반복하는 코드와 오류를 처리하는 코드를 직접 만들어야 해요 |
| `ollama` 패키지 | 응답에서 값을 이름으로 꺼내고, 오류를 `except`로 처리해요 | Ollama 서버에만 요청해요. 다른 회사의 API로 옮기려면 코드를 고쳐야 해요 |
| `openai` 패키지와 `/v1` 주소 | 주소와 모델 이름을 바꿔 [여러 서버에 같은 코드](../183-local-runtimes)를 써요 | 값의 이름이 이 강의와 달라요. 토큰 수는 `usage`에서 꺼내요 |

### 선택 기준 (23쪽)

- 서버가 켜져 있는지, 모델이 질문 하나에 어떻게 답하는지만 볼 때는 `ollama run`이나 `curl`로 충분해요.
- 같은 질문을 여러 상품에 반복하거나 답을 파일과 데이터베이스에 저장하려면 파이썬 코드에서 호출해요.
- 나중에 클라우드 모델로 바꿀 수도 있으면 모델을 호출하는 코드를 `ask()` 같은 함수 하나에 모아 둬요. 그러면 바꿀 때 그 함수만 고치면 돼요.

## 실습

macOS는 터미널, Windows는 Git Bash에서 실행해요.

### 1. 프로젝트 만들기 (6쪽)

```bash
uv init --no-package llm-shop
cd llm-shop
uv add ollama
```

```
Initialized project `llm-shop` at `~/llm-shop`
Using CPython 3.13.18
Creating virtual environment at: .venv
Resolved 13 packages in 104ms
Installed 12 packages in 358ms
 + annotated-types==0.9.0
 + anyio==4.17.0
 + certifi==2026.11.20
 + h11==0.16.0
 + httpcore==1.0.9
 + httpx==0.29.0
 + idna==3.22
 + ollama==0.6.5
 + pydantic==2.14.4
 + pydantic-core==2.50.5
 + typing-extensions==4.16.0
 + typing-inspection==0.4.5
```

이 폴더는 과목이 끝날 때까지 계속 써요.

### 2. 질문 보내기 (5쪽)

`main.py`의 내용을 모두 지우고 아래 코드를 넣어요. [완성 파일](./src/main.py)도 있어요.

```python
import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}],
)

print(response.message.content)
```

```bash
uv run main.py
```

```
스프링노트는 학습, 일기, 노트 등 다양한 내용을 구조화하고 관리할 수 있는 클라우드 기반 노트 툴입니다.
```

종이 공책을 컴퓨터 프로그램처럼 소개했어요. 질문을 "용수철로 묶은 종이 공책인 스프링노트를 한 문장으로 소개해 주세요."로 바꾸고 답이 어떻게 달라지는지 확인해 보세요. 확인했으면 원래 질문으로 되돌려요.

### 3. 토큰 수와 시간 꺼내고 답의 길이 제한하기 (10~11, 14쪽)

`main.py`의 마지막 줄을 `print(response)`로 바꿔 실행하면 응답에 들어 있는 값이 한 줄로 길게 나와요. 어떤 값이 있는지 봤으면, 마지막 줄을 아래 두 줄로 바꿔 필요한 값만 꺼내요.

```python
print(response.prompt_eval_count, response.eval_count)
print(response.total_duration / 1_000_000_000, "초")
```

```bash
uv run main.py
```

```
23 34
2.456907836 초
```

이번에는 답을 10토큰까지만 쓰게 해요. `messages` 줄 아래에 `options`를 넣고, 마지막 두 줄을 답과 `done_reason`을 출력하는 코드로 바꿔요.

```python
    options={"temperature": 0, "num_predict": 10},
)

print(response.message.content)
print(response.eval_count, response.done_reason)
```

```
스프링노트는 개인의 지식
10 length
```

문장이 끝나기 전에 잘려서 `done_reason`에 `stop`이 아니라 `length`가 나왔어요. 확인했으면 `main.py`를 2번 실습의 코드로 되돌려요.

### 4. 함수로 묶고 오류 처리하기 (15~17쪽)

`main.py` 옆에 `ask.py`를 만들고 아래 코드를 넣어요. 맨 아래 반복문에서 상품 세 개의 소개를 차례로 물어요. [완성 파일](./src/ask.py)도 있어요.

```python
import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def ask(question: str, temperature: float = 0.7) -> str:
    """질문 하나를 보내고 답을 반환해요. 토큰 수와 걸린 시간은 화면에 출력해요."""
    try:
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": question}],
            options={"temperature": temperature},
        )
    except ConnectionError:
        return "Ollama 서버가 꺼져 있어요. 서버를 켜고 다시 실행해 주세요."
    except ollama.ResponseError as error:
        return f"모델이 요청을 받지 못했어요: {error.error}"

    seconds = response.total_duration / 1_000_000_000
    print(f"[읽은 토큰 {response.prompt_eval_count} · 쓴 토큰 {response.eval_count} · {seconds:.1f}초]")
    return response.message.content


if __name__ == "__main__":
    products = ["형광펜", "바인더", "볼펜"]
    for product in products:
        print(product)
        print(ask(f"상품 목록에 쓸 {product} 한 줄 소개를 써 주세요. 20자 안으로요.", temperature=0))
        print()
```

```bash
uv run ask.py
```

```
형광펜
[읽은 토큰 38 · 쓴 토큰 14 · 1.9초]
형광펜으로도 편리한 일상!

바인더
[읽은 토큰 38 · 쓴 토큰 18 · 2.1초]
신뢰성 높은 바인더, 정리 완성!

볼펜
[읽은 토큰 38 · 쓴 토큰 15 · 1.9초]
편안한 글쓰기, 일상의 작은 도움!
```

세 답이 모두 20자 안인지 세어 보세요. 그다음 `MODEL`을 없는 이름인 `"qwen9:4b"`로 바꿔 실행해요.

```
형광펜
모델이 요청을 받지 못했어요: model 'qwen9:4b' not found

바인더
모델이 요청을 받지 못했어요: model 'qwen9:4b' not found

볼펜
모델이 요청을 받지 못했어요: model 'qwen9:4b' not found
```

확인했으면 `MODEL`을 원래 이름으로 되돌려요.

### 5. 클라우드 API와 비교하기 (21쪽)

여기서는 코드를 실행하지 않고 다른 점만 읽어 봐요. 회사에서는 Claude나 GPT 같은 클라우드 모델을 API로 쓰는 일이 많아요. 누가 한 말인지와 내용을 나눠 보내는 방식은 비슷하지만, 값의 이름과 반드시 보내야 하는 값은 회사마다 달라요.

| | Ollama | 클라우드 API |
| --- | --- | --- |
| 패키지 | `ollama` | 회사마다 제공하는 공식 SDK |
| 요청을 보내는 곳 | 내 컴퓨터의 `localhost:11434` | 모델 회사의 서버 |
| API 키 | 필요 없어요 | 필요해요. 환경 변수로 넘기고 Git에 올리지 않아요 |
| 비용 | 내 컴퓨터의 전기료 | 읽은 토큰과 쓴 토큰에 따른 요금 |

OpenAI는 새 프로젝트에 Responses API를 권하고, 이 API에서는 `messages` 대신 [`input`에 질문을 넣어요](https://developers.openai.com/api/docs/guides/migrate-to-responses). Claude의 Messages API는 `messages`를 쓰지만, 답의 최대 길이인 `max_tokens`를 함께 보내고 규칙은 [`system`에 따로 적어요](https://platform.claude.com/docs/en/api/messages/create).

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `ollama.chat(model=MODEL, messages=[…])` | 질문을 보내고 응답 객체를 받아요 |
| `response.message.content` | 답을 꺼내요 |
| `response.prompt_eval_count`, `response.eval_count` | 읽은 토큰과 쓴 토큰의 수를 꺼내요 |
| `response.total_duration / 1_000_000_000` | 걸린 시간을 초로 바꿔요 |
| `options={"temperature": 0, "seed": 7}` | 같은 질문에 되도록 같은 답을 받아요 |
| `options={"num_predict": 100}` | 답을 100토큰까지만 쓰게 해요 |
| `ollama.Client(timeout=30)` | 응답이 30초 넘게 없으면 오류가 나게 해요 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ConnectionError: Failed to connect to Ollama. …` | Ollama 서버가 꺼져 있어요 | macOS는 `brew services start ollama`를 실행하고, Windows는 시작 메뉴에서 Ollama를 켜요 |
| `ollama._types.ResponseError: model 'qwen9:4b' not found (status code: 404)` | 받지 않은 모델 이름이에요 | `ollama list`에서 이름을 확인하고 `MODEL`을 고쳐요 |
| `ModuleNotFoundError: No module named 'ollama'` | `uv add ollama`를 하지 않았거나 `python3`로 실행했어요 | `llm-shop` 폴더에서 `uv add ollama`를 한 다음 `uv run main.py`로 실행해요 |
| `AttributeError: 'ChatResponse' object has no attribute 'content'` | `response.content`로 꺼냈어요 | `response.message.content`로 고쳐요 |
| 답이 문장 중간에서 끊겨요 | `num_predict`로 정한 길이에 걸렸어요. `done_reason`이 `length`로 나와요 | 값을 늘리거나, 질문에 더 짧게 써 달라고 적어요 |

## 강사용

<details>
<summary>출력 다시 받기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
uv run --with ollama tools/gen_slides_extra.py
python3 tools/practice.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides llm-first-call-slides.html
node ../tools/export.js slides llm-first-call-slides.pdf
```

- `gen_responses.py`는 README의 출력(`tools/out/139-01`~`139-06`)을, `gen_slides_extra.py`는 슬라이드에서만 쓰는 출력(`139-07`~`139-14`)을 받아요. 뒤의 파일은 이미 있으면 건너뛰니, 다시 받으려면 지우고 실행해요.
- 2027-01-02에 GitHub Actions의 Linux 서버(CPU 4개)에서 `ollama` 패키지 0.6.5와 Ollama 0.40.25 컨테이너로 받았어요. 꺼진 서버의 출력은 서버를 끄는 대신 `OLLAMA_HOST`를 `http://localhost:11999`로 바꿔 받았어요.
- `ollama.Client(timeout=…)`과 `httpx.ReadTimeout`은 패키지 0.6.5의 소스에서 확인했고 실행해 보지는 않았어요. 클라우드 API도 문서만 읽고 호출하지 않았어요.
- 문서는 2027-01-03에 확인했어요. `ollama` 패키지의 [사용법](https://github.com/ollama/ollama-python)과 [소스](https://github.com/ollama/ollama-python/blob/v0.6.5/ollama/_client.py), [OpenAI의 Responses API](https://developers.openai.com/api/docs/guides/migrate-to-responses), [Claude의 Messages API](https://platform.claude.com/docs/en/api/messages/create)예요.
- Mac과 Windows에서는 다시 실행해 보지 못했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 3강 · 대화 이어 가기 →](../140-llm-conversation)

<!-- /curriculum:nav -->
