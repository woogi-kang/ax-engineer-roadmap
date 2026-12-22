# Lab 03 · AX Desk `v0.3` — 멱등성·DLQ·원본 대조 기반 일일 정산 파이프라인

> 대응 강의: [업무 자동화](https://axroadmap.com/ax/automation/) (Tier 2 · Engineering Track)

## 목표

스케줄과 웹훅이 겹쳐 들어오거나 마감 전 빈 파일·중복 주문 충돌이 발생해도 **단 한 번만 정확한 보고서를 발행**하고, 이상 데이터는 **DLQ**(Dead Letter Queue)로 격리하며 이전 정상 보고서를 보존하는 SQLite 기반 정산 파이프라인을 구현한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **마감 미완료 시 보류 (`cutoff_closed=False`)**
   - `cutoff_closed=False`인 배치가 들어오면 매출 `0원` 보고서를 발행하지 않고 `status="DEFERRED"`, `reason="cutoff_not_closed"`로 즉시 보류한다.
   - 보류 상태는 `idempotency_key`를 잠그지 않으므로, 이후 마감이 완료된 동일 `(report_date, revision)` 배치가 도착하면 정상 처리된다.
2. **SQLite 기반 멱등성 (`idempotency_key = f"{report_date}:rev{revision}"`)**
   - 스케줄(09:10)과 웹훅(09:12)이 같은 `(report_date, revision)`으로 두 번 들어오면, 첫 번째 요청만 `published_reports`에 기록하고 `published=True`를 반환한다.
   - 두 번째 요청은 DB에서 캐시된 보고서를 읽어 `published=False`, `from_cache=True`, `reason="idempotent_cache_hit"`를 반환한다.
   - 조회와 저장을 `BEGIN IMMEDIATE` 트랜잭션 하나로 묶는다. 두 트리거가 동시에 와도 하나만 발행하고 나머지는 캐시를 받는다.
   - 더 높은 정정본이 이미 발행된 날짜에 옛 정정본이 늦게 도착하면 `status="SUPERSEDED"`, `published=False`, `reason="newer_revision_published"`를 반환하고 저장된 보고서를 그대로 둔다.
3. **영업일 필터링 및 원본 행 수 검증 (`row_count_mismatch`)**
   - `order.business_date == batch.report_date`인 행만 집계 대상으로 삼는다.
   - 필터링된 행 수가 `batch.expected_row_count`와 다르면 발행을 중단하고 `dlq_events`에 `reason="row_count_mismatch"`를 기록한다.
4. **중복 주문 처리와 금액 충돌 격리 (`conflicting_duplicate_order`)**
   - 같은 `order_id`에 **동일한** `(amount, status)`가 반복되면 정확 중복으로 보고 1건만 집계한다.
   - 같은 `order_id`에 **서로 다른 금액 또는 상태**가 충돌하면(권위 있는 타임스탬프 없음) 집계를 즉시 중단하고 `dlq_events`에 `reason="conflicting_duplicate_order"`를 기록한다. 이때 **이전에 검증된 정상 보고서는 덮어쓰지 않고 보존**한다.
5. **취소 주문 제외 및 원본 원장 대조 (`reconciliation_mismatch`)**
   - `status == "cancelled"` 주문은 건수와 합계에서 제외한다.
   - `expected_ledger_total`이 주어졌을 때 집계 합계와 다르면 발행을 중단하고 `dlq_events`에 `reason="reconciliation_mismatch"`를 기록하며 이전 정상 보고서를 보존한다.

## 통과 기준

- `pytest 03-reliable-automation/tests` 전체 통과 (9개 테스트)
- 마감 미완료 보류 → 마감 완료 정상 발행 → 중복 트리거 캐시 반환 → 정정본(`revision=2`) 충돌 시 DLQ 격리 및 `revision=1` 보존 검증
- 취소 주문 제외, 타 영업일 행 제외, 행 수 불일치 및 원장 합계 불일치 DLQ 격리 검증

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증
pytest 03-reliable-automation/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 03-reliable-automation/tests

# 3) 일일 정산 파이프라인 시나리오 데모 실행
python3 03-reliable-automation/solution/run_settlement.py
```
