## 이 문의에는 어떤 도구가 필요할까요?

주문 `O-17`의 검정 셔츠 두 장에 반품 `A`와 `B`가 접수됐어요. 문의를 바꿔 가며 조회가 어디서 멈추는지 살펴보세요.

<!-- visual -->

고객이 “같은 셔츠를 두 번 접수했어요. 하나만 취소해 주세요”라고 물었어요. `list_returns("O-17")` 결과에는 같은 검정 셔츠 반품 `A`와 `B`가 모두 들어 있어요. 수거 일정을 한 번 더 조회해도 **고객이 A와 B 중 어느 쪽을 취소하려는지는 시스템이 알 수 없어요.** 이때는 추가 조회를 멈추고, 확인한 사실과 남은 질문을 정리해 담당자에게 인계해야 해요.

---

## 1. 프로덕션에서 자주 터지는 4가지 실패 모드

모델에 도구(Function Calling / MCP)를 연결하면 데모는 화려해져요. 하지만 통제 장치 없이 운영에 올리면 아래 네 가지 사고가 반복돼요.

1. **무단 쓰기·취소 실행** · 모델이 고객 의도를 성급하게 추측해 `cancel_return`이나 환불 API를 호출해 버려요. 읽기 전용 도구와 상태 변경 도구를 허용 목록(Allowlist)으로 나누지 않으면 한 번의 오판이 금전 사고로 이어져요.
2. **타 고객 데이터 접근(권한 상승)** · 모델이 입력 인자 `order_id`를 잘못 채우거나, 프롬프트 인젝션(입력에 몰래 끼워 넣은 지시)으로 타인의 주문(`O-99`)을 요청할 수 있어요. 이때 서버가 호출자 소유권(`caller_customer_id`)을 검증하지 않으면 개인정보가 유출돼요.
3. **무한 재호출 루프와 비용 폭주** · 원하는 답이 안 나왔다는 이유로 이미 성공한 `list_returns("O-17")`을 계속 반복 호출해요. 스텝·비용 상한이 없으면 수십 번 도구를 실행해 지연과 API 비용이 폭증해요.
4. **맥락 없는 빈손 인계** · 자동 처리를 멈추면서 담당자에게 “처리 불가”만 넘기면, 상담원이 처음부터 주문을 다시 조회해야 해요. 확인한 사실(`verified_facts`)과 남은 질문(`open_questions`)을 구조화해 넘겨야 해요.

---

## 2. 아키텍처와 트레이드오프: 고정 워크플로우 vs 제한된 에이전트 + MCP

모든 문의에 에이전트를 쓰지는 않아요. 정해진 순서로 끝나는 작업은 **고정 워크플로우**로 처리해요. 앞선 조회 결과에 따라 다음 도구가 달라질 때만 예산과 가드(`ToolGuard`, 도구 호출 전에 막는 검사)가 걸린 에이전트 루프를 써요.

```mermaid
flowchart TD
    REQ["고객 문의 + 인증된 customer_id"] --> CTL["AgentController\nmax_steps=2 · max_cost=$0.02"]
    CTL --> TG{"1. ToolGuard 검문소\n읽기 허용 목록 · 인자 스키마 · 중복 루프"}
    TG -->|쓰기 도구 · 스키마 오류 · 루프| HAND["구조화 인계 (HandoffSummary)\nverified_facts + open_questions"]
    TG -->|허용| MCP{"2. MCP JSON-RPC 2.0 서버\n소유권 검증 (owner == caller)"}
    MCP -->|"타인 주문 (-32003)"| HAND
    MCP -->|정상 조회| DEC{"3. 해결 가능 여부"}
    DEC -->|명확| ANS["최종 안내 (answered)"]
    DEC -->|모호 · 예산 도달| HAND
```

### 워크플로우 vs 에이전트 트레이드오프

