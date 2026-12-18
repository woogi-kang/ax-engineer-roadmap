## 40분짜리 보고서를 자동화하면 몇 분을 아낄까요?

운영팀은 오전 9시에 전날 결제 보고서를 만들기 시작해요. 팀장 승인을 기다리는 시간을 바꾸며 담당자가 아낀 시간과 업무가 끝나는 시각을 비교해 보세요.

<!-- visual -->

현재 업무 흐름(AS-IS)에서는 주문 파일 내려받기 5분, 취소·중복 확인과 합산 12분, 보고서 작성과 검산 8분, 팀장 승인 대기 15분이 걸려요.
시작부터 승인까지 걸린 경과 시간(Lead Time)은 40분이지만, 담당자가 직접 손으로 일한 작업 시간(Active Time)은 25분이에요. **두 숫자를 섞어 계산하면** 자동화 효과를 과대평가하거나 병목이 없는 구간에 개발 시간을 쓰게 돼요.

---

## 1. 프로세스 재설계 없이 자동화할 때 터지는 4가지 실패 모드

기존 수동 절차를 그대로 코드로 옮기기만 하면 아래 네 가지 문제가 반복돼요.

1. **고정 승인 시각 병목 무시** · 담당자 작업을 25분에서 10분으로 줄여 9시 12분에 보고서를 올렸다고 해 볼게요. 팀장이 매일 9시 40분에만 확인한다면 최종 완료 시각은 1분도 당겨지지 않아요.
2. **암묵적 예외 규칙 누락** · “중복을 빼 주세요”라는 말만 듣고 금액이 같은 행을 지우면 서로 다른 7천 원짜리 주문까지 지워져요. 실제로 제외할 행의 기준(주문 번호 일치 여부, 금액 충돌 시 중단 규칙)을 문서와 코드로 고정해야 해요.
3. **유지보수 시간이 절감 시간을 잠식** · 하루 15분씩 월 20일(300분)을 아껴도, 원본 파일 양식이 매주 바뀌면 점검에 월 5시간(300분)을 써요. 그러면 순절감 시간은 0분이 되고 도구 비용만큼 손해가 나요.
4. **허용되지 않은 상태 이동과 AI 자가 승인** · 상태 전이 규칙이 코드에 없으면 접수 직후 완료로 건너뛸 수 있어요. 사람 승인이 필요한 `PENDING_APPROVAL` 건을 봇이 스스로 `APPROVED`로 바꾸는 사고도 생겨요.

---

## 2. 아키텍처와 트레이드오프: 명시적 상태 머신 + HITL 승인 경계

AX Desk `v0.2`는 모든 티켓과 보고서 흐름을 **유한 상태 머신(Finite State Machine, 정해진 상태와 허용된 이동만 있는 모델)**으로 모델링해요. 허용되지 않은 상태 전이와 사람이 아닌 주체(`system`, `ai_bot`)의 승인은 코드 레벨에서 바로 막아요. 승인과 반려를 사람만 하도록 두는 이 경계를 HITL(Human-in-the-Loop, 사람이 판단 단계에 들어가는 방식)이라고 불러요.

```mermaid
stateDiagram-v2
    [*] --> RECEIVED
    RECEIVED --> TRIAGED: 분류 완료
    TRIAGED --> AUTO_GUIDED: 단순 절차 안내
    TRIAGED --> PENDING_APPROVAL: 대리 접수 · 예외
    AUTO_GUIDED --> COMPLETED: 안내 발송
    PENDING_APPROVAL --> APPROVED: 사람 승인 (사유 필수)
    PENDING_APPROVAL --> REJECTED: 사람 반려 (사유 필수)
    APPROVED --> COMPLETED
    REJECTED --> COMPLETED
    COMPLETED --> [*]
```

### 프로세스 개선 방식별 트레이드오프

| 개선 방식 | 담당자 작업 시간 | 전체 경과 시간 | 주요 리스크 | 적합한 상황 |
| :--- | :--- | :--- | :--- | :--- |
| **수동 집계만 스크립트화** | 크게 감소 (25분 → 10분) | 승인 대기 고정 시 변동 없음 | 승인 병목과 원본 포맷 변경에 취약 | 담당자 여유 시간 확보가 최우선일 때 |
| **승인 일정·임계치 재설계 + 자동화** | 크게 감소 | 함께 단축 (40분 → 27분) | 승인자 합의와 예외 기준 문서화 필요 | 최종 보고 마감 시각 단축이 목표일 때 |
| **승인 단계 완전 제거** | 최소 | 최소 | 오집계·오환불 시 정정 비용 급증 | 금액·상태 변경이 없는 내부 참고 지표 |

---

## 3. 프로덕션 스펙: 상태 전이 규칙과 감사 로그

상태 머신은 단순 문자열 필드가 아니에요. **허용 전이 테이블 + 권한 경계 + 불변 감사 로그**로 구현해요.

