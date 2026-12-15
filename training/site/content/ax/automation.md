## 오전 9시, 주문 파일이 비어 있다면?

전날 주문은 9시 7분에 마감됩니다. 마감 알림이 늦거나 두 번 와도 9시 20분까지 보고서를 한 번만 발행하려면 어떻게 해야 할까요?

<!-- visual -->

9시에 빈 파일을 읽고 매출 `0원`이라고 보고하면 주문이 정말 없는 날과 아직 마감 전인 날을 구분할 수 없습니다.
AX Desk `v0.3`은 **스케줄(정시 조회)과 웹훅(마감 알림)을 함께 쓰되**, 데이터베이스 기반 **멱등성(Idempotency)**과 **DLQ(Dead Letter Queue)**, **원본 원장 대조**로 중복 발행과 오집계를 동시에 막습니다.

---

## 1. 운영 자동화 파이프라인에서 자주 터지는 4가지 실패 모드

로컬에서 한 번 잘 돌아간 집계 스크립트를 매일 아침 스케줄에 올리면 아래 네 지점에서 사고가 납니다.

1. **마감 전 0원 오보고** · 주문 시스템 마감이 9시 7분인데 9시 정각 스케줄이 빈 파일을 읽어 `매출 0원` 보고서를 경영진 채널에 발행합니다.
2. **이중 트리거로 인한 중복 발행** · 9시 7분 웹훅과 9시 10분 예약 스케줄이 같은 날짜 배치를 각각 실행해 보고서와 알림이 두 번 나갑니다.
3. **금액이 다른 중복 주문의 무음 덮어쓰기** · 같은 `order_id`가 `25,000원`과 `28,000원`으로 두 줄 들어왔을 때, 권위 있는 타임스탬프 없이 첫 줄이나 마지막 줄을 임의로 택해 틀린 매출을 확정합니다.
4. **장애 배치가 정상 보고서를 덮어씀** · 1차 마감(`rev1`)은 정상이었는데 2차 정정본(`rev2`)에서 원장 합계 불일치나 행 수 누락이 발생했을 때, 기존 정상 보고서까지 깨뜨립니다.

---

## 2. 아키텍처와 트레이드오프: 스케줄 + 웹훅 하이브리드 & SQLite 멱등 파이프라인

신뢰할 수 있는 자동화는 트리거 계층(n8n·Cron·Webhook)과 검증·집계 계층(Python + DB)을 분리합니다.

```text
[Schedule 09:00 / 09:10] + [Webhook 마감 알림]
   └─▶ 1. 마감 상태 확인 (cutoff_closed == true?)
          ├─ False ─▶ DEFERRED (0원 발행 금지, idempotency_key 미점유 → 다음 트리거 재시도 허용)
          └─ True  ─▶ 2. 멱등성 조회 (settlement_runs WHERE idempotency_key = "YYYY-MM-DD:revN")
                         ├─ 이미 PUBLISHED ─▶ 캐시 보고서 반환 (from_cache=True, 이중 발행 차단)
                         └─ 신규 실행 ─────▶ 3. 영업일 필터 + expected_row_count 검증
                                               ├─ 불일치 ─▶ DLQ(row_count_mismatch) + 기존 보고서 보존
                                               └─ 일치 ──▶ 4. 중복 검사 (동일 중복 제거 / 금액 충돌 시 DLQ)
                                                             └─▶ 5. 취소 제외 합산 + expected_ledger_total 대조
                                                                   ├─ 불일치 ─▶ DLQ(reconciliation_mismatch) + 기존 보존
                                                                   └─ 일치 ──▶ 6. SQLite 트랜잭션 원자적 발행
```

### 트리거·상태 저장 방식별 트레이드오프

| 구성 방식 | 장점 | 한계 | 적합한 구간 |
| :--- | :--- | :--- | :--- |
| **스케줄 단독 (Cron)** | 구성 단순, 외부 웹훅 누락에 영향 없음 | 마감 직후 즉시 발행 불가, 마감 지연 시 재시도 설계 필요 | 정시 마감 보장이 강한 내부 배치 |
| **웹훅 단독 (Event-driven)** | 마감 즉시 발행(최소 지연) | 네트워크 유실·서버 재시작 시 알림 누락 위험 | 유실 시 재전송(Retry)을 보장하는 큐 연동 |
| **스케줄 + 웹훅 + DB 멱등 키** | 마감 즉시 발행 + 누락 자동 복구 + 이중 발행 원천 차단 | 고유 키(`report_date:revN`)와 상태 테이블 관리 필요 | 정산·결제·일일 경영 보고서 (프로덕션 표준) |
| **인메모리 중복 제거** | 구현이 가장 빠름 | 프로세스 재시작이나 멀티 워커 환경에서 중복 실행 발생 | 단발성 로컬 스크립트에만 한정 |

---

## 3. 프로덕션 스펙: 마감 API 계약과 SQLite 상태 테이블

주문 시스템에서 마감 상태를 조회할 때는 최소한 아래 4개 필드를 확인합니다.

```json
{
  "business_date": "2026-12-01",
  "closed": true,
  "rows": 6,
  "revision": 1
}
```

요청한 영업일과 `business_date`가 같고 `closed`가 참이며, 해당 영업일 원본 행 수가 `rows`와 일치할 때만 집계를 진행합니다. 상태와 장애 격리는 SQLite의 3개 테이블로 분리합니다.

