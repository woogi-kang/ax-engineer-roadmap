## 접수 화면이 멈췄어요

한 번 더 눌러도 될까요? 서버에는 이미 접수가 있어요.

<!-- visual -->

| 다음 행동 | 결과 |
| :--- | :--- |
| 새 번호 `K2`로 다시 보내요 | 같은 반품이 두 번 접수돼요 |
| `K1`로 다시 물어봐요 | 있던 접수 `B-71`을 받아요 |

## 요청이 지나가는 길

담당자가 본 버전만 승인돼요. 고객이 고치면 처음으로 돌아가요.

<!-- 그림:approval-path -->

## 요청 번호와 접수 번호는 무엇이 다를까요?

AX Desk `v0.8`은 고객의 대리 반품 요청 `R05`를 승인하고 동작 번호 `K1`로 접수해요. 서버는 접수 번호 `B-71`을 만들었지만 응답이 네트워크에서 끊겼어요.

**동작 번호** `K1`은 앱이 요청을 보내기 전에 저장하는 클라이언트 멱등성 키예요. 접수 번호 `B-71`은 서버가 접수를 커밋(저장을 확정하는 것)할 때 발급하는 결과 ID예요. 응답을 못 받았을 때 새 번호로 다시 보내면 같은 반품이 두 번 접수돼요.

같은 동작을 여러 번 요청해도 효과가 한 번 실행한 것과 같으면 **멱등성**(Idempotency)이 있다고 해요. 클라이언트가 같은 키를 보내는 것만으로는 부족해요. 서버도 `K1`과 처리 결과(`B-71`)를 한 트랜잭션으로 저장하고 중복 실행을 막아야 해요. 트랜잭션은 여러 저장을 한 묶음으로 처리해서, 모두 저장되거나 하나도 저장되지 않게 하는 방법이에요.

---

## 1. 실제로 쓸 때 자주 생기는 문제 네 가지

에이전트나 자동화 워크플로우가 외부 시스템(주문·결제·반품 API)에 쓰기 작업을 실행하면 아래 네 지점에서 사고가 나요.

1. **응답 유실 후 중복 실행** · 서버는 `B-71`을 커밋했는데 타임아웃이나 연결 끊김으로 클라이언트가 응답을 못 받아요. 사용자가 버튼을 한 번 더 누르거나 재시도 루프가 새 요청을 보내면 중복 반품이나 이중 환불이 생겨요.
2. **승인한 요청과 실행한 요청이 다름(Stale Approval, 이미 낡아 버린 승인)** · 상담원이 버전 1(강남구 회수지)을 보고 있거나 막 승인했는데, 고객이 주소를 마포구(버전 2)로 바꿔요. 버전을 대조하지 않으면 상담원이 본 적 없는 요청을 처리하게 돼요.
3. **동시 실행 경합(Race Condition, 두 실행이 같은 상태를 두고 앞다투는 상황)** · 두 담당자나 두 워커(요청을 대신 처리하는 서버 프로그램)가 동시에 `승인됨` 상태를 읽고 각각 외부 API를 호출해요.
4. **부분 실패 후 반쪽짜리 상태** · 반품 접수(`B-71`)는 성공했는데 뒤따르는 환불·알림 단계가 실패해요. 보상 트랜잭션(Compensation, 이미 실행한 단계를 되돌리는 처리)이 없으면 접수만 남고 환불은 빠진 불일치 상태로 방치돼요.

---

## 2. 내구성 HITL 상태 머신

HITL(Human-in-the-Loop)은 사람이 중간에 승인해야 다음 단계로 넘어가는 방식이에요. 고위험 쓰기 작업은 한 번에 끝까지 실행하지 않아요. 승인 체크포인트(Interrupt/Resume, 멈췄다가 승인 뒤 이어서 실행)와 **영속 멱등성 저장소(SQLite/PostgreSQL)** 사이에 가둬요.

