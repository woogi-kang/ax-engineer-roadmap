## 모델이 도구를 직접 실행할까요?

고객이 “주문 `O-22` 반품은 언제 수거해요?”라고 물었어요. 모델은 반품 목록과 수거 일정을 조회하는 도구 두 개를 쓸 수 있어요. 아래 도해에서 상황과 공급사를 바꿔 가며, 한 단계씩 누가 무엇을 보내는지 따라가 보세요.

<!-- visual -->

모델은 도구를 실행하지 않아요. **“이 도구를 이 인자로 불러 주세요”라는 요청만 응답에 담아요.** 실제 실행, 권한 확인, 결과 기록은 앱 코드가 맡아요. 앱은 결과를 다음 요청에 붙여 다시 보내고, 모델은 그걸 읽고 다음 도구를 고르거나 답을 써요. 이 왕복을 도구 호출(tool calling, function calling이라고도 해요) 루프라고 불러요.

[AI 에이전트와 도구 호출](/ax/agents/)에서는 이 루프 앞에 예산과 허용 목록 같은 가드를 세워요. 이번 강의는 그 앞 단계예요. 공급사 API로 루프를 직접 짤 때 메시지가 어떤 모양으로 오가는지, 도구 정의를 어떻게 써야 모델이 맞는 도구를 고르는지 봐요.

---

## 1. 도구 호출 루프에서 자주 생기는 실패 네 가지

1. **결과를 짝 없이 보내요** · Anthropic 문서는 `tool_result`가 해당 `tool_use` 바로 다음 메시지에 와야 하고, 내용 배열에서도 텍스트보다 앞에 둬야 한다고 적어요. 모델이 도구 세 개를 한 번에 불렀는데 결과를 두 개만 붙이거나 메시지를 나눠 보내면 요청이 거부되거나 이후 병렬 호출이 줄어요.
2. **인자를 그대로 실행해요** · OpenAI 응답의 `arguments`는 JSON 문자열이라 파싱이 실패할 수 있어요. 엄격 모드(strict)를 켜면 스키마에 맞는 인자가 오지만, 스키마가 맞다고 그 주문이 고객 것이라는 뜻은 아니에요. 형식 검사와 업무 규칙 검사는 앱 코드에서 따로 해요.
3. **오류를 숨기거나 루프를 끊어요** · 도구가 실패했을 때 예외를 던져 루프 전체를 끝내면, 모델이 인자를 고쳐 다시 시도할 기회가 사라져요. 반대로 권한 오류까지 모델에게 “다시 해 보세요”로 돌려주면 다른 주문 번호를 넣어 보는 시도가 이어져요. 어떤 오류를 모델에게 보여 주고 어떤 오류에서 멈출지 미리 나눠요.
4. **도구 설명이 짧거나 도구가 너무 많아요** · Anthropic 문서는 도구 설명을 “도구 성능에서 단연 가장 중요한 요소”라고 적고, OpenAI 문서는 한 번에 넘기는 함수를 20개 미만으로 두라고 권해요(엄격한 한도는 아니라고 밝혀요). 설명이 “반품 조회”뿐이면 모델은 비슷한 도구 사이에서 잘못 골라요.

---

## 2. 루프의 구조와 공급사별 메시지 모양

```mermaid
flowchart TD
    U["사용자 질문 + 도구 정의 목록"] --> M["모델 호출"]
    M --> S{"응답이 멈춘 까닭은?"}
    S -->|답을 끝냄| A["최종 답변"]
    S -->|잘림 · 거절| H
    S -->|도구 호출| V["앱 코드: 인자 형식 검사 · 권한 검사"]
    V -->|형식 오류 · 없는 ID| E["오류 결과를 모델에 돌려줌\n(Anthropic is_error)"]
    V -->|권한 오류 · 쓰기 도구| H["루프를 멈추고 담당자 인계"]
    V -->|통과| X["도구 실행"]
    X --> R["결과를 대화에 붙임"]
    E --> M
    R --> M
```

같은 루프를 두 공급사가 다른 이름으로 불러요. 아래는 2026-12-19에 각 공식 문서에서 확인한 이름이에요. OpenAI는 새 프로젝트에 Responses API를 권하고(Chat Completions도 계속 지원한다고 밝혀요), 표의 OpenAI 칸은 Responses API 기준이에요.

