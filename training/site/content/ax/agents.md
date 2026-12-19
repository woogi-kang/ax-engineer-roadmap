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

모든 문의에 에이전트를 쓰지는 않아요. 정해진 순서로 끝나는 작업은 **고정 워크플로우**로 처리해요. 앞선 조회 결과에 따라 다음 도구가 달라질 때만 예산과 가드(Tool Guard, 도구 호출 전에 막는 검사)가 걸린 에이전트 루프를 써요.

```mermaid
flowchart TD
    REQ["고객 문의 + 인증된 customer_id"] --> CTL["AgentController\nmax_steps=2 · max_cost=$0.02"]
    CTL --> TG{"1. ToolGuard 검문소\n읽기 Allowlist · 인자 스키마 · 중복 루프"}
    TG -->|쓰기 도구 · 스키마 오류 · 루프| HAND["구조화 핸드오프 (HandoffSummary)\nverified_facts + open_questions"]
    TG -->|허용| MCP{"2. MCP JSON-RPC 2.0 서버\n소유권 검증 (owner == caller)"}
    MCP -->|타인 주문 (-32003)| HAND
    MCP -->|정상 조회| DEC{"3. 해결 가능 여부"}
    DEC -->|명확| ANS["최종 안내 (answered)"]
    DEC -->|모호 · 예산 도달| HAND
```

### 워크플로우 vs 에이전트 트레이드오프

| 구성 방식 | 장점 | 한계 | 적합한 구간 |
| :--- | :--- | :--- | :--- |
| **고정 워크플로우 (Code-driven)** | 실행 경로·비용·지연이 100% 예측 가능 | 예외 분기마다 코드 수정 필요 | 포장 안내, 정해진 2단계 수거 일정 조회 |
| **제한된 에이전트 + Tool Guard** | 조회 결과에 따라 유연하게 다음 도구 선택 | 스텝·루프·권한 통제 구현 필수 | 주문 상태·예외 규정을 조건부로 확인하는 복합 문의 |
| **자율 쓰기 에이전트 (비권장)** | 사람 개입 없이 상태 변경까지 시도 | 오판 시 복구 비용 큼, 감사 추적 어려움 | 승인·롤백 장치 없는 초기 AX Desk에는 금지 |

---

## 3. 프로덕션 스펙: MCP JSON-RPC 2.0과 Tool Guard 계약

**MCP(Model Context Protocol)**는 호스트(상담 앱), 클라이언트(`tools/list`, `tools/call` 요청), 서버(권한 검증과 실행) 사이의 표준 통신 규약이에요. 상담 앱과 사내 관리 앱이 같은 반품 MCP 서버를 재사용할 수 있어요. 요청은 아래처럼 JSON-RPC 2.0(JSON으로 함수 호출을 주고받는 형식)으로 보내요.

```json
// 클라이언트 → MCP 서버 (JSON-RPC 2.0 tools/call)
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

쓰기 도구를 막으면 서버 호출 횟수와 비용이 모두 `0`으로 유지돼요. 타 고객 주문 접근은 MCP 서버의 소유권 검증(`-32003`)에서 막힌 뒤 바로 인계로 넘어가요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·CS 운영 담당자는 아래 순서로 **도구 권한 매트릭스와 중단 규칙**을 설계해요.

1. **[도구 호출을 멈추고 인계하기](/ax/projects/tools/#practice)** 실습에서 여섯 상황을 골라요. 네 장치(예산 상한·읽기 전용 허용 목록·반복 호출 차단·구조화 인계)를 하나씩 꺼 보며 어디서 조회를 멈춰야 하는지 확인해요.
2. 아래 4개 항목을 채워 팀의 **에이전트 안전 경계표**를 작성해요.
   - **허용 도구(Read-Only Allowlist)**: 에이전트가 호출할 수 있는 조회 도구 목록과 금지할 쓰기 도구
   - **예산 상한**: 문의 1건당 최대 도구 호출 횟수(예: 2회)와 최대 비용 상한
   - **중단 조건**: 중복 조회, 결과 모호성(예: 동일 상품 2건), 권한 오류 발생 시 즉시 정지 규칙
   - **인계 양식**: 담당자 화면에 표시할 `확인한 사실` / `남은 질문` 필수 필드
3. 에이전트가 읽을 팀 공통 지침과 스킬로 도구 사용 범위와 멈출 지점을 고정하는 실전 패턴은 **[팀 지침과 스킬로 반품 초안 만들기](/tips/harness/start/)**에서 이어서 확인해요.

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/07-agents-and-mcp/`에서 **AX Desk `v0.7` 최소 MCP JSON-RPC 2.0 서버와 Tool Guard 에이전트 루프**를 직접 구현하고 9개 자동화 테스트를 통과시켜요.

### 구현 과제 (`labs/07-agents-and-mcp/starter/`)

- `mcp_server.py` (`MCPServer.handle_request`): JSON-RPC 2.0 `tools/list`(읽기 전용 3종) 및 `tools/call` 구현, 타 고객 주문·반품 접근 시 `-32003` 반환
- `agent_loop.py` (`ToolGuard.validate`): 읽기 전용 Allowlist 강제, 엄격한 인자 키·타입 검증, 동일 `name + arguments` 중복 호출 루프 탐지
- `agent_loop.py` (`AgentController.run`): `max_steps=2`·`max_cost_usd` 예산 선행 차단, 차단·오류·모호성(`O-17` 검정 셔츠 A/B) 발생 시 `HandoffSummary` 생성

### 실행 및 검증 명령어

```bash
cd labs

# 1) 직접 구현(starter)을 대상으로 9개 MCP·Tool Guard·예산·인계 테스트 실행
AX_LAB_TARGET=starter pytest 07-agents-and-mcp/tests

# 2) 레퍼런스 구현(solution) 검증 및 6개 시나리오 실행 리포트 확인
pytest 07-agents-and-mcp/tests
python3 07-agents-and-mcp/solution/run_agent_demo.py
```

---

## 공식 문서

- [Anthropic의 워크플로우와 에이전트 선택 기준](https://www.anthropic.com/research/building-effective-agents)
- [OpenAI의 함수 호출과 결과 전달](https://developers.openai.com/api/docs/guides/function-calling)
- [MCP의 호스트·클라이언트·서버 구조](https://modelcontextprotocol.io/docs/learn/architecture)
