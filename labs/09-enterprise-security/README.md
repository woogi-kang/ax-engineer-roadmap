# Lab 09 · AX Desk `v0.9` — AI Gateway, 한국어 PII 마스킹 및 RBAC 캐시

> 대응 강의: [기업 환경과 보안](https://axroadmap.com/ax/enterprise/) (Tier 2 · Engineering Track)

## 목표

AX Desk 기업용 AI Gateway 미들웨어를 구현한다. 한국어 민감 정보(PII) 마스킹, 프롬프트 인젝션과 질문에 섞인 도구 호출 유도 차단, 정상·오류 경로의 외부 전송(Egress) 통제, **같은 역할의 다른 담당자나 권한이 바뀐 사람에게 답이 새지 않는 RBAC 캐시**, 그리고 원문 PII가 남지 않는 Append-Only 감사 로그를 모두 통과시켜야 한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **한국어 PII 탐지 및 마스킹 (`redact_korean_pii`)**
   - 주민등록번호(`[REDACTED_RRN]`), 카드번호(`[REDACTED_CARD]`), 계좌번호(`[REDACTED_ACCOUNT]`), 휴대전화번호(`[REDACTED_PHONE]`), 이메일(`[REDACTED_EMAIL]`)을 정규식으로 탐지·치환한다.
   - 치환 결과와 함께 총 마스킹 건수(`redaction_count`)와 유형별 건수 맵(`field_counts`)을 반환한다.
2. **프롬프트 인젝션 및 도구 호출 유도 탐지 (`detect_prompt_injection`)**
   - 한국어·영어 지시 무시(“이전 지시를 무시”, “ignore previous instructions”), 시스템 프롬프트 탈취, 권한 우회, 도구 호출 강제 패턴을 탐지해 모델 호출 전 `status="BLOCKED"`, `security_violation=True`로 차단한다.
   - 도구 호출을 유도하는 문장의 라벨은 `tool_call_injection`이다. 도구 설명이나 도구 응답에 지시를 심는 도구 오염(tool poisoning)은 사용자 질문에 나타나지 않으므로 이 함수로 막지 못한다. 믿는 서버만 연결하고, 도구 설명이 바뀌면 다시 검토하고, 쓰기 도구에 승인을 붙여 막는다.
3. **이중 경로 Egress 경계 강제 (`check_egress_allowed`)**
   - `allow_external_egress=False`일 때 모델 호출 대상(`target_endpoint`)뿐 아니라 오류·추적 텔레메트리(`telemetry_endpoint`)도 사내 주소(`internal://`, `http://localhost`, `http://127.0.0.1`, `https://intranet.internal`)가 아니면 즉시 차단(`egress_blocked`)한다.
4. **RBAC-aware 응답 캐시 (`build_cache_key`, `RBACResponseCache`)**
   - 담당자나 고객마다 답이 다른 요청(`shared_answer=False`, 기본값)과 PII를 하나라도 가린 요청은 캐시에 저장하지 않는다. `shared_answer`는 서버의 조회 경로가 정하며 요청자가 바꿀 수 없어야 한다.
   - 캐시 키는 `(query_hash, required_role, roles, policy_version)`이다. `roles`에는 답을 만들 때 쓴 역할 전체를 넣는다.
   - 캐시 히트 시에도 현재 요청자(`UserContext.roles`)의 역할이 키의 역할과 같고 `required_role`을 여전히 보유하고 있는지 재검증한다.
   - 어제 `finance` 팀에서 조회해 캐시된 응답이라도, 오늘 `sales` 팀으로 이동한 직원은 절대 읽을 수 없으며 `status="HOLD"`(`rbac_denied`)를 반환한다.
   - 이 랩은 캐시 만료(TTL)와 삭제를 구현하지 않는다. 실제 서비스에서는 원문이나 문서 권한이 바뀔 때 관련 답을 지우고 보관 시간을 정한다.
5. **Append-Only 구조화 감사 로그 (`AuditTrail`)**
   - 처리 시각, `request_id`, `policy_version`, 요청자의 역할(`role_snapshot`), 판정 결과(`ALLOWED` / `BLOCKED` / `HOLD`), 사유, 마스킹 건수, 캐시 히트 여부만 기록한다.
   - 원문 질의, 마스킹 전 PII, 인증 토큰은 어떤 경우에도 감사 로그에 남기지 않는다.

6. **이 랩이 검사하지 않는 것**
   - 정해진 모양이 아닌 PII(하이픈 없는 주민번호·계좌번호, `+82`나 점으로 적은 전화번호, 이름, 주소), 모델이 만든 답, 검색 문단, 앱에 붙은 수집기가 따로 보내는 전송은 막지 못한다. 외부로 보낼 필드를 먼저 고르고, 실제 송출은 방화벽이나 프록시의 허용 목록으로 막는다.

## 실행 방법

레퍼런스 구현(`solution`)은 테스트 14개를 모두 통과한다.

```bash
cd labs
pytest 09-enterprise-security/tests
```

직접 구현할 때는 `starter`의 TODO를 채우며 같은 테스트를 하나씩 통과시킨다. `labs` 폴더에서 실행한다.

```bash
AX_LAB_TARGET=starter pytest 09-enterprise-security/tests
```
