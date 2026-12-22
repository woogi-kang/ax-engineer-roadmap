## 접수 화면이 멈추면 한 번 더 눌러도 될까요?

AX Desk `v0.8`은 고객의 대리 반품 요청 `R05`를 승인하고 동작 번호 `K1`로 접수해요. 서버는 접수 번호 `B-71`을 만들었지만 응답이 네트워크에서 끊겼어요. 이 상황에서 다음 행동을 바꿔 보며 결과를 비교해 보세요.

<!-- visual -->

**동작 번호** `K1`은 앱이 요청을 보내기 전에 저장하는 클라이언트 멱등성 키예요. 접수 번호 `B-71`은 서버가 실제 접수를 커밋할 때 발급하는 결과 ID예요. 응답을 못 받았을 때 새 번호로 다시 보내면 같은 반품이 두 번 접수돼요.

같은 동작을 여러 번 요청해도 효과가 한 번 실행한 것과 같으면 **멱등성**(Idempotency)이 있다고 해요. 클라이언트가 같은 키를 보내는 것만으로는 부족해요. 서버도 `K1`과 처리 결과(`B-71`)를 트랜잭션으로 함께 저장하고 중복 실행을 막아야 해요.

---

## 1. 프로덕션에서 자주 터지는 4가지 실패 모드

에이전트나 자동화 워크플로우가 외부 시스템(주문·결제·반품 API)에 쓰기 작업을 실행하면 아래 네 지점에서 사고가 나요.

1. **응답 유실 후 중복 실행** · 서버는 `B-71`을 커밋했는데 타임아웃이나 연결 끊김으로 클라이언트가 응답을 못 받아요. 사용자가 버튼을 한 번 더 누르거나 재시도 루프가 새 요청을 보내면 중복 반품이나 이중 환불이 생겨요.
2. **승인 뒤 요청 변경(Stale Approval, 이미 낡아 버린 승인)** · 상담원이 버전 1(강남구 회수지)을 승인했는데, 실제 실행 직전에 고객이 주소를 마포구(버전 2)로 바꿔요. 버전을 대조하지 않고 실행하면 낡은 승인으로 바뀐 요청을 처리하게 돼요.
3. **동시 실행 경합(Race Condition, 두 실행이 같은 상태를 두고 앞다투는 상황)** · 두 담당자나 두 워커가 동시에 `승인됨` 상태를 읽고 각각 외부 API를 호출해요.
4. **부분 실패 후 반쪽짜리 상태** · 반품 접수(`B-71`)는 성공했는데 뒤따르는 환불·알림 단계가 실패해요. 보상 트랜잭션(Compensation, 이미 실행한 단계를 되돌리는 처리)이 없으면 접수만 남고 환불은 빠진 불일치 상태로 방치돼요.

---

## 2. 아키텍처와 트레이드오프: 내구성 HITL 상태 머신

HITL(Human-in-the-Loop)은 사람이 중간에 승인해야 다음 단계로 넘어가는 방식이에요. 고위험 쓰기 작업은 한 번에 끝까지 실행하지 않아요. 승인 체크포인트(Interrupt/Resume, 멈췄다가 승인 뒤 이어서 실행)와 **영속 멱등성 저장소(SQLite/PostgreSQL)** 사이에 가둬요.

```mermaid
flowchart TD
    SUB["submit_action(K1, R05, payload)"] --> ID{"1. 멱등성 조회\n이미 COMPLETED / COMPENSATED?"}
    ID -->|Yes| REP["기존 B-71 반환 (replayed=True)"]
    ID -->|No| HITL["2. 승인 체크포인트\nPENDING_APPROVAL 저장 후 중단"]
    HITL -->|요청 수정| VER["request_version += 1\n기존 승인 무효화"]
    VER --> HITL
    HITL -->|반려| REJ["REJECTED · 실행 차단"]
    HITL -->|"승인 (버전 일치)"| RES["3. 재개 (Resume)\nB-71 생성 즉시 커밋"]
    RES --> NEXT{"후속 환불 · 알림 성공?"}
    NEXT -->|성공| DONE["COMPLETED"]
    NEXT -->|실패| COMP["COMPENSATION_REQUIRED\n보상 트랜잭션 → COMPENSATED"]
```

### 실행 제어 방식별 트레이드오프

