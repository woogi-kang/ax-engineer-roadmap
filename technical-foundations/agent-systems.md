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

### 대표 구조 세 가지를 같은 문의로 비교

고객이 "주문 `O-17`의 반품 수거는 언제 오나요?"라고 물었고, 이 주문에는 반품 `A`와 `B`가 있다고 하자. 같은 조회 도구 두 개(`list_returns`, `get_pickup_status`)를 쓰더라도 다음 행동을 누가 정하느냐에 따라 실행이 달라진다. 표의 모델 호출 수는 이 예시의 순서대로 센 값이며 실측 결과가 아니다.

| 비교 | 고정 워크플로우 | ReAct | 계획 뒤 실행(Planner–Executor) |
|---|---|---|---|
| 다음 행동을 정하는 쪽 | 코드에 적어 둔 순서와 분기 | 도구 결과를 볼 때마다 모델 | 모델이 먼저 계획을 쓰고, 실행기가 그 순서대로 실행 |
| 이 문의의 실행 | `list_returns` → 돌아온 건마다 `get_pickup_status` → 답 초안 | `list_returns` → 결과의 `A`, `B`를 보고 `A` 조회 → `B` 조회 → 답 | 계획 "반품 조회, 건마다 수거 조회, 답 작성" → 실행기가 조회 세 번 → 답 |
| 모델 호출 | 1회(답 초안) | 4회(한 번에 도구 하나씩 고를 때) | 2회(계획, 답). 계획을 고칠 때마다 1회 추가 |
| `A`가 이미 취소된 건이면 | 이 분기를 코드에 넣어 두지 않았다면 멈추고 인계 | 모델이 결과를 보고 다음 조회를 바꿈 | 남은 계획이 맞지 않으므로 계획을 다시 쓰거나 인계 |
| 먼저 막을 실패 | 예외가 늘어 분기를 감당하지 못함 | 같은 조회 반복, 목적과 다른 도구 호출 | 낡은 계획을 끝까지 실행 |
| 맞는 업무 | 순서를 미리 적을 수 있는 업무 | 앞 결과를 봐야 다음 조회를 정할 수 있는 업무 | 단계가 많고, 실행 전에 계획을 검토하거나 승인해야 하는 업무 |

이 문의는 순서를 미리 적을 수 있으므로 고정 워크플로우로 충분하다. DAG는 단계를 점으로, 먼저 끝나야 하는 관계를 화살표로 적고 되돌아가는 길을 두지 않은 그래프다. 고정 워크플로우를 적을 때도, 모델이 쓴 계획을 받을 때도 쓴다. 위 예시에서 `A`와 `B`의 수거 조회는 서로 기다릴 필요가 없어서 DAG로 적으면 동시에 실행할 수 있다.

