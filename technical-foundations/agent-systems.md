# 에이전트 시스템

## 왜 필요한가

에이전트는 모델이 한 번 답하는 기능이 아니라, 상태를 관찰하고 다음 행동을 정해 도구를 호출하며 결과를 다시 확인하는 시스템이다. 반복 판단이 필요한 문제에는 유용할 수 있지만 비용·지연·예측 불가능성·권한 오남용 위험도 함께 커진다.

## 알아야 할 것

- Agent Loop: 관찰, 판단, 행동, 결과 확인
- 도구 선택과 도구 결과 해석
- 상태, 체크포인트, 중단 조건
- Planner–Executor, ReAct, DAG 등 대표 구조
- 단일 에이전트와 역할을 나눈 다중 에이전트
- 단기 작업 상태와 장기 메모리
- 반복·비용·시간 한도
- 담당자에게 넘길 조건과 승인

## 선택할 조건

Agent Loop를 사용하기 전에 묻는다.

- 단계와 분기가 미리 정해져 있지 않은가?
- 다음 행동이 앞선 결과에 따라 달라지는가?
- 규칙 기반 워크플로우로 풀 때 예외가 지나치게 많은가?
- 각 행동을 독립적으로 검증하고 취소할 수 있는가?
- 반복 횟수·비용·권한을 제한할 수 있는가?

답이 부족하면 고정된 워크플로우, 검색·분류, 초안·승인 방식을 먼저 사용한다.

### 다중 에이전트

역할을 나누면 책임이 분명해지고 평가가 쉬워지는 경우에만 사용한다. 같은 모델 호출을 여러 이름으로 감싸는 구조, 원인 추적이 어려워지는 구조는 피한다.

하위 에이전트마다 입력, 결과 형식, 도구 범위, 시간·비용 한도를 정한다. 상위 에이전트는 누락·충돌·실패 결과를 모아 검수하고 최종 결과를 책임진다. 위임 뒤에도 사람에게 받은 승인 범위를 넓히지 않는다.

다중 에이전트(A2A 위임 포함)에서는 아래 실패 모드를 구조화 핸드오프 계약으로 막는다.

| 실패 모드 | 발생 원인 | 설계 통제 |
|---|---|---|
| **홉(hop)당 컨텍스트·비용 증폭** | 에이전트 간 전체 대화 전문을 반복 전달해 토큰·지연이 제곱으로 증가 | 전문 대신 `verified_facts`·`open_questions`·원본 참조 ID만 전달, `budget_remaining_usd` 차감 위임 |
| **연쇄 장애 (OWASP `ASI08`)** | 앞 단계의 환각·오염 결과가 검증 없이 다음 에이전트의 쓰기 도구 입력으로 전파 | 홉마다 스키마·근거 검증 게이트 배치, 고위험 쓰기 전 원본 상태 재조회 |
| **순환·교착(Cycle / Deadlock)** | 에이전트 A↔B가 서로 작업을 재위임하거나 응답 대기 중 무기한 정지 | `max_hops`(예: 3), `visited_agents` 순환 차단, 단계별 lease 타임아웃 후 사람 인계 |
| **권한·신원 일탈 (`ASI03`·`ASI07`)** | 하위 에이전트가 상위 승인 범위를 넘는 도구를 호출하거나 위임자 신원 변조 | 단조 축소(monotonic narrowing) 권한 토큰과 `parent_run_id` 상관 ID 강제 |

```json
{
  "handoff_id": "ho-20261217-04",
  "parent_run_id": "run-9f31a",
  "from_agent": "triage-planner",
  "to_agent": "return-policy-checker",
  "hop_depth": 1,
  "max_hops": 3,
  "allowed_tools": ["list_returns", "get_policy_summary"],
  "budget_remaining_usd": 0.08,
  "verified_facts": ["order_id=O-17", "return_ids=[A,B]"],
  "open_questions": ["수거 일정 충돌 여부 확인 필요"]
}
```

### 오래 걸리는 작업과 재개