| 무엇을 | Anthropic Messages API | OpenAI Responses API |
| :--- | :--- | :--- |
| 도구 정의 | `tools`에 `name`, `description`, `input_schema` | `tools`에 `type: "function"`, `name`, `description`, `parameters` |
| 모델이 부를 때 | `stop_reason: "tool_use"`와 `tool_use` 블록(`id`, `name`, `input` 객체) | `function_call` 항목(`call_id`, `name`, `arguments` JSON 문자열) |
| 답이 끝까지 오지 않았을 때 | `stop_reason`이 `max_tokens`(길이 한도에 걸려 잘림)나 `refusal`(거절) | 응답의 `status`가 `incomplete`이고 `incomplete_details.reason`에 까닭이 있어요 |
| 결과 돌려주기 | 모델 응답을 그대로 붙인 뒤, 다음 `user` 메시지에 `tool_result`(`tool_use_id`, `content`), 실패면 `is_error: true` | 모델이 낸 `function_call` 항목을 다음 입력에 다시 넣고 그 뒤에 `function_call_output`(`call_id`, `output`) |
| 도구 쓰기 강제 | `tool_choice`: `auto`, `any`, `tool`(이름 지정), `none` | `tool_choice`: `auto`, `required`, 이름 지정, `none` |
| 병렬 호출 끄기 | `tool_choice` 안에 `disable_parallel_tool_use: true` | `parallel_tool_calls: false` |
| 인자를 스키마에 맞추기 | 도구 정의에 `strict: true` | 도구 정의에 `strict: true`(Responses는 가능하면 기본으로 엄격 모드를 적용해요). 모든 객체에 `additionalProperties: false`, 모든 필드를 `required`에 넣고 선택값은 `null`을 허용해요 |

### `tool_choice`는 언제 바꿀까요?

도구를 넘기면 기본값은 `auto`예요. 대부분의 상담 루프는 이 값으로 충분해요.

| 값 | 모델이 하는 일 | 반품 상담에서 쓰는 예 |
| :--- | :--- | :--- |
| `auto` | 도구를 부를지, 바로 답할지 스스로 골라요 | 인사말에는 바로 답하고, “언제 수거해요?”에는 조회 도구를 불러요 |
| `any`(OpenAI는 `required`) | 도구를 하나 이상 꼭 불러요. 어느 도구인지는 모델이 골라요 | 첫 요청에서 반품 목록이나 규정 가운데 하나는 반드시 조회하게 해요 |
| `tool`(이름 지정) | 적어 준 도구를 꼭 불러요 | 문의 글에서 주문 번호와 사유를 뽑아 정해진 도구의 인자로 받아요 |
| `none` | 도구를 부르지 못하고 글로만 답해요 | 조회 횟수를 다 썼을 때, 지금까지 나온 결과로만 정리하게 해요 |

`any`를 루프의 모든 요청에 걸면 조회가 끝나도 모델이 답을 쓰지 못해요. 첫 요청에만 걸고 그다음부터는 `auto`로 돌려놓아요.

두 가지를 더 기억해요.

- Anthropic 문서에 따르면 일부 최신 모델은 `tool_choice`의 `any`와 `tool`을 받지 않고 400 오류를 돌려줘요. 그때는 `auto`에 프롬프트 지시를 더하거나, 엄격 도구 사용이나 구조화 출력으로 대신하라고 안내해요. 쓰는 모델에서 먼저 확인해요.
- 도구 정의는 매 요청에 입력 토큰으로 들어가고 과금돼요. 두 공급사 문서 모두 이 점을 적어 둬요. 도구를 늘리면 비용과 지연도 같이 늘어요. 비용을 줄이는 방법은 [비용 한도와 사용량 통제](/ax/cost-control/)의 프롬프트 캐싱 절에서 다뤄요.

### 직접 짠 루프 한 벌

아래는 Anthropic Python SDK로 쓴 최소 루프예요. 문서의 루프 설명(`stop_reason`이 `tool_use`인 동안 도구를 실행하고, 응답 내용을 그대로 붙이고, 결과를 붙여 같은 `tools`로 다시 요청)을 옮기고, 답으로 내보내도 되는 때를 `end_turn` 하나로 좁혔어요. 실제 API로 실행해 보지는 않았고, 바로 아래의 가짜 응답으로 돌려 확인했어요(`anthropic` 2.24.0, 2026-12-22). `MODEL`은 공급사 문서에 있는 현재 모델 이름으로 바꿔요. 파일 이름은 `loop.py`로 저장해요.

