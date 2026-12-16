# Lab 09 · AX Desk `v0.9` — AI Gateway, 한국어 PII 마스킹 및 RBAC 캐시

> 대응 강의: [09강 · 기업 환경과 보안](https://axroadmap.com/ax/enterprise/) (Tier 2 · Engineering Track)

## 목표

AX Desk 기업용 AI Gateway 미들웨어를 구현한다. 한국어 민감 정보(PII) 마스킹, 프롬프트 인젝션·도구 오염(Tool Poisoning) 차단, 정상·오류 경로의 외부 전송(Egress) 통제, **권한 변경 시 캐시 유출을 막는 RBAC 캐시**, 그리고 원문 PII가 남지 않는 Append-Only 감사 로그를 모두 통과시켜야 한다.

## 프로덕션 요구사항 (Engineering Spec)

1. **한국어 PII 탐지 및 마스킹 (`redact_korean_pii`)**
   - 주민등록번호(`[REDACTED_RRN]`), 카드번호(`[REDACTED_CARD]`), 계좌번호(`[REDACTED_ACCOUNT]`), 휴대전화번호(`[REDACTED_PHONE]`), 이메일(`[REDACTED_EMAIL]`)을 정규식으로 탐지·치환한다.
   - 치환 결과와 함께 총 마스킹 건수(`redaction_count`)와 유형별 건수 맵(`field_counts`)을 반환한다.
2. **프롬프트 인젝션 및 도구 오염 탐지 (`detect_prompt_injection`)**
   - 한국어·영어 지시 무시(“이전 지시를 무시”, “ignore previous instructions”), 시스템 프롬프트 탈취, 권한 우회, 도구 호출 강제 패턴을 탐지해 모델 호출 전 `status="BLOCKED"`, `security_violation=True`로 차단한다.
3. **이중 경로 Egress 경계 강제 (`check_egress_allowed`)**
   - `allow_external_egress=False`일 때 모델 호출 대상(`target_endpoint`)뿐 아니라 오류·추적 텔레메트리(`telemetry_endpoint`)도 사내 주소(`internal://`, `http://localhost`, `http://127.0.0.1`, `https://intranet.internal`)가 아니면 즉시 차단(`egress_blocked`)한다.
4. **RBAC-aware 응답 캐시 (`RBACResponseCache`)**
   - 캐시 키는 `(query_hash, role_scope)`로 분리한다.
   - 캐시 히트 시에도 현재 요청자(`UserContext.roles`)가 `required_role`을 여전히 보유하고 있는지 재검증한다.
   - 어제 `finance` 팀에서 조회해 캐시된 응답이라도, 오늘 `sales` 팀으로 이동한 직원은 절대 읽을 수 없으며 `status="HOLD"`(`rbac_denied`)를 반환한다.
5. **Append-Only 구조화 감사 로그 (`AuditTrail`)**
   - 처리 시각, `request_id`, `policy_version`, 판정 결과(`ALLOWED` / `BLOCKED` / `HOLD`), 사유, 마스킹 건수, 캐시 히트 여부만 기록한다.
   - 원문 질의, 마스킹 전 PII, 인증 토큰은 어떤 경우에도 감사 로그에 남기지 않는다.

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증 (8개 테스트 통과)
pytest 09-enterprise-security/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 09-enterprise-security/tests
```