| 구성 방식 | 장점 | 한계 | 적합한 구간 |
| :--- | :--- | :--- | :--- |
| **단순 동기 호출 + 재시도** | 구현이 가장 단순함 | 쓰기 API에서 중복 생성 위험 | 읽기 전용 조회(GET) |
| **DB 멱등성 키 + 조건부 UPDATE** | 외부 브로커 없이 단일 DB로 중복·경합 차단 | 장시간 다단계 워크플로우는 상태 테이블 직접 관리 필요 | 반품 접수, 티켓 생성, 단일 결제 |
| **체크포인트 기반 HITL + 보상(Saga)** | 재시작 복구, 승인 버전 검증, 부분 실패 롤백 지원 | 상태 전이·보상 함수 설계 비용 발생 | 환불·정산·대리 접수 등 고위험 AI 워크플로우 |

Saga는 여러 단계를 차례로 실행하다 한 단계가 실패하면 앞 단계를 보상 트랜잭션으로 되돌리는 패턴이에요.

같은 승인 체크포인트를 LangGraph의 `interrupt()`와 체크포인터로 옮기면 무엇을 덜 짜고 무엇을 그대로 짜는지는 [에이전트 프레임워크](/ax/agent-frameworks/) 강의에서 비교해요.

---

## 3. 프로덕션 명세: 상태 전이와 조건부 잠금

### 상태별 허용 행동

이 팀은 30분 안에 검토하지 못한 건을 팀장에게 알려요. 그래도 **기한이 지났다고 자동으로 승인하지는 않아요.**

| 현재 상태 | 허용되는 다음 행동 |
| :--- | :--- |
| `PENDING_APPROVAL` (검토 대기) | 승인자 목록에 있는 담당자가 누락 정보를 확인해 `approve`하거나 사유를 남겨 `reject`해요. |
| `APPROVED` (승인됨) | `approved_version == request_version`일 때만 `IN_PROGRESS`로 전이해요. |
| `IN_PROGRESS` (접수 중) | 결과를 기다려요. 다른 담당자나 워커는 조회만 해요. |
| `COMPENSATION_REQUIRED` (보상 필요) | 생성된 `B-71`에 멱등 보상 함수를 실행해 `COMPENSATED`로 정리해요. |
| `COMPLETED` (접수 완료) | 접수 번호 `B-71`을 안내해요. 같은 `K1`으로 다시 요청하면 캐시된 결과만 돌려줘요. |

### 승인은 목록에 있는 사람만

`record_decision`은 엔진을 만들 때 넘긴 승인자 목록(`approver_ids`)에 있는 검토자의 결정만 기록해요. 서비스 계정 `svc-ax-desk`나 `system`이 승인을 시도하면 `ApprovalBoundaryError`가 나고 상태는 `PENDING_APPROVAL` 그대로예요. 목록을 넘기지 않으면 아무도 승인할 수 없어요. 이름만 보고 막으면 뚫리는 까닭은 「[업무 분석과 재설계](/ax/analysis/)」에서 봤어요.

이 랩도 `reviewer_id`를 부르는 쪽이 넘긴 글자로 받아요. 실제 서비스에서는 서버가 로그인 정보로 검토자를 확인하고 승인 권한을 조회한 뒤에 이 함수를 불러야 해요.

### 동시 실행을 막는 조건부 UPDATE

두 사람이 동시에 `승인됨`을 읽고 접수를 눌러도 한쪽만 실행권을 얻게 할 수 있어요. 상태 확인과 변경을 한 문장으로 묶으면 돼요.

```sql
UPDATE returns
SET state = 'IN_PROGRESS'
WHERE ticket_id = 'R05'
  AND state = 'APPROVED'
  AND approved_version = 1
  AND request_version = 1
RETURNING action_id;
```

한 행을 돌려받은 호출자만 `K1`로 접수를 진행해요. `0`행이면 요청을 보내지 않고 현재 상태를 다시 조회해요.

---

## 4. 실제 검증 결과 (`labs/08-hitl-workflows`)

AX Desk `v0.8` 레퍼런스 엔진(`SQLite` 영속화)에서 5가지 장애·경합 시나리오를 자동 테스트한 결과예요.