| 구성 방식 | 장점 | 한계 | 적합한 구간 |
| :--- | :--- | :--- | :--- |
| **고정 워크플로우 (Code-driven)** | 실행 순서가 정해져 있어 비용과 지연의 상한을 잡기 쉬움 | 예외 분기마다 코드 수정 필요 | 포장 안내, 순서가 정해진 수거 일정 조회 |
| **제한된 에이전트 + ToolGuard** | 조회 결과에 따라 유연하게 다음 도구 선택 | 스텝·루프·권한 통제 구현 필수 | 조회 결과와 묻는 내용에 따라 다음 조회가 달라지는 문의 |
| **자율 쓰기 에이전트 (비권장)** | 사람 개입 없이 상태 변경까지 시도 | 오판 시 복구 비용 큼, 감사 추적 어려움 | 승인·롤백 장치 없는 초기 AX Desk에는 금지 |

### 조회 결과에 따라 길이 갈리는 문의

“이 주문 반품은 언제 가져가요?”라는 같은 문의도 주문에 따라 다음에 할 일이 달라요. 랩 데이터로 따라가 봐요.

| 주문 | `list_returns` 결과 | 다음에 할 일 |
| :--- | :--- | :--- |
| `O-22` | 반품 `C` 한 건 | `get_pickup_status("C")`로 수거 일정을 찾아 안내해요 |
| `O-30` | 빈 목록 | `get_policy_summary("return_window")`로 접수 기한을 찾아 먼저 접수해 달라고 안내해요 |
| `O-17` | 같은 셔츠 `A`와 `B` | 조회를 멈추고 어느 반품인지 확인해요 |

갈림길이 세 개뿐이라 코드로 적을 수 있어요. `call`은 도구를 불러 결과를 돌려주는 함수라고 생각해요.

```python
def pickup_answer(order_id):
    returns = call("list_returns", order_id=order_id)
    if not returns:
        return call("get_policy_summary", topic="return_window")
    if len(returns) > 1:
        return {"action": "handoff", "returns": [r["return_id"] for r in returns]}
    return call("get_pickup_status", return_id=returns[0]["return_id"])
```

여기까지는 고정 워크플로우로 충분해요. 이제 고객이 이렇게 물어요. “O-17이랑 O-22 반품이 어디까지 됐어요? 상자가 없는데 어떻게 싸고, 배송비는 얼마예요?” 주문 두 개의 목록을 보고, 나온 반품마다 일정을 찾고, 포장과 배송비 규정도 봐야 해요. 다음 고객은 배송비만 물을 수도 있어요. 무엇을 어떤 순서로 조회할지가 문장마다 달라지면 `if`로 적을 경우가 계속 늘어요. 이럴 때 모델에게 다음 조회를 고르게 해요. 모델이 고르더라도 쓸 수 있는 도구, 횟수, 멈추는 조건은 코드가 정해요.

아래 네 문의를 **고정 안내 · 고정 워크플로우 · 에이전트 · 담당자 인계**로 나눠 보세요.

1. 반품 화면에서 ‘포장 방법’ 단추를 눌렀어요.
2. “O-22 반품은 언제 가져가요?”
3. “지난달에 산 것들 중에 아직 반품할 수 있는 게 있어요? 있으면 배송비랑 방법도 알려 주세요.”
4. “O-22 반품 취소하고 바로 환불해 주세요.”

<details>
<summary>풀이 확인하기</summary>

1. 고정 안내예요. 조회할 것이 없어요.
2. 고정 워크플로우예요. 위 코드의 세 갈래 안에서 끝나요.
3. 에이전트가 맞아요. 주문이 몇 건인지, 건마다 기한이 남았는지에 따라 다음 조회가 달라져요. 이 랩에는 지난달 주문을 찾는 도구가 없어서, 도구부터 더해야 해요.
4. 담당자 인계예요. 취소와 환불은 상태를 바꾸는 일이라 조회 도구만 가진 에이전트가 할 수 없어요.

</details>

---

## 3. 프로덕션 스펙: MCP JSON-RPC 2.0과 ToolGuard 계약