작업 식별자, 현재 상태, 마지막으로 확인한 외부 결과를 저장한다. 아래 상태 머신과 실습용 상태표를 선택한 API·저장소(SQLite, Durable Workflow 등)의 실제 상태값과 연결해 사용한다.

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> WORKING : "워커 할당 · 실행 시작"
    WORKING --> INPUT_REQUIRED : "추가 입력 또는 담당자 승인 대기"
    INPUT_REQUIRED --> WORKING : "승인·입력 수신 (버전·만료 재검증 통과)"
    INPUT_REQUIRED --> CANCELLED : "승인 거절 · TTL 만료 · 취소 확인"
    WORKING --> COMPLETED : "원본 최종 상태 대사 완료"
    WORKING --> FAILED : "예산·루프 초과 또는 복구 불가 오류"
    WORKING --> CANCELLED : "취소 요청 후 실제 중단 확인"
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

| 상태 | 저장하거나 확인할 내용 |
|---|---|
| 진행 중 (`WORKING`) | 실행 단계, 외부 작업 ID, 남은 시간·비용 |
| 추가 입력 필요 (`INPUT_REQUIRED`) | 질문이나 승인 대상, 응답 기한, 재개 조건 |
| 완료 (`COMPLETED`) | 원본 시스템의 최종 상태와 검수 결과 |
| 실패 (`FAILED`) | 성공한 부분, 실패 원인, 재시도·수동 처리 범위 |
| 취소됨 (`CANCELLED`) | 실제 중단 확인과 이미 발생한 외부 변경 |

반복 폭주와 비용 폭등을 막으려면 모델 프롬프트가 아니라 컨트롤러 코드에서 스텝·비용 서킷브레이커 설정을 강제한다.

```json
{
  "controller_limits": {
    "max_steps": 6,
    "max_wall_clock_sec": 45,
    "max_run_cost_usd": 0.25,
    "max_consecutive_tool_errors": 2,
    "block_duplicate_tool_call": true,
    "approval_ttl_sec": 900,
    "on_trip": "handoff_with_summary",
    "handoff_required_fields": ["verified_facts", "open_questions", "actions_taken", "stop_reason"]
  }
}
```

