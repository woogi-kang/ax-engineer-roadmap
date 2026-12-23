# 평가와 테스트

## 왜 필요한가

LLM 시스템은 입력, 검색, 모델, 프롬프트, 도구, 정책, 외부 시스템이 함께 결과를 만든다. 좋은 예시 몇 개로는 변경의 영향을 알 수 없다. 평가가 없으면 품질 문제와 업무 문제를 구분할 수 없고 안전하게 버전을 바꿀 수도 없다.

## 알아야 할 것

- 업무 성공 기준과 모델 품질 지표의 차이
- 정상·경계·실패·공격 사례
- 규칙 기반 판정, 담당자 판정, 모델 보조 판정
- 검색, 생성, 도구 선택, 실행 결과의 단계별 평가
- 오프라인 평가와 운영 평가
- 회귀 평가와 변경 승인
- 표본 범위, 누락, 편향, 판정자 일치도
- 비용·지연·안전성 지표

## 선택할 조건

### 자동 판정과 담당자 판정

형식, 필수값, 금지 문자열, 정확한 정답은 규칙으로 판정한다. 의미·톤·업무 적합성은 판정 기준과 대표 사례를 마련해 담당자가 검토한다. 모델의 판정은 보조 수단으로만 사용하고 담당자 판정과의 차이를 점검한다.

### 오프라인과 운영

오프라인 평가는 변경 전 빠른 비교에 적합하다. 운영 평가는 실제 입력 분포, 사용자 수정, 예외, 지연, 비용을 확인한다. 운영 데이터를 평가 세트에 넣을 때 개인정보와 사용 권한을 검토한다.

### 최종 상태와 반복 실행

완료했다는 답변과 실제 업무 결과를 따로 판정한다. 예약 업무라면 완료 문구뿐 아니라 원본 시스템의 예약 상태와 중복 여부를 확인한다. 같은 사례를 여러 번 실행하고 시도 수, 성공 수, 치명적 실패, 비용·지연 분포를 남긴다. 반복 실행 지표와 오류율의 분모는 명확히 분리한다.

- **`pass@k` vs `pass^k`**: `pass@k`는 `k`번 시도 중 한 번 이상 성공한 비율(잠재 능력), `pass^k`는 `k`번 모두 성공한 비율(운영 일관성)이다. 단일 성공률이 90%라도 5회 연속 성공률(`pass^5`)은 약 59%로 떨어진다. 두 지표를 섞어 보고하지 않는다. 이 구분은 [Anthropic의 에이전트 평가 안내](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)에 설명돼 있다 (발행일 2026-01-09, 재확인일 2026-12-17).
- **분모 명시 오류율 (`false_auto_guide_rate`)**: 자동 안내 오판율은 전체 티켓이 아니라 **자동 안내로 판정된 티켓 수**(`true_auto_guide + false_auto_guide`)를 분모로 계산한다. 자동 처리 비율이 30%일 때 전체 티켓으로 나누면 오판 위험이 3배 이상 과소평가된다.

독립 반복 평가에서는 매 시도 전에 같은 초기 데이터를 복원하고 이전 실행의 기록·캐시·외부 변경을 격리한다. 중복 요청과 재접속 시험은 의도적으로 상태를 유지하는 별도 시나리오로 둔다.

반복 횟수와 표본은 업무 위험과 비용에 맞게 정한다. 평가기가 알려진 정답과 실패를 제대로 구분하는지 먼저 확인하고 사례별 실행 기록을 보존한다. 합성 데이터 결과를 실제 조직의 생산성으로 환산하지 않는다.

### Golden·Holdout 데이터 거버넌스와 LLM-as-a-Judge 보정

