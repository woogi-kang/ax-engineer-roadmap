# 도구 호출과 MCP 1강 · 도구 호출 직접 짜기

> 가격을 찾는 함수와 운영 시간을 찾는 함수를 모델에게 도구로 알려 줘요. 모델이 "이 함수를 이 값으로 실행해 주세요"라고 답하면, 파이썬 코드로 함수를 실행하고 그 결과를 대화에 추가해 다시 물어요. 모델이 함수를 더 요청하지 않을 때까지 이 과정을 반복하는 코드를 20줄 남짓으로 만들고, 없는 도구나 틀린 인자가 와도 프로그램이 멈추지 않게 고쳐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/153-tool-calling/tool-calling-slides.html) · [PDF 받기](https://axroadmap.com/decks/153-tool-calling/tool-calling-slides.pdf) | [RAG 9강 · 문서가 바뀔 때 색인 맞추기](../233-rag-index-sync) | [도구 호출과 MCP 2강 · MCP는 왜 생겼나](../154-mcp-why) |

<!-- /curriculum:top -->

## 학습 목표

- 타입 힌트와 docstring을 적은 함수를 `tools=`로 넘기고, 모델이 어떤 설명을 받는지 확인해요.
- 모델의 답에서 `tool_calls`를 꺼내 도구 이름과 인자를 읽어요.
- 도구를 실행한 결과를 `{"role": "tool", ...}` 메시지로 추가하고 다시 묻는 반복문을 만들어요.
- 모델을 호출하는 횟수를 `max_steps`로 제한하고, 없는 도구나 틀린 인자가 오면 그 이유를 글로 적어 모델에게 보내요.
- 도구로 만들 일과 코드에서 바로 처리할 일을 구분해요.

## 시작하기 전에

- `ollama.chat()`과 `response.message`는 [LLM API와 프롬프팅 2강](../139-llm-first-call), 대화를 `messages` 리스트에 쌓는 방법은 [3강](../140-llm-conversation)에서 배웠어요.
- 타입 힌트와 `try`, `except`는 [예외 처리, 파일, 타입 힌트](../129-python-errors-files), 딕셔너리의 `get()`은 [파이썬 프로그래밍의 딕셔너리](../15-python-dict)에서 배웠어요.
- 2번 실습부터는 모델을 호출해요. Ollama를 켜고 `qwen3:4b-instruct-2507-q4_K_M` 모델을 받아 두세요.
- 모델의 답은 Ollama 0.40.25로 실제로 받은 결과예요. `temperature`를 0으로 정해도 실행할 때마다 글자가 조금 달라질 수 있어요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1~2 | 표지, 오늘의 순서 |
| 1 · 가격을 지어낸 챗봇 | 3~4 | 4,500원짜리를 3,000원이라고 한 답, 도구를 요청하고 실행하는 순서 |
| 2 · 도구 알려 주기 | 5~8 | 타입 힌트와 docstring으로 도구 설명 만들기, 모델에게 보내지 않는 코드, 설명을 지웠을 때 들어온 인자 |
| 3 · 모델의 요청 읽기 | 9~11 | 빈 답과 함께 온 `tool_calls`에서 도구 이름과 인자 꺼내기, 이름으로 함수를 찾아 실행하기 |
| 4 · 반복문 만들기 | 12~16 | 답이 나올 때까지 반복하는 `run()`, 질문 하나에 쌓이는 메시지 네 개, 질문마다 다른 도구 요청 비교하기 |
| 5 · 잘못된 요청 처리하기 | 17~19 | `max_steps`로 호출 횟수 제한하기, 등록하지 않은 도구와 틀린 인자 이름 처리하기 |
| 6 · 실무에서 쓰기 | 20~22 | 합계 도구 추가하기, 도구로 만들 일 고르기, 다른 앱에서 쓸 때 더 필요한 코드 |
| 정리 | 23~25 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 4,500원짜리를 3,000원이라고 답한 챗봇 (3쪽)

문구 쇼핑몰 "우리 문구"에서 상품 문의에 답하는 챗봇을 시험해 봤어요. 스프링노트 한 개가 얼마인지 묻자 "우리 문구 스프링노트 한 개는 3,000원예요."라고 답했는데, 실제 가격은 4,500원이에요. 이대로 공개하면 상담원은 결제 금액이 왜 1,500원 더 많은지 고객마다 설명해야 해요.

모델은 우리 상품 목록을 본 적이 없어서, 있을 법한 가격을 지어냈어요. 프롬프트에 가격표를 붙이는 방법도 있지만, 상품이 수백 개이거나 가격이 자주 바뀌면 질문할 때마다 긴 표를 새로 보내야 해요. [앞 강의](../233-rag-index-sync)에서 가격이나 재고처럼 자주 바뀌는 값은 질문을 받을 때 조회한다고 했는데, 모델이 그 조회를 요청하게 만드는 방법이 도구 호출이에요.

### 배우는 내용 (4쪽)

도구는 모델이 쓸 수 있게 이름과 설명을 알려 준 함수예요. 모델이 글로 답하는 대신 실행할 도구의 이름과 인자를 보내는 것을 도구 호출이라고 해요. 모델은 요청만 하고, 함수는 우리 코드에서 실행해요.

```mermaid
sequenceDiagram
    participant C as 내 코드
    participant M as 모델
    C->>M: 질문과 도구 설명
    M-->>C: tool_calls: get_price, {"product": "스프링노트"}
    Note over C: get_price("스프링노트") 실행
    C->>M: 지금까지의 대화 + 도구 결과
    M-->>C: 도구를 더 요청하지 않으면 이 글이 답
```

함수 두 개를 도구로 만들고, 이 순서를 반복하는 `run()`을 작성해요.

### 필요한 이유 (3, 13~14쪽)

같은 상품을 도구 없이 물었을 때와 도구를 함께 보냈을 때의 결과예요.

| 물어본 방법 | 모델이 받은 정보 | 답에 적힌 스프링노트 가격 |
| --- | --- | --- |
| 질문만 보내기 | 질문 | 3,000원 (틀림) |
| 도구와 함께 보내기 | 질문과 도구 설명, 코드가 `get_price`로 조회한 4500원 | 4500원 (맞음) |

도구를 써도 마지막 답은 모델이 써요. "스프링노트 두 개면 얼마예요?"를 같은 설정으로 세 번 물었더니 합계 9000원은 모두 맞았는데, 한 번은 한 개 가격을 "450이나요"라고 잘못 옮겨 적었어요. 결제 금액처럼 틀리면 안 되는 숫자는 모델이 쓴 글에서 가져오지 말고, 도구가 반환한 값을 화면에 따로 보여 줘요.

### 함수를 도구로 알려 주기 (5~8쪽)

`ollama.chat()`의 `tools=`에 함수를 넘기면, `ollama` 패키지가 함수를 읽어 모델에게 보낼 설명을 JSON으로 만들어요. 인자의 이름과 종류는 JSON 스키마라는 정해진 형식으로 적어요.

| 함수에 적은 것 | 모델이 받는 설명 |
| --- | --- |
| 함수 이름 `get_price` | `"name": "get_price"` |
| docstring의 첫 줄 | 도구가 하는 일을 적은 `description` |
| `Args:` 아래의 줄 | 인자에 무엇을 넣는지 적은 `description` |
| 타입 힌트 `str` | `"type": "string"` |

함수 안의 코드와 가격을 적은 딕셔너리는 모델에게 보내지 않아요. 모델은 설명만 읽고 언제 어떤 값을 넣어 도구를 쓸지 정하기 때문에, 설명이 부족하면 엉뚱한 값이 와요. 함수 이름을 `price`, 인자 이름을 `x`로 바꾸고 docstring까지 지웠더니 모델이 인자에 `'우리 문구 스프링노트'`를 넣었어요. 상품 목록에는 `'스프링노트'`라고 적혀 있어서, 이 값으로 실행하면 가격을 찾지 못해요. `get_price`처럼 상품 이름 세 개를 설명에 적어 두면 모델이 그중에서 골라 넣어요.

### 모델의 요청 읽고 실행하기 (9~11쪽)

도구를 알려 주고 물으면 답의 `content`가 비어 있고, 대신 `tool_calls`에 도구 이름과 인자가 들어 있어요. 이름 `'get_price'`는 문자열이라 함수처럼 바로 호출할 수 없어요. 그래서 이름과 함수를 짝지은 딕셔너리 `TOOLS`를 만들어 두고 `TOOLS[name](**args)`로 실행해요. `**args`는 `{"product": "스프링노트"}`를 `product="스프링노트"`로 풀어서 넣는 문법이에요.

### 답이 나올 때까지 반복하기 (12~16쪽)

도구를 실행한 결과는 `role`이 `tool`인 메시지로 대화에 추가해요. "스프링노트 두 개면 얼마예요?"라는 질문을 처리하면 `messages`에 메시지가 네 개 쌓여요.

| 맡은 쪽 | 하는 일 | 추가되는 메시지 | 전체 개수 |
| --- | --- | --- | :---: |
| 내 코드 | 고객의 질문을 넣어요 | `user` | 1 |
| 모델 | 메시지 1개를 읽고 `get_price`를 요청해요 | `assistant` (도구 요청) | 2 |
| 내 코드 | 함수를 실행해요 | `tool` (4500원) | 3 |
| 모델 | 메시지 3개를 읽고 글로 답해요 | `assistant` (답) | 4 |

모델은 앞에서 한 요청을 저장해 두지 않아서, 두 번째로 호출할 때 질문, 도구 요청, 도구 결과를 모두 다시 보내요. 도구 결과를 추가하지 않으면 모델은 가격을 알 수 없어서 같은 도구를 또 요청할 수 있어요.

도구를 몇 번 쓸지는 모델이 질문을 읽고 정해요. 토요일 운영 시간과 볼펜 가격을 함께 물으면 한 번에 도구 두 개를 요청하고, "안녕하세요!"에는 도구 없이 바로 답해요.

### 잘못된 요청 처리하기 (17~19쪽)

| 문제 | 그대로 두면 | 처리 방법 |
| --- | --- | --- |
| 모델이 도구를 계속 요청해요 | 반복문이 끝나지 않고, 유료 API라면 호출할 때마다 요금이 나와요 | `max_steps`번까지만 모델을 호출해요 |
| 등록하지 않은 도구를 요청해요 | `KeyError`로 프로그램이 멈춰요 | 실행하기 전에 `TOOLS`에 있는지 확인해요 |
| 인자 이름이 틀려요 | `TypeError`로 프로그램이 멈춰요 | `try` 안에서 실행하고, 오류 메시지를 도구 결과로 보내요 |

도구를 실행하지 못했을 때도 이유를 적어 도구 결과로 보내면, 모델이 그 글을 읽고 다른 도구를 요청하거나 답할 수 없다고 고객에게 안내할 수 있어요.

### 실무에서 쓰는 방식 (21쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 모델이 보낸 인자를 검사하지 않고 실행하기 | 실행하기 전에 개수, 날짜, 상품 번호의 범위를 코드로 검사해요 | 개수가 -3이면 합계가 -13500원으로 나와요 | 실습 5번에서 개수 검사 추가하기 |
| 필요한 값을 모두 모델에게 받기 | 고객 번호처럼 서버가 이미 아는 값은 로그인 정보에서 가져와요 | 모델이 다른 고객의 번호를 넣으면 남의 주문이 조회돼요 | [LLM 운영 4강](../173-guardrails)에서 고객 번호를 확인하는 도구 만들기 |
| 도구가 끝날 때까지 기다리기 | 도구마다 제한 시간을 정하고, 넘으면 실패했다는 글을 보내요 | 재고 조회 하나가 늦어지면 고객은 답을 받지 못해요 | [LLM API와 프롬프팅 7강](../232-llm-call-failures)에서 배운 제한 시간 넣기 |
| 실행 기록을 화면에만 출력하기 | 질문마다 도구 이름, 인자, 결과, 호출 횟수를 저장해요 | 틀린 답이 도구 때문인지 모델 때문인지 찾지 못해요 | [LLM 운영 2강](../171-tracing-logs)에서 단계마다 기록 남기기 |

[OpenAI의 함수 호출 안내](https://developers.openai.com/api/docs/guides/function-calling)에서도 이미 아는 값을 모델에게 채우게 하지 말라고 해요. 한 번에 알려 주는 함수는 20개보다 적게 두라고도 권해요. 도구 설명도 모델을 호출할 때마다 입력 토큰으로 계산되니, 쓰지 않는 도구는 `TOOLS`에서 빼 둬요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 가격표를 프롬프트에 붙이기 | 코드가 짧고 모델을 한 번만 호출해요 | 상품이 많으면 토큰이 늘고, 표를 고치지 않으면 옛 가격으로 답해요 |
| 코드에서 먼저 조회한 결과를 붙이기 | 조회를 빠뜨리지 않고 모델을 한 번만 호출해요 | 어떤 질문에 무엇을 조회할지 코드에 미리 정해 둬야 해요 |
| 도구 호출 | 질문에 맞는 조회를 모델이 고르고, 여러 조회를 이어서 해요 | 도구를 쓰면 모델을 두 번 이상 호출하고, 모델이 필요한 도구를 요청하지 않을 수도 있어요 |

### 선택 기준 (21쪽)

- 가격, 재고, 주문 상태처럼 모델이 모르거나 계속 바뀌는 값은 도구로 조회해요.
- 모든 질문에 같은 조회가 필요하면 도구로 만들지 않고, 코드에서 먼저 조회한 결과를 프롬프트에 붙여요.
- 주문이나 취소처럼 데이터를 바꾸는 일은 실행하기 전에 사람이 확인하게 해요. [5강](../157-mcp-client-security)에서 만들어요.
- 인사, 문장 다듬기, 대화에 있는 글의 요약에는 도구가 필요 없어요.

모델 회사마다 다른 도구 호출 형식은 [도구 호출 API로 직접 짜기](https://axroadmap.com/ax/tool-calling/)에서 비교해요.

## 실습

LLM API와 프롬프팅 2강에서 만든 `llm-shop` 폴더를 이어서 써요. [src](./src)에 있는 파이썬 파일 네 개를 `llm-shop` 바로 아래에 넣고, 명령도 이 폴더에서 실행해요. RAG 과목에서 쓰던 `llm-shop/src` 안에는 넣지 마세요.

### 1. 도구 설명 확인하기 (5~7쪽)

[shop_tools.py](./src/shop_tools.py)에 `get_price`와 `get_hours`가 있어요.

```python
def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요.

    Args:
        product: 상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요.
    """
    if product not in PRICES:
        return f"'{product}'은(는) 상품 목록에 없어요."
    return f"{product}은(는) {PRICES[product]}원이에요."
```

[schema.py](./src/schema.py)를 실행하면 `get_price`가 어떤 설명으로 바뀌는지 볼 수 있어요. 모델을 호출하지 않으니 Ollama가 꺼져 있어도 돼요.

```bash
uv run schema.py
```

```
{
  "type": "function",
  "function": {
    "name": "get_price",
    "description": "상품 이름을 받아 가격을 알려 줘요.",
    "parameters": {
      "type": "object",
      "required": [
        "product"
      ],
      "properties": {
        "product": {
          "type": "string",
          "description": "상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요."
        }
      }
    }
  }
}
```

docstring의 첫 줄과 `Args:` 줄을 고치고 다시 실행해서 어느 `description`이 바뀌는지 찾아보세요. 확인한 뒤에는 원래대로 고쳐 두세요.

### 2. 모델의 요청 보기 (9~10쪽)

[one_step.py](./src/one_step.py)는 도구 두 개를 알려 주고 "스프링노트 얼마예요?"를 한 번만 물어요.

```bash
uv run one_step.py
```

```
답 글자: ''
호출하려는 도구: get_price {'product': '스프링노트'}
```

답 글자는 비어 있고, 모델이 실행해 달라고 한 도구와 인자만 왔어요. 이 파일에는 함수를 실행하는 줄이 없어서 가격은 아직 나오지 않아요.

### 3. 답이 나올 때까지 반복하기 (12~16쪽)

[agent_loop.py](./src/agent_loop.py)의 `run()`에 오늘 배운 순서가 모두 들어 있어요. 아래에는 실행 기록을 출력하는 줄을 빼고 옮겼어요.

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
    return "도구를 너무 많이 호출해서 멈췄어요."
```

- 모델의 답은 도구 요청이 있든 없든 `messages`에 추가해요. 다음에 호출할 때 모델이 앞에서 무엇을 요청했는지 읽어야 하기 때문이에요.
- `tool_calls`가 비어 있으면 모델이 글로 답한 것이니, 그 글을 최종 답으로 반환하고 끝내요.
- 모델을 `max_steps`번 호출해도 글로 된 답이 나오지 않으면 안내 문장을 반환해요.

```bash
uv run agent_loop.py
```

```
질문: 스프링노트 두 개면 얼마예요?
  [1단계] get_price({'product': '스프링노트'}) → 스프링노트은(는) 4500원이에요.
답: 스프링노트 하나는 450이나요, 따라서 두 개는 4500원 × 2 = 9000원이에요.

질문: 토요일엔 수령 창구 몇 시까지 해요? 볼펜 가격도 알려 주세요.
  [1단계] get_hours({'day': '주말'}) → 오전 10시부터 오후 8시까지
  [1단계] get_price({'product': '볼펜'}) → 볼펜은(는) 5000원이에요.
답: 토요일엔 수령 창구는 오전 10시부터 오후 8시까지 운영이에요. 볼펜은 5000원이에요.

질문: 미니 스프링노트 있어요?
  [1단계] get_price({'product': '미니 스프링노트'}) → '미니 스프링노트'은(는) 상품 목록에 없어요.
답: 죄송합니다만, '미니 스프링노트'는 현재 상품 목록에 없습니다. 가능한 상품은 형광펜, 스프링노트, 볼펜입니다. 다른 상품이 필요하신가요? 😊

질문: 안녕하세요!
답: 안녕하세요! 어떻게 도와드릴까요? 😊
```

- **스프링노트 두 개**: 도구 결과는 4500원인데 모델은 한 개 가격을 "450이나요"라고 적었어요. 합계 9000원은 맞고, 다시 실행했을 때는 "스프링노트 하나는 4500원이므로"라고 바르게 적었어요. 여러분이 실행한 답도 이 글과 다를 수 있어요.
- **토요일과 볼펜**: 모델이 `[1단계]`에서 도구 두 개를 함께 요청했어요. 질문의 "토요일"은 `get_hours` 설명에 적힌 "주말"로 바꿔 넣었어요.
- **미니 스프링노트**: 도구 결과에는 목록에 없다는 말만 있어요. 답에 나온 상품 세 개는 `get_price`의 인자 설명에 적힌 이름이에요. 상품을 추가하거나 빼면 도구 설명도 함께 고쳐야 해요.
- **인사**: 도구를 요청하지 않고 바로 답했어요.

### 4. 잘못된 요청이 와도 계속 실행하기 (18~19쪽)

지금 코드는 없는 도구를 요청받아도 계속 실행되지만, 인자 이름이 틀리면 멈춰요. 두 경우를 모두 처리하는 함수를 `shop_tools.py` 맨 아래에 추가해요.

```python
def run_tool(name: str, args: dict) -> str:
    """요청받은 도구를 실행해요. 실행하지 못하면 이유를 글로 반환해요."""
    if name not in TOOLS:
        return f"{name}이라는 도구는 없어요."
    try:
        return TOOLS[name](**args)
    except TypeError as e:
        return f"인자가 잘못됐어요: {e}"
```

`try_tool.py`를 새로 만들어 모델을 호출하지 않고 시험해요.

```python
from shop_tools import run_tool

print(run_tool("get_price", {"product": "스프링노트"}))
print(run_tool("get_product", {}))
print(run_tool("get_price", {"name": "스프링노트"}))
```

```bash
uv run try_tool.py
```

```
스프링노트은(는) 4500원이에요.
get_product이라는 도구는 없어요.
인자가 잘못됐어요: get_price() got an unexpected keyword argument 'name'
```

세 줄이 모두 나오면 `agent_loop.py`의 `if name not in TOOLS:`부터 네 줄을 `result = run_tool(name, args)` 한 줄로 바꾸고, 맨 위의 `import`에 `run_tool`을 추가해요.

### 5. 변형: 합계 도구 추가하기 (20쪽)

`shop_tools.py`의 `TOOLS` 위에 합계를 계산하는 함수를 적고, `TOOLS`에 `"get_total": get_total`을 추가해요.

```python
def get_total(product: str, count: int) -> str:
    """상품 이름과 개수를 받아 합계 금액을 계산해요. 여러 개의 값을 물으면 이 도구를 써요.

    Args:
        product: 상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요.
        count: 개수
    """
    if product not in PRICES:
        return f"'{product}'은(는) 상품 목록에 없어요."
    return f"{product} {count}개는 {PRICES[product] * count}원이에요."
```

`agent_loop.py`의 질문을 "스프링노트 3개랑 형광펜 2개면 각각 얼마예요?"로 바꿔 실행해요.

```
  [1단계] get_total({'product': '스프링노트', 'count': 3}) → 스프링노트 3개는 13500원이에요.
  [1단계] get_total({'product': '형광펜', 'count': 2}) → 형광펜 2개는 8000원이에요.
답: 스프링노트 3개는 13500원이고, 형광펜 2개는 8000원이에요.
```

모델이 곱하지 않고, `get_total`이 계산한 합계를 답에 적었어요. 이제 개수에 음수를 넣어 봐요. `try_tool.py`에 아래 줄을 넣고 실행하면 `스프링노트 -3개는 -13500원이에요.`가 나와요.

```python
print(run_tool("get_total", {"product": "스프링노트", "count": -3}))
```

`get_total`에 `count`가 1보다 작으면 "개수는 1개 이상이어야 해요."를 반환하는 두 줄을 추가하고 다시 실행해 보세요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `ollama.chat(..., tools=[함수, …])` | 함수를 도구로 알려 주고 묻기 |
| `response.message.tool_calls` | 모델이 요청한 도구 목록 읽기 |
| `call.function.name`, `call.function.arguments` | 도구 이름과 인자 딕셔너리 꺼내기 |
| `TOOLS[name](**args)` | 이름에 맞는 함수를 찾아 인자를 넣고 실행하기 |
| `{"role": "tool", "tool_name": 이름, "content": 결과}` | 도구를 실행한 결과를 대화에 추가하기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `error: Failed to spawn`과 `No such file or directory` | 파일이 다른 폴더에 있어요 | `llm-shop` 바로 아래에 파일 네 개를 넣고 그 폴더에서 실행해요 |
| `ConnectionError: Failed to connect to Ollama.` | Ollama가 꺼져 있어요 | macOS는 `brew services start ollama`, Windows는 시작 메뉴에서 Ollama를 켜요 |
| `KeyError: 'get_hours'` | 등록하지 않은 도구 이름으로 함수를 찾았어요 | `TOOLS`에 도구를 추가하고, 실행하기 전에 `if name not in TOOLS:`로 확인해요 |
| `TypeError: get_price() got an unexpected keyword argument 'name'` | 모델이 인자 이름을 다르게 보냈어요 | 4번 실습의 `run_tool()`로 실행하고, `Args:`에 인자 설명을 적어요 |
| 모델이 도구를 요청하지 않고 가격을 지어내요 | 도구 설명이 질문과 맞지 않거나 비어 있어요 | docstring 첫 줄에 언제 쓰는 도구인지 적어요 |
| 모델이 같은 도구를 계속 요청해요 | 도구 결과를 `messages`에 추가하지 않았어요 | `role`이 `tool`인 메시지를 추가하는 줄이 있는지 확인해요 |

## 강사용

<details>
<summary>응답 다시 받기, 파일 구조, 버전</summary>

```bash
uv run --with ollama tools/gen_responses.py
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides tool-calling-slides.html
node ../tools/export.js slides tool-calling-slides.pdf
```

- `gen_responses.py`는 README의 출력(`153-01`~`153-03`), `gen_slides_extra.py`는 슬라이드에만 쓰는 출력(`153-04`~`153-12`)을 `tools/out`에 저장해요. 슬라이드 원본은 `tools/gen.py`, 함께 쓰는 그리기 도구는 `../tools/llmdeck.py`예요.
- 응답은 2027년 1월 2일에 CPU 4개짜리 리눅스 서버(GitHub Actions)의 Ollama 0.40.25에서 받았어요. 스프링노트 두 개 질문은 `153-03`, `153-07`, 따로 한 번 더 실행한 기록까지 세 번이고, "450이나요"는 `153-03`에만 있어요.
- 4번 실습의 출력과 `-13500원`은 모델 없이 Python 3.13에서 실행한 결과예요.
- `schema.py`가 쓰는 `convert_function_to_tool`은 `ollama` 패키지 안쪽의 함수(`ollama._utils`)예요. 패키지 버전이 바뀌면 이 파일부터 실행해 확인해요.
- 2026년 12월에 클라우드 작업 컴퓨터에서 예전 예제로 실행했을 때는 `get_total`을 추가해도 모델이 `get_price`를 두 번 요청해 직접 곱했어요. 어느 도구를 고르는지는 실행할 때마다 확인해요.
- 확인한 문서(2027년 1월 3일): [OpenAI의 함수 호출 안내](https://developers.openai.com/api/docs/guides/function-calling). 20개는 엄격한 제한이 아니라 가볍게 권하는 숫자라고 적혀 있어요.
- 클라우드 API의 도구 호출 형식, 답을 조금씩 받으면서 도구를 호출하는 방법, 도구를 동시에 실행하는 방법은 다루지 않아요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 9강 · 문서가 바뀔 때 색인 맞추기](../233-rag-index-sync) · [커리큘럼](../README.md) · [다음: 도구 호출과 MCP 2강 · MCP는 왜 생겼나 →](../154-mcp-why)

<!-- /curriculum:nav -->
