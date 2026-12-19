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
    M --> S{"응답에 도구 호출이 있나?"}
    S -->|없음| A["최종 답변"]
    S -->|있음| V["앱 코드: 인자 형식 검사 · 권한 검사"]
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
| 결과 돌려주기 | 모델 응답을 그대로 붙인 뒤, 다음 `user` 메시지에 `tool_result`(`tool_use_id`, `content`), 실패면 `is_error: true` | 모델이 낸 `function_call` 항목을 다음 입력에 다시 넣고 그 뒤에 `function_call_output`(`call_id`, `output`) |
| 도구 쓰기 강제 | `tool_choice`: `auto`, `any`, `tool`(이름 지정), `none` | `tool_choice`: `auto`, `required`, 이름 지정, `none` |
| 병렬 호출 끄기 | `tool_choice` 안에 `disable_parallel_tool_use: true` | `parallel_tool_calls: false` |
| 인자를 스키마에 맞추기 | 도구 정의에 `strict: true` | 도구 정의에 `strict: true`(Responses는 가능하면 기본으로 엄격 모드를 적용해요). 모든 객체에 `additionalProperties: false`, 모든 필드를 `required`에 넣고 선택값은 `null`을 허용해요 |

두 가지를 더 기억해요.

- Anthropic 문서에 따르면 일부 최신 모델은 `tool_choice`의 `any`와 `tool`을 받지 않고 400 오류를 돌려줘요. 그때는 `auto`에 프롬프트 지시를 더하거나, 엄격 도구 사용이나 구조화 출력으로 대신하라고 안내해요. 쓰는 모델에서 먼저 확인해요.
- 도구 정의는 매 요청에 입력 토큰으로 들어가고 과금돼요. 두 공급사 문서 모두 이 점을 적어 둬요. 도구를 늘리면 비용과 지연도 같이 늘어요. 비용을 줄이는 방법은 [비용 한도와 사용량 통제](/ax/cost-control/)의 프롬프트 캐싱 절에서 다뤄요.

### 직접 짠 루프 한 벌

아래는 Anthropic Python SDK로 쓴 최소 루프예요. 문서의 루프 설명(`stop_reason`이 `tool_use`인 동안 도구를 실행하고, 응답 내용을 그대로 붙이고, 결과를 붙여 같은 `tools`로 다시 요청)을 그대로 옮겼어요. 이 강의에서 실제 API로 실행해 보지는 않았어요. `MODEL`은 공급사 문서에 있는 현재 모델 이름으로 바꿔요.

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
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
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
<summary>3번 풀이 예시</summary>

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
```

`customer_id`는 키워드 인자로만 받아서 모델이 만든 `args`로는 바꿀 수 없어요. 2절의 루프는 `execute(block.name, block.input)`으로 부르니, `functools.partial(execute, customer_id=로그인한_고객_번호)`로 고객 번호를 묶어서 넘겨요.

</details>

---

## 공식 문서

- [Anthropic 도구 사용 개요 (tool_use, tool_result, 클라이언트·서버 도구)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [Anthropic 도구 정의와 tool_choice](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)
- [Anthropic 도구 호출 결과 다루기](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)
- [Anthropic 병렬 도구 사용](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)
- [Anthropic 엄격 도구 사용](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use)
- [OpenAI 함수 호출](https://developers.openai.com/api/docs/guides/function-calling)
- [OpenAI Responses API로 옮기기](https://developers.openai.com/api/docs/guides/migrate-to-responses)
- [Anthropic 「에이전트용 도구 쓰기」](https://www.anthropic.com/engineering/writing-tools-for-agents)
- [Anthropic 「효과적인 에이전트 만들기」](https://www.anthropic.com/research/building-effective-agents)