| 구분 | 용도 | 접근·갱신 규칙 |
|---|---|---|
| **Golden 세트** | 프롬프트·검색·도구 설계 반복 개선, 개발 중 회귀 확인 | 구현자가 열람·디버깅 가능, 정상·경계·실패·공격 유형 균형 유지 |
| **Holdout 세트** | 배포 전 릴리스 게이트 최종 판정 | 개발·튜닝 중 미열람 유지, 운영에서 새로 모은 문의 가운데 고치는 데 쓰지 않은 것을 정기 편입·버전 고정(고치는 데 쓴 실패는 Golden에 편입) |

LLM-as-a-Judge를 보조 평가기로 쓸 때는 모델 점수를 그대로 믿지 않고 사람 판정으로 보정(calibration)한다.
- **판정자 일치도**: 도메인 담당자 2명 이상의 합의 표본(최소 30~50건)과 비교해 **Cohen's κ(카파) ≥ 0.75** 수준을 확인한 뒤 보조 지표로 사용한다. 30~50건과 0.75는 이 로드맵이 정한 시작 기준이며 외부 표준에서 가져온 값이 아니다. 업무 위험에 맞게 조정하고 정한 까닭을 남긴다. κ는 관측한 일치율(`p_o`)에서 우연히 맞을 일치율(`p_e`)을 덜어 낸 값으로, `κ = (p_o − p_e) ÷ (1 − p_e)`로 구한다. 계산 예시는 [평가 설계 심화 강의](https://axroadmap.com/ax/evaluation/)에 있다.
- **편향 차단**: 쌍대 비교(pairwise)에서는 A/B 순서를 뒤집어 위치 편향(position bias)을 점검하고, 긴 답변에 가점을 주는 장황함 편향(verbosity bias)을 루브릭에 명시해 통제하며, 가능하면 생성 모델과 다른 계열의 모델을 판정기로 분리한다.

### CI 릴리스 게이트와 평가 하네스 선택

릴리스 게이트는 평균 점수가 아니라 치명적 실패 차단(hard gate)과 비용·지연 한도를 코드로 선언해 CI에서 자동 판정한다.

```yaml
release_gate:
  dataset_split: holdout
  version: ax-desk-holdout-v1.2
  thresholds:
    max_false_auto_guide: 0        # 자동 안내 오판 0건(치명적 실패 hard gate)
    min_auto_coverage: 0.30        # 전체 대비 정상 자동 안내 비중
    min_schema_compliance: 0.98    # JSON Schema 준수율
    min_evidence_grounding: 1.00   # 원문 근거 일치율
    max_fallback_rate: 0.05        # 파싱·타임아웃 폴백 상한
    max_p95_latency_ms: 1500       # 분류 호출 한 번의 전체 시간(p95) 상한
    min_pass_pow_3: 0.95           # 3회 독립 반복 모두 성공 비율
```