```mermaid
flowchart TD
    SUB["K1으로 요청"] --> ID{"1. 같은 K1이\n이미 있나요?"}
    ID -->|"있어요"| REP["저장된 상태와\n접수 번호 반환"]
    ID -->|"없어요"| WAIT["2. PENDING_APPROVAL\n저장하고 멈춤"]
    WAIT -->|"반려"| REJ["REJECTED"]
    WAIT -->|"본 버전으로 승인"| OK["APPROVED"]
    OK -->|"요청이 바뀜"| WAIT
    OK -->|"UPDATE 1행"| RUN["3. IN_PROGRESS\n접수와 환불 요청"]
    RUN -->|"모두 성공"| DONE["COMPLETED"]
    RUN -->|"환불 거절"| COMP["COMPENSATION_REQUIRED\n보상 뒤 COMPENSATED"]
    RUN -->|"응답이 끊김"| ASK{"4. 상대 시스템에서\n결과 조회"}
    ASK -->|"끝남"| DONE
    ASK -->|"접수만 있음"| COMP
    ASK -->|"접수 없음"| OK
```

### 실행 제어 방식 비교

| 구성 방식 | 장점 | 한계 | 적합한 구간 |
| :--- | :--- | :--- | :--- |
| **단순 동기 호출 + 재시도** | 구현이 가장 단순함 | 쓰기 API에서 중복 생성 위험 | 읽기 전용 조회(GET) |
| **DB 멱등성 키 + 조건부 UPDATE** | 외부 브로커(메시지를 맡았다가 전달하는 서버) 없이 단일 DB로 중복·경합 차단 | 장시간 다단계 워크플로우는 상태 테이블 직접 관리 필요 | 반품 접수, 티켓 생성, 단일 결제 |
| **체크포인트 기반 HITL + 보상(Saga)** | 재시작 복구, 승인 버전 검증, 부분 실패 롤백 지원 | 상태 전이·보상 함수 설계 비용 발생 | 환불·정산·대리 접수 등 고위험 AI 워크플로우 |

Saga는 여러 단계를 차례로 실행하다 한 단계가 실패하면 앞 단계를 보상 트랜잭션으로 되돌리는 패턴이에요.

같은 승인 체크포인트를 LangGraph의 `interrupt()`와 체크포인터로 옮기면 무엇을 덜 짜고 무엇을 그대로 짜는지는 [에이전트 프레임워크](/ax/agent-frameworks/) 강의에서 비교해요.

---

## 3. 상태 전이와 조건부 잠금

### 상태별 허용 행동

이 팀은 30분 안에 검토하지 못한 건을 팀장에게 알려요. 그래도 **기한이 지났다고 자동으로 승인하지는 않아요.**

| 현재 상태 | 허용되는 다음 행동 |
| :--- | :--- |
| `PENDING_APPROVAL` (검토 대기) | 승인자 목록에 있는 담당자가 누락 정보를 확인해 `approve`하거나 사유를 남겨 `reject`해요. 이때 자기가 본 버전 번호를 함께 넘겨요. 고객은 요청을 고칠 수 있어요. |
| `APPROVED` (승인됨) | `approved_version == request_version`일 때만 `IN_PROGRESS`로 전이해요. 고객이 요청을 고치면 검토 대기로 돌아가요. |
| `REJECTED` (반려됨) | 실행도 수정도 하지 않아요. 고객이 다시 원하면 새 동작 번호로 접수해요. |
| `IN_PROGRESS` (접수 중) | 다른 담당자나 워커는 조회만 해요. 응답이 끊겨 여기에 남으면 상대 시스템에서 결과를 확인한 뒤 `recover_in_progress_action`으로 옮겨요. |
| `COMPENSATION_REQUIRED` (보상 필요) | 한 호출자만 `COMPENSATING`(보상 중)으로 바꾸고, `B-71`에 멱등 보상 함수를 실행해 `COMPENSATED`로 정리해요. |
| `COMPLETED` (접수 완료) | 접수 번호 `B-71`을 안내해요. 같은 `K1`으로 다시 요청하면 캐시된 결과만 돌려줘요. |

접수를 시작한 뒤에는 요청을 고치지 못해요. `B-71`이 이미 있는 요청을 고쳐서 다시 승인하면 같은 `K1`으로 `B-72`가 새로 생기고, `B-71`은 취소되지 않은 채 남기 때문이에요.

