# AX Desk Labs — 프로페셔널 AX 엔지니어링 2-Tier 코드 랩 (`v0.1` → `v1.0`)

[English](README.md) · [한국어](README.ko.md) · [로드맵 홈](../README.ko.md)

이 디렉터리는 [`/ax/`](../training/site/app/ax/page.tsx) 강의의 **Tier 2(Engineering Track)** 실습 코드베이스다.
단편적인 예제 스크립트 대신, 가상의 커머스 운영 플랫폼 **AX Desk** 하나를 `v0.1`에서 `v1.0`까지 10단계로 구축하면서 현업 AX 엔지니어링의 설계·평가·보안·운영 기준을 코드와 테스트로 검증한다.

## 2-Tier 학습 구조

모든 강의는 같은 문제와 아키텍처를 공유하되, 독자 역할에 따라 두 트랙으로 분기한다.

| 트랙 | 대상 | 학습 방식 | 완료 기준 |
| :--- | :--- | :--- | :--- |
| **Tier 1 · Practitioner** | 기획자, PM, 운영 담당자, 초급 개발자 | 웹(`/ax/`)의 도해·트레이드오프·브라우저 시뮬레이터·의사결정 워크시트 | 코드 설치 없이 자동화 경계, 평가 기준, 보안·롤백 의사결정 완료 |
| **Tier 2 · Engineering** | 백엔드·풀스택·데이터·AI 엔지니어 | 이 디렉터리(`labs/XX-...`)의 `starter/` 구현 → `pytest` 및 Eval Gate 통과 | 기능·장애·보안 테스트와 정량 Eval 게이트를 코드로 통과 |

## AX Desk 진화 로드맵 (`v0.1` → `v1.0`)

| 강 | 버전 | 디렉터리 | 테스트 | 핵심 엔지니어링 산출물 |
| :--- | :--- | :--- | :--- | :--- |
| 01 | `v0.1` | [`01-discovery/`](./01-discovery/) | 8 tests | 60건 티켓 프로파일링, Rule Baseline, ROI/손익분기점, Execution Contract 검증 |
| 02 | `v0.2` | [`02-process-redesign/`](./02-process-redesign/) | 8 tests | 명시적 티켓 상태 머신(불법 전이 차단·승인 경계), AS-IS/TO-BE 병목 분석기 |
| 03 | `v0.3` | [`03-reliable-automation/`](./03-reliable-automation/) | 8 tests | SQLite 멱등 정산 파이프라인, 마감 지연 보류, 충돌 중복 DLQ 격리, 원본 대조 |
| 04 | `v0.4` | [`04-llm-engineering-eval/`](./04-llm-engineering-eval/) | 8 tests | 구조화 출력, 원문 근거 검증, 3-Mode Provider, Golden/Holdout Release Gate |
| 05 | `v0.5` | [`05-local-llm-serving/`](./05-local-llm-serving/) | 8 tests | VRAM·KV Cache 용량 산정, 동시성 TTFT/TPOT SLA 추정, Build-vs-Buy TCO |
| 06 | `v0.6` | [`06-enterprise-rag/`](./06-enterprise-rag/) | 8 tests | 18건 사내 규정 Hybrid Search(BM25+Vector+RRF), Pre-Retrieval ACL·시행일 필터, Abstention |
| 07 | `v0.7` | [`07-agents-and-mcp/`](./07-agents-and-mcp/) | 8 tests | JSON-RPC 2.0 읽기 전용 MCP 서버, Tool Guard(Allowlist·루프·스텝/비용 예산), 핸드오프 |
| 08 | `v0.8` | [`08-hitl-workflows/`](./08-hitl-workflows/) | 8 tests | SQLite Durable HITL 엔진, 멱등 키(`K1→B-71`) 복구, 승인 큐·낙관적 버전·보상 트랜잭션 |
| 09 | `v0.9` | [`09-enterprise-security/`](./09-enterprise-security/) | 8 tests | AI Gateway: 한국어 PII 5종 마스킹, 프롬프트 인젝션 차단, 이중 송출 경계, RBAC 캐시 격리, 감사 로그 |
| 10 | `v1.0` | [`10-llmops-operations/`](./10-llmops-operations/) | 8 tests | OTel 호환 트레이싱, 분모 명시 SLI/SLO, 카나리 비교, Circuit Breaker·자동 롤백·장애 메모 |

## 빠른 시작 (외부 패키지·API 키 없이 1분 안에 실행)

모든 랩은 Python 3.11+ 표준 라이브러리와 `pytest`만으로 동작한다. LLM 호출이 필요한 랩은 기본 `mock` 모드를 제공하므로 API 키나 GPU 없이도 전체 80개 테스트를 즉시 실행할 수 있다.

```bash
cd labs

# 1) 전체 10개 랩 레퍼런스 구현(solution) 일괄 검증 (80 tests)
pytest

# 2) 특정 랩을 직접 구현할 때 (starter 모드: TODO를 채워 테스트를 하나씩 통과)
AX_LAB_TARGET=starter pytest 04-llm-engineering-eval/tests

# 3) 로컬 Ollama 또는 상용 API로 Lab 04 Eval 실행
AX_PROVIDER=ollama AX_MODEL=qwen2.5:7b python3 04-llm-engineering-eval/solution/run_eval.py
```

라이선스: [MIT License](../LICENSE)
