# Lab 02 · AX Desk `v0.2` — 프로세스 재설계와 상태 머신(State Machine)

> 대응 강의: [업무 분석과 재설계](https://axroadmap.com/ax/analysis/) (Tier 2 · Engineering Track)

## 목표

자동화 코드를 짜기 전에 업무의 **명시적 상태 전이**(State Machine)와 **AS-IS vs TO-BE 병목 분석기**를 구현해, 승인 대기에 가려진 가짜 자동화 효과를 걸러내고 불법 상태 점프를 원천 차단한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **AX Desk 티켓 상태 머신 (`TicketStateMachine`)**
   - 허용 상태: `RECEIVED`, `TRIAGED`, `AUTO_GUIDED`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED`, `COMPLETED`
   - 허용 전이만 통과시킨다:
     - `RECEIVED -> TRIAGED`
     - `TRIAGED -> AUTO_GUIDED | PENDING_APPROVAL`
     - `AUTO_GUIDED -> COMPLETED`
     - `PENDING_APPROVAL -> APPROVED | REJECTED`
     - `APPROVED -> COMPLETED`
     - `REJECTED -> COMPLETED`
   - `RECEIVED -> COMPLETED`, `AUTO_GUIDED -> APPROVED`, `PENDING_APPROVAL -> COMPLETED`, 종료 상태(`COMPLETED`) 이후 재전이 등 **불법 전이는 `IllegalStateTransitionError`로 즉시 차단**한다.
   - **위험 등급 경계**: `TRIAGED -> AUTO_GUIDED`는 `risk_tier="low"`인 건만 통과시킨다. 나머지 등급은 `IllegalStateTransitionError`로 막고 `PENDING_APPROVAL`로만 보낸다. 등급을 넘기지 않은 건은 `high`로 본다.
   - **HITL 승인 경계**: `PENDING_APPROVAL -> APPROVED | REJECTED` 전이는 `approver_ids`에 등록된 승인자(`actor`)만 수행할 수 있으며 사유(`reason`)가 필수다. 목록을 넘기지 않으면 아무도 승인할 수 없다.
   - **이름 검사의 한계**: `passes_actor_name_check()`는 `system`, `ai_bot` 같은 자동 계정이 승인자 목록에 잘못 들어갔을 때 거르는 보조 검사다. `svc-returns`, `batch-job`, `반품봇`은 이 검사를 통과하므로 이름만으로 사람이라고 판정하지 않는다. 랩의 `actor`는 호출자가 넘긴 문자열이다. 운영 환경에서는 서버가 로그인 세션에서 사용자를 확인하고 승인 권한을 조회해야 한다.
   - 모든 정상 전이는 불변 감사 로그(`TransitionRecord`)에 `(ticket_id, from_state, to_state, actor, reason, timestamp_utc)`로 남긴다.
2. **AS-IS vs TO-BE 병목 분석기 (`analyze_process`, `compare_as_is_to_be`)**
   - 각 단계(`ProcessStep`)를 **직접 작업 시간**(`active_work_min`)과 **승인·대기 시간**(`wait_min`), 수행 주체(`owner`: `human` / `system` / `approver`)로 분리해 집계한다.
   - 경과 리드타임(`elapsed_min`), 담당자 직접 작업 시간(`operator_active_min`), 시스템 처리 시간(`system_active_min`), 승인 대기 시간(`approval_wait_min`)을 각각 분리 보고한다.
   - 담당자 작업 시간은 줄었지만 승인 대기가 늘어나 전체 종료 시각이 줄지 않는 **고정 승인 시각 병목**을 자동 감지해 `bottleneck_warning="approval_wait_dominates"`를 반환한다.
   - 월간 점검 시간(`monthly_maintenance_min`)과 월 도구 비용(`monthly_tool_cost_krw`)을 차감한 **월 순절감 시간·월 순편익·회수 기간·6개월 ROI**를 계산한다. 절감한 작업 시간은 담당자(`operator_active_min`)와 승인자(`approver_active_min`)의 작업 시간을 더한 값으로 비교한다.
   - 월 순절감 시간이 0분 이하이면 `bottleneck_warning="maintenance_erases_savings"`를 반환한다. 시간은 남아도 도구 비용을 빼고 월 순편익이 0원 이하이면 `"running_cost_erases_savings"`를 반환한다.

## 통과 기준

- `pytest 02-process-redesign/tests` 전체 통과 (24개 테스트. 승인을 막을 계정 15개를 바꿔 넣는 매개변수 테스트 포함)
- 정상 경로(자동 안내 경로 + 승인/반려 경로) 및 불법 전이, 저위험이 아닌 건의 자동 안내, 승인자 목록 밖 계정의 승인 차단 검증
- AS-IS(40분 경과 / 25분 작업) vs TO-BE(27분 경과 / 10분 작업, 3.6개월 회수, 6개월 ROI 50%) 및 고정 승인 시각 병목 감지 검증

## 실행 방법

TODO를 채우면서 직접 구현(starter)을 검증한다.

```bash
cd labs
AX_LAB_TARGET=starter pytest 02-process-redesign/tests
```

레퍼런스 구현(solution)을 검증하고 상태 머신 감사 로그와 AS-IS/TO-BE 병목 분석 리포트를 출력한다.

```bash
pytest 02-process-redesign/tests
python3 02-process-redesign/solution/run_redesign.py
```