```python
import json
import anthropic

client = anthropic.Anthropic()  # ANTHROPIC_API_KEY 환경 변수를 읽어요
MODEL = "공급사 문서의 모델 이름"
MAX_STEPS = 4  # 루프 상한은 프롬프트가 아니라 코드에서 정해요

def run(question: str, tools: list[dict], execute) -> str:
    messages = [{"role": "user", "content": question}]
    for _ in range(MAX_STEPS):
        resp = client.messages.create(
            model=MODEL, max_tokens=1024, tools=tools, messages=messages
        )
        if resp.stop_reason == "end_turn":
            return "".join(b.text for b in resp.content if b.type == "text")
        if resp.stop_reason != "tool_use":
            # 잘린 답(max_tokens)이나 거절(refusal)은 고객에게 보내지 않고 멈춰요
            raise RuntimeError(f"stopped: {resp.stop_reason}")
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                ok, payload = execute(block.name, block.input)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(payload, ensure_ascii=False),
                    "is_error": not ok,
                })
        # 병렬 호출의 결과는 한 user 메시지에 모아서 보내요
        messages.append({"role": "user", "content": results})
    raise RuntimeError("max_steps_reached")  # 실제로는 인계 요약을 만들어요
```

### 답이 도중에 잘리면 어떻게 될까요?

`max_tokens=1024`에 걸려 모델의 글이 “반품 C는 7월 4일에 수거하고, 시간은”에서 끊겼어요. 루프가 `stop_reason != "tool_use"`면 모두 답으로 본다면 고객은 무엇을 받을까요? 먼저 예상한 뒤, `loop.py` 옆에 아래 파일을 `try_loop.py`로 저장하고 `python3 try_loop.py`로 돌려 보세요. 정해 둔 응답을 차례로 내는 가짜 클라이언트를 끼워서 API 키가 없어도 돌아가요. `anthropic` 패키지는 가상 환경을 켠 터미널에서 `uv pip install anthropic`으로 설치해요. uv 없이 준비했다면 `python -m pip install anthropic`을 쳐요.

```python
from types import SimpleNamespace as Fake
import loop

def reply(stop_reason, *blocks):
    return Fake(stop_reason=stop_reason, content=list(blocks))

def text(value):
    return Fake(type="text", text=value)

def use(id, name, **args):
    return Fake(type="tool_use", id=id, name=name, input=args)

def execute(name, args):  # 도구 자리에 둔 가짜예요
    return True, {"return_id": "C"} if name == "list_returns" else {"date": "7월 4일", "window": "오후 1시~4시"}

def show(title, *replies):
    queue = iter(replies)
    loop.client = Fake(messages=Fake(create=lambda **request: next(queue)))
    try:
        print(title, "| 답:", repr(loop.run("O-22 반품은 언제 수거해요?", [], execute)))
    except RuntimeError as error:
        print(title, "| 멈춤:", error)

show("정상",
     reply("tool_use", use("t1", "list_returns", order_id="O-22")),
     reply("tool_use", use("t2", "get_pickup_status", return_id="C")),
     reply("end_turn", text("7월 4일 오후 1시~4시에 수거해요.")))
show("잘림", reply("max_tokens", text("반품 C는 7월 4일에 수거하고, 시간은")))
show("거절", reply("refusal"))
```

```
정상 | 답: '7월 4일 오후 1시~4시에 수거해요.'
잘림 | 멈춤: stopped: max_tokens
거절 | 멈춤: stopped: refusal
```

이번에는 `loop.py`에서 `stop_reason`을 보는 두 `if`를 `if resp.stop_reason != "tool_use":` 하나로 바꾸고, 그때 글을 모아 `return`하게 해서 다시 돌려요.

```
정상 | 답: '7월 4일 오후 1시~4시에 수거해요.'
잘림 | 답: '반품 C는 7월 4일에 수거하고, 시간은'
거절 | 답: ''
```

쓰다 만 문장과 빈 글이 정상 답으로 나가요. 오류가 나지 않아서 로그만 봐서는 알기 어려워요. Anthropic 문서는 모델이 답을 쓰기 전에 생각하는 토큰(thinking)도 `max_tokens`에 들어간다고 적어요. 그래서 답이 짧아도 한도에 걸릴 수 있어요. 잘렸다면 `max_tokens`를 늘려 다시 부르고, 거절이면 담당자에게 넘겨요(확인일 2026-12-22).

`execute`가 권한 오류를 만나면 `(False, ...)`를 돌려주지 말고 루프 밖으로 멈춰야 해요. 그 부분이 [AI 에이전트와 도구 호출](/ax/agents/)의 `ToolGuard`와 인계 요약이에요.

---

