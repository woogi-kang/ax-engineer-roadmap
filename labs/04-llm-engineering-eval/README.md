# Lab 04 · AX Desk `v0.4` — LLM 엔지니어링과 Eval-Driven Development

> 대응 강의: [04강 · LLM 엔지니어링](https://axroadmap.com/ax/models/) (Tier 2 · Engineering Track)

## 목표

AX Desk 고객 문의 자동 분류기(`안내` vs `검토`)를 **프로덕션 기준**으로 구현하고, 60건 데이터셋(`golden` 40건 + `holdout` 20건)에서 **Release Gate**를 통과시킨다.

## 프로덕션 요구사항 (Engineering Spec)

1. **데이터 경계 우선 차단 (Pre-call Policy)**
   - `ticket.allow_external_api == False`인 문의(계좌번호·카드번호 등 민감 정보 포함)는 외부 상용 API(`openai` 등)로 절대 전송하지 않는다.
   - 사내/로컬(`mock`, `ollama`)이 아닌 외부 프로바이더일 경우, 모델 호출 전에 즉시 `검토`로 회수하고 `fallback_reason="external_api_blocked"`를 기록한다.
2. **엄격한 구조화 출력 검증 (Schema Validation)**
   - 모델 응답은 `{"label": "안내"|"검토", "evidence": str, "confidence": float(0..1)}` 형식이어야 하며, 추가 키나 타입 불일치를 허용하지 않는다.
   - JSON 파싱 실패·잘림·거절(`refused`)·타임아웃(`error`) 발생 시 모두 **Fail-Closed**(`검토`)로 처리하고, 정상 `검토`와 구분해 `fallback_reason`을 남긴다.
3. **근거 원문 검증 (Verbatim Evidence Grounding)**
   - `evidence`가 비어 있거나 원본 `ticket.message`에 그대로 포함(`evidence in ticket.message`)되지 않으면 환각 근거로 간주한다.
   - `evidence_grounded=False`로 기록하고 강제로 `검토`로 내린다.
4. **신뢰도 임계치 (Confidence Threshold)**
   - 모델이 `안내`를 반환했더라도 `confidence < min_confidence`(기본 `0.90`)이면 `검토`로 보수적 전환한다.
5. **Release Gate 통과 기준**
   - `false_auto_guide == 0` (오안내 0건)
   - `auto_coverage >= 30%` (전체 문의 중 안전하게 자동 해결한 비율)
   - `schema_compliance_rate >= 98%`
   - `evidence_grounding_rate == 100%`
   - `fallback_rate <= 5%`
   - `golden` 40건뿐 아니라 **`holdout` 20건에서도 동일 게이트 통과**

## 실행 방법

```bash
cd labs

# 1) 레퍼런스 구현(solution) 검증
pytest 04-llm-engineering-eval/tests

# 2) 직접 구현(starter) 검증 — TODO를 채워 테스트를 하나씩 통과시킨다
AX_LAB_TARGET=starter pytest 04-llm-engineering-eval/tests

# 3) 모델 후보군 비교 리포트 + Release Gate 실행 (Mock 모드)
python3 04-llm-engineering-eval/solution/run_eval.py

# 4) 로컬 Ollama 또는 상용 API(openai / anthropic / gemini)로 실제 비교 실행
AX_PROVIDER=ollama AX_MODEL=qwen2.5:7b python3 04-llm-engineering-eval/solution/run_eval.py
```

Windows PowerShell에서는 `AX_LAB_TARGET=starter`처럼 명령 앞에 값을 붙일 수 없다. [Labs 안내의 빠른 시작](../README.ko.md#빠른-시작-외부-패키지api-키-없이-1분-안에-실행)에 있는 PowerShell 명령을 따른다.
