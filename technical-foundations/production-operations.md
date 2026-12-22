# 운영과 관측성

## 왜 필요한가

프로토타입은 성공한 실행을 보여 준다. 운영 단계에서는 실패한 실행을 찾아 영향 범위를 확인하고, 장애 중에도 업무를 이어갈 수 있어야 한다. 모델 품질, 시스템 안정성, 비용, 승인 대기, 사용자 수정 부담을 함께 관찰해야 한다.

## 알아야 할 것

- 로그, 메트릭, 트레이스의 역할
- 실행·업무 식별자와 상관관계
- SLI, SLO, 오류 예산
- 품질·지연·비용 한도
- 경보와 담당자
- 배포, 기능 차단, 롤백
- 재시도, 큐, 부분 성공, 원본 대조(대사)
- 장애 대응, 사후 검토, 수동 대체

## 선택할 조건

### 로그, 메트릭, 트레이스

같은 요청 하나도 세 가지 모양으로 남는다. 아래는 문의 `T-2026-041`을 처리한 요청의 예시다.

```text
로그: 일어난 일 한 건을 한 줄로
  {"time":"2026-12-22T01:00:01.850Z","level":"INFO","trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","workflow_id":"T-2026-041","event":"ticket_classified","latency_ms":1850}

메트릭: 여러 요청을 모은 숫자
  ax_requests_total{status="ok"} 3293
  ax_requests_total{status="error"} 40

트레이스: 요청 하나를 구간으로 나눈 나무
  handle_ticket T-2026-041             0 ~ 1,850 ms
  ├─ execute_tool list_returns        10 ~   190 ms
  └─ chat claude-sonnet-4-6          210 ~ 1,830 ms
```

메트릭으로 실패가 늘었는지 보고, 트레이스에서 느리거나 실패한 구간을 찾고, 로그에서 그때의 사유를 읽는다. 로그와 트레이스에는 같은 `trace_id`와 업무 ID를 넣어 서로 찾아갈 수 있게 한다. 메트릭 라벨에 업무 ID를 넣으면 요청 수만큼 시계열이 늘어나므로, 메트릭에는 상태·모델처럼 값의 종류가 적은 항목만 붙인다.

### 무엇을 기록할까

대화 전문보다 원인 추적과 대사에 필요한 구조화 스팬(span)을 **OpenTelemetry GenAI Semantic Conventions(`gen_ai.*`)** 기준으로 기록한다. 이 규약은 아직 Development 단계여서 속성 이름이 바뀔 수 있다. 따르는 규약의 버전을 스팬과 함께 남긴다. 아래 이름은 v0.1.0(2026-11-21 공개)과 2026-12-22 확인 기준이다.

| 표준·업무 속성 | 예시 값 | 용도 |
|---|---|---|
| `gen_ai.operation.name` | `chat`, `execute_tool`, `embeddings` | 모델 호출·도구 실행·임베딩 단계 구분 |
| `gen_ai.provider.name` | `anthropic`, `openai`, `vllm` | 공급자·로컬 서빙별 지연·오류 분리 |
| `gen_ai.request.model` | `claude-sonnet-4-6`, `qwen2.5-7b-q4` | 모델·양자화 버전 회귀 추적 |
| `gen_ai.usage.input_tokens` / `output_tokens` | `1840` / `215` | 토큰 비용 |
| `gen_ai.usage.cache_read.input_tokens` | `1200` | 캐시에서 읽은 입력 토큰. 비용과 캐시 적중률 |
| `gen_ai.response.time_to_first_chunk` | `0.62` (초) | 스트리밍에서 첫 출력 조각까지 걸린 시간. TTFT로 쓴다 |
| `gen_ai.tool.name` | `list_returns` | 도구별 성공·차단·지연 분해 |
| `error.type` | `timeout`, `policy_blocked`, `400` | 일시 장애와 계약·권한 오류 구분 |
| `ax.workflow_name` / `ax.workflow_id` / `ax.external_job_id` / `ax.harness_version` | `ax-desk-triage` / `T-2026-041` / `B-71` / `v0.9.2` | 업무·하위 에이전트·원본 결과 상관 추적 |