워크플로우와 에이전트의 구분은 [Building effective agents](https://www.anthropic.com/research/building-effective-agents), ReAct는 [ReAct 논문](https://arxiv.org/abs/2210.03629), 계획을 먼저 세우고 하위 작업을 차례로 푸는 방식은 [Plan-and-Solve 논문](https://arxiv.org/abs/2305.04091)을 참고했다(확인일 2026-12-22).

### 다중 에이전트

역할을 나누면 책임이 분명해지고 평가가 쉬워지는 경우에만 사용한다. 같은 모델 호출을 여러 이름으로 감싸는 구조, 원인 추적이 어려워지는 구조는 피한다.

하위 에이전트마다 입력, 결과 형식, 도구 범위, 시간·비용 한도를 정한다. 상위 에이전트는 누락·충돌·실패 결과를 모아 검수하고 최종 결과를 책임진다. 위임 뒤에도 사람에게 받은 승인 범위를 넓히지 않는다.

다중 에이전트(A2A 위임 포함)에서는 아래 실패 모드를 구조화 핸드오프 계약으로 막는다.

| 실패 모드 | 발생 원인 | 설계 통제 |
|---|---|---|
| **홉(hop)당 컨텍스트·비용 증폭** | 에이전트 간 전체 대화 전문을 반복 전달해 토큰·지연이 제곱으로 증가 | 전문 대신 `verified_facts`·`open_questions`·원본 참조 ID만 전달, `budget_remaining_usd` 차감 위임 |
| **연쇄 장애 (OWASP `ASI08`)** | 앞 단계의 환각·오염 결과가 검증 없이 다음 에이전트의 쓰기 도구 입력으로 전파 | 홉마다 스키마·근거 검증 게이트 배치, 고위험 쓰기 전 원본 상태 재조회 |
| **순환·교착(Cycle / Deadlock)** | 에이전트 A↔B가 서로 작업을 재위임하거나 응답 대기 중 무기한 정지 | `max_hops`(예: 3), `visited_agents` 순환 차단, 단계별 lease 타임아웃 후 사람 인계 |
| **권한·신원 일탈 (`ASI03`·`ASI07`)** | 하위 에이전트가 상위 승인 범위를 넘는 도구를 호출하거나 위임자 신원 변조 | 상위 실행이 서명한 위임 봉투(`parent_run_id`, 허용 도구, 만료 포함)를 받는 쪽이 검증, 위임할 때마다 권한을 줄이기만 함(단조 축소, monotonic narrowing) |

```json
{
  "handoff_id": "ho-20261217-04",
  "parent_run_id": "run-9f31a",
  "from_agent": "triage-planner",
  "to_agent": "return-policy-checker",
  "hop_depth": 1,
  "max_hops": 3,
  "visited_agents": ["triage-planner"],
  "allowed_tools": ["list_returns", "get_policy_summary"],
  "budget_remaining_usd": 0.08,
  "expires_at": "2026-12-17T09:05:00+09:00",
  "lease_expires_at": "2026-12-17T09:00:30+09:00",
  "source_refs": {
    "S1": "inquiry:R05",
    "S2": "list_returns(order_id=O-17)"
  },
  "verified_facts": [
    { "value": "order_id=O-17", "source_ref": "S1" },
    { "value": "return_ids=[A,B]", "source_ref": "S2" }
  ],
  "open_questions": ["수거 일정 충돌 여부 확인 필요"],
  "result_schema": {
    "type": "object",
    "properties": {
      "conflict": { "type": "boolean" },
      "evidence_refs": { "type": "array", "items": { "type": "string" } }
    },
    "required": ["conflict", "evidence_refs"],
    "additionalProperties": false
  },
  "signature": {
    "alg": "HMAC-SHA256",
    "key_id": "planner-2026-12",
    "value": "31fb2b0ca1338b221827c8bc34734ee5374d32a940149b809ff2589ecc7c1a10"
  }
}
```

받는 쪽은 실행하기 전에 봉투를 검증한다. 하나라도 맞지 않으면 실행하지 않고 돌려보낸다.

1. `signature`를 뺀 봉투로 서명을 다시 계산해 비교한다. 도구나 만료 시각이 바뀌면 서명이 맞지 않는다.
2. `expires_at`이 지나지 않았는지, `to_agent`가 자신인지, 이미 받은 `handoff_id`가 아닌지 확인한다.
3. `hop_depth`가 `max_hops` 이하이고 `visited_agents`에 자신이 없는지 확인한다.
4. 도구는 `allowed_tools` 안에서만 실행한다. 다시 위임할 때는 도구와 예산을 줄여서만 넘긴다.
5. 결과는 `result_schema`에 맞춰 `lease_expires_at` 전에 돌려준다. 이 시각이 지나면 상위 에이전트는 늦게 온 결과를 받지 않고 담당자에게 넘긴다.

`parent_run_id`는 로그를 이어 보기 위한 추적용 값이다. 누구나 적어 넣을 수 있으므로 신원이나 권한의 근거로 쓰지 않는다. `verified_facts`의 값은 `source_refs`에 적힌 원본을 다시 조회해 확인할 수 있어야 한다.

예시의 서명은 `signature`를 뺀 봉투를 키 순서로 정렬한 공백 없는 UTF-8 JSON으로 만들고, 연습용 키 `demo-key-not-for-production`으로 계산한 HMAC-SHA256 값이다(2026-12-22 실행). HMAC은 받는 쪽도 같은 키를 가지므로 받는 쪽이 서명을 지어낼 수 있다. 서로 믿지 않는 팀이나 조직 사이에서는 개인 키로 서명하고 공개 키로 확인하는 방식을 쓴다.

### 오래 걸리는 작업과 재개

작업 식별자, 현재 상태, 마지막으로 확인한 외부 결과를 저장한다. 아래 상태 머신과 실습용 상태표를 선택한 API·저장소(SQLite, Durable Workflow 등)의 실제 상태값과 연결해 사용한다.

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> WORKING : 워커 할당 · 실행 시작
    WORKING --> INPUT_REQUIRED : 추가 입력 또는<br/>담당자 승인 대기
    INPUT_REQUIRED --> WORKING : 승인·입력 수신<br/>(버전·만료 재검증 통과)
    INPUT_REQUIRED --> CANCELLED : 승인 거절 · TTL 만료 ·<br/>취소 확인
    WORKING --> RECONCILING : 쓰기 응답을 받지 못함<br/>(결과 불명확)
    RECONCILING --> WORKING : 원본 조회로<br/>반영 여부 확정
    RECONCILING --> FAILED : 기한 안에 확정 못 함 ·<br/>수동 대사로 인계
    WORKING --> COMPLETED : 원본 최종 상태<br/>대사 완료
    WORKING --> FAILED : 예산·루프 초과 또는<br/>복구 불가 오류
    WORKING --> CANCELLED : 취소 요청 후<br/>실제 중단 확인
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

| 상태 | 저장하거나 확인할 내용 |
|---|---|
| 진행 중 (`WORKING`) | 실행 단계, 외부 작업 ID, 남은 시간·비용 |
| 추가 입력 필요 (`INPUT_REQUIRED`) | 질문이나 승인 대상, 응답 기한, 재개 조건 |
| 결과 확인 중 (`RECONCILING`) | 보낸 쓰기의 멱등 키와 시각, 원본 조회 결과, 확인 기한. 확정하기 전에는 같은 쓰기를 다시 보내지 않음 |
| 완료 (`COMPLETED`) | 원본 시스템의 최종 상태와 검수 결과 |
| 실패 (`FAILED`) | 성공한 부분, 실패 원인, 재시도·수동 처리 범위 |
| 취소됨 (`CANCELLED`) | 실제 중단 확인과 이미 발생한 외부 변경 |

[`labs/08`](../labs/08-hitl-workflows/README.md)은 상태 이름을 다르게 쓴다. 아래처럼 짝지어 읽는다.

| 이 문서 | `labs/08`의 상태 |
|---|---|
| `INPUT_REQUIRED` | `PENDING_APPROVAL` |
| `WORKING` | `APPROVED`(승인 뒤 실행 대기), `IN_PROGRESS` |
| `RECONCILING` | 따로 없음. 접수 함수가 응답 없이 끝나면 `IN_PROGRESS`에 남고, 원본을 확인한 뒤 `recover_in_progress_action()`으로 정리 |
| `COMPLETED` | `COMPLETED` |
| `FAILED` | `COMPENSATION_REQUIRED`, 보상하는 동안 `COMPENSATING`, 보상까지 끝나면 `COMPENSATED` |
| `CANCELLED` | `REJECTED`(승인 거절) |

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

`max_wall_clock_sec`은 `WORKING`과 `RECONCILING`에서 보낸 시간만 더한다. `INPUT_REQUIRED` 동안에는 멈추고, 기다린 시간은 `approval_ttl_sec`으로 따로 잰다. 그래서 전체 제한 45초와 승인 유효 900초를 함께 둘 수 있다.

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
- [`PRIMARY_OFFICIAL` OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) · [ASI01–ASI10 항목 목록](https://genai.owasp.org/top-10-for-agentic-applications-2026/) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents) (2026-12-22 확인)
- [ReAct 논문 (Yao 외)](https://arxiv.org/abs/2210.03629) · [Plan-and-Solve 논문 (Wang 외)](https://arxiv.org/abs/2305.04091) (2026-12-22 확인)
- [`PRIMARY_REPOSITORY` AI Agents content: Agent Loop and architectures](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
- [`PRIMARY_OFFICIAL` NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)
