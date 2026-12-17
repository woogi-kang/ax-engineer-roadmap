---
name: kr-public-api
description: 한국 공공 Open API(나라장터 입찰공고, 국세청 사업자등록 상태조회 등)를 공통 규격과 Replay/Live 이중 모드로 조회하고 출처 메타데이터를 반환하는 확장형 커넥터 팩.
---

# kr-public-api

한국 기업 AX 워크플로우에서 자주 연동하는 공공 Open API를 **단일 인터페이스 + 플러그인 레지스트리**로 묶어 둔 스킬입니다.

## 현재 포함된 커넥터 (4종)

| 커넥터 ID | 대상 API | 환경 변수 (Live 모드) | 용도 |
| :--- | :--- | :--- | :--- |
| `kr_g2b` | 조달청 나라장터(G2B) 입찰공고 정보 | `DATA_GO_KR_SERVICE_KEY` | 입찰공고·발주기관·배정예산·마감일 조회 (키워드 입력 시 `getBidPblancListInfoServcPPSSrch` 사용) |
| `kr_nts_biz` | 국세청 사업자등록정보 상태조회 | `DATA_GO_KR_SERVICE_KEY` | 협력사·발주처 사업자번호 계속/휴업/폐업 및 과세유형 검증 |
| `kr_law` | 법제처 국가법령정보 | `LAW_GO_KR_OC` | `lawSearch.do`로 법령 목록 메타데이터 조회 (`lawService.do`는 조문 원문 조회용 엔드포인트) |
| `kr_bizinfo` | 중소벤처기업부 기업마당 지원사업 | `BIZINFO_API_KEY` | AX 바우처·AI 실증·클라우드 도입 등 정부 지원사업 공고 조회 |

> **추가 확장 예시**: `kr_dart`(금융감독원 전자공시), `kr_kipris`(특허정보) 등을 `connectors/`에 동일 규격으로 추가할 수 있습니다.

## 동작 모드

- **`replay` (기본값)**: API 키 없이도 공식 Open API 응답 스키마에 맞춘 오프라인 샘플 데이터로 실행됩니다. 검색어와 일치하는 레코드가 없으면 빈 목록(`[]`)을 반환합니다.
- **`live`**: 각 커넥터의 환경 변수(`DATA_GO_KR_SERVICE_KEY`, `LAW_GO_KR_OC`, `BIZINFO_API_KEY`)가 설정되어 있고 `mode="live"` 또는 `mode="auto"`일 때 공식 Open API 엔드포인트를 호출합니다.
  - 공공데이터포털(`DATA_GO_KR_SERVICE_KEY`)은 Encoding 키와 Decoding 키를 모두 지원하며, 이미 퍼센트 인코딩된 키가 이중 인코딩(`%252B` 등)되지 않도록 1회 정규화해 요청합니다.
  - HTTP 오류, 네트워크 실패, XML 오류 응답(`OpenAPI_ServiceResponse` 등) 발생 시 진단 메시지가 포함된 `RuntimeError`를 발생시킵니다.

## CLI 사용법

```bash
# 등록된 커넥터 목록 확인
python3 skills/kr-public-api/connectors/registry.py list

# 나라장터 공고 검색 (Replay 모드)
python3 skills/kr-public-api/connectors/registry.py query kr_g2b --query "AI 문서"

# 국세청 사업자등록 상태 조회 (Replay 모드)
python3 skills/kr-public-api/connectors/registry.py query kr_nts_biz --query "211-88-12345"
```

## 준수 원칙 및 데이터 경계

- 모든 커넥터는 **공공데이터포털·정부 기관 공식 Open API**만 호출합니다.
- 로그인 우회, CAPTCHA 우회, 비공식 스크래핑은 포함하지 않습니다.
- 모든 응답은 `mode` (`replay` 또는 `live`)와 `citation` 필드를 함께 반환해 근거 추적과 데이터 신뢰 경계를 구분합니다.
- `kr_law`의 Live `lawSearch.do` 응답은 법령 목록 메타데이터를 반환하며, 조문 원문은 별도 `lawService.do` 엔드포인트(`KrLawConnector.build_article_url`)를 통해 조회합니다.
