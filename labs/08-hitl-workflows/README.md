# Lab 08 · AX Desk `v0.8` — 내구성 HITL 워크플로우와 멱등성 엔진

> 대응 강의: [08강 · 워크플로우 설계](https://axroadmap.com/ax/workflow/) (Tier 2 · Engineering Track)

## 목표

AX Desk 반품 대리 접수(`R05` · `K1` · `B-71`)를 처리하는 **SQLite 기반 Durable HITL(Human-in-the-Loop) 워크플로우 엔진**을 구현한다. 네트워크 응답 유실, 승인 대기 중 재시작, 승인 후 요청 변경, 하위 단계 부분 실패 상황에서도 중복 접수 없이 안전하게 복구해야 한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **멱등성 키(Idempotency Key) 영속화**
   - `submit_action(action_key, ticket_id, payload)`는 클라이언트 동작 번호(`action_key`, 예: `K1`)를 SQLite에 저장한다.
   - 서버가 `B-71`을 생성·커밋한 직후 네트워크 응답이 유실되더라도, 같은 `action_key`로 재시도하면 하위 반품 생성 함수를 다시 호출하지 않고 기존 `B-71`을 `replayed=True`로 반환한다.
   - 프로세스(엔진 인스턴스)가 재시작돼도 SQLite 상태를 읽어 동일하게 동작한다.
2. **Interrupt / Resume 승인 체크포인트**
   - 고위험 작업(`requires_approval=True`)은 실행을 멈추고 `PENDING_APPROVAL` 상태로 체크포인트한다.
   - `record_decision(action_key, decision="approve"|"reject", reviewer_id=..., reason=...)`로 검토자 ID와 결정 사유를 기록한다.
   - 엔진을 만들 때 넘긴 `approver_ids`에 있는 검토자만 승인하거나 반려할 수 있다. 목록에 없는 `svc-ax-desk`나 `system`이 부르면 `ApprovalBoundaryError`로 막고, 목록을 넘기지 않으면 아무도 결정할 수 없다.
   - 랩의 `reviewer_id`는 호출자가 넘긴 문자열이다. 운영 환경에서는 서버가 로그인 세션에서 검토자를 확인하고 승인 권한을 조회해야 한다.
   - `reject`된 작업은 `resume_action()`을 호출해도 실행되지 않는다.
3. **낙관적 버전 잠금 (Stale Approval 차단)**
   - 승인 이후 고객이 회수지나 수량을 수정(`update_request_payload`)하면 `request_version`이 증가하고 상태가 `PENDING_APPROVAL`로 되돌아간다.
   - 이전 버전(`approved_version != request_version`)에 대한 승인으로 `resume_action()`을 시도하면 실행을 차단한다.
4. **부분 실패와 멱등 보상 트랜잭션 (Saga Compensation)**
   - 반품 접수(`create_return_fn`)는 성공해 `B-71`이 발급됐지만, 후속 환불/알림(`notify_or_refund_fn`)이 실패하면 상태를 `COMPENSATION_REQUIRED`로 기록한다.
   - `compensate(action_key)`는 보상 함수(`compensate_fn`)를 1회만 실행하고 `COMPENSATED`로 전환한다. 보상을 다시 호출해도 중복 실행하지 않고 기존 `compensation_id`를 `replayed=True`로 반환한다.

## 아키텍처

```text
submit_action(K1, R05, payload)
  ├─ 멱등성 조회(SQLite) ── 이미 COMPLETED/COMPENSATED → 기존 B-71 반환 (replayed=True)
  ├─ requires_approval=True ── PENDING_APPROVAL 체크포인트 저장 후 중단(Interrupt)
  │     ├─ update_request_payload() → request_version += 1, 재승인 강제
  │     └─ record_decision(approve/reject, reviewer_id) → APPROVED / REJECTED
  └─ resume_action(K1)
        ├─ SQLite 조건부 전이: APPROVED & approved_version == request_version → IN_PROGRESS
        ├─ create_return_fn() → B-71 즉시 커밋 (이후 응답 유실돼도 재시도 안전)
        ├─ notify_or_refund_fn() 성공 → COMPLETED
        └─ notify_or_refund_fn() 실패 → COMPENSATION_REQUIRED → compensate(K1) → COMPENSATED
```

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증 (8개 테스트 통과)
pytest 08-hitl-workflows/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 08-hitl-workflows/tests
```