취소 요청은 별도 기록한다. 요청을 접수했다는 응답만으로 작업을 취소됨으로 바꾸지 않는다. MCP Tasks도 취소를 협력적으로 처리하며 작업이 반드시 멈춘다고 보장하지 않는다. [Tasks](https://modelcontextprotocol.io/extensions/tasks/overview) (2026-07-28에 공식 확장으로 이동, 재확인일 2026-12-17).

재접속하면 저장한 작업 ID로 상태를 조회한다. 승인 뒤 대상이나 데이터가 바뀌었거나 승인이 만료됐으면 다시 검토한다. 결과가 불명확한 쓰기는 원본과 대사하기 전까지 재실행하지 않는다.

관리형 실행환경도 비교할 수 있다. OpenAI Agents API는 세션·컨텍스트 압축·복구를 관리하는 public beta로 공개됐다. 기능 제공과 별개로 권한·완료 판정·운영 인수 기준은 직접 시험한다. [Agents API](https://developers.openai.com/api/docs/guides/agents-api/overview), [발표 기록](https://developers.openai.com/api/docs/changelog) (발표일 2026-09-10, 확인일 2026-10-26).

### 메모리

업무 원본과 에이전트 메모리를 구분한다. 장기 메모리에는 저장 목적, 출처, 갱신, 정정, 삭제, 접근 권한을 둔다. 모델 요약을 검증 없이 장기 사실로 저장하지 않는다.

### 업무 절차를 Skills로 재사용할 때

반복되는 절차와 참고 자료는 `SKILL.md`와 관련 파일로 묶을 수 있다. 적용할 요청, 적용하지 않을 요청, 필요한 도구, 실패 시 처리, 검수 방법을 함께 적는다. Agent Skills는 YAML frontmatter의 `name`, `description`을 필수로 정하며 `allowed-tools` 필드는 experimental이다. 지원 여부를 확인하고 실제 권한은 실행환경에서 통제한다. [Agent Skills 명세](https://agentskills.io/specification) (확인일 2026-10-26).

Agent Skills의 출시와 표준 공개는 각각 2025년 10월과 12월이며 AAIF 기증 발표는 2026-10-22다. 기능의 등장과 운영 주체의 변경을 구분한다. [공식 발표](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation) (발행일 2026-10-22, 확인일 2026-10-26). 두 번째 업무에서 재사용하기 전에 출처·변경 버전·의존성을 검토하고 잘못 활성화되거나 절차가 충돌하는 요청도 시험한다.

구체적인 비교와 통과 기준은 [P5의 Skill 재사용 실습](../projects/05-second-workflow-reuse.md#skill-재사용을-선택한-경우)에서 다룬다. [재사용 검수 카드](../toolkit/reusable-skill-card.md)의 버전·설치 검토·라이선스 항목은 로드맵의 별도 기록이며 Agent Skills의 필수 frontmatter 필드가 아니다. 고정 코드나 문서로 충분하면 Skill을 채택하지 않아도 된다.

## 직접 해볼 것

1. 같은 문제를 고정 워크플로우와 Agent Loop로 각각 구현한다.
2. 성공률, 비용, 지연, 재현성, 실패 원인 추적을 비교한다.
3. 최대 단계, 시간, 비용, 도구 범위를 제한한다.
4. 도구 오류, 모순된 결과, 무한 반복, 잘못된 계획을 주입한다.
5. 체크포인트에서 중단·재개하고 담당자에게 넘긴다.
6. 메모리 정정과 삭제가 이후 실행에 반영되는지 시험한다.
7. 승인 대기 중 연결을 끊고 재접속해 작업을 이어 간다. 만료된 승인과 늦게 도착한 도구 결과를 시험한다.
8. 취소 요청 뒤 실제 중단 여부와 외부 변경을 확인한다. 하위 에이전트 실패·결과 충돌·권한 초과도 주입한다.
9. 재사용할 Skill이 있다면 정상 요청과 비적용 요청을 비교하고 승인·검수 조건이 유지되는지 확인한다.

실행 가능한 코드 랩:
- Tool Guard(Allowlist·중복 루프·스텝/비용 예산)와 구조화 핸드오프 컨트롤러: [`labs/07-agents-and-mcp/`](../labs/07-agents-and-mcp/README.md)
- SQLite Durable HITL 엔진, 멱등 키(`K1→B-71`) 복구, 낙관적 버전 승인, 보상 트랜잭션: [`labs/08-hitl-workflows/`](../labs/08-hitl-workflows/README.md)

## 확인할 결과

- 에이전트 사용 결정과 더 단순한 대안 비교
- 상태·단계·중단 스키마와 재접속·취소·부분 성공 대사 기록
- 도구 허용 목록과 단계별 권한
- 반복·비용·시간 한도
- 실패 주입과 인계 기록
- 메모리 출처·갱신·삭제 정책

## 실패 패턴

- “자율적”이라는 이유만으로 에이전트를 선택한다.
- 중단 조건 없이 모델이 완료를 스스로 판단한다.
- 여러 에이전트가 같은 데이터를 복제하고 서로 다른 결론을 사실처럼 저장한다.
- 작업 상태와 장기 기억, 업무 원본을 한 저장소에 섞는다.
- 계획 설명을 실제 실행 검증으로 오해한다.

## 함께 합의할 사람

- 업무 책임자: 자율 판단을 허용할 범위
- 보안 담당자: 도구·데이터·실행 권한
- 운영 담당자: 한도·중단·재개·인계
- 데이터 소유자: 메모리의 출처·보유·삭제

## 출처

- [`PRIMARY_OFFICIAL` Model Context Protocol Tasks Extension](https://modelcontextprotocol.io/extensions/tasks/overview) (2026-12-17 재확인)
- [`PRIMARY_OFFICIAL` OWASP GenAI Security Project (Agentic Applications Top 10)](https://genai.owasp.org/) (2026-12-17 확인)
- [`PRIMARY_REPOSITORY` AI Agents content: Agent Loop and architectures](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
- [`PRIMARY_OFFICIAL` NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)
