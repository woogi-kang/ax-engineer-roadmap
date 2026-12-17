# AX 업무 전환 8단계

## 목적

한 업무를 고르는 시점부터 운영과 재사용까지 이어 가는 과정을 여덟 단계로 정리한다.

검증된 산업 표준이나 인증 기준은 아니다. AX 업무에서 자주 빠뜨리는 결정과 결과물을 점검하기 위해 이 저장소가 제안하는 작업 순서다. 순서대로 진행하되 운영 결과나 새로운 제약이 발견되면 앞 단계로 돌아간다.

```mermaid
flowchart LR
    S1["1. 목표와 경계"] --> S2["2. 현재 업무 파악"]
    S2 --> S3["3. 업무 흐름 재설계"]
    S3 --> S4["4. 데이터와 업무 맥락"]
    S4 --> S5["5. 실행 규칙과 통제"]
    S5 --> S6["6. 배포와 운영"]
    S6 --> S7["7. 현업 적용과 역할 전환"]
    S7 --> S8["8. 표준화와 확장"]
    S8 -->|"성과·실패·운영 결과"| S1
```

## 사용하는 방법

- 처음부터 모든 단계를 자세히 문서화할 필요는 없다.
- 위험이 낮은 업무는 범위를 작게 잡고 빠르게 검증한다.
- 데이터·권한·복구가 준비되지 않으면 자율 실행 범위를 높이지 않는다.
- 운영 중 새 제약이 발견되면 앞 단계로 돌아간다.
- 통과 기준을 충족하지 못한 단계가 있다면 구현 범위를 줄이거나 보류한다.

## 단계

1. [목표와 경계](01-outcomes-and-boundaries.md)
2. [현재 업무 파악](02-workflow-discovery.md)
3. [업무 흐름 재설계](03-process-redesign.md)
4. [데이터와 업무 맥락](04-data-and-context.md)
5. [실행 규칙과 통제](05-execution-contracts.md)
6. [배포와 운영](06-production-deployment.md)
7. [현업 적용과 역할 전환](07-adoption-and-change.md)
8. [표준화와 확장](08-standardization-and-scale.md)

## 실행 코드 랩·캡스톤 대응표

각 전환 단계의 설계·통제 기준은 저장소의 실행 가능한 [`labs/`](../labs/README.ko.md) (AX Desk `v0.1`→`v1.0`)와 [`capstone/`](../capstone/README.md) (AX DocOps Workbench)에서 코드와 테스트로 연습할 수 있다.

| 전환 단계 | 대응 코드 랩 (`labs/`) | 캡스톤·스킬 연계 |
|---|---|---|
| 1. [목표와 경계](01-outcomes-and-boundaries.md) · 2. [현재 업무 파악](02-workflow-discovery.md) | [`01-discovery`](../labs/01-discovery/README.md) (티켓 프로파일링, Rule Baseline, ROI) | — |
| 3. [업무 흐름 재설계](03-process-redesign.md) | [`02-process-redesign`](../labs/02-process-redesign/README.md) (상태 머신·승인 경계), [`03-reliable-automation`](../labs/03-reliable-automation/README.md) (멱등 정산·DLQ) | [`capstone/`](../capstone/README.md) (문서 변환 어댑터 경계) |
| 4. [데이터와 업무 맥락](04-data-and-context.md) | [`04-llm-engineering-eval`](../labs/04-llm-engineering-eval/README.md), [`05-local-llm-serving`](../labs/05-local-llm-serving/README.md), [`06-enterprise-rag`](../labs/06-enterprise-rag/README.md) | [`capstone/`](../capstone/README.md) (`is_latest` 최신본·Pre-Retrieval ACL) |
| 5. [실행 규칙과 통제](05-execution-contracts.md) | [`07-agents-and-mcp`](../labs/07-agents-and-mcp/README.md), [`08-hitl-workflows`](../labs/08-hitl-workflows/README.md), [`09-enterprise-security`](../labs/09-enterprise-security/README.md) | [`capstone/`](../capstone/README.md) (`legal`/`exec` 승인 큐·감사 로그) |
| 6. [배포와 운영](06-production-deployment.md) · 7. [현업 적용과 역할 전환](07-adoption-and-change.md) | [`10-llmops-operations`](../labs/10-llmops-operations/README.md) (OTel 트레이싱·카나리·자동 롤백·`IncidentMemo`) | [`capstone/`](../capstone/README.md) (로컬 기동·Replay/Live 전환) |
| 8. [표준화와 확장](08-standardization-and-scale.md) | [`labs/shared/eval_runner.py`](../labs/shared/eval_runner.py) (공통 평가 하네스) | [`skills/`](../skills/README.md) (`hwpx-kit`, `kr-public-api` 재사용) |

## 공통 완료 질문

- 누가 이 업무 결과를 사용하고 최종 책임지는가?
- 입력과 출력은 다른 사람이 확인할 수 있는가?
- AI에 허용하지 않는 행동과 담당자 승인 지점이 분명한가?
- 실패를 탐지하고 중단·복구할 수 있는가?
- 기존 업무보다 나아졌다는 근거가 있는가?
- 운영 책임을 다른 사람에게 넘길 수 있는가?
- 다음 업무에서 재사용할 부분과 버릴 부분을 구분했는가?