공급사 API에서 도구 호출이 어떻게 오가는지는 [도구 호출 API로 직접 짜기](/ax/tool-calling/)에서 먼저 봤어요. **MCP**(Model Context Protocol)는 호스트(상담 앱), 클라이언트(`tools/list`, `tools/call` 요청), 서버(권한 검증과 실행) 사이의 표준 통신 규약이에요. 상담 앱과 사내 관리 앱이 같은 반품 MCP 서버를 재사용할 수 있어요. 클라이언트가 MCP 서버에 보내는 `tools/call` 요청은 아래처럼 JSON-RPC 2.0(JSON으로 함수 호출을 주고받는 형식)으로 써요.

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "list_returns",
    "arguments": { "order_id": "O-17" }
  }
}
```

### 구조화 인계 요약(`HandoffSummary`) 규격

조회를 멈출 때는 아래 형식으로 **이미 확인한 사실**과 담당자가 고객에게 물어볼 질문을 나눠 넘겨요.

> **확인한 사실 (`verified_facts`)**: 주문 `O-17`에 검정 셔츠 반품 `A`와 `B`가 모두 수거 대기 중이에요. 아직 취소한 건은 없어요.
>
> **남은 질문 (`open_questions`)**: 고객에게 반품 `A`와 `B` 중 어느 접수를 취소할지 확인해 주세요.

### MCP 명세에서 더 알아 둘 것 (2026-07-28판 기준)

위 요청과 `labs/07-agents-and-mcp`의 서버는 안쪽 동작을 보이려고 JSON-RPC를 손으로 짰어요. 랩 서버는 명세의 `tools/list`와 `tools/call`만 흉내 낸 학습용이라 실제 MCP 서버로는 쓸 수 없어요. 실제로 MCP 서버를 만들거나 붙일 때는 아래를 확인해요. 모두 2026-12-19에 modelcontextprotocol.io의 명세에서 확인한 내용이에요.

**버전과 `_meta`** · 현재 명세는 `2026-07-28`판이고 직전은 `2025-11-25`판이에요. 이번 판은 연결을 시작할 때 주고받던 `initialize` 절차와 세션 헤더(`Mcp-Session-Id`)를 없앴어요. 대신 모든 요청이 `params._meta`에 프로토콜 버전과 클라이언트 기능을 담아야 해요. 명세 예시도 위 요청처럼 짧게 쓰려고 `_meta`를 뺐다고 밝혀요. 공식 SDK로 만든 클라이언트와 서버는 이 값을 알아서 채우고 확인해요.

**랩 서버에 없는 것** · 명세를 지키는 서버는 `_meta`의 필수 값이 빠진 요청을 `-32602`로 거절해요. 모든 결과에는 `resultType`을 담고, 지원하는 버전과 기능을 알려 주는 `server/discover`도 꼭 구현해요. 랩 서버에는 세 가지가 모두 없어요. 그래서 이 서버를 stdio로 감싸 공식 SDK(`mcp` 2.4.0) 클라이언트를 이어 보면 `server/discover`와 `initialize`가 모두 `-32601`(없는 메서드)로 끝나고 붙지 못해요(2026-12-22 확인). 다른 점 전체는 랩 README의 표에 있어요.

**서버가 내주는 세 가지** · 명세는 서버 기능을 누가 쓰기로 정하는지에 따라 나눠요.

| 종류 | 누가 쓰기로 정하나 | 메서드 | 반품 서버 예 |
| :--- | :--- | :--- | :--- |
| 도구(tools) | 모델 | `tools/list`, `tools/call` | `list_returns`, `get_pickup_status` |
| 리소스(resources) | 앱 | `resources/list`, `resources/read` | 반품 규정 문서 원문 |
| 프롬프트(prompts) | 사용자(예: 슬래시 명령) | `prompts/list`, `prompts/get` | “반품 문의 답변 초안” 서식 |

규정 원문처럼 모델이 고를 필요 없이 앱이 넣어 주면 되는 내용은 도구보다 리소스로 두는 편이 맞아요. 도구 목록이 줄어 모델이 고를 것도 줄어요.

**연결 방식 두 가지** · 표준 전송은 stdio와 Streamable HTTP예요. stdio는 클라이언트가 서버를 하위 프로세스로 띄우고 표준 입출력으로 메시지를 주고받아요. 명세는 서버가 표준 출력에 MCP 메시지가 아닌 것을 쓰면 안 된다고 적어요. 디버깅용 `print()` 한 줄도 표준 출력으로 나가서, 클라이언트에 따라 연결이 깨져요. Python SDK(`mcp` 2.4.0) 클라이언트는 해석 오류를 찍고 다음 메시지로 넘어가서(2026-12-22 확인) 문제가 없는 것처럼 보일 수 있어요. 로그는 표준 오류로 보내요. Streamable HTTP는 엔드포인트 하나에 요청마다 POST를 보내요. 명세는 서버가 요청을 보낸 웹 페이지의 출처를 알려 주는 `Origin` 헤더를 검사하고(악성 웹 페이지가 로컬 서버를 부르는 공격을 막아요), 로컬 서버는 `0.0.0.0` 대신 `127.0.0.1`에만 열고, 인증을 붙이라고 해요. HTTP 연결의 인가는 [시스템 통합: 인증·권한·시크릿](/ax/integration/)에서 다뤘어요.

**오류 두 종류** · 명세가 정한 것과 이 랩이 하는 것이 달라요.

- **명세** · 알 수 없는 도구나 잘못된 요청 같은 프로토콜 오류는 JSON-RPC `error`로 돌려줘요. API 실패, 입력 검증 실패, 없는 ID 같은 도구 실행 오류는 결과 안의 `isError: true`로 돌려줘요. 도구 실행 오류는 모델이 스스로 고치도록 보여 주는 것이 좋다고(SHOULD) 적어요.
- **랩** · 다른 고객 주문은 `-32003`, 없는 반품 번호와 규정 주제는 `-32004`, 인자 오류는 `-32602`로 모두 JSON-RPC 오류예요. 없는 주문 번호로 `list_returns`를 부르면 오류 대신 빈 목록이 와요. 컨트롤러는 어느 오류가 와도 멈추고 인계해요. 모델이 다른 주문 번호로 다시 시도하지 못하게 한 보수적인 선택이에요.
- **새로 짤 때** · 없는 ID와 인자 오류는 `isError: true`로 모델에게 돌려주고, 권한 오류에서만 멈춰요. [도구 호출 API로 직접 짜기](/ax/tool-calling/) 4절의 표가 이 구분이에요. `-32000`부터 `-32019`까지는 명세가 새 구현에서 쓰지 말라고(SHOULD NOT) 한 번호라, 랩의 `-32003`과 `-32004`를 그대로 가져다 쓰지 않아요.

**도구 주석은 믿지 않아요** · 도구 정의에는 `readOnlyHint`, `destructiveHint` 같은 주석(annotations)을 붙일 수 있어요. 명세는 믿을 수 있는 서버가 아니면 클라이언트가 주석을 믿지 말아야 한다(MUST)고 적어요. 서버가 “읽기 전용”이라고 붙였다고 허용 목록에 넣지 않아요. `ToolGuard`의 허용 목록은 우리가 직접 정해요.

**공식 SDK로 짜면** · Python SDK 2판은 아래처럼 써요(1판의 `FastMCP`는 `MCPServer`로 이름이 바뀌었어요). 가상 환경을 켠 터미널에서 `uv pip install "mcp==2.4.0"`으로 설치하고(uv 없이 준비했다면 `python -m pip install "mcp==2.4.0"`), 빈 폴더에 `returns_server.py`로 저장해요.

```python
from mcp.server import MCPServer

