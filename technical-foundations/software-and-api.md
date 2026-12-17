# 소프트웨어와 API

## 왜 필요한가

AX 시스템은 모델 호출만으로 끝나지 않는다. 사용자, 원본 시스템, 승인, 외부 실행, 결과 기록을 연결해야 한다. 상태·권한·중복·부분 실패를 다루지 못하면 데모가 동작하더라도 실제 업무 운영이 불안정해질 수 있다.

## 알아야 할 것

- HTTP와 REST API의 요청·응답·상태 코드
- 인증과 인가의 차이
- 동기 요청, 비동기 작업, 배치, 이벤트, 웹훅
- 관계형 데이터, 트랜잭션, 상태 전이
- 스키마와 버전 호환성
- 타임아웃, 재시도, 중복 실행 방지와 멱등성(idempotency)
- 환경 설정, 시크릿, 조직 계정
- 단위·통합·종단 간 테스트, CI/CD

## 선택할 조건

### API와 화면 자동화

공식 API가 필요한 기능과 감사를 지원하면 API를 우선한다. 화면 자동화는 필요한 업무를 공식 연결로 처리할 수 없고 업무 가치가 검증될 때 제한된 대안으로 검토한다. 화면 변경, 세션 만료, 개인 계정 의존, 감사 한계를 운영 위험에 포함한다.