### 승인은 목록에 있는 사람만

`record_decision`은 엔진을 만들 때 넘긴 승인자 목록(`approver_ids`)에 있는 검토자의 결정만 기록해요. 서비스 계정 `svc-ax-desk`나 `system`이 승인을 시도하면 `ApprovalBoundaryError`가 나고 상태는 `PENDING_APPROVAL` 그대로예요. 목록을 넘기지 않으면 아무도 승인할 수 없어요. 이름만 보고 막으면 뚫리는 까닭은 「[업무 분석과 재설계](/ax/analysis/)」에서 봤어요.

이 랩도 `reviewer_id`를 부르는 쪽이 넘긴 글자로 받아요. 실제 서비스에서는 서버가 로그인 정보로 검토자를 확인하고 승인 권한을 조회한 뒤에 이 함수를 불러야 해요.

### 승인할 때 본 버전을 함께 넘겨요

고객이 주소를 바꾸는 때는 두 가지예요. 막는 자리도 달라요.

| | 상담원이 보는 동안 바뀜 | 승인한 뒤 바뀜 |
| :--- | :--- | :--- |
| 일어난 순서 | 버전 1 화면을 열어요. 고객이 버전 2로 바꿔요. 상담원이 승인을 눌러요. | 버전 1을 승인해요. 고객이 버전 2로 바꿔요. 워커가 실행해요. |
| 막는 함수 | `record_decision` | `resume_action` |
| 막는 근거 | 상담원이 본 버전 1이 지금 버전 2와 달라요. | 요청을 고칠 때 검토 대기로 돌아가서 `APPROVED`가 아니에요. |
| 다음 행동 | 화면을 새로 열고 버전 2를 확인해요. | 버전 2를 다시 승인받아요. |

왼쪽은 승인 기록만 봐서는 알 수 없어요. 그래서 `record_decision`은 상담원이 본 버전을 `expected_version`으로 받아요. 상담원이 버전 1을 보고 승인을 눌렀는데 지금 버전이 2라면 이런 오류가 나고, 상태는 검토 대기 그대로예요.

```text
Stale view of K6: reviewer saw version 1, current version is 2
```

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

한 행을 돌려받은 호출자만 `K1`으로 접수를 진행해요. `0`행이면 요청을 보내지 않고 현재 상태를 다시 조회해요. 담당자 A와 B가 거의 동시에 누르면 이런 순서로 지나가요.

| 순서 | 담당자 A | 담당자 B |
| :--- | :--- | :--- |
| 1 | `APPROVED`를 읽어요. | `APPROVED`를 읽어요. |
| 2 | UPDATE가 1행을 돌려줘요. 상태가 `IN_PROGRESS`로 바뀌어요. | A가 저장을 마칠 때까지 기다려요. |
| 3 | 접수를 요청해 `B-71`을 받아요. | UPDATE가 0행을 돌려줘요. 접수를 요청하지 않아요. |

`WHERE`에서 `state`와 버전 두 줄을 지우면 어떻게 될까요? 표의 3번 줄이 어떻게 바뀔지 먼저 적어 보세요.

<details>
<summary>풀이 확인하기</summary>

B의 UPDATE도 1행을 돌려줘요. B도 자기가 실행권을 얻은 줄 알고 접수를 요청해서 접수 함수가 두 번 불려요. 랩 08의 답안에서 이 조건을 지우고 테스트하면 11개 가운데 두 워커가 같은 `APPROVED`를 실행하는 테스트 하나가 실패해요.

</details>

보상도 같은 방법으로 막아요. `COMPENSATION_REQUIRED`를 `COMPENSATING`으로 바꾼 호출자만 보상 함수를 실행해요.

### 응답이 끊기면 결과부터 확인해요

첫 장면으로 돌아가요. 주문 서버는 `B-71`을 만들었는데 엔진은 그 번호를 받지 못했어요. 엔진에 저장된 상태는 `IN_PROGRESS`이고 접수 번호 칸은 비어 있어요. 이때 `K1`으로 다시 요청해도 엔진은 저장된 그대로, 번호가 빈 결과를 돌려줘요. `B-71`은 주문 시스템에 `K1`을 조회해야 알 수 있어요.