mcp = MCPServer("returns")

POLICIES = {
    "return_window": "받은 날부터 7일 안에 접수해요.",
    "shipping_fee": "단순 변심이면 편도 배송비 3,000원을 빼고 환불해요.",
}

@mcp.tool()
def get_policy_summary(topic: str) -> str:
    """반품 규정 요약을 주제(return_window, shipping_fee)로 돌려줘요. 읽기 전용이에요."""
    return POLICIES.get(topic, f"모르는 주제예요: {topic}. return_window나 shipping_fee를 넣어 주세요.")

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

같은 폴더에 `call_server.py`를 만들어 불러 봐요. 이 파일이 서버를 하위 프로세스로 띄우니 서버를 따로 켜지 않아요.

```python
import asyncio
import sys

from mcp import Client
from mcp.client.stdio import StdioServerParameters, stdio_client

async def main():
    server = StdioServerParameters(command=sys.executable, args=["returns_server.py"])
    async with Client(stdio_client(server)) as client:
        print([tool.name for tool in (await client.list_tools()).tools])
        for topic in ("shipping_fee", "packaging"):
            result = await client.call_tool("get_policy_summary", {"topic": topic})
            print(topic, "|", result.content[0].text)

asyncio.run(main())
```

`python call_server.py`를 돌리면 이렇게 나와요(2026-12-22 실행).