브라우저를 쓰는 에이전트도 사이트 접근, 로그인, 실제 변경 승인을 따로 다룬다. OpenAI Agents API의 computer use는 이런 처리를 애플리케이션에 요구하는 구현 예다. [공식 가이드](https://developers.openai.com/api/docs/guides/agents-api/tools/computer-use), [발표 기록](https://developers.openai.com/api/docs/changelog) (추가일 2026-09-29, 확인일 2026-10-26). 클릭이나 제출 메시지 대신 원본 시스템의 상태로 완료를 확인한다.

### 공식 연결을 쓸 수 없는 업무

같은 업무를 공식 API, MCP 연결, 화면 조작으로 처리할 수 있는지 비교하고 선택 근거를 남긴다.

| 경로 | 선택 전에 확인할 것 |
|---|---|
| 공식 API | 필요한 읽기·변경 기능, 인증, 대상 ID, 결과 조회와 중복 방지 |
| MCP 연결 | 제공 도구의 실제 기능, 원본 시스템의 권한, Host·Server 지원과 결과 검증 |
| 화면 조작 | 공식 연결이 부족한 이유, 시스템 소유자의 허용 범위, 테스트 환경과 결과 확인 경로 |
| 사람의 직접 처리 | 자동 조작을 허용하지 않거나 대상·결과를 확실히 확인할 수 없는 경우 |

MCP 연결이 있어도 필요한 업무 기능이나 권한을 제공하는지는 별도 확인한다. 화면 조작은 테스트 계정과 합성 자료로 시작한다. 계정·조직·작업 대상 ID를 확인하고 제출 전 승인 내용과 실제 입력값을 대조한다. API가 없어도 원본 시스템의 상세 화면, 처리 이력, 내보낸 결과 등으로 저장 상태를 확인할 수 있어야 한다.

결과를 확인할 수 없으면 같은 버튼을 다시 누르지 않고 보류한다. 로그인 만료, UI 변경, 악성 화면 지시, 중복 제출, 부분 성공과 재접속은 [화면 연동 실습 점검표](../toolkit/ui-integration-checklist.md)로 시험한다. 제품의 computer use 기능은 구현 선택지이며 화면 자동화의 등장 시점이나 업계 공통 표준을 뜻하지 않는다.

### 동기와 비동기

사용자가 즉시 결과를 기다려야 하고 작업이 짧으면 동기를 고려한다. 외부 시스템이 느리거나 작업이 길고 재시도가 필요하면 비동기 작업과 상태 조회를 고려한다.

### API·SDK 변경

모델 이름이 같아도 API 버전, SDK, 도구 스키마가 달라지면 요청이나 인증 처리가 즉시 깨질 수 있다. 예를 들어 Claude API `2026-10-21`과 대응하는 주요 SDK 버전에서는 다음 두 가지 호환성 파괴(breaking change)가 발생한다.

- **Sampling 파라미터 제거 (`HTTP 400 Bad Request`)**: `temperature`, `top_p`, `top_k`를 기본값(예: `temperature: 1.0`)으로라도 요청 본문에 포함하면 Messages API, 토큰 카운팅, Message Batches 모두 `400 Bad Request`를 반환한다. 요청 페이로드에서 해당 필드를 완전히 제거해야 한다.
- **인증 헤더 전환 (`X-Api-Key` → `Authorization: Bearer`)**: 주요 SDK(Python v2+, TypeScript v1+) 기본 인증 헤더가 `Authorization: Bearer <key>`로 바뀌었다. 공급자 엔드포인트가 양쪽을 허용하더라도 `X-Api-Key`만 기대하는 사내 API 게이트웨이, 프록시, 로그 마스커가 요청을 차단하거나 키를 마스킹하지 못할 수 있다.

이 예시는 특정 공급자의 변경이며 모든 공급자의 공통 규칙이 아니다. [공식 이전 가이드](https://platform.claude.com/docs/en/api/migration-2026-10-21) (API 버전일 2026-10-21, 재확인일 2026-12-17).

사용 중인 모델·API·SDK·도구 버전을 고정해 기준선을 남긴다. 변경 뒤에는 정상 응답뿐 아니라 인증 거부, 입력 오류(`400`), 타임아웃, 부분 성공, 게이트웨이 마스킹까지 함께 비교한다. 공급자별 파라미터를 지원 여부 확인 없이 공통 요청에 넣지 않는다.

### 멱등 쓰기 계약과 재시도·DLQ 아키텍처

스케줄러와 웹훅이 동시에 같은 업무를 트리거하거나 네트워크 타임아웃 뒤 재시도할 때, 멱등성(idempotency)과 버전 가드가 없으면 중복 정산·중복 발송·역행 덮어쓰기가 발생한다.

```mermaid
sequenceDiagram
    participant T as 트리거 (스케줄/웹훅)
    participant P as 파이프라인
    participant DB as 상태 저장소 (SQLite/RDB)
    participant DLQ as 격리 큐 (dlq_events)

    T->>P: 배치 요청 (idempotency_key, revision)
    P->>DB: settlement_runs 조회 (idempotency_key)
    alt 이미 PUBLISHED
        DB-->>P: 캐시된 결과 반환
        P-->>T: from_cache=true (외부 쓰기 생략)
    else 신규 요청
        P->>P: 마감 여부·건수·충돌 중복·원장 총액 대조
        alt 충돌 중복 또는 원장 불일치
            P->>DLQ: 실패 원인·상세 기록 후 중단
            P-->>T: FAILED_DLQ (운영자 검토)
        else 검증 통과
            P->>DB: 원자적 트랜잭션 (settlement_runs + ON CONFLICT revision 가드)
            DB-->>P: 반영 완료
            P-->>T: PUBLISHED
        end
    end
```

외부 쓰기 요청에는 최소한 아래 형태의 멱등 봉투(envelope)를 부여한다.

```json
{
  "idempotency_key": "2026-12-17:rev2",
  "workflow_id": "ax-desk-settlement",
  "target_date": "2026-12-17",
  "revision": 2,
  "approved_version": 2,
  "payload_sha256": "e3b0c44298fc1c149afbf4c8996fb924",
  "attempt": 1
}
```

늦게 도착한 이전 버전(`rev1`)이 최신 버전(`rev2`)을 덮어쓰지 못하도록 저장소 수준에서 버전 가드(`WHERE excluded.revision >= ...`)를 강제한다.

```sql
INSERT INTO published_reports (
    report_date, revision, idempotency_key, payload_json, updated_at
) VALUES (?, ?, ?, ?, ?)
ON CONFLICT(report_date) DO UPDATE SET
    revision = excluded.revision,
    idempotency_key = excluded.idempotency_key,
    payload_json = excluded.payload_json,
    updated_at = excluded.updated_at
WHERE excluded.revision >= published_reports.revision;
```

- **재시도 허용**: 일시적 네트워크 타임아웃(`503`, `429`), 읽기 조회, 또는 동일 `idempotency_key`로 부작용 중복이 차단된 쓰기만 지수 백오프(exponential backoff + jitter)로 재시도한다.
- **즉시 격리(DLQ)**: 동일 주문 ID에 금액·상태가 서로 다른 충돌 중복, 원장 합계 불일치, `400/403` 계약 오류는 재시도해도 해결되지 않으므로 즉시 `dlq_events`에 격리하고 담당자에게 넘긴다.

### 직접 구축과 기존 SaaS

고유한 UI가 필요하다는 이유만으로 새 서비스를 만들지 않는다. 기존 업무 도구 안에서 승인·상태·감사를 충족할 수 있는지 먼저 확인한다.

## 직접 해볼 것

1. 테스트 환경의 두 시스템을 연결한다.
2. 읽기와 쓰기 권한을 분리한다.
3. 입력·출력 스키마와 상태 전이를 정의한다.
4. 타임아웃, 권한 거부, 부분 성공, 중복 요청을 주입한다.
5. 같은 실행 키를 두 번 보내도 외부 작업이 한 번만 적용되게 한다.
6. 다른 개발자가 새 환경에서 같은 동작을 재현할 수 있게 한다.
7. SDK·API 변경 전후에 같은 계약 검사를 실행하고 되돌리는 절차를 확인한다.
8. 화면 자동화를 택했다면 로그인 만료·UI 변경·잘못된 대상 선택·중복 제출을 시험한다.

선택한 연결 방식의 동작과 실패를 검증한다. API·MCP·화면 조작을 모두 구현할 필요는 없다. 사용하지 않는 방식의 전용 항목은 선택 근거와 함께 `해당 없음`으로 남기되 권한·승인·결과 확인·복구 기준은 그대로 적용한다.

실행 가능한 코드 랩과 레퍼런스 앱:
- SQLite 멱등 정산 파이프라인, 마감 보류, 충돌 중복 DLQ 격리, 원장 대조: [`labs/03-reliable-automation/`](../labs/03-reliable-automation/README.md)
- FastAPI + SQLite + HWPX 변환 어댑터·감사 로그 통합 레퍼런스: [`capstone/`](../capstone/README.md)

## 확인할 결과

- 선택한 연결의 입력·출력·상태 계약(API·MCP·이벤트·화면 조작 등)
- 상태 전이와 오류 분류
- 실행 가능한 코드와 테스트
- 시크릿이 없는 환경 설정 예시
- 배포·롤백 절차
- 재현과 인수인계 기록

## 실패 패턴

- 성공 응답만 처리하고 부분 실패 상태를 저장하지 않는다.
- 자동 재시도가 메시지·결제·주문 변경을 중복 실행한다.
- 사용자 개인 계정과 브라우저 세션에 의존한다.
- 자유 형식 모델 출력을 검증 없이 API 요청으로 보낸다.
- 테스트 환경 없이 실제 시스템에서 첫 통합 시험을 한다.

## 함께 합의할 사람

- 업무 책임자: 상태와 완료의 의미
- 원본 시스템 소유자: 공식 연결과 제한
- 보안 담당자: 인증·인가·시크릿
- 운영 담당자: 재시도·경보·복구

## 출처

- [`PRIMARY_OFFICIAL` MDN, HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview)
- [`PRIMARY_OFFICIAL` Claude API, Migration guide 2026-10-21](https://platform.claude.com/docs/en/api/migration-2026-10-21) (API 버전일 2026-10-21, 2026-12-17 재확인)
- [`PRIMARY_REPOSITORY` roadmap.sh AI Agents, backend·REST API prerequisites](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
