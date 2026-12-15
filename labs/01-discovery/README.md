# Lab 01 · AX Desk `v0.1` — 문제 발견, Non-AI Baseline, 실행 계약

> 대응 강의: [01강 · AX 엔지니어의 역할과 문제 정의](https://axroadmap.com/ax/role/) (Tier 2 · Engineering Track)

## 목표

모델을 고르기 전에 AX Desk 고객 문의 데이터셋(`labs/shared/datasets/ax_desk_tickets.jsonl`, 60건)을 프로파일링하고, **결정론적 Non-AI 규칙 베이스라인**, **ROI·손익분기 계산기**, **실행 계약(Execution Contract) 검증기**를 프로덕션 기준으로 구현한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **데이터셋 프로파일링 (`profile_dataset`)**
   - `ax_desk_tickets.jsonl`을 읽어 전체 건수, `split`(`golden`/`holdout`), `expected_label`(`안내`/`검토`), `risk_tier`(`low`/`medium`/`high`), `category`, 그리고 `allow_external_api=False` 건수를 정확히 집계한다.
2. **결정론적 Non-AI 규칙 베이스라인 (`classify_rule_baseline`, `evaluate_rule_baseline`)**
   - API 호출 없이 규칙만으로 `안내` / `검토`를 분류하는 기준선을 만든다.
   - `allow_external_api=False` 문의, 너무 짧은 모호한 문의(10자 미만), 대리 접수·취소·환불·파손·예외·프롬프트 인젝션 등 위험 키워드가 하나라도 섞인 문의는 **반드시 `검토`로 Fail-Closed** 처리한다.
   - 전체 60건에서 **오안내(`false_auto_guide`) 0건**을 유지하면서 단순 절차 안내를 안전하게 자동화한다.
3. **ROI 및 손익분기 계산기 (`calculate_roi`)**
   - 월간 문의량(`monthly_volume`), 자동 해결 커버리지(`auto_coverage`), 자동 안내 기준 오안내율(`false_auto_guide_rate`), 검토 시간(`review_min`), 오안내 정정 시간(`correction_min`), 월 유지보수 시간(`maintenance_min`), 시간당 인건비(`hourly_rate_krw`), 초기 개발 시간(`build_hours`), 월 도구 비용(`monthly_tool_cost_krw`)을 입력받아 월 순절감 시간, 월 순편익, 회수 기간(`payback_months`), 6개월 ROI(%)를 계산한다.
   - 유지보수·정정 비용 때문에 월 순편익이 `0` 이하가 되면 `is_viable=False`, `payback_months=None`을 반환한다.
4. **실행 계약 검증기 (`validate_execution_contract`)**
   - 자동화 착수 전 필수 항목(`task_name`, `in_scope_actions`, `out_of_scope_actions`, `success_metric`, `metric_denominator`, `max_false_auto_rate`, `data_boundary`, `rollback_plan`, `owner`)을 검증한다.
   - 롤백 계획 누락, 분모 없는 지표, 허용 오안내율 초과(`> 0.05` 또는 음수), 범위 충돌(`in_scope`와 `out_of_scope` 중복)을 모두 거부한다.

## 통과 기준

- `pytest 01-discovery/tests` 전체 통과 (8개 테스트)
- 60건 데이터셋에서 규칙 베이스라인 `false_auto_guide == 0` 및 `auto_coverage >= 0.30`
- ROI 음수 편익·계약 누락 경계 조건 모두 통과

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증
pytest 01-discovery/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 01-discovery/tests

# 3) 60건 데이터셋 프로파일 + 규칙 베이스라인 + ROI 요약 리포트 출력
python3 01-discovery/solution/run_discovery.py
```