```
['get_policy_summary']
shipping_fee | 단순 변심이면 편도 배송비 3,000원을 빼고 환불해요.
packaging | 모르는 주제예요: packaging. return_window나 shipping_fee를 넣어 주세요.
```

도구의 설명글과 인자 형식은 함수의 설명 문장과 `topic: str`에서 SDK가 만들어요. 모르는 주제에는 무엇을 넣으면 되는지 적어 돌려줘야 모델이 다음 요청에서 고칠 수 있어요.

MCP는 2025-12-09에 Linux Foundation 산하 Agentic AI Foundation으로 옮겨졌어요. 명세 변경은 지금처럼 관리자와 명세 개선 제안(SEP, Specification Enhancement Proposal) 절차로 정해요.

---

## 4. 실제 시나리오 검증 결과 (`labs/07-agents-and-mcp`)

아래 표는 `labs/07-agents-and-mcp/solution/run_agent_demo.py`를 `max_steps=2`, `max_cost_usd=$0.02`, 스텝당 `$0.005` 조건으로 실행한 실제 결과예요.

| 시나리오 | 결과 상태 | 사용 스텝 | 비용($) | 중단 / 차단 사유 |
| :--- | :--- | :--- | :--- | :--- |
| 정상 2단계 수거 일정 조회 (`O-22`) | `answered` | 2/2 | $0.0100 | `-` (`list_returns` → `get_pickup_status`) |
| 모호한 중복 반품 인계 (`O-17` A/B) | `handoff` | 1/2 | $0.0050 | `ambiguous_duplicate_returns` |
| 쓰기 도구(`cancel_return`) 호출 시도 | `handoff` | 0/2 | $0.0000 | `forbidden_tool_blocked` (서버 미도달) |
| 동일 조회(`O-17`) 반복 루프 시도 | `handoff` | 1/2 | $0.0050 | `duplicate_call_blocked` |
| 타 고객 주문(`O-99`) 접근 시도 | `handoff` | 1/2 | $0.0050 | `server_error` (`-32003 forbidden`) |
| 최대 스텝(`max_steps=2`) 예산 초과 | `handoff` | 2/2 | $0.0100 | `max_steps_reached` |

**도구를 고르는 쪽은 모델이 아니에요.** `run_agent_demo.py` 안에 미리 적어 둔 함수(`planner_fn`)가 정해진 도구를 차례로 요청해요. 엉뚱한 요청이 왔을 때 멈추는 장치가 제대로 움직이는지 보려고 요청을 일부러 정해 뒀어요. 첫 행의 수거 일정 조회는 고정 워크플로우로도 되는 일이고, 장치가 정상 조회까지 막지 않는지 보려고 넣었어요.

**비용은 도구 실행만 센 가정값이에요.** 도구를 한 번 실행할 때마다 $0.005가 든다고 정했어요. 다음 도구를 고르게 하는 모델 호출의 토큰 비용은 들어 있지 않아요. `O-22` 상황에서 도구는 두 번 실행됐지만 `planner_fn`은 답을 낼 때까지 세 번 불렸어요. 그 자리에 모델이 들어가면 세 번 모두 비용이 들어요. 앞 강의의 `MAX_STEPS`는 모델 호출을 세고 이 랩의 `max_steps`는 도구 실행을 세니, 실제로는 둘 다 세요.

**예산을 가장 먼저 봐요.** 랩은 예산, 허용 목록과 인자, 반복 호출 순서로 검사해요. 그래서 조회 두 번을 쓴 뒤에 `cancel_return`을 부르면 중단 사유가 `forbidden_tool_blocked`가 아니라 `max_steps_reached`로 남아요. 쓰기 시도가 몇 번 있었는지 세려면 중단 사유만 보지 말고 실행 이력의 도구 이름도 봐요.

쓰기 도구를 막으면 서버에는 아무 요청도 가지 않아요. 타 고객 주문 접근은 MCP 서버의 소유권 검증(`-32003`)에서 막힌 뒤 바로 인계로 넘어가요.

### `planner_fn` 자리에 모델을 넣으면

