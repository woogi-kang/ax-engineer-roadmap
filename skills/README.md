# 한국형 AX 실무 스킬 & 커넥터 팩 (`skills/`)

이 디렉터리는 한국 기업·공공 AX 실무에서 반복적으로 등장하는 **한글(HWPX) 문서 처리**와 **공공 Open API 연동**을 재사용 가능한 Python 패키지(`ax-kr-skills`)와 에이전트 스킬(`SKILL.md`) 형태로 모아 둔 팩입니다.

## 구성

| 디렉터리 | 역할 | 핵심 기능 |
| :--- | :--- | :--- |
| [`hwpx-kit/`](./hwpx-kit/SKILL.md) | HWPX 문서 파싱·생성 스킬 | KS X 6101 / OWPML(`.hwpx`) 구조 준수 문서 생성, 문서 순서 기반 문단·표·조항 구조 추출, AI 판독용 Markdown 변환, 분할 `<hp:run>` 대응 `.hwpx` 템플릿 치환 |
| [`kr-public-api/`](./kr-public-api/SKILL.md) | 한국 공공 Open API 커넥터 팩 | 공통 커넥터 규격 + 레지스트리, 나라장터(`kr_g2b`)·국세청(`kr_nts_biz`)·법제처(`kr_law`)·기업마당(`kr_bizinfo`) 커넥터 (Replay/Live 이중 모드) |

> 참고: `hwpx-kit` 출력물은 KS X 6101 / OWPML 구조 준수를 목표로 하며, LibreOffice는 `.hwpx`를 기본 지원하지 않습니다.

## 설치 및 실행

별도 설치 없이 스크립트로 직접 실행하거나, 표준 Python 패키지(`skills/pyproject.toml`)로 설치해 import·CLI(`ax-hwpx`, `ax-kr-api`)로 사용할 수 있습니다.

```bash
pip install -e ./skills
ax-kr-api list
```

## 설계 원칙

1. **공식 Open API 및 이용약관 경계 준수**: 로그인 우회나 무단 스크래핑 대신 공공데이터포털·기관 공식 Open API 규격만 지원합니다.
2. **Replay/Mock 기본 내장 + Live 전환**: API 키 없이도 클론 직후 전체 파이프라인과 테스트를 실행할 수 있으며, 환경 변수에 발급받은 서비스 키를 설정하면 실제 API 호출(Live 모드)로 전환됩니다.
3. **에이전트와 백엔드 공용 구조**: 각 모듈은 코딩 에이전트(Claude Code, Codex 등)가 `SKILL.md`를 보고 CLI로 실행할 수도 있고, [`capstone/`](../capstone/README.md) 같은 서비스 백엔드가 Python 라이브러리로 직접 import해 사용할 수도 있습니다.

## 새 공공 API 커넥터 추가 방법

1. `skills/kr-public-api/connectors/` 아래에 `BasePublicAPIConnector`를 상속하는 모듈을 추가합니다(예: `kr_dart.py`, `kr_kipris.py`).
2. `replay_search()`(실제 응답 스키마 기반 샘플 데이터)와 `live_search()`(공식 Open API 호출)를 구현합니다.
3. `skills/kr-public-api/connectors/registry.py`에 커넥터를 등록하고 `skills/tests/`에 테스트를 추가합니다.

## 테스트 실행

```bash
pytest skills/tests
```