## 3. 모델이 맞는 도구를 고르게 쓰는 법

### 설명은 길게, 인자는 좁게

Anthropic 문서는 도구 하나에 적어도 서너 문장으로 무엇을 하는지, 언제 쓰고 언제 쓰지 말아야 하는지, 각 인자가 무슨 뜻인지, 어떤 한계가 있는지 적으라고 해요. OpenAI 문서는 “인턴 테스트”를 제안해요. 모델이 받는 설명만 보고 사람이 이 함수를 바로 쓸 수 있는지 확인하라는 거예요.

```json
{
  "name": "get_pickup_status",
  "description": "반품 한 건의 택배 수거 일정(택배사, 날짜, 시간대)을 조회해요. 읽기 전용이에요. return_id는 list_returns 결과의 return_id 값이고, 주문 번호(O-로 시작)를 넣으면 찾지 못해요. 반품 접수나 취소에는 쓰지 않아요.",
  "input_schema": {
    "type": "object",
    "properties": {
      "return_id": { "type": "string", "description": "list_returns가 돌려준 반품 ID. 예: C" }
    },
    "required": ["return_id"],
    "additionalProperties": false
  },
  "strict": true
}
```

### 코드가 이미 아는 값은 모델에게 맡기지 않아요

OpenAI 문서는 코드가 이미 아는 인자를 모델이 채우게 하지 말라고 해요. 로그인한 고객 번호(`customer_id`)를 도구 인자로 열어 두면, 프롬프트 인젝션 한 줄로 다른 고객 번호가 들어올 수 있어요. 고객 번호는 앱이 인증 정보에서 꺼내 서버에 따로 넘기고, 서버가 주문 주인과 대조해요. `labs/07-agents-and-mcp`의 `MCPServer.handle_request(request, *, caller_customer_id)`가 이렇게 나뉘어 있어요.

### 도구 결과도 모델이 읽는 글이에요

Anthropic의 「에이전트용 도구 쓰기」 글(2025-09-11)은 API를 그대로 감싸기보다 업무 흐름을 묶은 도구를 만들고, 내부 ID보다 사람이 읽는 이름을 돌려주고, 결과가 길면 잘라 주고, 오류 메시지에는 다음에 무엇을 하면 되는지 적으라고 해요. 도해의 “도구 오류” 상황에서 오류 결과에 “`list_returns`로 받은 `return_id`를 넣어 주세요”라고 적자 모델이 바로 인자를 고쳐요.

---

## 4. 오류를 어디로 보낼지 나누기

| 오류 종류 | 예 | 모델에게 돌려줄까요? | 이유 |
| :--- | :--- | :--- | :--- |
| 인자 형식 · 없는 ID | `get_pickup_status("O-22")` | 돌려줘요(`is_error: true`) | 모델이 인자를 고쳐 다시 부를 수 있어요 |
| 일시 장애 | 택배사 API 타임아웃 | 앱이 정한 횟수만 재시도하고, 넘으면 멈춰요 | 모델이 같은 호출을 반복해도 나아지지 않아요 |
| 권한 · 소유권 | 다른 고객 주문 `O-99` | 돌려주지 않고 멈춰요 | 다른 번호로 바꿔 보는 시도를 막아요 |
| 금지된 쓰기 | `cancel_return` 호출 | 실행 전에 막고 인계해요 | 상태를 바꾸는 행동은 승인 흐름으로 가요 |

MCP 명세도 같은 구분을 둬요. 도구 실행 오류는 결과 안의 `isError: true`로 돌려주고 클라이언트가 모델에게 보여 주는 것이 좋다고(SHOULD) 적고, 알 수 없는 도구 같은 프로토콜 오류는 JSON-RPC `error`로 돌려준다고 적어요. 자세한 내용은 [AI 에이전트와 도구 호출](/ax/agents/)의 MCP 절에서 봐요.

### API를 직접 쓸까, 프레임워크를 쓸까

이 강의의 루프는 30줄 남짓이에요. Anthropic의 「효과적인 에이전트 만들기」 글은 LLM API를 직접 쓰는 것부터 시작하라고 권하고, 프레임워크는 그 아래 프롬프트와 응답을 가려 디버깅을 어렵게 할 수 있다고 적어요. 대화 기록 저장, 승인에서 멈췄다 다시 이어 가기, 추적과 평가가 필요해지면 그때 [에이전트 프레임워크](/ax/agent-frameworks/) 강의에서 LangChain, LangGraph, LangSmith가 무엇을 대신해 주는지 비교해요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

