# Lab 02 · AX Desk `v0.2` — 프로세스 재설계와 상태 머신(State Machine)

> 대응 강의: [02강 · 업무 분석과 프로세스 재설계](https://axroadmap.com/ax/analysis/) (Tier 2 · Engineering Track)

## 목표

자동화 코드를 짜기 전에 업무의 **명시적 상태 전이(State Machine)**와 **AS-IS vs TO-BE 병목 분석기**를 구현해, 승인 대기에 가려진 가짜 자동화 효과를 걸러내고 불법 상태 점프를 원천 차단한다.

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
   - **HITL 승인 경계**: `PENDING_APPROVAL -> APPROVED | REJECTED` 전이는 자동화 주체(`system`, `ai_bot`, 빈 문자열)가 수행할 수 없으며, 사람 승인자(`actor`)와 사유(`reason`)가 필수다.
   - 모든 정상 전이는 불변 감사 로그(`TransitionRecord`)에 `(ticket_id, from_state, to_state, actor, reason, timestamp_utc)`로 남긴다.
2. **AS-IS vs TO-BE 병목 분석기 (`analyze_process`, `compare_as_is_to_be`)**
   - 각 단계(`ProcessStep`)를 **직접 작업 시간(`active_work_min`)**과 **승인·대기 시간(`wait_min`)**, 수행 주체(`owner`: `human` / `system` / `approver`)로 분리해 집계한다.
   - 경과 리드타임(`elapsed_min`), 담당자 직접 작업 시간(`operator_active_min`), 시스템 처리 시간(`system_active_min`), 승인 대기 시간(`approval_wait_min`)을 각각 분리 보고한다.
   - 담당자 작업 시간은 줄었지만 승인 대기가 늘어나 전체 종료 시각이 줄지 않는 **고정 승인 시각 병목**을 자동 감지해 `bottleneck_warning="approval_wait_dominates"`를 반환한다.
   - 월간 점검 시간(`monthly_maintenance_min`)과 월 도구 비용(`monthly_tool_cost_krw`)을 차감한 **월 순절감 시간·월 순편익·회수 기간·6개월 ROI**를 계산한다.

## 통과 기준

- `pytest 02-process-redesign/tests` 전체 통과 (8개 테스트)
- 정상 경로(자동 안내 경로 + 승인/반려 경로) 및 불법 전이·AI 자가 승인 차단 검증
- AS-IS(40분 경과 / 25분 작업) vs TO-BE(27분 경과 / 10분 작업, 3.6개월 회수, 6개월 ROI 50%) 및 고정 승인 시각 병목 감지 검증

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증
pytest 02-process-redesign/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 02-process-redesign/tests

# 3) 상태 머신 감사 로그 + AS-IS/TO-BE 병목 분석 리포트 출력
python3 02-process-redesign/solution/run_redesign.py
```