오류가 났다고 모두 실패는 아니에요. 상대가 거절했는지, 대답을 못 들었는지부터 나눠요.

| 일어난 일 | 지금 아는 것 | 다음 행동 |
| :--- | :--- | :--- |
| 접수 응답이 끊겼어요. | 접수됐는지 몰라요. | `K1`으로 주문 시스템을 조회해요. |
| 환불이 거절됐어요. | 돈이 나가지 않았어요. | `B-71`을 취소하는 보상을 실행해요. |
| 환불 응답이 끊겼어요. | 돈이 나갔는지 몰라요. | 환불 번호로 결제 시스템을 조회해요. |

환불 응답이 끊겼는데 실패로 보고 `B-71`을 취소하면, 돈은 나가고 접수는 사라질 수 있어요. 그래서 환불 요청에도 번호를 붙여요. 엔진은 환불 함수에 접수 번호를 넘기니 `refund-B-71`처럼 만들면 조회할 때 같은 번호를 다시 쓸 수 있어요. 결제 시스템이 이 번호로 조회하는 기능을 주는지는 연결하기 전에 확인해요.

엔진은 환불 함수가 `DownstreamRejectedError`를 낼 때만 거절로 봐요. 다른 오류는 모두 결과를 모르는 것으로 보고 `IN_PROGRESS`에 남겨요. 환불 함수를 짤 때는 결제 시스템이 분명히 거절한 응답만 이 오류로 바꿔요.

조회한 사람이나 복구 작업은 결과를 `recover_in_progress_action`에 알려요.

| 조회 결과 | 넘기는 값 | 다음 상태 |
| :--- | :--- | :--- |
| 접수가 있고 뒤 단계도 끝났어요(뒤 단계가 없는 경우 포함). | `downstream_succeeded=True`, `external_ref="B-71"` | `COMPLETED` |
| 접수만 있고 환불은 안 나갔어요. | `downstream_succeeded=False`, `external_ref="B-71"` | 보상을 거쳐 `COMPENSATED` |
| 접수도 없어요. | `downstream_succeeded=False` | `APPROVED`. 같은 `K1`으로 다시 실행해요. |
| 조회가 안 돼요. | 부르지 않아요. | `IN_PROGRESS` 그대로. 담당자에게 넘겨요. |

환불 기록이 없다고 나오면 시간을 두고 한 번 더 조회한 뒤 보상해요. 요청이 늦게 처리될 수도 있어요. 접수가 없다고 나와도 새 번호를 만들지 않아요. 늦게 도착한 첫 요청이 그 뒤에 처리될 수 있는데, 같은 `K1`이면 주문 서버가 중복을 막아 줘요.

---

## 4. 실제 검증 결과 (`labs/08-hitl-workflows`)

AX Desk `v0.8` 레퍼런스 엔진(`SQLite` 영속화)에 장애와 경합을 넣고 자동 테스트한 결과예요. 2026-12-23에 Python 3.14.1로 돌려 11개 테스트가 모두 통과했어요.

