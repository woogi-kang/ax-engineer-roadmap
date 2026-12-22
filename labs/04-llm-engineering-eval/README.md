# Lab 04 · AX Desk `v0.4` — LLM 엔지니어링과 Eval-Driven Development

> 대응 강의: [LLM 엔지니어링](https://axroadmap.com/ax/models/) (Tier 2 · Engineering Track)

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

직접 구현한 `starter`를 검증한다. `TODO`를 채워 테스트를 하나씩 통과시킨다.

```bash
cd labs
AX_LAB_TARGET=starter pytest 04-llm-engineering-eval/tests
```

레퍼런스 구현(`solution`)을 검증하고, 모델 후보를 `golden` 40건으로 비교한다(Mock 모드).

```bash
pytest 04-llm-engineering-eval/tests
python3 04-llm-engineering-eval/solution/run_eval.py
```

`holdout` 20건은 프롬프트를 확정한 뒤 한 번만 확인한다.

```bash
python3 04-llm-engineering-eval/solution/run_eval.py --split holdout
```

로컬 Ollama 모델로 비교한다. 상용 API는 `AX_PROVIDER`를 `openai`, `anthropic`, `gemini`로 바꾸고 각 API 키를 환경 변수로 정한다. 기본 모델과 요금은 `shared/providers.py`에 있다.

```bash
AX_PROVIDER=ollama AX_MODEL=qwen3:4b-instruct-2507-q4_K_M python3 04-llm-engineering-eval/solution/run_eval.py
```

프롬프트를 바꿔 비교할 때는 `--prompt 파일.txt`로 `SYSTEM_PROMPT` 대신 쓸 글을 넘긴다. Mock 모델은 프롬프트를 읽지 않아 결과가 같다. 폴백 수가 문의 수와 같으면 모델에서 답을 받지 못한 것이므로 표 아래 폴백 이유부터 확인한다.

Windows PowerShell에서는 `AX_LAB_TARGET=starter`처럼 명령 앞에 값을 붙일 수 없다. [Labs 안내의 빠른 시작](../README.ko.md#빠른-시작-외부-패키지api-키-없이-1분-안에-실행)에 있는 PowerShell 명령을 따른다.
