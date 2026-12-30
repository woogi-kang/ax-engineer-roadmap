# LLM API와 프롬프팅 3강 · 대화 이어 가기

> 모델은 앞에서 한 말을 기억하지 않아요. 대화처럼 보이게 하려면 지금까지 주고받은 말을 리스트에 쌓아 매번 통째로 보내야 해요. `system`, `user`, `assistant` 세 역할로 대화를 쌓고, 길어지면 오래된 말을 잘라 내는 함수를 만들어요. 2강의 `ollama.chat()`과 파이썬 프로그래밍의 리스트, 함수를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/140-llm-conversation/llm-conversation-slides.html) · [PDF 받기](https://axroadmap.com/decks/140-llm-conversation/llm-conversation-slides.pdf) | [LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기](../139-llm-first-call) | [LLM API와 프롬프팅 4강 · 프롬프트 네 칸](../141-prompt-four-parts) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 한 번씩 따로 보내면 모델이 이름을 잊는 까닭을 설명해요.
- `messages` 리스트에 `user`와 `assistant` 말을 번갈아 쌓아 대화를 이어 가요.
- `system` 역할로 모델이 지킬 규칙(메뉴, 말투, 길이)을 맨 앞에 둬요.
- 대화가 길어질수록 읽는 토큰이 늘어난다는 것을 `prompt_eval_count`로 확인해요.
- 시스템 규칙은 남기고 최근 말만 남기는 `trim()` 함수를 만들고, 너무 많이 자르면 무엇을 잊는지 봐요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 리스트 `append`, 슬라이싱 `[-6:]` | 파이썬 프로그래밍 2강 |
| 함수, 리스트를 넘겨 고치면 원본이 바뀌는 것 | 파이썬 프로그래밍 9강 |
| `ollama.chat()`, `messages`, `prompt_eval_count` | 2강 |

2강의 `llm-cafe` 프로젝트 폴더에서 이어서 해요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 방금 말한 이름을 모르는 모델, 매번 새 리스트를 보내는 `once()`, 큰 그림 |
| 2 · 세 역할 | 6~9 | `talk()`로 `user`와 `assistant` 쌓기, 세 번째 턴의 이름, 틀린 합계, `system` 규칙을 뺐을 때 |
| 3 · 쌓을수록 늘어나는 토큰 | 10~12 | 턴마다 `prompt_eval_count`, 규칙이 없을 때 더 빨리 느는 토큰, 컨텍스트 창 4096 |
| 4 · 잘라 내기 | 13~15 | `trim()`과 `KEEP`, `KEEP = 2`로 잊는 이름, 토큰과 기억 맞바꾸기 |
| 5 · 비교와 오류 | 16~18 | 채팅 앱과 비교, 역할 이름 오타(`bot`), `assistant` 답을 안 쌓은 경우 |
| 6 · 실제 상황 | 19~20 | 메뉴에 없는 주문, 대화 요약해서 줄이기(맛보기) |
| 정리 | 21~23 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    A["1턴에 보내는 글<br/>system<br/>user 1: 지민이에요. 라떼 두 잔"] --> M1["모델"] --> R1["assistant 1"]
    B["2턴에 보내는 글<br/>system<br/>user 1<br/>assistant 1<br/>user 2: 하나는 에이드로"] --> M2["모델"] --> R2["assistant 2"]
    C["3턴에 보내는 글<br/>system<br/>user 1<br/>assistant 1<br/>user 2<br/>assistant 2<br/>user 3: 제 이름?"]:::hot --> M3["모델"] --> R3["#quot;지민 님이에요#quot;"]
```

- 서버는 요청 하나하나를 처음 보는 일로 받아요. "기억"은 우리 코드가 리스트에 쌓아서 다시 보내는 것이에요.
- `system`은 모델이 대화 내내 지킬 규칙이에요. 리스트 맨 앞에 한 번 둬요.
- 턴이 쌓일수록 매번 보내는 글이 길어져요. 읽는 토큰이 늘고, 느려지고, 클라우드 API라면 돈도 늘어요.
- 리스트가 컨텍스트 창을 넘으면 Ollama는 `system` 규칙과 마지막 말은 남기고 오래된 말부터 빼요. 뺐다고 알려 주지 않아서, 첫 말에 있던 이름을 어느새 몰라요.
- 창이 넘칠 때까지 기다리지 않고, 얼마나 남길지 `trim()`으로 직접 정해요. 규칙과 최근 말만 보내면 읽는 토큰도 줄어요. 창 크기는 컴퓨터마다 다르니 `ollama ps`의 `CONTEXT` 칸에서 봐요.
- 빼는 순서는 Ollama 0.40.25의 소스 코드에서 확인했어요(2026-12-22). 창을 `num_ctx` 512로 줄이고 말을 열네 번 더 주고받아 보니, `system`에 적은 말버릇은 지켰지만 첫 말에 있던 이름은 없다고 답했어요. 같은 대화를 8192로 열면 이름을 맞혔어요(2026-12-23).

## 실습

### 1. 따로 보내면 잊어요

`llm-cafe` 폴더에 `forget.py`를 만들고 아래 코드를 넣어요. 두 질문을 각각 새 리스트로 보내는 코드예요. 완성 코드는 [src/forget.py](./src/forget.py)에도 있어요.

```python
import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"


def once(text: str) -> str:
    # 매번 새 리스트를 보내요. 앞에서 한 말은 들어 있지 않아요.
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": text}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content


print(once("안녕하세요, 저는 지민이에요."))
print("---")
print(once("제 이름이 뭐였죠?"))
```

```bash
uv run forget.py
```

```
안녕하세요, 지민이! 😊 어떻게 되셨나요? 도움이 필요하신가요?
---
저는 Qwen(通義千問)입니다. 제 이름은 'Qwen'이며, 중국어로는 '통의천문'이라고도 합니다. 혹시 더 궁금한 점이 있거나 도움이 필요하신가요? 😊
```

두 번째 질문을 받은 모델은 '지민'을 들은 적이 없어요. 그래서 질문을 자기 이름을 묻는 말로 알아듣고 "저는 Qwen"이라고 답해요. 모델은 요청 하나하나를 따로 읽어요.

### 2. 리스트에 쌓아서 보내기

이번에는 `chat.py`를 만들어요. `talk()`는 손님 말을 쌓고, 모델에 보내고, 모델의 답도 `assistant`로 쌓아요. 맨 아래에서 같은 `history`로 `talk()`를 세 번 불러요.

```python
import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
SYSTEM = "당신은 '우리 카페'의 주문 도우미예요. 메뉴는 아메리카노 4,000원, 라떼 4,500원, 레몬 에이드 5,000원뿐이에요. 해요체로 두 문장 안에 답해요."


def talk(history: list[dict], text: str) -> str:
    history.append({"role": "user", "content": text})
    response = ollama.chat(
        model=MODEL,
        messages=history,
        options={"temperature": 0, "seed": 7},
    )
    answer = response.message.content
    history.append({"role": "assistant", "content": answer})
    print(f"손님: {text}")
    print(f"도우미: {answer}")
    print(f"[이번에 읽은 토큰 {response.prompt_eval_count}]")
    print()
    return answer


if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    talk(history, "안녕하세요, 저는 지민이에요. 라떼 두 잔 주세요.")
    talk(history, "하나는 레몬 에이드로 바꿀게요. 모두 얼마예요?")
    talk(history, "제 이름이 뭐였죠?")
```

슬라이드 6쪽의 코드는 4번까지 마친 모양이라 `messages=trim(history)`로 적혀 있어요. 지금은 `messages=history`로 두고 실행해요.

```bash
uv run chat.py
```

```
손님: 안녕하세요, 저는 지민이에요. 라떼 두 잔 주세요.
도우미: 지민이, 라떼 두 잔이에요. 총 9,000원이에요.
[이번에 읽은 토큰 111]

손님: 하나는 레몬 에이드로 바꿀게요. 모두 얼마예요?
도우미: 하나는 레몬 에이드로 바꿨어요. 총 5,500원이에요.
[이번에 읽은 토큰 170]

손님: 제 이름이 뭐였죠?
도우미: 제 이름은 지민이에요.
[이번에 읽은 토큰 217]
```

세 턴의 `[이번에 읽은 토큰 …]`이 111, 170, 217로 늘어나요. 앞의 말을 매번 다시 읽어서예요. 세 번째 답에 '지민'이 나오는 까닭도 첫 번째 말이 리스트에 남아 있어서예요.

그런데 답을 잘 보면 두 군데가 틀렸어요.

- **합계:** 라떼 하나와 레몬 에이드 하나는 9,500원인데 5,500원이라고 했어요. 작은 모델은 셈을 자주 틀려요. 돈 계산은 모델에게 맡기지 말고 코드로 해요. 내 컴퓨터에서는 9,500원으로 맞을 수도 있어요. 맞은 답도 코드로 계산한 값은 아니니 그대로 믿지 않아요.
- **이름:** "제 이름이 뭐였죠?"를 자기 이름을 묻는 말로 알아듣고 "제 이름은 지민이에요"라고 했어요. 기억은 했지만 누가 누구인지 헷갈렸어요.

기억하게 하는 일과 맞게 답하게 하는 일은 따로예요. 맞게 답하게 하는 방법은 4강부터 다뤄요.

### 3. system 규칙 빼 보기

`history = [{"role": "system", "content": SYSTEM}]`을 `history = [{"role": "system", "content": ""}]`로 바꾸고 다시 실행해요. 규칙이 없으면 '우리 카페' 도우미라는 것도 모르고, 메뉴판 가격 대신 '일반적으로 3,000~5,000원' 같은 짐작을 늘어놓아요.

```
손님: 안녕하세요, 저는 지민이에요. 라떼 두 잔 주세요.
도우미: 안녕하세요, 지민이! 😊  
하지만 저는 커피를 주문하는 데 도움을 드릴 수는 없어요.  
실제로 라떼를 주문하고 싶으시면, 카페나 커피숍에서 직접 말씀해 주세요!  
혹시 다른 도움이 필요하신가요? 😊
[이번에 읽은 토큰 33]

손님: 하나는 레몬 에이드로 바꿀게요. 모두 얼마예요?
도우미: 아, 이해했어요! 😊  
지민이, 라떼 하나와 레몬 에이드 하나를 주문하셨군요.  

이 두 가지를 모두 주문할 경우, 가격은 다음과 같아요:

- **라떼 (1잔)**: 일반적으로 3,000~5,000원 (카페마다 다름)  
- **레몬 에이드 (1잔)**: 일반적으로 3,500~4,500원 (레몬의 강도나 품질에 따라 다름)

👉 따라서 **총 가격은 약 6,500~9,500원** 정도로 예상됩니다.  
(예: 라떼 4,000원 + 레몬 에이드 5,000원 = 9,000원)

📌 참고로, 가격은 카페나 지역에 따라 달라질 수 있으니,  
실제로 주문할 때는 해당 카페의 메뉴판을 확인하시는 게 좋아요!  

혹시 어떤 카페를 방문하시는지 알려주시면, 더 정확한 가격도 알려드릴 수 있어요! 😊  
또는 다른 주문을 원하시면 언제든지 말씀해 주세요! 🍃☕
[이번에 읽은 토큰 146]

손님: 제 이름이 뭐였죠?
도우미: 아, 정말 미안해요! 😊  
제 이름은 **지민이**예요! 🎉  
당신이 먼저 "지민이에요"라고 말씀하셨고, 저는 그걸 기억해요.  

그래서 제가 말씀드린 내용도 모두 **지민이**를 위한 조언이에요!  
이제 라떼와 레몬 에이드를 함께 주문하는 지민이의 하루가 더 즐거워지길 바랍니다! ☀️🍋☕  

혹시 더 궁금한 게 있거나, 다른 주문을 원하시면 언제든지 말씀해 주세요! 😊
[이번에 읽은 토큰 456]
```

비교가 끝나면 `"content": SYSTEM`으로 되돌려요.

### 4. 너무 많이 잘라 내기

지금 코드는 쌓인 말을 전부 보내요. 최근 말만 남기는 `trim()`을 더해 볼게요. `chat.py`의 `SYSTEM` 줄 바로 아래에 이 코드를 넣어요.

```python
KEEP = 6  # 시스템 규칙 말고 최근 몇 개의 말만 남길지


def trim(history: list[dict]) -> list[dict]:
    """맨 앞의 시스템 규칙은 두고, 그 뒤로는 최근 KEEP개만 남겨요."""
    return [history[0]] + history[1:][-KEEP:]
```

`talk()` 안의 `messages=history,`는 이렇게 바꿔요.

```python
        messages=trim(history),
```

여기까지 마친 모양이 [src/chat.py](./src/chat.py)예요. 다시 실행하면 2번과 똑같이 나와요. 세 번째 질문까지 쌓인 말이 다섯 개라서 `KEEP = 6`으로는 아직 아무것도 잘리지 않아요.

이제 `KEEP = 6`을 `KEEP = 2`로 바꾸면 세 번째 질문 때 첫 말("지민이에요")이 잘려 나가요. 읽은 토큰은 줄었지만 이름을 몰라요.

```
손님: 안녕하세요, 저는 지민이에요. 라떼 두 잔 주세요.
도우미: 지민이, 라떼 두 잔이에요. 총 9,000원이에요.
[이번에 읽은 토큰 111]

손님: 하나는 레몬 에이드로 바꿀게요. 모두 얼마예요?
도우미: 레몬 에이드 하나는 5,000원이에요. 총 5,000원이에요.
[이번에 읽은 토큰 145]

손님: 제 이름이 뭐였죠?
도우미: 제 이름은 모르겠어요. 카페 도우미예요.
[이번에 읽은 토큰 136]
```

결과를 봤으면 `KEEP = 6`으로 되돌려요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `{"role": "system", "content": 규칙}` | 대화 내내 지킬 규칙. 리스트 맨 앞에 둬요 |
| `{"role": "user", "content": 말}` | 사람이 한 말 |
| `{"role": "assistant", "content": 답}` | 모델이 한 말. 받은 답을 그대로 쌓아요 |
| `[history[0]] + history[1:][-KEEP:]` | 시스템 규칙과 최근 `KEEP`개만 남기기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 두 번째 질문부터 앞 내용을 몰라요 | `assistant` 답을 `history`에 안 쌓았거나, 매번 새 리스트를 만들었어요 | `talk()`처럼 질문과 답을 둘 다 `append`해요. `chat.py` 맨 아래에 `print("보낸 역할:", *(m["role"] for m in history))`를 넣으면 무엇이 빠졌는지 보여요 |
| 에러는 안 나는데 무엇을 물어도 메뉴만 되풀이해요 | `role`에 `"bot"`처럼 없는 이름을 썼어요. Ollama는 막지 않고, 모델은 질문을 손님 말로 읽지 못해요 | `system`, `user`, `assistant` 중 하나로 써요 |
| 규칙을 자꾸 어겨요 | 시스템 규칙이 잘려 나갔거나 맨 앞이 아니에요 | `trim()`이 `history[0]`을 항상 남기는지 확인해요 |
| 대화가 길어질수록 느려져요 | 매번 쌓인 말을 전부 다시 읽어요 | `KEEP`을 정해 오래된 말을 잘라요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 140-llm-conversation
```

- 대화 요약해서 줄이기는 6파트에서 맛보기만 하고, LangChain과 LangGraph 과목의 메모리에서 다시 다뤄요.
- 버전: `ollama`(파이썬) 0.6.5, 서버 Ollama 0.40.25.
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요. M1 Max에서는 2번의 합계가 9,500원으로 맞게 나왔고, 이름을 헷갈린 답과 `KEEP = 2`에서 이름을 잊는 것은 같았어요(2026-12-23).

슬라이드에만 쓰는 출력(역할 이름 오타, `assistant`를 안 쌓은 `talk()`, 메뉴에 없는 주문, 요약해서 줄이기, 같은 말을 `user`로 보낼 때와 `system`만 보낼 때의 토큰 수)은 `tools/gen_slides_extra.py`가 `tools/out/140-05.txt`~`140-09.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 실습 칸은 `tools/practice.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides llm-conversation-slides.html
node ../tools/export.js slides llm-conversation-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기](../139-llm-first-call) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 4강 · 프롬프트 네 칸 →](../141-prompt-four-parts)

<!-- /curriculum:nav -->