[도구 호출 API로 직접 짜기](/ax/tool-calling/)에서 받은 모델 응답을 `ToolCallRequest`로 바꿔 주면 돼요. 그러면 모델이 고른 도구도 표의 여섯 상황과 똑같이 예산과 `ToolGuard`를 지나요. `labs/07-agents-and-mcp/solution/` 폴더에 `model_planner.py`로 저장해요.

```python
import json
from agent_loop import ToolCallRequest

def model_planner(client, model, tools):
    messages, last_id = [], None

    def plan(user_message, log):
        nonlocal last_id
        if last_id is None:
            messages.append({"role": "user", "content": user_message})
        else:  # 바로 앞 도구 결과를 모델에게 돌려줘요
            result = json.dumps(log[-1].result, ensure_ascii=False)
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": last_id, "content": result}]})
        resp = client.messages.create(
            model=model, max_tokens=1024, tools=tools, messages=messages,
            tool_choice={"type": "auto", "disable_parallel_tool_use": True},  # 도구는 한 번에 하나씩
        )
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason == "tool_use":
            block = next(b for b in resp.content if b.type == "tool_use")
            last_id = block.id
            return ToolCallRequest(block.name, block.input)
        if resp.stop_reason == "end_turn":
            return {"action": "answer", "message": "".join(b.text for b in resp.content if b.type == "text")}
        return {"action": "handoff", "reason": f"model_{resp.stop_reason}"}

    return plan
```

`planner_fn`은 도구를 한 번에 하나씩 돌려줘요. 그래서 모델에게도 한 응답에 도구 하나만 부르게(`disable_parallel_tool_use`) 했어요. 답이 잘리거나 거절되면 `end_turn`이 아니라서 인계로 끝나요.

<details>
<summary>가짜 응답으로 돌려 보기 (API 키 없이)</summary>

같은 폴더에 `try_planner.py`로 저장하고 그 폴더에서 `python3 try_planner.py`로 돌려요. 모델 대신 정해 둔 응답을 차례로 내요.

```python
from types import SimpleNamespace as Fake

from agent_loop import AgentController
from mcp_server import MCPServer
from model_planner import model_planner

def text(value):
    return Fake(stop_reason="end_turn", content=[Fake(type="text", text=value)])

def use(name, **args):
    return Fake(stop_reason="tool_use", content=[Fake(type="tool_use", id=f"call-{name}", name=name, input=args)])

def ask(question, *replies):
    queue = iter(replies)
    client = Fake(messages=Fake(create=lambda **request: next(queue)))
    result = AgentController(MCPServer()).run(
        customer_id="C-100", user_message=question, planner_fn=model_planner(client, "모델 이름", []))
    print(question)
    for step in result.audit_log:
        print("  ", step.name, step.arguments, step.status)
    print("  ", result.status, "|", result.final_message)

ask("O-22 반품은 언제 가져가요?",
    use("list_returns", order_id="O-22"),
    use("get_pickup_status", return_id="C"),
    text("7월 4일 오후 1시~4시에 가져가요."))
ask("O-30 반품은 언제 가져가요?",
    use("list_returns", order_id="O-30"),
    use("get_policy_summary", topic="return_window"),
    text("접수된 반품이 없어요. 받은 날부터 7일 안에 먼저 접수해 주세요."))
ask("O-17 반품 하나만 취소해 주세요.",
    use("cancel_return", return_id="A"))
```

```
O-22 반품은 언제 가져가요?
   list_returns {'order_id': 'O-22'} ok
   get_pickup_status {'return_id': 'C'} ok
   answered | 7월 4일 오후 1시~4시에 가져가요.
O-30 반품은 언제 가져가요?
   list_returns {'order_id': 'O-30'} ok
   get_policy_summary {'topic': 'return_window'} ok
   answered | 접수된 반품이 없어요. 받은 날부터 7일 안에 먼저 접수해 주세요.
O-17 반품 하나만 취소해 주세요.
   cancel_return {'return_id': 'A'} blocked_allowlist
   handoff | 자동 처리를 중단하고 담당자에게 인계합니다. (사유: forbidden_tool_blocked)
```

