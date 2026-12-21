# LLM API와 프롬프팅 3강 · 대화 이어 가기

> 모델은 앞에서 한 말을 기억하지 않아요. 대화처럼 보이게 하려면 지금까지 주고받은 말을 리스트에 쌓아 매번 통째로 보내야 해요. `system`, `user`, `assistant` 세 역할로 대화를 쌓고, 길어지면 오래된 말을 잘라 내는 함수를 만들어요. 2강의 `ollama.chat()`과 파이썬 프로그래밍의 리스트, 함수를 이어서 써요.

<!-- curriculum:top -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:top -->

> 이 강의의 모델 응답 칸은 아직 비어 있어요. `⟦응답 대기: …⟧`로 표시한 칸은 강사 Mac의 Ollama로 실제 응답을 받아 채워요.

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

슬라이드는 응답을 채운 뒤 만들어요. 쪽 번호는 계획이에요.

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3~5 | 방금 말한 이름을 모르는 모델, 큰 그림, 대화 리스트 한 장 |
| 1 · 모델은 기억하지 않아요 | 6~8 | 따로 두 번 보내기, 서버는 매번 처음 보는 요청으로 받아요 |
| 2 · 세 역할 | 9~13 | `user`, `assistant`로 쌓기, `system` 규칙, 순서가 중요한 까닭 |
| 3 · 쌓을수록 늘어나는 토큰 | 14~17 | 턴마다 `prompt_eval_count`, 컨텍스트 창과 만나는 지점 |
| 4 · 잘라 내기 | 18~21 | `trim()`, 시스템 규칙은 남기기, 너무 많이 자르면 잊는 것 |
| 5 · 비교와 오류 | 22~26 | 채팅 앱과 비교, 역할 이름 오타, `assistant` 말을 안 쌓은 경우 |
| 6 · 실제 상황 | 27~30 | 주문 도우미 세 턴, 메뉴에 없는 것을 물었을 때, 대화 요약해서 줄이기(맛보기) |
| 정리 | 31 | 한 장 요약 |

## 핵심 개념

```
1턴: [system] [user: 지민이에요. 라떼 두 잔]                         ──▶ 모델 ──▶ assistant 1
2턴: [system] [user 1] [assistant 1] [user: 하나는 에이드로]           ──▶ 모델 ──▶ assistant 2
3턴: [system] [user 1] [assistant 1] [user 2] [assistant 2] [user: 제 이름?] ──▶ 모델 ──▶ "지민 님이에요"
```

- 서버는 요청 하나하나를 처음 보는 일로 받아요. "기억"은 우리 코드가 리스트에 쌓아서 다시 보내는 것이에요.
- `system`은 모델이 대화 내내 지킬 규칙이에요. 리스트 맨 앞에 한 번 둬요.
- 턴이 쌓일수록 매번 보내는 글이 길어져요. 읽는 토큰이 늘고, 느려지고, 클라우드 API라면 돈도 늘어요.
- 리스트가 컨텍스트 창을 넘으면 앞부분이 잘려요. 무엇을 남길지는 우리가 정하는 게 안전해요. 시스템 규칙은 남기고, 오래된 말부터 잘라요.

## 실습

### 1. 따로 보내면 잊어요

[src/forget.py](./src/forget.py)는 두 질문을 각각 새 리스트로 보내요.

```bash
uv run forget.py
```

```
⟦응답 대기: 140-01⟧
```

### 2. 리스트에 쌓아서 보내기

[src/chat.py](./src/chat.py)의 `talk()`는 손님 말을 쌓고, 모델에 보내고, 모델의 답도 `assistant`로 쌓아요.

```python
def talk(history: list[dict], text: str) -> str:
    history.append({"role": "user", "content": text})
    response = ollama.chat(model=MODEL, messages=trim(history), think=False,
                           options={"temperature": 0, "seed": 7})
    answer = response.message.content
    history.append({"role": "assistant", "content": answer})
    ...
```

```bash
uv run chat.py
```

```
⟦응답 대기: 140-02⟧
```

세 턴의 `[이번에 읽은 토큰 …]`이 어떻게 늘어나는지 보세요. 세 번째 질문에 이름을 맞히는 까닭은 첫 번째 말이 리스트에 남아 있어서예요.

### 3. system 규칙 빼 보기

`history = [{"role": "system", "content": SYSTEM}]`을 `history = [{"role": "system", "content": ""}]`로 바꾸고 다시 실행해요. 메뉴판에 없는 가격을 지어내는지 보세요.

```
⟦응답 대기: 140-03⟧
```

### 4. 너무 많이 잘라 내기

`KEEP = 6`을 `KEEP = 2`로 바꾸면 세 번째 질문 때 첫 말("지민이에요")이 잘려 나가요.

```
⟦응답 대기: 140-04⟧
```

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
| 두 번째 질문부터 앞 내용을 몰라요 | `assistant` 답을 `history`에 안 쌓았거나, 매번 새 리스트를 만들었어요 | `talk()`처럼 질문과 답을 둘 다 `append`해요 |
| ⟦응답 대기: 140-05⟧ | `role`에 `"bot"`처럼 없는 이름을 썼어요 | `system`, `user`, `assistant` 중 하나로 써요 |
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

</details>

---

<!-- curriculum:nav -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:nav -->
