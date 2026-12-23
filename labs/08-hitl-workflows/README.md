# Lab 08 · AX Desk `v0.8` — 내구성 HITL 워크플로우와 멱등성 엔진

> 대응 강의: [워크플로우 설계](https://axroadmap.com/ax/workflow/) (Tier 2 · Engineering Track)

## 목표

AX Desk 반품 대리 접수(`R05` · `K1` · `B-71`)를 처리하는 **SQLite 기반 Durable HITL(Human-in-the-Loop) 워크플로우 엔진**을 구현한다. 네트워크 응답 유실, 승인 대기 중 재시작, 승인 후 요청 변경, 하위 단계 부분 실패 상황에서도 중복 접수 없이 안전하게 복구해야 한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **멱등성 키(Idempotency Key) 영속화**
   - `submit_action(action_key, ticket_id, payload)`는 클라이언트 동작 번호(`action_key`, 예: `K1`)를 SQLite에 저장한다.
   - 서버가 `B-71`을 생성·커밋한 직후 네트워크 응답이 유실되더라도, 같은 `action_key`로 재시도하면 하위 반품 생성 함수를 다시 호출하지 않고 기존 `B-71`을 `replayed=True`로 반환한다.
   - 같은 `action_key`로 두 요청이 동시에 와서 둘 다 기록이 없다고 읽어도 한 행만 저장한다. 저장한 쪽만 다음 단계로 가고, 늦은 쪽은 먼저 저장된 결과를 `replayed=True`로 받는다.
   - 같은 `action_key`로 `ticket_id`가 다른 요청이 오면 `ValueError`로 거절한다. `ticket_id`가 같고 `payload`만 다르면 먼저 저장된 요청의 결과를 돌려준다. 두 요청이 동시에 와도 규칙은 같다.
   - 프로세스(엔진 인스턴스)가 재시작돼도 SQLite 상태를 읽어 동일하게 동작한다.
2. **Interrupt / Resume 승인 체크포인트**
   - 고위험 작업(`requires_approval=True`)은 실행을 멈추고 `PENDING_APPROVAL` 상태로 체크포인트한다.
   - `record_decision(action_key, decision="approve"|"reject", reviewer_id=..., expected_version=..., reason=...)`로 검토자 ID, 검토자가 본 버전, 결정 사유를 기록한다.
   - 엔진을 만들 때 넘긴 `approver_ids`에 있는 검토자만 승인하거나 반려할 수 있다. 목록에 없는 `svc-ax-desk`나 `system`이 부르면 `ApprovalBoundaryError`로 막고, 목록을 넘기지 않으면 아무도 결정할 수 없다.
   - 랩의 `reviewer_id`는 호출자가 넘긴 문자열이다. 운영 환경에서는 서버가 로그인 세션에서 검토자를 확인하고 승인 권한을 조회해야 한다.
   - `reject`된 작업은 `resume_action()`을 호출해도 실행되지 않는다.
3. **낙관적 버전 잠금 (Stale Approval 차단)**
   - 승인 이후 고객이 회수지나 수량을 수정(`update_request_payload`)하면 `request_version`이 증가하고 상태가 `PENDING_APPROVAL`로 되돌아간다.
   - 이전 버전(`approved_version != request_version`)에 대한 승인으로 `resume_action()`을 시도하면 실행을 차단한다.
   - 검토자가 화면을 보는 동안 요청이 바뀌면 `expected_version`이 지금 버전과 달라서 승인도 반려도 거절한다.
   - 수정은 `PENDING_APPROVAL`과 `APPROVED`에서만 받는다. 반려됐거나 실행이 시작된 요청을 고치려면 새 `action_key`로 다시 접수한다.
   - 두 워커가 같은 `APPROVED` 행을 동시에 읽어도 조건부 `UPDATE`로 한쪽만 `IN_PROGRESS`로 바꾼다.
4. **부분 실패와 멱등 보상 트랜잭션 (Saga Compensation)**
   - 반품 접수(`create_return_fn`)는 성공해 `B-71`이 발급됐지만, 후속 환불/알림(`notify_or_refund_fn`)이 `DownstreamRejectedError`로 거절되면 상태를 `COMPENSATION_REQUIRED`로 기록한다.
   - `compensate(action_key)`는 조건부 `UPDATE`로 `COMPENSATING`을 먼저 차지한 호출자만 보상 함수(`compensate_fn`)를 실행하고 `COMPENSATED`로 전환한다. 보상이 끝난 뒤 다시 호출하면 기존 `compensation_id`를 `replayed=True`로 반환한다.
5. **결과를 모르는 실패 복구 (Reconciliation)**
   - 시간 초과나 연결 끊김처럼 결과를 모르는 오류가 나면 보상하지 않고 `IN_PROGRESS`에 머문다. 접수나 환불이 이미 끝났을 수 있다.
   - 담당자나 복구 작업이 하위 시스템에서 결과를 조회한 뒤 `recover_in_progress_action(action_key, downstream_succeeded=..., external_ref=...)`을 부른다. 끝났으면 `COMPLETED`, 접수만 있으면 보상, 접수도 없으면 `APPROVED`로 돌아간다.
   - 보상 도중 워커가 죽어 `COMPENSATING`에 남으면 같은 함수가 `COMPENSATION_REQUIRED`로 되돌리고 보상을 다시 실행한다. 그래서 `compensate_fn`은 같은 접수 번호로 두 번 불려도 결과가 같아야 한다.

## 아키텍처

```text
submit_action(K1, R05, payload)
  ├─ 멱등성 조회(SQLite) ── 같은 K1이 있으면 저장된 상태와 접수 번호 반환 (replayed=True)
  ├─ requires_approval=True ── PENDING_APPROVAL 체크포인트 저장 후 중단(Interrupt)
  │     ├─ update_request_payload() → request_version += 1, 재승인 강제
  │     └─ record_decision(approve/reject, reviewer_id, expected_version) → APPROVED / REJECTED
  └─ resume_action(K1)
        ├─ SQLite 조건부 전이: APPROVED & approved_version == request_version → IN_PROGRESS
        ├─ create_return_fn() → B-71 즉시 커밋 (이후 응답 유실돼도 재시도 안전)
        ├─ notify_or_refund_fn() 성공 → COMPLETED
        ├─ notify_or_refund_fn() 거절 → COMPENSATION_REQUIRED → COMPENSATING → COMPENSATED
        └─ 응답 유실 → IN_PROGRESS 유지 → 하위 시스템 조회
              └─ recover_in_progress_action() → COMPLETED / 보상 / APPROVED
```

## 실행 방법

레퍼런스 구현(solution)을 검증한다. 테스트 11개가 통과한다.

```bash
cd labs
pytest 08-hitl-workflows/tests
```

직접 구현(starter)은 같은 `labs` 폴더에서 검증한다. TODO를 채워 테스트를 하나씩 통과시킨다.

```bash
AX_LAB_TARGET=starter pytest 08-hitl-workflows/tests
```