1. 위 도해에서 세 상황을 끝까지 넘겨 보고 아래 표를 채워요. 공급사를 바꿔도 횟수는 같아요.

   | 상황 | 모델 호출 수 | 도구 실행 수 | 모델에게 돌아간 오류 |
   | :--- | :--- | :--- | :--- |
   | 정상 두 단계 | | | |
   | 도구 오류 뒤 고치기 | | | |
   | 병렬 호출 | | | |

2. 우리 팀 업무의 조회 도구 하나를 골라 **도구 정의서**를 써요. 칸은 이름, 설명(무엇을·언제 쓰고 언제 쓰지 않는지·한계), 인자와 각 인자의 뜻, 모델이 채우지 않을 값(고객 번호처럼 코드가 넣는 값), 오류마다 돌려줄지 멈출지예요.
3. 아래 두 설명 중 모델이 더 잘 고를 쪽을 고르고, 나머지 하나를 고쳐 써요.
   - A: “반품 조회”
   - B: “고객 주문 한 건에 걸린 반품 목록(반품 ID, 상품, 상태)을 돌려줘요. 읽기 전용이에요. 주문 번호는 O-로 시작해요. 수거 일정은 get_pickup_status로 따로 조회해요.”

<details>
<summary>풀이 확인하기</summary>

1. 정상 두 단계는 모델 호출 3번, 도구 실행 2번, 돌아간 오류 0건이에요. 도구 오류 뒤 고치기는 모델 호출 4번, 도구 실행 2번(실행 전에 막은 호출 1번은 빼요), 돌아간 오류 1건이에요. 병렬 호출은 모델 호출 2번, 도구 실행 2번, 오류 0건이에요. 병렬이면 두 결과를 한 메시지에 모아 보내서 왕복이 한 번 줄어요.
2. 답은 팀마다 달라요. 고객 번호, 담당자 ID, 오늘 날짜처럼 앱이 이미 아는 값이 인자에 들어 있으면 빼요.
3. B예요. A에는 무엇을 돌려주는지, 어떤 번호를 넣는지, 언제 다른 도구를 써야 하는지가 없어요.

</details>

---

## Tier 2 · 엔지니어링 트랙

이 강의에는 새 코드 랩이 없어요. `labs/07-agents-and-mcp`의 코드를 API 루프 관점에서 다시 읽어요.

1. `labs/07-agents-and-mcp/solution/mcp_server.py`의 `TOOL_DEFINITIONS` 세 개를 Anthropic `tools` 형식으로 바꿔 써요. MCP의 `inputSchema`가 어느 칸으로 가는지 확인해요.
2. `labs/07-agents-and-mcp/solution/agent_loop.py`의 `ToolGuard.validate()`가 위 루프의 어느 줄 앞에 들어가야 하는지 표시해요.
3. 표준 라이브러리만으로 `execute(name, args)`를 써요. 반환값은 `(ok, payload)`이고, 권한 오류는 예외로 루프를 멈춰요. 조건은 아래와 같아요.
   - 알 수 없는 도구면 `(False, {"error": "unknown_tool"})`
   - `get_pickup_status`에 `O-`로 시작하는 값이 오면 `(False, {"error": "return_id에 주문 번호가 들어왔어요. list_returns 결과의 return_id를 넣어 주세요."})`
   - 서버가 `-32003`을 돌려주면 `PermissionError`를 일으켜요.

<details>
<summary>1번 풀이 예시</summary>

`inputSchema`는 이름만 `input_schema`로 바뀌고 안의 내용은 그대로예요. `labs/07-agents-and-mcp/solution/` 폴더에서 `to_anthropic.py`로 저장해 돌려요.

```python
import json
from mcp_server import TOOL_DEFINITIONS

tools = [
    {"name": t["name"], "description": t["description"], "input_schema": t["inputSchema"]}
    for t in TOOL_DEFINITIONS
]
print(json.dumps(tools[1], ensure_ascii=False, indent=2))
```

출력의 첫 네 줄이에요.

```
{
  "name": "get_pickup_status",
  "description": "Retrieve courier pickup schedule for a return request (read-only).",
  "input_schema": {
```

설명이 한 문장뿐이에요. 3절의 기준으로 보면 언제 쓰지 않는지, `return_id`를 어디서 얻는지가 빠져 있으니 옮기면서 함께 고쳐요.

</details>

<details>
<summary>2번 풀이 예시</summary>

