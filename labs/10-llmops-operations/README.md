# Lab 10 · AX Desk `v1.0` — LLMOps 관측성, 카나리 게이트와 킬스위치 롤백

> 대응 강의: [AX 서비스 운영](https://axroadmap.com/ax/operations/) (Tier 2 · Engineering Track)

## 목표

AX Desk `v1.0` 프로덕션 운영을 위한 **관측성(Observability)·분모 명시형 SLI/SLO·카나리 비교 게이트·자동 킬스위치 및 버전 롤백 엔진**을 구현한다. 오류율이 급증하거나 사람의 검수에서 오안내 1건이 확인되는 즉시 신규 트래픽을 상담원 큐(`human_review`)로 우회하고, 직전 검증 버전(`last_known_good_version`)으로 롤백하며 구조화된 운영 메모를 생성해야 한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **OpenTelemetry 호환 Trace/Span 기록 (`TraceRecorder`)**
   - `trace_id`(32-hex), `span_id`(16-hex), `operation`, `model_version`, `latency_ms`, `cost_usd`, `outcome`(`auto_guide` | `human_review` | `error`), `fallback_reason`을 기록한다.
   - 오안내는 시스템이 스스로 알 수 없다. 표본 검수, 고객 재문의, 담당자 정정으로 확인한 결과를 `record_review(span_id, expected_outcome)`로 나중에 붙인다. `expected_outcome`은 원래 나왔어야 할 처리(`auto_guide` | `human_review`)이고, `None`은 아직 확인하지 않았다는 뜻이다.
   - `export_otlp_dict()`로 OpenTelemetry OTLP/JSON 구조(`resourceSpans[].scopeSpans[].spans[]`, `startTimeUnixNano`/`endTimeUnixNano`, 타입별 `attributes`)를 내보낸다. 모델 제공자는 `gen_ai.provider.name`에 적는다. 옛 이름 `gen_ai.system`은 폐기됐다. OpenTelemetry의 GenAI 규약은 아직 개발 중(Development, v0.1.0)이라 이름이 더 바뀔 수 있다(2026-12-22 확인).
2. **분모 명시형 SLI/SLO 계산기 (`calculate_slo`)**
   - **오안내율**(FAGR)은 전체 문의 건수가 아니라 **자동 안내 건수**를 분모로 계산한다. 일부만 검수했다면 검수한 자동 안내 건수(`labeled_auto_guide_count`)로 나눈다(`false_auto_guide_count / labeled_auto_guide_count`).
   - 검수한 자동 안내가 없으면 `fagr`은 0이 아니라 `None`이다. 자동 안내가 있는데 검수가 없으면 `fagr_unverified`, 정답이 하나도 없으면 `accuracy_unverified`를 위반으로 적어 SLO를 통과시키지 않는다.
   - 전체 대비 오안내 비율(`overall_false_auto_guide_rate`), 전체 정확도(`accuracy`), 오류율(`error_rate`), `p95_latency_ms`, 1천 건당 비용(`cost_per_1k_usd`), 그리고 복합 SLO 통과 여부(`slo_passed`, `breached_checks`)를 함께 산출한다.
3. **카나리 vs 안정 버전 비교기 (`compare_canary`)**
   - 카나리 후보에서 오안내가 1건이라도 발생(`fagr > 0`)하거나, 복합 SLO를 위반하거나, `p95_latency_ms`가 안정 버전 대비 허용 회귀 비율(`max_p95_regression_ratio`, 기본 20%)을 초과하면 승격을 거부(`promote=False`)하고 사유를 반환한다.
   - 카나리 요청이 `min_canary_requests`(기본 20건)보다 적거나 검수한 자동 안내가 `min_labeled_auto_guide`(기본 10건)보다 적으면 판단할 근거가 없으므로 승격하지 않는다. 두 값은 예시이며 업무 위험에 맞춰 정한다.
4. **자동 서킷 브레이커 / 킬스위치 및 버전 롤백 (`CircuitBreakerRollbackManager`)**
   - `false_auto_guide >= 1` 또는 `error_rate > 0.10` 등 임계치 위반 시 즉시 킬스위치를 연다(`kill_switch_open=True`). `false_auto_guide`는 검수로 정답이 붙은 건만 세므로, 검수 결과를 붙일 때마다 `evaluate_and_protect()`를 다시 부른다.
   - 킬스위치가 열린 동안 `route_traffic()`은 모든 신규 문의를 `human_review`로 라우팅한다.
   - `active_version`을 즉시 `last_known_good_version`으로 롤백하고, 중단한 기능·영향 범위·복구한 버전·재개 판단자(`미확인`)가 담긴 `IncidentMemo`를 생성한다.
   - `resume(approver, validation_passed=True)`는 검증 통과와 책임자 승인이 모두 확인될 때만 킬스위치를 해제한다.

## 실행 방법

레퍼런스 구현(`solution`)은 테스트 13개를 모두 통과한다. `run_ops_demo.py`는 내보낸 Span 하나와, 카나리 하루를 조건별로 돌린 결과를 표로 출력한다.

```bash
cd labs
pytest 10-llmops-operations/tests
python3 10-llmops-operations/solution/run_ops_demo.py
```

직접 구현할 때는 `starter`의 TODO를 채우며 같은 테스트를 하나씩 통과시킨다. `labs` 폴더에서 실행한다.

```bash
AX_LAB_TARGET=starter pytest 10-llmops-operations/tests
```
