# LLM 기초

## 왜 필요한가

LLM은 확률적으로 결과를 생성한다. 입력 형식과 모델 이름만 정해서는 품질·비용·지연을 관리하고 최신성과 출처를 확인할 수 없다. 모델의 특성을 업무의 허용 범위와 평가 조건으로 바꿀 수 있어야 한다.

## 알아야 할 것

- 토큰화와 입력·출력 길이, 프롬프트·KV 캐시 접두사(prefix) 안정성
- 컨텍스트 창, 정보 배치와 슬롯별 토큰 예산
- 생성 제어와 비결정성
- 구조화 출력(`strict` 제약 디코딩)과 사후 스키마 검증·결정론적 복구 루프
- 모델별 기능·지연(TTFT·TPOT)·비용·데이터 처리 조건
- 프롬프트, 검색, 미세조정의 역할 차이
- 임베딩, BM25, 하이브리드 검색(RRF)과 사전 권한·시행일 필터
- RAG의 검색·생성 단계, 근거 검증과 거절(abstention)
- 로컬·온프레미스·VPC 서빙의 양자화(FP16·Q8·Q4), VRAM·KV 캐시 용량 산정과 TCO
- 모델 버전 변경과 회귀 위험

## 선택할 조건

### 토큰과 생성 제어

모델은 글을 토큰 단위로 읽고 쓴다. 요금, 컨텍스트 창, 출력 한도를 모두 토큰 수로 계산한다. 같은 문장도 모델마다 토큰 수가 다르므로 글자 수로 어림하지 않고 응답의 사용량으로 잰다.

