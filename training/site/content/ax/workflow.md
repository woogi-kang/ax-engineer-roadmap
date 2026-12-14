## 접수 화면이 멈추면 한 번 더 눌러도 될까요?

반품 신청 R05를 승인하고 동작 번호 K1로 접수했어요. 서버가 접수 번호 B-71을 만들었지만 응답이 끊겼어요. 결과를 조회할 때와 접수를 다시 요청할 때 서버에 남는 기록을 비교해 보세요.

<!-- visual -->

## 동작 번호와 접수 번호가 왜 다를까요?

**동작 번호 K1**은 앱이 요청을 보내기 전에 저장해요. **접수 번호 B-71**은 서버가 실제 접수를 만들 때 발급해요. 이 실습에서는 K1로 결과를 조회할 수 있어요.

같은 요청을 반복해도 한 번 실행한 것과 효과가 같으면 **멱등성**이 있다고 해요. 같은 번호로 재시도할 때 중복 검사를 꺼 보세요. 서버가 K1의 처리 기록을 확인하지 않으면 접수가 늘어나요.

## 다음 담당자는 무엇을 할 수 있나요?

[고객 문의 처리 실습](/ax/projects/support/#files)에서 고객이 반품 접수를 부탁한 R05는 검토 대상이에요. 이후 상담팀에서 어떤 일을 맡을까요?

| 현재 상태 | 다음 행동 |
| --- | --- |
| 검토 대기 | 담당자가 주문, 상품, 수량, 기존 접수 여부를 확인해 승인하거나 사유를 남겨 반려해요. |
| 승인됨 | 승인한 내용과 현재 주문이 같을 때만 접수해요. |
| 접수 중 | 다른 담당자는 결과만 조회해요. |
| 결과 미확인 | 동작 번호로 조회해서 상품과 수량까지 대조해요. |
| 접수 완료 | 접수 번호를 안내하고 추가 실행을 막아요. |

이 팀은 30분 안에 검토하지 못한 문의를 팀장에게 알려요. 기한이 지나도 자동으로 승인하지 않아요.

## 두 사람이 동시에 접수하면 어떻게 될까요?

두 담당자가 각자 승인 여부를 읽은 뒤 상태를 바꾸면 둘 다 요청을 보낼 수 있어요. PostgreSQL에서 상태 확인과 변경을 한 문장으로 묶어요. 아래는 한 문의에 하나의 동작만 있는 연습용 임시 표예요.

```sql
BEGIN;
CREATE TEMP TABLE ax_demo_returns (
  ticket_id text PRIMARY KEY,
  state text,
  action_id text,
  approved_version int,
  request_version int
);
INSERT INTO ax_demo_returns VALUES
  ('R05', '승인됨', 'K1', 1, 1),
  ('R06', '승인됨', 'K6', 1, 2);

UPDATE ax_demo_returns
SET state = '접수 중'
WHERE ticket_id = 'R05'
  AND state = '승인됨'
  AND approved_version = request_version
RETURNING action_id;
ROLLBACK;
```

`RETURNING`은 변경한 행의 동작 번호만 돌려줘요. 실행 전에 `UPDATE` 문을 `ROLLBACK` 바로 위에 두 번 더 복사하고 마지막 문의 번호만 R06으로 바꿔 보세요.

| 시험 | 결과 | 이유 |
| --- | --- | --- |
| 첫 R05 | K1 | 승인한 버전과 현재 버전이 같아요. |
| 같은 R05 한 번 더 | 0행 | 이미 접수 중이에요. |
| 조건을 R06으로 바꿔 실행 | 0행 | 고객이 회수지를 고쳐 요청 버전이 2가 됐어요. 다시 승인받아요. |

`ROLLBACK`은 실습한 내용을 되돌려요. 실제 앱에서는 한 행을 받고 변경을 확정한 쪽만 요청을 보내요. 응답이 끊겨 재시도할 때는 접수 서버의 중복 검사도 필요해요.

## 조회마저 실패하면

결과 조회에서 점검 중인 상황을 켜 보세요. 5초와 15초는 실습용 대기 시간이에요. 서버가 중복을 얼마나 오래 막아 주는지 모르면 자동으로 재접수하지 않아요.

## 공식 문서

- [AWS의 멱등 API 설계와 요청 번호 사용 사례](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [Microsoft의 일시 오류와 재시도 패턴](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry)
- [PostgreSQL의 UPDATE와 RETURNING 사용법](https://www.postgresql.org/docs/current/sql-update.html)