| 검증 항목 | 프로덕션 규칙 | 위반 시 동작 |
| :--- | :--- | :--- |
| **허용 전이 테이블** | `RECEIVED -> TRIAGED`, `TRIAGED -> AUTO_GUIDED \| PENDING_APPROVAL`, `PENDING_APPROVAL -> APPROVED \| REJECTED`, `AUTO_GUIDED \| APPROVED \| REJECTED -> COMPLETED` | `IllegalStateTransitionError` 발생, 상태 불변 |
| **종료 상태 불변성** | `COMPLETED` 이후 어떤 상태로도 재전이 불가 | `IllegalStateTransitionError` 발생 |
| **HITL 승인 경계** | `APPROVED`, `REJECTED` 전이는 `system`, `ai_bot`, 빈 문자열 불가 | `ApprovalBoundaryError` 발생 |
| **승인·반려 사유 필수** | `APPROVED`, `REJECTED` 시 비어 있지 않은 `reason` 필수 | `ValueError` 발생 |
| **감사 로그(`audit_log`)** | 모든 정상 전이에 `(ticket_id, from_state, to_state, actor, reason, timestamp_utc)` 기록 | 사후 감사 및 책임 추적 가능 |

---

## 4. 실제 AS-IS vs TO-BE 병목 분석 검증 수치

아래 수치는 `labs/02-process-redesign/solution/run_redesign.py`로 일일 결제 보고서(월 20일, 초기 개발 12시간, 시급 3만 원, 월 도구비 2만 원)의 3가지 시나리오를 실행한 결과예요. 시나리오마다 현재 흐름(AS-IS)과 개선 후 흐름(TO-BE)을 비교해요.

| 시나리오 | 경과 시간 (AS-IS → TO-BE) | 담당자 작업 (AS-IS → TO-BE) | 월 순절감 시간 | 월 순편익 | 회수 기간 | 6개월 ROI | 병목 경고 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **정상 TO-BE** (승인 대기 15분, 점검 60분/월) | 40분 → **27분** (-13분) | 25분 → **10분** (-15분) | **240분** (4시간) | **100,000원** | **3.6개월** | **50.0%** | 없음 |
| **09:40 고정 승인** (승인 대기 28분) | 40분 → **40분** (0분) | 25분 → **10분** (-15분) | 240분 (4시간) | 100,000원 | 3.6개월 | 50.0% | `approval_wait_dominates` |
| **점검 과다** (월 점검 300분) | 40분 → 27분 (-13분) | 25분 → 10분 (-15분) | **0분** | **-20,000원** | **회수 불가** | **-100.0%** | `maintenance_erases_savings` |

확보한 시간을 다른 업무에 쓴다는 전제라서 실제 현금 지출 감소와는 구분해야 해요. 월 점검이 5시간(300분)으로 불어나는 순간 자동화는 적자가 돼요. 그래서 코드를 고치기 전에 원본 파일 양식부터 표준화해야 해요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·운영 담당자·입문자는 아래 순서로 **AS-IS/TO-BE 프로세스 재설계서**를 완성해요.

1. **[결제 보고서 자동화 실습](/ax/projects/report/#practice)**에서 원본 주문 파일을 직접 확인하며 취소·중복·타 영업일 제외 기준을 검증해요.
2. 팀에서 반복하는 업무 하나를 골라 아래 3가지를 표로 정리해요.
   - **시간 분리**: 단계별 `담당자 직접 작업 시간`, `시스템 실행 시간`, `승인·회신 대기 시간`을 별도 열로 기록해요
   - **상태와 승인 경계**: 어떤 상태에서만 완료로 갈 수 있는지, 누가 어떤 사유를 남기고 승인하는지 1줄씩 정의해요
   - **손익분기 점검**: 월간 점검 시간과 도구 비용을 뺀 뒤에도 6개월 안에 회수되는지 확인해요. 적자라면 입력 양식 표준화부터 먼저 해요

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/02-process-redesign/`에서 **AX Desk `v0.2` 티켓 상태 머신과 AS-IS/TO-BE 병목 분석기**를 구현하고 24개 자동 테스트(승인 차단 행위자 15개를 바꿔 넣는 매개변수 테스트 포함)를 통과시켜요.

### 구현 과제 (`labs/02-process-redesign/starter/redesign.py`)

- `TicketStateMachine.transition()`: 허용 전이 테이블 검증, `RECEIVED -> COMPLETED` 및 `AUTO_GUIDED -> APPROVED` 등 불법 전이 차단, `COMPLETED` 재전이 차단, 불변 `audit_log` 기록
- HITL 경계 검증: `ai_bot`/`system`의 승인·반려 시도를 `ApprovalBoundaryError`로 차단하고 빈 사유 거부
- `analyze_process()` & `compare_as_is_to_be()`: 경과 시간·작업 시간·승인 대기 분리 집계, 고정 승인 병목(`approval_wait_dominates`) 및 유지보수 잠식(`maintenance_erases_savings`) 자동 감지

### 실행 및 검증 명령어

```bash
cd labs

# 1) 직접 구현(starter)을 대상으로 24개 테스트 실행
AX_LAB_TARGET=starter pytest 02-process-redesign/tests

# 2) 레퍼런스 구현(solution) 검증 및 3개 시나리오 비교 출력
pytest 02-process-redesign/tests
python3 02-process-redesign/solution/run_redesign.py
```

---

## 공식 문서

- [Martin Fowler · State Machine 패턴과 명시적 전이 모델링](https://martinfowler.com/bliki/StateMachine.html)
- [AX 엔지니어 로드맵 전체 보기](/roadmap/)
