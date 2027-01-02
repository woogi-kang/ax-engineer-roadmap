# LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기

> 1강에서 터미널로 묻던 것을 파이썬 프로그램이 묻게 해요. `ollama` 패키지로 질문을 보내고, 돌아온 답에서 글자와 토큰 수, 걸린 시간을 꺼내요. 서버가 꺼졌을 때 프로그램이 멈추지 않게 예외도 잡아요. 터미널과 Git 10강의 uv, FastAPI 1강의 예외 처리와 타입 힌트를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/139-llm-first-call/llm-first-call-slides.html) · [PDF 받기](https://axroadmap.com/decks/139-llm-first-call/llm-first-call-slides.pdf) | [LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) | [LLM API와 프롬프팅 3강 · 대화 이어 가기](../140-llm-conversation) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- `uv add ollama`로 패키지를 넣고 `ollama.chat()`으로 질문 하나를 보내요.
- `messages`가 역할(`role`)과 내용(`content`)을 담은 딕셔너리의 리스트라는 것을 설명해요.
- 응답에서 `message.content`, `prompt_eval_count`, `eval_count`, `total_duration`을 꺼내요.
- `options={"temperature": 0}`처럼 고르기 방식을 코드에서 정해요.
- 서버가 꺼졌을 때(`ConnectionError`)와 모델 이름이 틀렸을 때(`ollama.ResponseError`)를 잡아 안내 문장을 돌려줘요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `uv init --no-package`, `uv add`, `uv run 파일` | 터미널과 Git 10강 |
| 딕셔너리, 딕셔너리 리스트 | 파이썬 프로그래밍 4강 |
| 함수와 기본값 | 파이썬 프로그래밍 8~9강 |
| `try`/`except`, 타입 힌트 | FastAPI 1강 |
| Ollama 설치, `qwen3:4b-instruct-2507-q4_K_M` 받기 | 로컬 LLM 시작하기 1강 |
| 토큰과 `temperature` | 1강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 메뉴 세 개 소개를 한 번에 받는 `ask.py`, 큰 그림, 열 줄짜리 첫 예제 |
| 2 · 준비 | 6~7 | `uv add ollama`, 서버 주소 `localhost:11434` |
| 3 · messages | 8~9 | 역할과 내용을 담은 딕셔너리 리스트, 3강에서 더할 `assistant`와 `system` |
| 4 · 응답 꺼내기 | 10~12 | `print(response)`, 토큰 수와 나노초, `response.content`의 `AttributeError` |
| 5 · options | 13~14 | `temperature` 0과 1, `num_predict`와 `done_reason` |
| 6 · 함수와 오류 | 15~18 | `ask()`, 없는 모델, 서버 꺼짐, `python3`로 실행 |
| 7 · 실제 상황 | 19~21 | 1강 curl과 칸 맞추기, 토큰 영수증, 클라우드 API(참고) |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant A as ask.py
    participant P as ollama 패키지
    participant S as Ollama 서버 (localhost:11434)<br/>qwen3:4b-instruct-2507-q4_K_M
    A->>P: messages (딕셔너리 리스트)
    P->>S: HTTP
    S-->>P: 답
    P-->>A: ChatResponse (답, 토큰 수, 시간)
```

- 1강의 `curl`과 같은 서버에 같은 내용을 보내요. 사람이 치던 요청을 프로그램이 만들 뿐이에요.
- `messages`의 한 칸은 `{"role": "user", "content": "질문"}`이에요. `role`은 누가 한 말인지예요. 3강에서 `assistant`(모델이 한 말)와 `system`(규칙)을 더해요.
- 답은 `response.message.content`에 있어요. `response.prompt_eval_count`는 읽은 토큰, `response.eval_count`는 쓴 토큰, `response.total_duration`은 걸린 시간(나노초, 10억분의 1초)이에요.
- 이 과목의 `qwen3:4b-instruct-2507-q4_K_M`은 생각하는 글 없이 바로 답만 쓰는 판(instruct)이에요. 같은 Qwen3에도 답하기 전에 생각 글을 길게 쓰는 판이 있어서, 이름까지 정확히 받아요.

## 실습

### 1. 프로젝트 만들기

```bash
uv init --no-package llm-cafe
cd llm-cafe
uv add ollama
```

```
Initialized project `llm-cafe` at `~/llm-cafe`
Using CPython 3.13.18 interpreter at: /usr/bin/python3.13
Creating virtual environment at: .venv
Resolved 13 packages in 100ms
Downloading pydantic-core (2.2MiB)
 Downloaded pydantic-core
Prepared 1 package in 236ms
Installed 12 packages in 3ms
 + annotated-types==0.8.0
 + anyio==4.16.0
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

### 2. 첫 호출

`main.py`를 [src/main.py](./src/main.py)처럼 고쳐요.

```python
import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"

response = ollama.chat(
    model=MODEL,
    messages=[{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}],
)

print(response.message.content)
```

```bash
uv run main.py
```

```
라떼는 우유와 풍미를 지닌 커피를 담은, 따뜻하고 달콤하면서도 부드러운 맛을 즐길 수 있는 인기 있는 음료입니다.
```

### 3. 응답에 든 것 보기

`main.py`의 마지막 줄을 `print(response)`로 바꿔 통째로 찍어 보면 답 말고도 많은 값이 들어 있어요. 필요한 값은 이름으로 꺼내요. 마지막 줄을 아래 두 줄로 바꾸고 다시 `uv run main.py`를 쳐요.

```python
print(response.prompt_eval_count, response.eval_count)
print(response.total_duration / 1_000_000_000, "초")
```

```
20 44
4.497061318 초
```

### 4. 함수로 묶고 오류 잡기

`main.py` 옆에 `ask.py`를 새로 만들고 아래 코드를 넣어요. `ask()`는 질문 하나를 받아 답 글자만 돌려주는 함수예요. 서버가 꺼졌거나 모델 이름이 틀려도 프로그램이 멈추지 않고 안내 문장을 돌려줘요. 맨 아래 반복문은 메뉴 세 개로 `ask()`를 불러요. 완성 코드는 [src/ask.py](./src/ask.py)에도 있어요.

```python
import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def ask(question: str, temperature: float = 0.7) -> str:
    """질문 하나를 보내고 답 글자만 돌려줘요. 토큰 수와 걸린 시간은 화면에 찍어요."""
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
    menus = ["아메리카노", "바닐라 라떼", "레몬 에이드"]
    for menu in menus:
        print(menu)
        print(ask(f"{menu}를 메뉴판에 쓸 한 줄 소개로 써 주세요. 20자 안으로요.", temperature=0))
        print()
```

```bash
uv run ask.py
```

```
아메리카노
[읽은 토큰 40 · 쓴 토큰 22 · 2.7초]
아메리카노, 깨끗한 커피의 본연의 맛.

바닐라 라떼
[읽은 토큰 41 · 쓴 토큰 17 · 2.2초]
바닐라 향이 담긴 따뜻한 라떼

레몬 에이드
[읽은 토큰 40 · 쓴 토큰 19 · 2.4초]
신선한 레몬 향, 시원한 에이드!
```

이번엔 `MODEL`을 `"qwen9:4b"`처럼 없는 이름으로 바꿔 실행해 보세요.

```
아메리카노
모델이 요청을 받지 못했어요: model 'qwen9:4b' not found

바닐라 라떼
모델이 요청을 받지 못했어요: model 'qwen9:4b' not found

레몬 에이드
모델이 요청을 받지 못했어요: model 'qwen9:4b' not found
```

확인했으면 `MODEL`을 원래 이름으로 되돌려요.

### 5. 참고: 클라우드 API로 바꿀 때 (읽기만)

회사에서는 Claude, GPT 같은 클라우드 모델을 API 키로 불러요. 누가 한 말인지와 내용을 담아 보내는 생각은 같아요. 칸 이름과 꼭 넣어야 하는 값은 회사마다 다르고, 키는 코드에 적지 않고 `.env` 파일이나 환경 변수에 둬요. 이 과목은 키 없이 Ollama로 실습해요.

| | Ollama (이 과목) | 클라우드 API |
| --- | --- | --- |
| 패키지 | `uv add ollama` | 회사마다 공식 SDK |
| 주소 | `localhost:11434` | 회사 서버 |
| 키 | 필요 없음 | 환경 변수(`.env`)에 두고 Git에 올리지 않기 |
| 돈 | 전기와 내 컴퓨터 | 토큰 수만큼 |
| 질문 모양 | `messages=[{"role": ..., "content": ...}]` | `role`과 `content`를 담는 생각은 같고, 칸 이름과 꼭 넣을 값은 회사마다 달라요 |

OpenAI가 새 프로젝트에 권하는 Responses API는 `messages` 대신 `input`에 넣어요([OpenAI 문서](https://developers.openai.com/api/docs/guides/migrate-to-responses)). Claude의 Messages API는 `messages`를 쓰지만 답의 최대 길이 `max_tokens`를 꼭 넣고, 맨 앞 규칙은 `system` 칸에 따로 적어요([Claude 문서](https://platform.claude.com/docs/en/api/messages/create)). 두 문서 모두 2026-12-22에 확인했고, 직접 호출해 보지는 않았어요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `ollama.chat(model=..., messages=[...])` | 질문을 보내고 응답을 받아요 |
| `response.message.content` | 답 글자 |
| `response.prompt_eval_count` / `response.eval_count` | 읽은 토큰 / 쓴 토큰 |
| `response.total_duration` | 걸린 시간(나노초) |
| `options={"temperature": 0, "seed": 7, "num_predict": 100}` | 고르기 방식, 같은 답 내기, 최대 토큰 수 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ConnectionError: Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible. https://ollama.com/download` | Ollama 서버가 꺼져 있어요 | 1강처럼 서버를 켜요 |
| `ollama._types.ResponseError: model 'qwen9:4b' not found (status code: 404)` | 받지 않은 모델 이름이에요 | `ollama list`로 확인하고 `MODEL`을 고쳐요 |
| `ModuleNotFoundError: No module named 'ollama'` | `uv add ollama`를 안 했거나 `python main.py`로 실행했어요 | `uv add ollama` 뒤 `uv run main.py`로 실행해요 |
| `AttributeError: 'ChatResponse' object has no attribute 'content'` | `response.content`로 꺼냈어요 | 답은 `response.message.content`에 있어요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 139-llm-first-call
```

- `ConnectionError` 문구는 클라우드 작업 컴퓨터에서 `ollama` 0.6.5로 서버 없는 주소에 직접 요청해 옮겼어요(2026-12-21). Mac에서 한 번 더 확인해요.
- 버전: `ollama`(파이썬) 0.6.5, 서버 Ollama 0.40.25.
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.

슬라이드에만 쓰는 출력(서버 주소 확인, `print(response)`, `num_predict`, `temperature` 0과 1, 서버 꺼짐, `python3`로 실행, `response.content`)은 `tools/gen_slides_extra.py`가 `tools/out/139-07.txt`~`139-14.txt`로 받아요. 서버 꺼짐 화면은 서버를 끄는 대신 `OLLAMA_HOST`를 아무도 없는 주소(`localhost:11999`)로 바꿔 받았어요. 슬라이드 원본은 `tools/gen.py`가, 실습 칸은 `tools/practice.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides llm-first-call-slides.html
node ../tools/export.js slides llm-first-call-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요](../138-llm-how-it-works) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 3강 · 대화 이어 가기 →](../140-llm-conversation)

<!-- /curriculum:nav -->