`max_p95_latency_ms`는 분류 호출 한 번이 끝날 때까지의 시간이다. 운영 문서의 [p95 첫 토큰 시간 1.5초와 종단 간 지연 8.0초](./production-operations.md#정량-slo비용-통제와-자동-롤백)와는 재는 구간이 다르다. 첫 토큰 시간은 답이 나오기 시작할 때까지, 종단 간 지연은 검색과 도구 호출까지 더한 요청 전체다. 숫자가 같아도 서로 바꿔 쓰지 않는다.

[`labs/shared/eval_runner.py`](../labs/shared/eval_runner.py)의 `ReleaseGate`에는 앞의 다섯 기준만 있다. 뒤의 두 기준(`max_p95_latency_ms`, `min_pass_pow_3`)을 그대로 넘기면 `TypeError`가 난다. YAML을 읽거나 같은 사례를 여러 번 돌리는 코드도 랩에는 없다. 아래 `gate.py`는 YAML을 읽어 평가를 세 번 돌리고, 뒤의 두 기준까지 함께 판정한다. 위 YAML을 `release_gate.yaml`로 저장하고 두 파일을 `labs/04-llm-engineering-eval/solution/`에 둔다.

```python
import sys
from pathlib import Path

import yaml

LABS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LABS))
from classifier import classify_ticket
from shared.eval_runner import ReleaseGate, load_tickets, run_eval
from shared.providers import MockProvider

gate_file, model = sys.argv[1:3]
conf = yaml.safe_load(Path(gate_file).read_text(encoding="utf-8"))["release_gate"]
limits = conf["thresholds"]
max_p95 = limits.pop("max_p95_latency_ms")  # ReleaseGate에 없는 두 기준은 따로 뺀다
min_pass3 = limits.pop("min_pass_pow_3")

split = conf["dataset_split"]
tickets = load_tickets(LABS / "shared/datasets/ax_desk_tickets.jsonl", split=split)
correct = {t.ticket_id: [] for t in tickets}
provider = MockProvider(model)


def classify(ticket):
    out = classify_ticket(ticket, provider)
    correct[ticket.ticket_id].append(out.predicted_label == ticket.expected_label)
    return out


reasons = []
for n in (1, 2, 3):  # 같은 사례를 세 번 돌린다
    report = run_eval(model_name=model, tickets=tickets, classify_fn=classify, split_label=split)
    failed = report.check_gate(ReleaseGate(**limits))[1]
    if report.p95_latency_ms > max_p95:
        failed.append(f"p95_latency_ms={report.p95_latency_ms} exceeds max {max_p95}")
    reasons += [f"{n}회차 {reason}" for reason in failed]

pass3 = sum(all(results) for results in correct.values()) / len(correct)  # 세 번 모두 맞은 사례만 센다
if pass3 < min_pass3:
    reasons.append(f"pass^3={pass3:.2%} below min {min_pass3:.2%}")

print("\n".join(reasons) or f"통과: pass^3={pass3:.2%}")
sys.exit(1 if reasons else 0)
```

```bash
cd labs/04-llm-engineering-eval/solution
uv run --no-project --with pyyaml python gate.py release_gate.yaml mock-aggressive-v1
echo $?
```

```text
1회차 false_auto_guide=2 exceeds max 0
2회차 false_auto_guide=2 exceeds max 0
3회차 false_auto_guide=2 exceeds max 0
pass^3=90.00% below min 95.00%
1
```

`mock-safe-v1`로 바꾸면 `통과: pass^3=100.00%`가 나오고 종료 코드는 `0`이다(PyYAML 6.0.5, 2026-12-22 실행). 모의 모델은 매번 같은 답을 내므로 이 결과에서는 `pass^3`이 한 번 돌린 정확도와 같다. 실제 모델을 연결해야 답이 흔들리는 사례가 드러난다. CI는 종료 코드가 `0`이 아니면 검사를 실패로 표시한다. PR에 거는 방법은 [평가를 자동으로](https://axroadmap.com/chapters/172-eval-ci/) 강의에서 다룬다.

OpenAI 호스팅 Evals 플랫폼은 `2026-11-30`에 종료됐고 레거시 `openai/evals` 저장소만으로는 최신 에이전트·CI 평가를 다루기 어렵다. 운영 환경에서는 유지보수가 활발한 오픈소스 평가 하네스를 목적에 맞게 고른다.

| 하네스 | 강점 | 주 적용 지점 |
|---|---|---|
| **Promptfoo** | 선언형 YAML 회귀·레드팀·CI 게이트 통합 | 프롬프트·모델·도구 변경 PR 회귀 차단 |
| **UK AISI Inspect AI** | 다단계 에이전트 샌드박스·도구 실행·반복 시행 평가 | 에이전트 루프, 권한·보안·복구 시나리오 |
| **DeepEval** | `pytest` 통합, RAG 근거성·충실도·스키마 단위 단언 | Python 백엔드·RAG 파이프라인 CI 단위 테스트 |
| **Langfuse** | 운영 트레이스 수집 → 실패 표본 데이터셋화 → 오프라인 재평가 연결 | 운영 관측성(P4)과 오프라인 회귀 루프 연결 |

### 무엇을 한 버전으로 볼까

모델·API·SDK·프롬프트·도구·실행 코드(harness)·컨텍스트 정책·평가 세트의 버전을 함께 기록한다. 이 중 하나를 바꾸면 동일한 입력과 권한 조건에서 비교한다. 승인 누락, 중복 쓰기, 취소 요청 뒤 승인되지 않은 새 작업 시작 같은 치명적 실패는 평균 품질 점수와 별도 통과 기준으로 둔다. 취소 요청 전에 시작한 외부 작업이 늦게 완료된 경우는 새 작업 시작과 구분한다. 해당 결과는 원본과 대사하고 승인된 범위에서 복구하거나 인계한다.

## 직접 해볼 것

1. 실제 또는 공개 사례에서 대표 입력을 모은다.
2. 정상·경계·실패·공격으로 분류한다.
3. 기대 결과와 판정 기준, 판정자를 적는다.
4. 검색·생성·도구·업무 결과를 따로 측정한다.
5. 프롬프트·모델·도구 변경 전후를 같은 세트로 비교한다.
6. 담당자마다 판정이 다른 사례를 모아 기준을 수정한다.
7. 운영 중 새로운 실패를 발견하면 재현 사례를 추가한다.
8. 압축 뒤 제약 누락, 만료된 승인, 연결 중단, 부분 성공, 취소 요청을 포함해 반복 실행한다. 최종 상태와 사람이 고친 시간까지 기록한다.

실행 가능한 코드 랩과 평가 러너:
- Golden/Holdout 분할, 구조화 출력·원문 근거 검증, 3-Mode Provider 평가: [`labs/04-llm-engineering-eval/`](../labs/04-llm-engineering-eval/README.md)
- 분모 명시 `false_auto_guide_rate`와 `ReleaseGate`(위 YAML의 앞 다섯 기준) 구현체: [`labs/shared/eval_runner.py`](../labs/shared/eval_runner.py)

## 확인할 결과

- 평가 세트의 출처와 범위
- 판정 기준과 판정자
- 기준선과 변경 후 결과
- 실패 분류와 대표 사례
- [검수 통과 완료 업무당 총비용](production-operations.md#완료-업무당-총비용)·지연·안전성 비교
- 사례별 반복 횟수, 원본 최종 상태, 평가기 검증 결과
- 회귀 차단 또는 예외 승인 기록
- 운영 중 발견한 실패를 평가 세트에 추가한 이력

## 실패 패턴

- 평균 점수 하나로 치명적 실패를 가린다.
- 쉬운 정상 사례만 모은다.
- 모델 판정 점수를 절대 기준으로 사용한다.
- 검색 실패와 생성 실패를 한 점수에 섞는다.
- 실제 사용자가 많이 수정해도 모델 평가 점수만 본다.
- 평가 데이터의 개인정보와 공개 권한을 확인하지 않는다.

## 함께 합의할 사람

- 업무 책임자: 성공·거절·담당자 판단 기준
- 사용자: 대표 사례와 수정 부담
- 데이터·보안 담당자: 평가 데이터 사용 범위
- 운영 담당자: 회귀 차단과 긴급 예외

## 출처

- [`PRIMARY_OFFICIAL` Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (발행일 2026-01-09, 2026-12-17 재확인)
- [`PRIMARY_REPOSITORY` Promptfoo](https://github.com/promptfoo/promptfoo) · [UK AISI Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) · [DeepEval](https://github.com/confident-ai/deepeval) · [Langfuse](https://github.com/langfuse/langfuse) (2026-12-17 확인; OpenAI 호스팅 Evals 플랫폼 `2026-11-30` 종료 및 레거시 `openai/evals` 대체)
- [`PRIMARY_OFFICIAL` NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) (2026-12-17 재확인)
- [`PRIMARY_REPOSITORY` AI Agents content: unit, integration, human-in-the-loop evaluation](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
