# Lab 07 · AX Desk `v0.7` — 에이전트 루프, Tool Guard 및 MCP를 흉내 낸 학습용 JSON-RPC 2.0 서버

> 대응 강의: [07강 · 에이전트와 도구 연결(MCP)](https://axroadmap.com/ax/agents/) (Tier 2 · Engineering Track)

## 목표

AX Desk 고객 문의 에이전트를 위한 **프로세스 안에서 도는 학습용 JSON-RPC 2.0 도구 서버(읽기 전용 도구 3종 + 고객 소유권 검증 + MCP의 `content`/`structuredContent` 응답 모양)**와 **Tool Guard & 에이전트 루프 컨트롤러(허용 목록, 인자 검증, 중복 호출 차단, 스텝·비용 예산, 구조화 인계 요약)**를 구현한다.

이 서버는 MCP 명세의 `tools/list`와 `tools/call`만 흉내 낸다. 소유권 검사와 Tool Guard를 연습하는 랩이라 명세의 나머지는 뺐고, 실제 MCP 서버로 쓸 수 없다.

### MCP 명세(2026-07-28판)와 다른 점

2026-12-22에 [명세](https://modelcontextprotocol.io/specification/2026-07-28/basic/index)와 대조했다.

| 명세가 정한 것 | 이 랩의 서버 |
| :--- | :--- |
| 요청마다 `params._meta`에 프로토콜 버전과 클라이언트 기능을 담고, 빠지면 서버가 `-32602`로 거절 | `_meta`를 읽지 않고 그대로 처리 |
| 모든 결과에 `resultType`을 담고, `tools/list` 결과에는 `ttlMs`와 `cacheScope`도 담음 | 세 값 모두 없음 |
| 지원하는 버전과 기능을 알려 주는 `server/discover`를 반드시 구현 | 없음(`-32601`) |
| 입력 검증·업무 규칙 오류는 결과의 `isError: true`로 돌려주고, 새 구현에는 `-32000`~`-32019` 코드를 쓰지 말라고 권함(SHOULD NOT) | 차단이 눈에 띄도록 JSON-RPC 오류 `-32003`, `-32004`로 돌려줌 |
| stdio나 Streamable HTTP로 메시지를 주고받음 | 같은 프로세스에서 `handle_request()`를 직접 부름 |

이 서버를 stdio로 감싸 공식 Python SDK(`mcp` 2.4.0)의 클라이언트를 이어 보면 `server/discover`와 예전 방식인 `initialize`가 모두 `-32601`로 끝나 붙지 못한다. 실제 MCP 서버는 공식 SDK로 만든다. SDK로 만드는 연습은 [도구 호출과 MCP 3강](https://axroadmap.com/chapters/155-mcp-server/)에 있다.

## 프로덕션 요구사항 (Engineering Spec)

1. **MCP를 흉내 낸 JSON-RPC 2.0 서버 (`mcp_server.py`)**
   - `tools/list`: 읽기 전용 도구 3종(`list_returns`, `get_pickup_status`, `get_policy_summary`)의 이름·설명·입력 스키마를 반환한다. 쓰기/취소 도구는 노출하지 않는다.
   - `tools/call`:
     - 요청한 도구와 필수 인자를 검증한다.
     - **고객 소유권·권한 검증**: `list_returns(order_id)`와 `get_pickup_status(return_id)`는 반드시 호출자(`caller_customer_id`)가 해당 주문·반품 건의 소유자인지 확인한다. 타 고객의 주문(`O-99`)·반품(`Z`) 조회 시 JSON-RPC 오류 코드 `-32003`(`forbidden`)을 반환한다.
     - 존재하지 않는 메서드(`-32601`), 미등록 도구(`-32602`), 잘못된 인자(`-32602`)를 표준 JSON-RPC 2.0 오류 형식으로 반환한다.
2. **Tool Guard (`agent_loop.py`)**
   - **허용 목록(Allowlist)**: `{"list_returns", "get_pickup_status", "get_policy_summary"}` 외의 모든 도구(예: `cancel_return`, `issue_refund`)는 서버로 전달하기 전에 즉시 차단(`blocked_allowlist`)한다.
   - **엄격한 인자 검증**: 도구별 필수 키와 비어 있지 않은 문자열 타입을 검사하고, 허용되지 않은 추가 키가 있으면 차단(`blocked_invalid_args`)한다.
   - **중복 호출 루프 탐지**: 이미 성공한 `name + arguments` 조합을 다시 호출하면 즉시 차단(`blocked_duplicate`)해 무한 루프를 막는다.
3. **에이전트 루프 컨트롤러 및 구조화 인계 (`AgentController.run`)**
   - **스텝 예산(`max_steps=2`)**과 **비용 예산(`max_cost_usd`)**을 초과하기 전에 루프를 멈추고 담당자 인계(`status="handoff"`)로 전환한다.
   - 주문 `O-17`에 동일한 검정 셔츠 반품 `A`, `B`가 함께 접수되어 취소 대상을 특정할 수 없는 경우처럼 모호함이 남으면, **확인한 사실(`verified_facts`)**, **남은 질문(`open_questions`)**, **실행 이력(`actions_taken`)**, **중단 사유(`stop_reason`)**를 담은 구조화 `HandoffSummary`를 생성한다.

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증
pytest 07-agents-and-mcp/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 07-agents-and-mcp/tests

# 3) 6개 프로덕션 시나리오(정상 조회·모호성 인계·쓰기 차단·권한 차단·루프 차단·예산 중단) 실행
python3 07-agents-and-mcp/solution/run_agent_demo.py
```