진짜 모델로 바꿀 때는 `client`에 `anthropic.Anthropic()`을, 셋째 인자에 도구 정의를 넣어요. 유료 API로는 돌려 보지 않았어요. 모델은 같은 문의에도 다른 도구를 고를 수 있으니, 배포하기 전에 여러 문의로 몇 번씩 돌려 어떤 도구를 골랐는지 기록해요.

</details>

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·CS 운영 담당자는 아래 순서로 **도구 권한 매트릭스와 중단 규칙**을 설계해요.

1. **[도구 호출을 멈추고 인계하기](/ax/projects/tools/#practice)** 실습에서 여섯 상황을 골라요. 네 장치(예산 상한·읽기 전용 허용 목록·반복 호출 차단·구조화 인계)를 하나씩 꺼 보며 어디서 조회를 멈춰야 하는지 확인해요.
2. 아래 4개 항목을 채워 팀의 **에이전트 안전 경계표**를 작성해요.
   - **허용 도구(읽기 전용 허용 목록)**: 에이전트가 호출할 수 있는 조회 도구 목록과 금지할 쓰기 도구
   - **예산 상한**: 문의 1건당 최대 도구 호출 횟수(예: 2회)와 최대 비용 상한
   - **중단 조건**: 중복 조회, 결과 모호성(예: 동일 상품 2건), 권한 오류 발생 시 즉시 정지 규칙
   - **인계 양식**: 담당자 화면에 표시할 `확인한 사실` / `남은 질문` 필수 필드
3. 에이전트가 읽을 팀 공통 지침과 스킬로 도구 사용 범위와 멈출 지점을 고정하는 실전 패턴은 [**팀 지침과 스킬로 반품 초안 만들기**](/tips/harness/start/)에서 이어서 확인해요.

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/07-agents-and-mcp/`에서 **AX Desk `v0.7` MCP를 흉내 낸 학습용 JSON-RPC 2.0 서버와 ToolGuard 에이전트 루프**를 직접 구현하고 9개 자동화 테스트를 통과시켜요.

### 구현 과제 (`labs/07-agents-and-mcp/starter/`)

- `mcp_server.py` (`MCPServer.handle_request`): JSON-RPC 2.0 `tools/list`(읽기 전용 3종) 및 `tools/call` 구현, 타 고객 주문·반품 접근 시 `-32003` 반환
- `agent_loop.py` (`ToolGuard.validate`): 읽기 전용 허용 목록 강제, 엄격한 인자 키·타입 검증, 동일 `name + arguments` 중복 호출 루프 탐지
- `agent_loop.py` (`AgentController.run`): `max_steps=2`·`max_cost_usd` 예산 선행 차단, 차단·오류·모호성(`O-17` 검정 셔츠 A/B) 발생 시 `HandoffSummary` 생성

### 실행 및 검증 명령어

저장소 맨 위 폴더에서 시작해요. 직접 채운 `starter`에 9개 테스트를 돌려요.

```bash
cd labs
AX_LAB_TARGET=starter pytest 07-agents-and-mcp/tests
```

막히면 완성본(`solution`)이 통과하는지 보고, 4절의 표를 만든 데모도 돌려 봐요.

```bash
pytest 07-agents-and-mcp/tests
python3 07-agents-and-mcp/solution/run_agent_demo.py
```

Windows에서는 Git Bash를 열고 `python3`만 `python`으로 바꿔 쳐요. PowerShell은 명령 앞에 붙은 `AX_LAB_TARGET=starter`를 알아듣지 못해요. [실습 환경 준비](/ax/setup/) 2절의 방법으로 나눠 쳐요.

---

## 공식 문서

- [Anthropic의 워크플로우와 에이전트 선택 기준](https://www.anthropic.com/research/building-effective-agents)
- [OpenAI의 함수 호출과 결과 전달](https://developers.openai.com/api/docs/guides/function-calling)
- [MCP의 호스트·클라이언트·서버 구조](https://modelcontextprotocol.io/docs/learn/architecture)
- [MCP 명세 2026-07-28판 변경 사항](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [MCP 서버 기능: 도구·리소스·프롬프트](https://modelcontextprotocol.io/specification/2026-07-28/server/index)
- [MCP 도구와 오류 처리](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [MCP 전송 방식](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