`execute(block.name, block.input)`을 부르는 줄 바로 앞이에요. 도구를 실행하기 전에 막아야 해요. 실행한 뒤에 검사하면 이미 취소된 반품을 되돌려야 해요.

```python
            if block.type == "tool_use":
                call = ToolCallRequest(block.name, block.input)
                allowed, reason = guard.validate(call, seen)
                if not allowed:
                    raise RuntimeError(reason)  # 실행하지 않고 인계해요
                ok, payload = execute(block.name, block.input)
                if ok:
                    seen.add(guard.canonical_key(call))
```

`agent_loop.py`를 불러와야 하니 `loop.py`와 `try_loop.py`를 `labs/07-agents-and-mcp/solution/` 폴더에 복사해 거기서 고치고 돌려요. `loop.py` 맨 위에 `from agent_loop import ToolCallRequest, ToolGuard`를, `messages`를 만든 다음 줄에 `guard, seen = ToolGuard(), set()`을 더해요. `cancel_return`을 부르는 응답을 넣으면 `blocked_allowlist`, 같은 조회를 두 번 부르는 응답을 넣으면 `blocked_duplicate`로 멈춰요.

</details>

<details>
<summary>3번 풀이 예시</summary>

`labs/07-agents-and-mcp/solution/` 폴더 안에 `execute_demo.py`로 저장해요. `mcp_server.py`와 같은 폴더에 있어야 첫 줄의 `import`가 돼요. 다른 폴더에서 만들면 `ModuleNotFoundError: No module named 'mcp_server'`가 나요.

```python
from mcp_server import MCPServer

server = MCPServer()
KNOWN = {"list_returns", "get_pickup_status", "get_policy_summary"}

def execute(name: str, args: dict, *, customer_id: str):
    if name not in KNOWN:
        return False, {"error": "unknown_tool"}
    if name == "get_pickup_status" and str(args.get("return_id", "")).startswith("O-"):
        return False, {"error": "return_id에 주문 번호가 들어왔어요. list_returns 결과의 return_id를 넣어 주세요."}
    resp = server.handle_request(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}},
        caller_customer_id=customer_id,
    )
    if "error" in resp:
        if resp["error"]["code"] == -32003:
            raise PermissionError("forbidden")
        return False, {"error": resp["error"]["message"]}
    if resp["result"].get("isError"):
        return False, resp["result"]
    return True, resp["result"]["structuredContent"]

if __name__ == "__main__":
    print(execute("cancel_return", {"return_id": "A"}, customer_id="C-100"))
    print(execute("get_pickup_status", {"return_id": "O-22"}, customer_id="C-100"))
    print(execute("get_pickup_status", {"return_id": "C"}, customer_id="C-100"))
    try:
        execute("list_returns", {"order_id": "O-99"}, customer_id="C-100")
    except PermissionError as error:
        print("멈춤:", error)
```

레포 맨 위 폴더에서 아래처럼 돌려요.

```bash
cd labs/07-agents-and-mcp/solution
python3 execute_demo.py
```

```
(False, {'error': 'unknown_tool'})
(False, {'error': 'return_id에 주문 번호가 들어왔어요. list_returns 결과의 return_id를 넣어 주세요.'})
(True, {'return_id': 'C', 'order_id': 'O-22', 'carrier': 'CJ대한통운', 'scheduled_date': '2026-07-04', 'window': '오후 1시~4시'})
멈춤: forbidden
```

`customer_id`는 키워드 인자로만 받아서 모델이 만든 `args`로는 바꿀 수 없어요. 2절의 루프는 `execute(block.name, block.input)`으로 부르니, `functools.partial(execute, customer_id=로그인한_고객_번호)`로 고객 번호를 묶어서 넘겨요.

</details>

---

## 공식 문서

- [Anthropic 도구 사용 개요 (tool_use, tool_result, 클라이언트·서버 도구)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [Anthropic 도구 정의와 tool_choice](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)
- [Anthropic 응답이 멈춘 까닭(stop_reason)](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [Anthropic 도구 호출 결과 다루기](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)
- [Anthropic 병렬 도구 사용](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)
- [Anthropic 엄격 도구 사용](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use)
- [OpenAI 함수 호출](https://developers.openai.com/api/docs/guides/function-calling)
- [OpenAI Responses API로 옮기기](https://developers.openai.com/api/docs/guides/migrate-to-responses)
- [Anthropic 「에이전트용 도구 쓰기」](https://www.anthropic.com/engineering/writing-tools-for-agents)
- [Anthropic 「효과적인 에이전트 만들기」](https://www.anthropic.com/research/building-effective-agents)