답은 다음 토큰 후보마다 확률을 매기고 하나씩 골라 이어 붙인 결과다. 그래서 입력이 같아도 답이 달라질 수 있다. `temperature`를 낮추면 확률이 높은 후보에 몰리지만, 0으로 두어도 같은 답이 보장되지는 않는다([Claude 용어집](https://platform.claude.com/docs/en/about-claude/glossary), 확인일 2026-12-22). 이 값을 아예 받지 않는 API도 있다([API·SDK 변경](./software-and-api.md#apisdk-변경)). 재현성은 설정값 하나에 맡기지 않고 모델 버전 고정, 같은 입력의 반복 평가, 스키마 검증으로 관리한다.

### 규칙, 분류, 검색, 생성

- 값이 명확한 조건이면 규칙 기반 처리를 우선한다.
- 정해진 범주로 나누는 일이면 분류를 검토한다.
- 기존 사실을 찾아 보여 주는 일이면 검색 품질을 먼저 본다.
- 새 문장이나 제안이 필요할 때 생성을 사용한다.

한 요청에 모두 넣지 말고 실패 원인을 나눠 볼 수 있게 단계를 분리한다.

### RAG와 원본 조회

정책·매뉴얼처럼 문서 근거가 필요한 질문에는 RAG를 고려할 수 있다. 주문 상태, 재고, 승인 상태처럼 현재 값이 중요한 정보는 원본 시스템에서 먼저 조회한다. 검색 인덱스를 최신 업무 상태를 확인하는 원본으로 사용하지 않는다.

### 프롬프트, 검색, 미세조정

| 방법 | 바꾸는 것 | 맞는 문제 | 반품 업무의 예 | 한계 |
|---|---|---|---|---|
| 프롬프트 | 요청에 넣는 지시와 예시 | 할 일이나 출력 형식이 모호함 | "규정에 없는 요청은 `검토`로 답한다"를 지시에 추가 | 모델이 모르는 사실은 지시를 고쳐도 생기지 않음 |
| 검색(RAG) | 요청에 넣는 자료 | 최신 규정이나 사내 사실을 모름 | 시행 중인 반품 규정 조항을 찾아 함께 넣음 | 검색이 놓친 자료는 답에 반영되지 않음. 자료를 넣은 만큼 입력 토큰이 늘어남 |
| 미세조정(fine-tuning) | 모델 자체(학습으로 가중치를 바꿈) | 지시와 예시를 넣어도 형식이나 말투가 일정하지 않음 | 검수를 마친 답변으로 상담 말투를 학습 | 규정이 바뀌면 다시 학습해야 하고 답의 출처를 보여 주지 못함. 학습 자료의 개인정보도 검토해야 함 |

먼저 프롬프트로 기준선을 잰 뒤, 틀린 사례의 원인을 보고 고른다. 사실이 모자라면 검색을, 사실은 맞는데 형식과 말투가 들쭉날쭉하면 미세조정을 검토한다. 둘은 단계가 아니라 다른 문제를 푸는 방법이므로 함께 쓸 수도 있다. 바꿀 때마다 같은 평가 세트로 비교한다. [OpenAI 정확도 개선 안내](https://developers.openai.com/api/docs/guides/optimizing-llm-accuracy) (확인일 2026-12-22).

### 컨텍스트 선택과 압축

실행 지시, 이번 작업의 상태, 검색한 자료, 장기 메모리를 구분한다. 자료마다 출처·조회 시점·접근 권한을 남기고 다음 판단에 필요한 부분만 넣는다. 오래된 도구 결과를 지우거나 대화를 압축할 때도 승인 범위, 금지 행동, 미완료 작업, 원본 참조가 남는지 확인한다. 이 실습은 컨텍스트 압축과 구조화 메모를 다룬 [Anthropic 기술 문서](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)를 참고한다 (발행일 2025-09-29, 확인일 2026-10-26). 2026년 하반기에 처음 나온 개념으로 보지 않는다.

압축한 요약은 현재 상태의 원본이 아니다. 실행 직전에는 주문·권한·승인 상태를 원본에서 다시 조회한다. 메모리 정정·삭제가 검색 결과와 후속 실행에도 반영되는지 시험한다.

### 더 큰 모델

품질 문제의 원인이 누락된 데이터, 모호한 지시, 잘못된 검색, 불분명한 판정 기준이면 모델 크기를 바꾸기 전에 그 원인을 고친다. 모델 변경은 같은 평가 세트로 비용·지연·품질을 비교한다.

### 컨텍스트 예산과 프롬프트 캐시 배치

긴 컨텍스트를 그대로 이어 붙이면 입력 토큰 비용과 첫 토큰 지연(TTFT)이 함께 늘어난다. 프롬프트 캐시(KV 캐시 재사용)를 쓰려면 정적인 블록을 앞쪽에 고정하고 요청마다 바뀌는 값을 뒤쪽에 둔다.

| 순서 | 슬롯 | 예시 예산 (8k~16k 기준) | 캐시 성격 | 관리 기준 |
|---|---|---:|---|---|
| 1 | 시스템 지시 + 도구 스키마 | 800~1,500 토큰 | 정적(고정) | 버전 고정, 요청별 타임스탬프·임의 ID 삽입 금지 |
| 2 | 공통 규정·업무 용어집 | 1,000~2,500 토큰 | 준정적 | 개정 시점에만 갱신, 캐시 적중률 추적 |
| 3 | 검색 근거 청크(출처·시행일 포함) | 1,500~4,000 토큰 | 동적 | 상위 k개 제한, 예산 초과 시 순위 하위부터 절단 |
| 4 | 현재 작업 상태 + 최근 턴 | 500~2,000 토큰 | 동적 | 승인 범위·금지 행동·미완료 ID는 압축 대상에서 제외 |
| 5 | 출력 + 추론(reasoning) 예비량 | 800~2,000 토큰 | 예약 | `max_output_tokens` 명시, 초과 시 보류·재시도 분기 |

공급자마다 캐시할 수 있는 최소 길이가 있다. Claude API는 모델에 따라 512, 1,024, 2,048, 4,096토큰이고, OpenAI는 GPT-5.6 이후 모델이 1,024토큰이다. 모자라면 오류 없이 처리되고 캐시만 되지 않는다. 1번 슬롯을 800토큰으로 잡고 거기까지만 캐시로 표시하면, 최소 길이가 1,024토큰 이상인 모델에서는 비용이 그대로다. 1번과 2번을 합친 길이가 쓰는 모델의 최소 길이를 넘는지 보고, 응답의 캐시 토큰 수로 확인한다. Claude API에서는 `cache_creation_input_tokens`와 `cache_read_input_tokens`가 둘 다 0이면 캐시되지 않은 것이다. [Claude 프롬프트 캐시](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [OpenAI 프롬프트 캐시](https://developers.openai.com/api/docs/guides/prompt-caching) (확인일 2026-12-22).

### 구조화 출력과 결정론적 검증 루프

업무 시스템에 넘길 값은 자유 문장이 아니라 JSON Schema로 계약한다. 공급자가 `strict` 제약 디코딩(constrained decoding)을 지원하면 문법 오류를 생성 단계에서 줄일 수 있지만, **스키마 일치만으로 사실 정확성과 근거성이 보장되지는 않는다.** 따라서 스키마 검증 뒤에 원문 근거 확인과 제한된 복구 루프(최대 1~2회 재시도 후 담당자 검토로 폴백)를 둔다.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ax-desk-triage-v1",
  "type": "object",
  "additionalProperties": false,
  "required": ["predicted_label", "evidence_quote", "policy_id", "confidence"],
  "properties": {
    "predicted_label": { "type": "string", "enum": ["안내", "검토"] },
    "evidence_quote": { "type": "string", "minLength": 5, "maxLength": 240 },
    "policy_id": { "type": "string", "pattern": "^POL-[0-9]{3}$" },
    "confidence": { "type": "number", "minimum": 0.0, "maximum": 1.0 }
  }
}
```

- **보내기 전에 공급자별 제약 확인**: 위 스키마는 우리 쪽 검증 기준이며 그대로 보내면 거절될 수 있다. Claude API의 구조화 출력은 `minimum`이나 `maximum`이 있으면 `400`을 돌려주고, `minLength`와 `maxLength`는 받기만 하고 지키지 않는다. OpenAI의 구조화 출력은 이 조건들을 지원한다. 공급자가 받지 않는 조건은 빼고 보내고, 받은 답은 원래 스키마 전체로 코드에서 다시 검사한다. 지원 목록은 모델에 따라서도 다르므로 모델을 바꿀 때 다시 확인한다. [Claude 스키마 규칙](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules), [OpenAI 구조화 출력](https://developers.openai.com/api/docs/guides/structured-outputs) (확인일 2026-12-22). 공급자마다 스키마를 넣는 칸은 [LLM 엔지니어링 강의](https://axroadmap.com/ax/models/)의 표에서 비교한다.
- **제약 디코딩 (`strict: true`)**: 필수 키 누락, 타입 불일치, enum 이탈을 크게 줄이므로 우선 선택한다. 거절(refusal)이나 출력 길이 초과로 끝난 답은 스키마와 맞지 않을 수 있다. 종료 사유를 먼저 확인하고 이런 답은 따로 처리한다.
- **사후 검증 + 결정론적 복구**: `evidence_quote`가 실제 입력·검색 문서의 부분 문자열인지 코드로 대조한다. 불일치하거나 JSON 파싱이 반복 실패하면 자동 안내 대신 `검토`로 안전하게 내린다(`fallback_reason` 기록).

### 하이브리드 RAG와 사전 권한·시행일 필터

사내 규정·계약·CS 문서 검색은 의미 유사도(벡터 검색)만 쓰면 조항 번호, 상품 코드, 고유명사 검색이 약해진다. 키워드(BM25)와 벡터 검색을 결합해 RRF(`score = Σ 1 / (k + rank)`, 보통 `k = 60`)로 재정렬하되, **점수 계산 이전(Pre-Retrieval)에 사용자 권한(ACL)과 최신본·시행일 필터를 반드시 적용한다.**

```mermaid
flowchart LR
    Q["사용자 질의 + 역할(role) + 기준일(as_of)"] --> F["사전 필터(Pre-Retrieval)<br/>ACL 권한 · is_latest=1 · 시행일 유효"]
    F --> B["BM25 키워드 검색"]
    F --> V["Dense 벡터 검색"]
    B --> R["RRF 결합·재정렬"]
    V --> R
    R --> G{"근거 충분성 검사<br/>(상위 청크 임계치·충돌 여부)"}
    G -->|"충분"| GEN["출처·시행일 포함 초안 생성"]
    G -->|"부족·충돌"| ABS["거절(Abstention) 또는 담당자 인계"]
```

### 로컬·온프레미스·VPC LLM 서빙 용량 산정

망분리, 개인정보 통제, 대량 호출 비용 때문에 자체 서빙(vLLM, SGLang, Ollama 등)을 검토할 때는 모델 크기보다 **VRAM 예산, 동시성별 KV 캐시 증가량, 지연 SLA(TTFT·TPOT), 손익분기 트래픽**(TCO)을 숫자로 계산한다.

```text
모델 가중치 VRAM (GB) ≈ 파라미터 수(B) × (양자화 비트 / 8) × 1.10 (엔진 오버헤드)
KV 캐시 VRAM (GB)     = (2 × 레이어 수 × KV 헤드 수 × 헤드 차원 × 시퀀스 길이 × 동시성 × KV 바이트) / 10^9
필요 총 VRAM (GB)     = 모델 가중치 + KV 캐시 + 활성화 여유분(약 1.5 GB)
```

예를 들어 8B급 GQA 모델(32 layers, 8 KV heads, head_dim 128, FP16 KV 2바이트, `seq_len = 4,096`)을 24 GB GPU 1장에 올릴 때의 개략 비교는 다음과 같다(예시 계산, 실제 엔진별 페이징·배치 오버헤드는 벤치마크로 재측정).

| 구성 | 가중치 VRAM | 동시성 8 KV 캐시 | 동시성 32 KV 캐시 | 총 필요(동시성 8 / 32) | 24 GB GPU 판정 |
|---|---:|---:|---:|---:|---|
| 8B · FP16 (16-bit) | 약 17.6 GB | 약 4.3 GB | 약 17.2 GB | 23.4 GB / 36.3 GB | 동시성 8 빠듯 / 32 OOM |
| 8B · Q4 (4-bit) | 약 4.4 GB | 약 4.3 GB | 약 17.2 GB | 10.2 GB / 23.1 GB | 동시성 8 여유 / 32 빠듯 |

- **TTFT (Time To First Token)**: 입력 프롬프트 Prefill 단계로 GPU 연산량(TFLOPS)의 영향을 크게 받는다. 대화형 보조는 보통 `p95 TTFT <= 1.5s`를 기준으로 잡는다.
- **TPOT (Time Per Output Token)**: 출력 토큰 Decode 단계로 GPU 메모리 대역폭(GB/s)이 병목이 된다. 읽기 쾌적 기준은 보통 `TPOT <= 50 ms/token` (초당 20토큰 이상)이다.
- **Build vs Buy(TCO)**: 상시 GPU 임대·운영 인건비(고정비)가 크므로, 일일 요청량이 손익분기점 이하이거나 보안 규정이 허용하는 비민감 업무는 외부 API가 유리하다. 반대로 외부 전송 불가 데이터나 고정 트래픽이 손익분기점을 넘으면 양자화·배칭 검증 후 자체 서빙을 택한다.

## 직접 해볼 것

1. 실제 또는 공개 사례에서 정상·경계·실패 입력을 모은다.
2. 규칙 기반 방식과 LLM 방식을 비교한다.
3. 검색 결과와 생성 결과를 따로 평가한다.
4. 출처가 없거나 충돌하는 사례의 거절·인계 규칙을 만든다.
5. 모델·프롬프트·컨텍스트 변경 전후를 회귀 평가한다.
6. 토큰, 지연, 비용 한도를 넘는 입력을 시험한다.
7. 긴 대화를 압축한 전후에 같은 요청을 실행해 승인 범위·금지 행동·미완료 작업이 유지되는지 비교한다.
8. API·SDK가 바뀌어도 입력 형식, 도구 호출, 오류 처리가 같은 기준을 지키는지 확인한다.
9. 8B·70B 모델의 FP16/Q4 양자화, 시퀀스 길이, 동시성별 VRAM·TTFT/TPOT·월간 TCO를 계산해 서빙 한계를 확인한다.

실행 가능한 코드 랩:
- 구조화 출력, 원문 근거 검증, Golden/Holdout 게이트: [`labs/04-llm-engineering-eval/`](../labs/04-llm-engineering-eval/README.md)
- VRAM·KV 캐시 용량 산정, TTFT/TPOT SLA 추정, Build-vs-Buy TCO: [`labs/05-local-llm-serving/`](../labs/05-local-llm-serving/README.md)
- BM25+Vector+RRF 하이브리드 검색, Pre-Retrieval ACL·시행일 필터, 거절(Abstention): [`labs/06-enterprise-rag/`](../labs/06-enterprise-rag/README.md)

## 확인할 결과

- 모델 선택 근거, 서빙 방식(API vs VPC/로컬)과 TCO·VRAM 용량 산정표
- 프롬프트·검색·모델·JSON Schema 버전과 캐시 적중률 기록
- 평가 세트와 결과(검색 단계·생성 단계 분리)
- 토큰·지연(TTFT·TPOT)과 [검수 통과 완료 업무당 총비용](production-operations.md#완료-업무당-총비용) 측정
- 컨텍스트 선택·예산·압축·삭제 정책과 제약 보존 시험
- 사전 권한·시행일 필터와 출처·거절·인계 규칙
- 모델 변경 승인과 회귀 기록

## 실패 패턴

- 컨텍스트 창이 크면 모든 문서를 넣어도 된다고 생각한다.
- 검색 결과의 출처·최신성·누락을 숨긴다.
- 좋은 예시 몇 개만 보고 품질을 확정한다.
- 모델 출력이 유창하다는 이유로 사실이 정확하고 업무에도 맞는다고 판단한다.
- 모델 가격만 비교하고 통합·평가·수정 비용을 빼놓는다.

## 함께 합의할 사람

- 업무 책임자: 좋은 결과와 거절 조건
- 데이터 소유자: 원본·복제·최신성
- 보안·개인정보 담당자: 입력·보관·공급자 조건
- 운영 담당자: 비용·지연·장애 한도

## 출처

- [`PRIMARY_OFFICIAL` Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (발행일 2025-09-29, 2026-12-17 재확인)
- [`PRIMARY_OFFICIAL` Claude API, Glossary](https://platform.claude.com/docs/en/about-claude/glossary) · [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Structured outputs, Schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` OpenAI API, Optimizing LLM accuracy](https://developers.openai.com/api/docs/guides/optimizing-llm-accuracy) · [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) · [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` roadmap.sh, AI Agents Roadmap](https://roadmap.sh/ai-agents) (2026-12-17 재확인)
- [`PRIMARY_REPOSITORY` AI Agents content: tokens, context, RAG, model controls](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