| 검증 시나리오 | 주입된 조건 | 기대 결과 | 검증 결과 |
| :--- | :--- | :--- | :--- |
| 프로세스 재시작 복구 | `PENDING_APPROVAL` 저장 후 DB 재오픈 | 체크포인트 상태(`R05`) 유지 | **PASS** |
| 응답 유실 후 재시도 | `B-71` 커밋 직후 `ConnectionError` 발생 | `K1` 재시도 시 `B-71` 반환, 생성 호출 `1회` | **PASS** |
| 승인 후 주소 변경(`R06`) | 승인 후 `payload` 수정(`v1 -> v2`) | 구버전 실행 차단, `v2` 재승인 후 완료 | **PASS** |
| 반려된 요청 재개 시도 | `reject` 기록 후 `resume_action` 호출 | 실행 차단(`ValueError`), 외부 호출 `0회` | **PASS** |
| 부분 실패와 멱등 보상 | `B-71` 생성 후 환불 API 타임아웃 | `COMPENSATION_REQUIRED` 기록, 중복 보상 호출에도 `1회`만 실행 | **PASS** |

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·운영 담당자는 아래 세 상황마다 현재 상태, 다음 행동, 판단 근거를 한 줄씩 정리해 **팀의 승인 운영 규칙**을 완성해요. 정리한 뒤 [승인과 재시도 안전하게 처리하기](/ax/projects/approval/#practice) 실습에서 같은 상황을 직접 눌러 결과를 대조해요.

1. 시간 초과 뒤 `K1`을 조회하니 승인 내용과 일치하는 `B-71`이 나왔어요.
2. `K1`을 조회하려는데 주문 시스템이 점검 중이에요.
3. 회수지 변경 요청 `R06`을 승인한 뒤, 실행 전에 고객이 주소를 다시 수정했어요.

<details>
<summary>풀이 확인하기</summary>

1. **`COMPLETED`로 기록하고 `B-71`을 안내해요.** 이미 같은 상품과 수량으로 접수됐어요.
2. **결과 미확인 상태를 유지하고 조회만 재시도해요.** 예를 들어 5초 뒤, 15초 뒤에 조회하고 모두 실패하면 `K1`과 마지막 조회 시각을 담당자에게 넘겨요. 중복 검사를 보장하는지 모르면 자동으로 재접수하지 않아요.
3. **`PENDING_APPROVAL`로 되돌려요.** 주소가 바뀌어 요청 버전이 2가 됐다면 버전 1 승인으로 실행할 수 없어요. 새 주소를 확인하고 다시 승인받아요.

</details>

- 에이전트 작업 흐름에 체크포인트와 승인 단계를 끼워 넣는 실전 패턴은 [**승인과 복구가 있는 워크플로우 하네스**](/tips/harness/workflow/)에서 이어서 확인해요.

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/08-hitl-workflows/`에서 **AX Desk `v0.8` SQLite 내구성 HITL 워크플로우 엔진**을 직접 구현하고 9개 자동 검증 테스트를 통과시켜요. Python 3.11+ 표준 라이브러리(`sqlite3`)만으로 동작해요.

### 구현 과제 (`labs/08-hitl-workflows/starter/workflow_engine.py`)

- `submit_action(action_key, ticket_id, payload)`에 SQLite 영속 멱등성 키 검사 구현 (`B-71` 커밋 후 응답 유실 재시도 시 `replayed=True`)
- 고위험 작업의 `PENDING_APPROVAL` 체크포인트 저장 및 `record_decision(approve/reject, reviewer_id)` 기록. `approver_ids`에 없는 검토자는 `ApprovalBoundaryError`로 차단
- `update_request_payload()`로 버전 증가 시 기존 승인을 무효화하고 `approved_version == request_version` 조건부 전이 강제
- 하위 환불/알림 실패 시 `COMPENSATION_REQUIRED` 기록 및 `compensate()` 멱등 실행

### 실행 및 검증 명령어

```bash
cd labs

# 1) 직접 구현(starter)을 대상으로 9개 내구성·장애 주입 테스트 실행
AX_LAB_TARGET=starter pytest 08-hitl-workflows/tests

# 2) 레퍼런스 구현(solution) 검증
pytest 08-hitl-workflows/tests
```

---

## 공식 문서

- [AWS의 멱등 API 설계와 요청 번호 사용 사례](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [Microsoft의 일시 오류와 재시도 패턴](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)
- [PostgreSQL의 UPDATE와 RETURNING 사용법](https://www.postgresql.org/docs/current/sql-update.html)