| 테이블 | 핵심 컬럼 | 역할 |
| :--- | :--- | :--- |
| `settlement_runs` | `idempotency_key (PK)`, `report_date`, `revision`, `status`, `payload_json` | 동일 `(report_date, revision)` 재실행 시 캐시 반환(멱등성 보장) |
| `published_reports` | `report_date (PK)`, `revision`, `idempotency_key`, `payload_json` | 검증 완료된 최신 정상 보고서만 유지 (`rev2` 실패 시 `rev1` 보존) |
| `dlq_events` | `id`, `idempotency_key`, `reason`, `details_json`, `created_at` | 행 수 불일치·금액 충돌·원장 불일치 배치를 사유와 함께 격리 |

---

## 4. 실제 SQLite 파이프라인 시나리오 검증 수치

아래 결과는 `labs/03-reliable-automation/solution/run_settlement.py`를 실행해 하루 정산 흐름(원본 7행: 대상일 6행 중 정확 중복 1건·취소 1건·정상 결제 4건, 익일 주문 1행)을 검증한 출력입니다.

| 시각 · 트리거 | 입력 조건 | 파이프라인 상태 | 발행 여부 | 결과 및 운영 효과 |
| :--- | :--- | :--- | :--- | :--- |
| **09:00 스케줄** | `cutoff_closed=False`, `orders=[]` | `DEFERRED` | `False` | `cutoff_not_closed` — 0원 보고서 발행 차단, 재시도 허용 |
| **09:07 웹훅 (`rev1`)** | `cutoff_closed=True`, 6행(익일 1행 제외), 원장 `80,000원` | `PUBLISHED` | **`True`** | 결제 4건(`80,000원`) 발행 (취소 1건·정확 중복 1건 제거) |
| **09:10 스케줄 (`rev1`)** | 동일 `2026-12-01:rev1` 중복 도착 | `PUBLISHED` | `False` | `from_cache=True` (`idempotent_cache_hit`) — 이중 발행 차단 |
| **09:15 웹훅 (`rev2`)** | `O-1001` 금액 충돌 (`25,000원` vs `28,000원`) | `FAILED_DLQ` | `False` | `conflicting_duplicate_order` DLQ 기록, **`rev1 (80,000원)` 보존** |

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

기획자·PM·운영 담당자·입문자는 아래 순서로 **운영 자동화 안전 체크리스트**를 점검합니다.

1. **[결제 보고서 자동화 실습](/ax/projects/report/#practice)**에서 12월 1일 주문 원본 파일의 취소·중복·타 영업일 행을 직접 걸러 보고 합계를 대조합니다.
2. 팀에서 n8n이나 스케줄러로 돌릴 자동화 업무에 대해 아래 4가지 질문에 답을 적습니다.
   - **미마감 처리**: 정시에 원본이 아직 준비되지 않았을 때 `0원`을 보낼지, 보류하고 몇 분 뒤 재시도할지
   - **멱등 키**: 같은 날짜·같은 정정본 알림이 두 번 오면 어떤 값 조합(`영업일 + revision`)으로 중복을 판별할지
   - **중단 기준(DLQ)**: 행 수 불일치, 동일 주문 금액 충돌, 원장 합계 불일치가 생기면 누구에게 어떤 내용으로 알림을 보낼지
   - **정상본 보존**: 정정본 처리가 실패했을 때 이전 정상 보고서를 유지하는지 확인
3. 중복 실행 방지와 승인 큐를 워크플로우 단위로 확장하는 방법은 **[워크플로우 설계](/ax/workflow/)**에서 이어서 확인합니다.

---

## Tier 2 · 엔지니어링 트랙 (GitHub 코드 랩)

개발자는 레포지토리의 `labs/03-reliable-automation/`에서 **AX Desk `v0.3` SQLite 기반 멱등 일일 정산 파이프라인**을 외부 패키지 없이 Python 표준 라이브러리(`sqlite3`)만으로 구현하고 8개 자동 테스트를 통과시킵니다.

### 구현 과제 (`labs/03-reliable-automation/starter/pipeline.py`)

- `_init_db()`: `settlement_runs`, `published_reports`, `dlq_events` 테이블 초기화
- `process_batch()`:
  - `cutoff_closed=False` 시 `DEFERRED` 반환 (키 미점유, 0원 발행 방지)
  - 동일 `idempotency_key` 재실행 시 캐시 반환 (`published=False, from_cache=True`)
  - 영업일 필터링 및 `expected_row_count` 검증 실패 시 `row_count_mismatch` DLQ 격리
  - 동일 `order_id`의 정확 중복 제거 vs 금액·상태 충돌 시 `conflicting_duplicate_order` DLQ 격리 및 이전 정상 보고서 보존
  - `cancelled` 주문 제외 후 `expected_ledger_total` 원장 대조 실패 시 `reconciliation_mismatch` DLQ 격리

### 실행 및 검증 명령어

```bash
cd labs

# 1) 직접 구현(starter)을 대상으로 8개 테스트 실행
AX_LAB_TARGET=starter pytest 03-reliable-automation/tests

# 2) 레퍼런스 구현(solution) 검증 및 정산 시나리오 데모 실행
pytest 03-reliable-automation/tests
python3 03-reliable-automation/solution/run_settlement.py
```

---

## 공식 문서

- [n8n Schedule Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/)
- [n8n Webhook](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)
- [n8n HTTP Request](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
- [Python sqlite3 표준 라이브러리 문서](https://docs.python.org/3/library/sqlite3.html)
