# AX Desk Labs — 프로페셔널 AX 엔지니어링 2-Tier 코드 랩 (`v0.1` → `v1.0`)

[English](README.md) · [한국어](README.ko.md) · [로드맵 홈](../README.ko.md)

이 디렉터리는 [`/ax/`](../training/site/app/ax/page.tsx) 강의의 **Tier 2(Engineering Track)** 실습 코드베이스다.
10개 랩은 가상의 커머스 운영 도메인 **AX Desk**와 `v0.1`→`v1.0` 단계별 설계를 공유하되, 서로 강하게 결합된 단일 애플리케이션이 아니라 **외부 런타임 의존성 없이 독립 실행·테스트할 수 있는 Python 모듈**로 구성했다.

- **실제 LLM 프로바이더 지원 범위**: Lab 04(`04-llm-engineering-eval/`)가 [`shared/providers.py`](./shared/providers.py)를 통해 기본 `mock` 외에도 `ollama`, `openai`, `anthropic`, `gemini` API 호출(표준 라이브러리 `urllib.request`)을 지원한다. 나머지 랩은 API 키나 GPU 없이 오프라인으로 결정론적 실행이 가능하다.
- **Anthropic 기본 모델**: `AX_MODEL`을 지정하지 않으면 `claude-sonnet-5-6`을 호출한다(2026-12-22 공식 문서 확인). 이 모델은 `temperature`와 강제 `tool_choice`를 받지 않으므로 도구 호출이 없는 응답이 올 수 있다. Lab 04는 그 응답의 텍스트도 같은 스키마로 검증하고, 통과하지 못하면 `검토`로 보낸다. 자동 테스트는 모의 응답만 사용하며 실제 API를 호출하지 않는다.
- **MCP 하네스 범위**: Lab 07(`07-agents-and-mcp/`)은 네트워크·stdio 데몬이 아니라 프로세스 내부에서 동작하는 학습용 JSON-RPC 2.0 서버와 Tool Guard 검증 하네스다. MCP 명세의 `tools/list`, `tools/call`과 `content`, `structuredContent` 응답 모양만 흉내 내고, 요청 `_meta` 검사, 응답 `resultType`, `server/discover`는 없다. [명세와 다른 점](./07-agents-and-mcp/README.md)을 랩 README에 적었다.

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
| 02 | `v0.2` | [`02-process-redesign/`](./02-process-redesign/) | 24 tests | 명시적 티켓 상태 머신(불법 전이, 저위험이 아닌 건의 자동 안내, 승인자 목록 밖 승인 차단), AS-IS/TO-BE 병목 분석기(승인자 작업 시간 포함) |
| 03 | `v0.3` | [`03-reliable-automation/`](./03-reliable-automation/) | 9 tests | SQLite 원자적(`BEGIN IMMEDIATE`) 멱등 정산 파이프라인, 마감 지연 보류, 충돌 중복 DLQ 격리, 원본 대조 |
| 04 | `v0.4` | [`04-llm-engineering-eval/`](./04-llm-engineering-eval/) | 9 tests | 구조화 출력, 원문 근거 검증, 실시간·오프라인 프로바이더(`mock`/`ollama`/`openai`/`anthropic`/`gemini`), Golden/Holdout Release Gate |
| 05 | `v0.5` | [`05-local-llm-serving/`](./05-local-llm-serving/) | 9 tests | VRAM·KV Cache 용량 산정, 동시성 TTFT/TPOT SLA 추정, Build-vs-Buy TCO |
| 06 | `v0.6` | [`06-enterprise-rag/`](./06-enterprise-rag/) | 10 tests | 18건 사내 규정 Hybrid Search(BM25+희소 TF-IDF 코사인+RRF), Pre-Retrieval ACL·시행일 필터, 충돌 감지 보류 |
| 07 | `v0.7` | [`07-agents-and-mcp/`](./07-agents-and-mcp/) | 9 tests | MCP를 흉내 낸 프로세스 내 JSON-RPC 2.0 읽기 전용 하네스(학습용), Tool Guard(Allowlist·루프·스텝/비용 예산), 핸드오프 |
| 08 | `v0.8` | [`08-hitl-workflows/`](./08-hitl-workflows/) | 11 tests | SQLite Durable HITL 엔진, 멱등 키(`K1→B-71`)·장애 복구(`IN_PROGRESS` 정합성 회복), 승인 큐·낙관적 버전·보상 트랜잭션 |
| 09 | `v0.9` | [`09-enterprise-security/`](./09-enterprise-security/) | 14 tests | AI Gateway: 한국어 PII 5종(외국인등록번호 포함) 마스킹, 프롬프트 인젝션 차단, URL 파싱 기반 이중 송출 경계, RBAC 캐시 격리, 감사 로그 |
| 10 | `v1.0` | [`10-llmops-operations/`](./10-llmops-operations/) | 13 tests | OTLP/JSON 트레이싱(`resourceSpans`), 분모 명시 SLI/SLO, 카나리 비교, Circuit Breaker·자동 롤백·장애 메모 |

## 빠른 시작 (외부 패키지·API 키 없이 1분 안에 실행)

모든 랩은 Python 3.11+ 표준 라이브러리와 `pytest`만으로 동작한다. Lab 04는 기본 `mock` 모드를 제공하며(`shared/providers.py`로 `ollama`/`openai`/`anthropic`/`gemini` 선택 가능), API 키나 GPU 없이도 전체 116개 테스트를 즉시 실행할 수 있다.

```bash
cd labs

# 1) 전체 10개 랩 레퍼런스 구현(solution) 일괄 검증 (116 tests)
pytest

# 2) 특정 랩을 직접 구현할 때 (starter 모드: TODO를 채워 테스트를 하나씩 통과)
AX_LAB_TARGET=starter pytest 04-llm-engineering-eval/tests

# 3) 로컬 Ollama 또는 상용 API(openai/anthropic/gemini)로 Lab 04 Eval 실행
AX_PROVIDER=ollama AX_MODEL=qwen3:4b-instruct-2507-q4_K_M python3 04-llm-engineering-eval/solution/run_eval.py
```

위 명령은 macOS·Linux 셸과 Windows Git Bash 기준이다. Windows에서는 `python3`를 `python`으로 바꾼다. PowerShell에는 명령 앞에 `이름=값`을 붙이는 문법이 없으므로 환경 변수를 먼저 정하고, 끝나면 지운다. 지우지 않으면 같은 창의 다음 `pytest`도 starter를 대상으로 실행된다. 모든 랩의 `AX_LAB_TARGET=starter` 명령에 똑같이 적용한다(2026-12-22 공식 문서 확인, Windows 실행은 미검증).

```powershell
$env:AX_LAB_TARGET = "starter"
pytest 04-llm-engineering-eval/tests
Remove-Item Env:AX_LAB_TARGET
```

상용 API 결과가 전부 폴백이면 표 아래 `폴백 이유`를 먼저 확인한다. macOS에 python.org Python을 설치한 뒤 `CERTIFICATE_VERIFY_FAILED`가 나오면 `/Applications/Python 3.x/Install Certificates.command`를 한 번 실행하거나, 실행 명령 앞에 `SSL_CERT_FILE=/etc/ssl/cert.pem`을 붙인다.

라이선스: [MIT License](../LICENSE)