| 검증 시나리오 | 주입된 조건 | 확인한 결과 |
| :--- | :--- | :--- |
| 프로세스 재시작 복구 | `PENDING_APPROVAL` 저장 후 DB 재오픈 | 체크포인트 상태(`R05`) 유지 |
| 저장한 뒤 응답 유실 | 엔진이 `B-71`과 `COMPLETED`를 저장한 직후 `ConnectionError` 발생 | `K1` 재시도 시 `B-71` 반환, 생성 호출 `1회` |
| 저장하기 전 응답 유실 | 접수 함수가 오류로 끝나 `IN_PROGRESS`에 남음 | 조회 결과에 따라 `COMPLETED`, `COMPENSATED`, `APPROVED`로 이동 |
| 두 워커의 동시 실행 | 두 스레드가 같은 `APPROVED`를 읽은 뒤 `resume_action` 호출 | 접수 함수 호출 `1회` |
| 보는 동안 주소 변경 | 지금은 `v2`인데 `expected_version=1`로 승인과 반려 시도 | 둘 다 거절(`ValueError`), 검토 대기 유지 |
| 승인 후 주소 변경(`R06`) | 승인 후 `payload` 수정(`v1`에서 `v2`) | 실행 차단, `v2` 재승인 후 완료 |
| 반려된 요청 재개 시도 | `reject` 기록 후 재개와 수정 시도 | 둘 다 거절(`ValueError`), 외부 호출 `0회` |
| 환불 거절과 멱등 보상 | `B-71` 생성 후 환불 거절, 두 스레드가 동시에 보상 호출 | 보상 함수 `1회` 실행. 보상이 필요한 요청은 수정 거절 |
| 환불 응답 시간 초과 | `B-71` 생성 후 환불 함수에서 `TimeoutError` 발생 | 보상하지 않고 `IN_PROGRESS` 유지, 조회 뒤 `COMPLETED` |

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·운영 담당자는 아래 세 상황마다 현재 상태, 다음 행동, 판단 근거를 한 줄씩 정리해 **팀의 승인 운영 규칙**을 완성해요. 정리한 뒤 [승인과 재시도 처리하기](/ax/projects/approval/#practice) 실습에서 같은 상황을 직접 눌러 결과를 대조해요.

1. 시간 초과 뒤 `K1`을 조회하니 승인 내용과 일치하는 `B-71`이 나왔어요.
2. `K1`을 조회하려는데 주문 시스템이 점검 중이에요.
3. 회수지 변경 요청 `R06`을 승인한 뒤, 실행 전에 고객이 주소를 다시 수정했어요.

<details>
<summary>풀이 확인하기</summary>

1. **`IN_PROGRESS`를 `COMPLETED`로 바꾸고 `B-71`을 안내해요.** 이미 같은 상품과 수량으로 접수됐어요. 다시 접수하지 않아요.
2. **`IN_PROGRESS`를 유지하고 조회만 재시도해요.** 접수됐는지 아직 몰라요. 예를 들어 5초 뒤, 15초 뒤에 조회하고 모두 실패하면 `K1`과 마지막 조회 시각을 담당자에게 넘겨요. 중복 검사를 보장하는지 모르면 자동으로 재접수하지 않아요.
3. **`PENDING_APPROVAL`로 되돌려요.** 주소가 바뀌어 요청 버전이 2가 됐다면 버전 1 승인으로 실행할 수 없어요. 새 주소를 확인하고 다시 승인받아요.

</details>

- 승인 기록에 무엇을 남길지, 발송 도구가 호출되기 전에 훅으로 어떻게 멈추는지는 [**승인 절차와 도구 호출 훅 설계하기**](/tips/harness/workflow/)에서 이어서 확인해요.

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/08-hitl-workflows/`에서 **AX Desk `v0.8` SQLite 내구성 HITL 워크플로우 엔진**을 직접 구현하고 11개 자동 검증 테스트를 통과시켜요. Python 3.11+ 표준 라이브러리(`sqlite3`)만으로 동작해요.

### 구현 과제 (`labs/08-hitl-workflows/starter/workflow_engine.py`)

- `submit_action(action_key, ticket_id, payload)`에 SQLite 영속 멱등성 키 검사 구현 (`B-71` 커밋 후 응답 유실 재시도 시 `replayed=True`). 같은 키로 두 요청이 동시에 와도 한 행만 저장
- 고위험 작업의 `PENDING_APPROVAL` 체크포인트 저장 및 `record_decision(approve/reject, reviewer_id, expected_version)` 기록. `approver_ids`에 없는 검토자는 `ApprovalBoundaryError`로 차단하고, 본 버전이 지금 버전과 다르면 거절
- `update_request_payload()`로 버전 증가 시 기존 승인을 무효화하고 `approved_version == request_version` 조건부 전이 강제. 수정은 `PENDING_APPROVAL`과 `APPROVED`에서만 허용
- 두 워커가 같은 행을 읽어도 한쪽만 실행하도록 `resume_action()`과 `compensate()`의 상태 전이를 조건부 `UPDATE`로 구현
- 하위 환불/알림이 `DownstreamRejectedError`로 거절되면 `COMPENSATION_REQUIRED` 기록 및 `compensate()` 멱등 실행
- 응답이 끊겨 `IN_PROGRESS`에 남은 작업을 조회 결과에 따라 옮기는 `recover_in_progress_action()` 구현

### 실행 및 검증 명령어

직접 구현한 starter로 테스트 11개를 돌려요.

```bash
cd labs
AX_LAB_TARGET=starter pytest 08-hitl-workflows/tests
```

Windows에서는 Git Bash를 열고 `python3`만 `python`으로 바꿔 쳐요. PowerShell은 명령 앞에 붙은 `AX_LAB_TARGET=starter`를 알아듣지 못해요. [실습 환경 준비](/ax/setup/) 2절의 방법으로 나눠 쳐요.

막히면 같은 `labs` 폴더에서 레퍼런스 구현(solution)을 돌려 견줘요.

```bash
pytest 08-hitl-workflows/tests
```

### 끊긴 접수를 직접 정리해 보기

첫 장면을 엔진으로 만들어 봐요. 아래 코드를 `labs/08-hitl-workflows/solution/lost_reply.py`로 저장해요. `create_return`은 주문 시스템에 `B-71`을 저장한 뒤 응답을 끊어요.

```python
from workflow_engine import DurableWorkflowEngine

orders = {}  # 주문 시스템이 저장한 접수


def create_return(action_key, ticket_id, payload):
    orders[action_key] = "B-71"
    raise ConnectionError("응답이 끊겼어요")


engine = DurableWorkflowEngine(create_return_fn=create_return, approver_ids={"manager-kim"})
seen = engine.submit_action("K1", "R05", {"item": "키보드", "qty": 1})
engine.record_decision("K1", decision="approve", reviewer_id="manager-kim", expected_version=seen.version)

try:
    engine.resume_action("K1")
except ConnectionError as error:
    print("접수 요청:", error)

again = engine.submit_action("K1", "R05", {"item": "키보드", "qty": 1})
print("같은 K1으로 다시 요청:", again.state, again.receipt_id)

found = orders.get("K1")
print("주문 시스템에서 K1 조회:", found)

settled = engine.recover_in_progress_action(
    "K1", downstream_succeeded=found is not None, external_ref=found
)
print("정리한 뒤:", settled.state, settled.receipt_id)
```

뒤 세 줄에 무엇이 나올지 먼저 적고 실행해 보세요.

```bash
python3 08-hitl-workflows/solution/lost_reply.py
```

<details>
<summary>실행 결과와 풀이</summary>

```text
접수 요청: 응답이 끊겼어요
같은 K1으로 다시 요청: IN_PROGRESS None
주문 시스템에서 K1 조회: B-71
정리한 뒤: COMPLETED B-71
```

둘째 줄에서 접수 번호가 `None`이에요. 엔진은 `B-71`을 저장한 적이 없으니 같은 번호로 다시 물어도 알려 주지 못해요. 주문 시스템을 조회해서 얻은 번호를 엔진에 알려 줘야 `COMPLETED`가 돼요.

</details>

이번에는 `orders[action_key] = "B-71"` 줄을 `pass`로 바꿔요. 요청이 주문 시스템에 닿기 전에 끊긴 상황이에요. 마지막 두 줄이 어떻게 바뀔지 적고 다시 실행해 보세요.

<details>
<summary>실행 결과와 풀이</summary>

```text
접수 요청: 응답이 끊겼어요
같은 K1으로 다시 요청: IN_PROGRESS None
주문 시스템에서 K1 조회: None
정리한 뒤: APPROVED None
```

앞 두 줄은 똑같아요. 엔진이 가진 기록만으로는 두 상황을 가르지 못해요. 조회해 보니 접수가 없어서 `APPROVED`로 돌아갔고, 이제 `resume_action("K1")`로 같은 번호를 다시 보낼 수 있어요.

</details>

---

## 공식 문서

- [AWS의 멱등 API 설계와 요청 번호 사용 사례](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [Microsoft의 일시 오류와 재시도 패턴](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)
- [PostgreSQL의 UPDATE와 RETURNING 사용법](https://www.postgresql.org/docs/current/sql-update.html)
