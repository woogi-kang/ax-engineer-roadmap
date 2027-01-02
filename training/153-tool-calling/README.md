# 도구 호출과 MCP 1강 · 도구 호출 직접 짜기

> 모델은 계산기도, 메뉴판도, 시계도 없어요. 대신 "이 함수를 이 값으로 불러 주세요"라고 말할 수는 있어요. 이 강의에서는 파이썬 함수 두 개(가격 찾기, 영업시간 찾기)를 모델에게 도구로 알려 주고, 모델이 부르고 싶다고 한 도구를 내 코드가 실행해 결과를 돌려주는 루프를 짜요. 도구를 몇 번 부를지는 모델이 정하고, 진짜로 실행하는 쪽은 언제나 내 코드라는 것이 핵심이에요. LLM API와 프롬프팅 2·3강의 `ollama.chat()`과 대화 리스트를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/153-tool-calling/tool-calling-slides.html) · [PDF 받기](https://axroadmap.com/decks/153-tool-calling/tool-calling-slides.pdf) | [RAG 9강 · 문서가 바뀔 때 색인 맞추기](../233-rag-index-sync) | [도구 호출과 MCP 2강 · MCP는 왜 생겼나](../154-mcp-why) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 타입 힌트와 docstring을 단 함수를 `tools=`로 넘기면 모델이 어떤 설명(JSON 스키마)을 받는지 확인해요.
- 모델이 돌려준 `tool_calls`에 도구 이름과 인자만 있고, 실행은 하지 않는다는 것을 봐요.
- 도구 결과를 `{"role": "tool", ...}` 메시지로 돌려주고 다시 묻는 루프를 짜요.
- `max_steps`로 루프가 끝없이 돌지 않게 막고, 없는 도구 이름이 오면 오류 대신 안내 문장을 돌려줘요.
- 도구 호출이 언제 쓸모 있고 언제 필요 없는지 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 함수, 매개변수, `return`, 딕셔너리 `get()` | 파이썬 프로그래밍 4·8강 |
| 타입 힌트 | FastAPI 1강 |
| `ollama.chat()`, `response.message` | LLM API와 프롬프팅 2강 |
| `messages` 리스트에 쌓기 | LLM API와 프롬프팅 3강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 도구 없이 지어낸 라떼 값, 부탁과 실행이 나뉜 큰 그림 |
| 2 · 도구 알려 주기 | 5~8 | 타입 힌트와 docstring, 모델이 받는 JSON 스키마, 함수 몸통은 안 가요, 설명 없는 도구 |
| 3 · 한 번 묻기 | 9~11 | 빈 답 글자와 `tool_calls`, 응답 메시지 통째로, `TOOLS[name](**args)` |
| 4 · 루프 짜기 | 12~16 | `run()` 한 줄씩, 쌓인 메시지 네 개, 질문 네 개의 결과, 한 번에 도구 두 개, 도구가 필요 없을 때 |
| 5 · 막아 두기 | 17~19 | `max_steps`, 표에 없는 도구, 틀린 인자 이름 |
| 6 · 실제 상황 | 20~22 | 합계 도구를 줘도 직접 곱한 모델, 도구를 쓸 일과 안 쓸 일, 다른 앱에서도 쓰려면 |
| 정리 | 23~25 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
sequenceDiagram
    participant C as 내 코드
    participant M as 모델
    C->>M: 질문
    M-->>C: tool_calls: get_price, {"menu": "라떼"}
    Note over C: get_price("라떼") 실행
    C->>M: {"role": "tool", "content": "라떼은(는) 4500원이에요."}
    M-->>C: 도구를 더 부르지 않으면 그 답이 최종 답
```

- **도구**는 모델이 부를 수 있게 알려 준 함수예요. 모델에게는 함수 몸통이 아니라 이름, 설명, 인자 모양(JSON 스키마)만 가요.
- **도구 호출**은 모델이 "이 도구를 이 인자로 불러 주세요"라고 답하는 것이에요. 실행은 내 코드가 해요. 그래서 무엇을 실행할지 마지막으로 정하는 것도 내 코드예요.
- **루프**는 도구 결과를 대화에 붙여 다시 묻고, 모델이 도구를 더 부르지 않을 때 끝나요. 끝나지 않을 수 있으니 횟수 상한을 꼭 둬요.

### 더 깊이 보기

[도구 호출 API로 직접 짜기](https://axroadmap.com/ax/tool-calling/) 글에서는 모델 회사마다 다른 도구 호출 형식과, 도구를 여러 개 한꺼번에 부를 때의 처리를 다뤄요.

## 실습

LLM API와 프롬프팅 2강에서 만든 `llm-cafe` 폴더를 이어 써요. [src](./src)에 든 파이썬 파일 네 개를 `llm-cafe` 바로 아래에 넣어요. RAG 강의에서 쓰던 `llm-cafe/src` 안이 아니에요. 명령은 모두 `llm-cafe` 폴더에서 치고, 2번부터는 Ollama가 켜져 있어야 해요.

### 1. 도구 알려 주기

[src/cafe_tools.py](./src/cafe_tools.py)에 함수 두 개가 있어요.

```python
def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요.

    Args:
        menu: 메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요.
    """
    if menu not in PRICES:
        return f"'{menu}'은(는) 메뉴에 없어요."
    return f"{menu}은(는) {PRICES[menu]}원이에요."
```

`ollama.chat(..., tools=[get_price])`처럼 함수를 넘기면 `ollama` 패키지가 함수 이름, 타입 힌트, docstring을 읽어 모델에게 보낼 설명을 만들어요. [src/schema.py](./src/schema.py)로 그 설명을 들여다봐요.

```bash
uv run schema.py
```

```
{
  "type": "function",
  "function": {
    "name": "get_price",
    "description": "메뉴 이름을 받아 가격을 알려 줘요.",
    "parameters": {
      "type": "object",
      "required": [
        "menu"
      ],
      "properties": {
        "menu": {
          "type": "string",
          "description": "메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요."
        }
      }
    }
  }
}
```

docstring 첫 줄이 도구 설명, `Args:` 아래 줄이 인자 설명, 타입 힌트 `str`이 `"type": "string"`이 됐어요. 모델은 이 글만 보고 언제 이 도구를 부를지 정해요. 설명을 대충 쓰면 모델도 대충 불러요.

### 2. 한 번 묻기

[src/one_step.py](./src/one_step.py)는 도구를 알려 주고 "라떼 얼마예요?"를 한 번만 물어요.

```bash
uv run one_step.py
```

```
답 글자: ''
부르고 싶은 도구: get_price {'menu': '라떼'}
```

답 글자는 비어 있고, 대신 `tool_calls`에 "get_price를 menu=라떼로 불러 주세요"가 들어 있어요. 모델은 가격을 몰라요. 부탁만 했어요.

### 3. 루프 짜기

[src/agent_loop.py](./src/agent_loop.py)의 `run()`이에요.

```python
def run(question: str, max_steps: int = 5) -> str:
    messages = [{"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        response = ollama.chat(model=MODEL, messages=messages,
                               tools=list(TOOLS.values()), options={"temperature": 0, "seed": 7})
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content
        for call in response.message.tool_calls:
            name = call.function.name
            args = call.function.arguments
            if name not in TOOLS:
                result = f"{name}이라는 도구는 없어요."
            else:
                result = TOOLS[name](**args)
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "도구를 너무 많이 불러서 멈췄어요."
```

- 모델의 답(`response.message`)을 대화에 그대로 붙여요. 모델이 "내가 이 도구를 불렀다"는 것을 다음 차례에 알아야 해요.
- `TOOLS[name](**args)`는 표에서 이름으로 함수를 찾고, `{"menu": "라떼"}`를 `menu="라떼"`로 풀어 넣어 불러요.
- 도구 결과는 `role`이 `tool`인 메시지로 돌려줘요.
- 도구 호출이 없는 답이 오면 그게 최종 답이에요. `max_steps`번 안에 안 끝나면 멈춰요.

"라떼 두 잔이면 얼마예요?"를 물으면 `messages`가 이렇게 늘어나요.

| 차례 | 하는 일 | 새로 붙는 메시지 | 개수 |
| --- | --- | --- | :---: |
| 시작 | 질문을 넣어요 | `user` | 1 |
| 모델 | 메시지 1개를 읽고 `get_price`를 부탁해요 | `assistant` (부탁) | 2 |
| 내 코드 | 함수를 실행해요 | `tool` (4500원) | 3 |
| 모델 | 메시지 3개를 읽고 글로 답해요 | `assistant` (답) | 4 |

모델은 앞 대화를 기억하지 않아요. 두 번째로 부를 때 질문, 부탁, 결과를 모두 다시 보내서 아는 거예요.

```bash
uv run agent_loop.py
```

```
질문: 라떼 두 잔이면 얼마예요?
  [1단계] get_price({'menu': '라떼'}) → 라떼은(는) 4500원이에요.
답: 라떼 한 잔은 4500원이에요. 따라서 두 잔은 4500원 × 2 = 9000원입니다.

질문: 토요일엔 몇 시까지 해요? 레몬 에이드 가격도 알려 주세요.
  [1단계] get_hours({'day': '주말'}) → 오전 10시부터 오후 8시까지
  [1단계] get_price({'menu': '레몬 에이드'}) → 레몬 에이드은(는) 5000원이에요.
답: 토요일은 오전 10시부터 오후 8시까지 영업해요. 레몬 에이드는 5000원이에요.

질문: 녹차 라떼 있어요?
답: 죄송합니다. 현재 제공하는 메뉴에 '녹차 라떼'가 포함되어 있지 않습니다. 가능한 메뉴는 아메리카노, 라떼, 레몬 에이드입니다. 다른 메뉴를 원하시나요?

질문: 안녕하세요!
답: 안녕하세요! 어떻게 도와드릴까요? 😊
```

- **라떼 두 잔:** 가격을 도구로 받고, 두 잔 값은 모델이 곱했어요. 이번엔 맞았지만 LLM 3강에서 합계를 틀린 적이 있어요. 돈 계산이 중요하면 곱하기도 도구로 만들어요.
- **토요일과 레몬 에이드:** 한 차례에 도구 두 개를 같이 불렀어요. "토요일"을 도구 설명에 맞게 "주말"로 바꿔 넣은 것도 모델이에요.
- **녹차 라떼:** 도구를 부르지 않고 답했어요. 도구 설명에 적힌 메뉴 세 개를 보고 알아챘어요. 설명에 적은 내용도 모델이 쓰는 정보예요.
- **인사:** 도구가 필요 없으니 바로 답했어요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `ollama.chat(..., tools=[함수, …])` | 함수를 도구로 알려 줘요 |
| `response.message.tool_calls` | 모델이 부르고 싶은 도구 목록 |
| `call.function.name`, `call.function.arguments` | 도구 이름과 인자 딕셔너리 |
| `TOOLS[name](**args)` | 이름으로 함수를 찾아 인자를 풀어 넣어 불러요 |
| `{"role": "tool", "tool_name": 이름, "content": 결과}` | 도구 결과를 돌려주는 메시지 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `error: Failed to spawn`과 `No such file or directory` | 파일이 다른 폴더에 있어요 | `llm-cafe` 폴더에서 치는지, 파일 네 개를 바로 아래에 넣었는지 봐요 |
| `ConnectionError: Failed to connect to Ollama.` | Ollama가 꺼져 있어요 | macOS는 `brew services start ollama`, Windows는 시작 메뉴에서 Ollama를 켜요 |
| `KeyError: 'get_menu'` | 모델이 없는 도구 이름을 지었어요 | 실행 전에 `if name not in TOOLS:`로 확인하고 안내 문장을 돌려줘요 |
| `TypeError: get_price() got an unexpected keyword argument 'name'` | 모델이 인자 이름을 다르게 지었어요 | docstring의 `Args:` 설명을 분명히 쓰고, 실행을 `try`로 감싸 오류 글을 도구 결과로 돌려줘요 |
| 모델이 도구를 안 부르고 가격을 지어내요 | 도구 설명이 질문과 안 맞거나 너무 짧아요 | docstring 첫 줄에 언제 쓰는 도구인지 적어요 |
| 같은 도구를 계속 불러요 | 도구 결과를 대화에 안 붙였어요 | `role: tool` 메시지를 꼭 붙이고 `max_steps`를 둬요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 153-tool-calling
```

슬라이드에만 쓰는 출력(도구 없이 물은 답, `get_hours` 스키마, 응답 메시지 통째로, 대화 리스트, `max_steps=1`, 표에 없는 도구, 틀린 인자 이름, 설명 없는 도구, 합계 도구)은 `tools/gen_slides_extra.py`가 `tools/out/153-04.txt`~`153-12.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides tool-calling-slides.html
node ../tools/export.js slides tool-calling-slides.pdf
```

- `convert_function_to_tool`은 `ollama` 0.6.5의 안쪽 함수(`ollama._utils`)예요. 버전이 바뀌면 `schema.py`를 먼저 확인해요.
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요. M1 Max에서는 고른 도구와 인자가 모두 같았고, 도구 없이 물은 라떼 값(`153-04.txt`)만 4,000원이 아니라 4,500원이었어요(2026-12-23). 메뉴판을 보지 않고 맞힌 값이에요.
- 클라우드 API(Claude, OpenAI)의 도구 호출 모양, 스트리밍 중 도구 호출, 병렬 실행, 도구 결과를 구조화 출력으로 받기는 1강에서 다루지 않아요. 같은 생각을 앱마다 다시 짜야 하는 불편이 2강 MCP의 출발점이에요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 9강 · 문서가 바뀔 때 색인 맞추기](../233-rag-index-sync) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 2강 · MCP는 왜 생겼나 →](../154-mcp-why)

<!-- /curriculum:nav -->