아래는 기본 메타데이터 중심(metadata-only)으로 수집하는 OTLP `resourceSpans` JSON 예시다.

```json
{
  "resourceSpans": [
    {
      "resource": {
        "attributes": [
          { "key": "service.name", "value": { "stringValue": "ax-desk-worker" } },
          { "key": "ax.harness_version", "value": { "stringValue": "v1.0.3" } }
        ]
      },
      "scopeSpans": [
        {
          "schemaUrl": "https://opentelemetry.io/schemas/semconv-genai-dev/0.1.0-dev",
          "spans": [
            {
              "traceId": "4bf92f3577b34da6a3ce929d0e0e4736",
              "spanId": "00f067aa0ba902b7",
              "parentSpanId": "b7ad6b7169203331",
              "name": "chat claude-sonnet-4-6",
              "kind": 3,
              "startTimeUnixNano": "1797901200210000000",
              "endTimeUnixNano": "1797901201830000000",
              "attributes": [
                { "key": "gen_ai.operation.name", "value": { "stringValue": "chat" } },
                { "key": "gen_ai.provider.name", "value": { "stringValue": "anthropic" } },
                { "key": "gen_ai.request.model", "value": { "stringValue": "claude-sonnet-4-6" } },
                { "key": "gen_ai.request.stream", "value": { "boolValue": true } },
                { "key": "gen_ai.response.time_to_first_chunk", "value": { "doubleValue": 0.62 } },
                { "key": "gen_ai.usage.input_tokens", "value": { "intValue": "1840" } },
                { "key": "gen_ai.usage.cache_read.input_tokens", "value": { "intValue": "1200" } },
                { "key": "gen_ai.usage.output_tokens", "value": { "intValue": "215" } },
                { "key": "ax.workflow_name", "value": { "stringValue": "ax-desk-triage" } },
                { "key": "ax.workflow_id", "value": { "stringValue": "T-2026-041" } },
                { "key": "ax.policy_version", "value": { "stringValue": "policy-v3" } }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

규약은 스팬 이름을 `{작업} {모델}`로 권하므로 업무 이름은 `ax.workflow_name`에 둔다. `kind`의 `3`은 외부를 호출한 쪽(CLIENT)이라는 뜻이다. 이 스팬 하나로 모델 호출 시간과 아래 SLO 표의 첫 토큰 시간, 캐시 적중률을 구할 수 있다.

```text
모델 호출 시간 = (endTimeUnixNano - startTimeUnixNano) / 1,000,000 = 1,620 ms
첫 토큰 시간   = gen_ai.response.time_to_first_chunk = 0.62초
캐시 적중률    = cache_read.input_tokens / input_tokens = 1200 / 1840 = 65.2%
```

종단 간 지연은 모델 호출이 아니라 맨 위 스팬(`handle_ticket`)의 시간으로 잰다. Claude API의 `input_tokens`에는 캐시로 읽고 쓴 토큰이 빠져 있다. 규약의 `gen_ai.usage.input_tokens`에는 `cache_read_input_tokens`와 `cache_creation_input_tokens`를 더한 값을 넣어야 적중률이 100%를 넘지 않는다.

개인정보·기밀은 최소화하고 보유 기간을 정하며 접근 권한을 제한한다.

업무 ID에서 상위 실행, 하위 에이전트, 도구 호출, 외부 작업 ID까지 연결한다. 재전송된 기록을 중복 집계하지 않고 누락된 연결을 표시한다. Claude의 OpenTelemetry export는 2026-10-14에 베타로 공개됐고 2026-12-16에 정식 제공으로 바뀌었다. 기본 수집 범위는 metadata only다. 기능의 공개 상태와 선택한 공급자의 수집·보유 조건은 따로 확인한다. [공식 안내](https://platform.claude.com/docs/en/manage-claude/opentelemetry), [발표 기록](https://platform.claude.com/docs/en/release-notes/overview) (재확인일 2026-12-22).

### 완료 업무당 총비용

비교 기간과 업무 범위를 정한 뒤 아래처럼 계산한다.

```text
검수 통과 완료 업무당 총비용
= 해당 범위의 총비용 / 검수를 통과한 완료 업무 수(중복 제외)
```

총비용에는 모델·도구·인프라 사용료와 실패·재시도 비용, 사람의 검수·재작업·운영 비용, 같은 기간과 범위에 배분한 고정비를 포함한다. 인건비 환산 단가와 고정비 배분 방식도 기록한다. 아직 비용으로 환산하지 못한 시간과 제외 항목은 별도로 표시한다.

실패·재시도 비용이 사용료에 이미 포함됐으면 다시 더하지 않는다. 비용 항목별 포함 범위를 적어 누락과 중복을 함께 확인한다.

분모는 호출 수나 생성한 초안 수가 아니다. 완료 업무가 0건이면 `N/A`로 표시하고 비용 효율 판단을 보류한다. 전후 비교는 같은 업무 범위와 검수 기준을 사용하며 누락 비용을 숨기지 않는다.

### 언제 자동 재시도할까

일시적이고 부작용이 없거나 중복 방지가 보장될 때만 자동 재시도한다. 금전·메시지·주문 변경처럼 부작용이 있는 작업은 실행 결과를 원본과 대사해 일치 여부를 확인한 뒤 재시도한다.

### 언제 중단할까

금지 행동, 권한 이상, 품질 급락, 비용·반복 한도 초과가 발생하거나 실행 상태와 원본 시스템이 불일치하면 자동 범위를 줄이거나 즉시 중단한다. 중단 권한과 사용자 안내를 배포 전에 정한다.

### 정량 SLO·비용 통제와 자동 롤백

운영 기준선은 "빠르고 저렴하게" 같은 추상 문구가 아니라 정량 SLI/SLO와 경보·롤백 조건으로 고정한다(아래 수치는 대화형·티켓 분류 AX 서비스의 예시 기준이며 업무 특성에 맞춰 조정한다).

| SLI | 예시 SLO 목표 | 측정 분모 | 위반 시 자동 조치 |
|---|---|---|---|
| **p95 TTFT** | `<= 1.5s` | 정상 응답 요청 | 프롬프트 캐시 적중률 점검, 저지연 라우팅 전환 |
| **p95 종단 간 지연** | `<= 8.0s` | 전체 완료 실행(도구 포함) | 도구 타임아웃 단축, 비동기 큐 전환 |
| **시스템 오류율** | `< 1.0%` | 전체 실행 | 카나리 승격 차단, 이전 안정 버전 자동 롤백 |
| **자동 안내 오판율 (FAGR)** | `0.0%` (표본 검수 기준) | 자동 안내 실행 건수 | 즉시 자동 안내 기능 플래그 차단 + `IncidentMemo` 발행 |
| **프롬프트 캐시 적중률** | `>= 60%` | 캐시 대상 정적 접두사 요청 | 접두사 변동 원인(타임스탬프·동적 키) 경보 |
| **건당·월간 비용 한도** | 예: 1,000건당 `$5.00` 이하 | 검수 통과 완료 업무 | 스텝·달러 서킷브레이커 작동, 초과 시 수동 큐 전환 |

오류 예산은 SLO를 지키면서 실패해도 되는 양이다. 월 요청 1만 건에 오류율 목표가 1.0%라면 계산은 다음과 같다(예시 수치).

```text
한 달 오류 예산   = 10,000건 × 1.0% = 100건
10일째까지 처리   = 3,333건, 실패 40건 (실패율 1.2%)
쓴 예산           = 40 / 100 = 40%   (기간은 10 / 30 = 33% 지남)
이 속도의 월말    = 40 × 3 = 120건   (예산보다 20건 많음)
```

기간보다 예산이 빨리 줄면 한도를 넘기 전에 카나리 승격을 멈추고 원인을 찾는다. 예산을 다 쓰면 새 기능 배포를 미루고 안정화 작업을 먼저 한다. 자동 안내 오판율처럼 목표가 `0.0%`인 항목에는 예산이 없으므로 한 건이라도 나오면 바로 차단한다.

비용과 안정성을 함께 통제하는 세 가지 운영 패턴:
- **계층형 모델 라우팅(Tiered Routing)**: 결정론적 규칙 → 경량 분류·추출 모델 → 저신뢰·복잡 예외만 고성능 모델로 단계적 라우팅해 토큰 단가를 낮춘다.
- **프롬프트 캐시 적중률 감시**: 배포 직후 캐시 적중률이 급락하면 정적 접두사가 깨졌다는 신호이므로 즉시 회귀를 점검한다.
- **카나리 비교와 서킷브레이커 자동 롤백**: 카나리 버전이 안정 버전 대비 `FAGR`, 오류율, `p95` 지연, 비용 중 하나라도 위반하면 승격을 차단하고 이전 버전으로 자동 롤백한다. 재가동은 원인·영향 건수·복구 상태를 적은 장애 메모(`IncidentMemo`)와 승인자 확인 뒤에만 허용한다.

## 직접 해볼 것

1. 한 실행을 서비스 경계 전체에서 추적한다.
2. 품질·비용·지연·오류·승인 대기 지표를 만든다.
3. 외부 API 장애, 모델 오류, 오래된 데이터, 권한 거부를 주입한다.
4. 경보를 받고 자동 실행을 차단한다.
5. 이전 버전 또는 수동 절차로 전환한다.
6. 복구 뒤 누락·중복 결과를 대사한다.
7. 구현자의 도움 없이도 운영자가 같은 절차를 수행한다.
8. 승인 대기·재접속·취소 요청·늦은 도구 결과를 재현하고 외부 상태를 대사한다.
9. 같은 업무를 기준으로 검수 통과 완료 업무당 총비용을 계산한다. 중복 기록과 실패 비용이 집계에 미친 영향도 확인한다.

실행 가능한 코드 랩:
- OTel 호환 트레이싱, 분모 명시 SLI/SLO, 카나리 비교, 서킷브레이커·자동 롤백·장애 메모(`IncidentMemo`): [`labs/10-llmops-operations/`](../labs/10-llmops-operations/README.md)

## 확인할 결과

- 관측 필드와 보유 정책
- 대시보드 또는 상태 보고
- 업무 ID와 하위 실행·외부 결과 연결표, 비용 분자·분모·배분 근거
- SLO와 경보 기준
- 장애 주입·중단·복구 기록
- 수동 대체와 대사 결과
- 사후 검토와 재발 방지 결정
- 운영 인수인계 확인

## 실패 패턴

- 대화 전문을 저장하면 감사와 관측이 끝났다고 생각한다.
- 모델 오류율만 보고 승인 대기와 사용자 수정 부담을 놓친다.
- 경보가 담당자와 복구 절차에 연결되지 않는다.
- 롤백 문서는 있지만 실제로 실행하지 않는다.
- 성공한 외부 작업을 재시도해 중복 결과를 만든다.

## 함께 합의할 사람

- 업무 책임자: 업무 영향과 수동 처리 우선순위
- 개인정보·보안 담당자: 기록·보유·접근
- 시스템 소유자: 장애와 대사 방식
- 리더: SLO, 비용 한도, 중단 권한

## 출처

- [`PRIMARY_OFFICIAL` OpenTelemetry Semantic Conventions for Generative AI](https://github.com/open-telemetry/semantic-conventions-genai) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/) — 2026-12-17 재확인
- [`PRIMARY_OFFICIAL` OpenTelemetry signals](https://opentelemetry.io/docs/concepts/signals/) — 2026-12-17 재확인
- [`PRIMARY_REPOSITORY` AI Agents content: structured logging and tracing](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
