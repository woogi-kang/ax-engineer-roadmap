# AX DocOps Workbench (`capstone/`)

[한국형 AX 실무 스킬 팩 (`skills/`)](../skills/README.md)과 [`labs/`](../labs/README.ko.md)의 핵심 원리를 하나의 실행 가능한 **준(準)서비스**로 묶은 Phase 1 캡스톤 레퍼런스 앱입니다.

## 무엇을 시연하나

1. **한국형 문서 파이프라인 (`hwpx-kit` + 변환 어댑터)**
   - `.hwpx`(KS X 6101 OWPML) 문서를 순수 Python으로 파싱해 문단·표·조항(`제N조`) 구조로 인덱싱합니다.
   - 구형 `.hwp`, 스캔 PDF, 도면 파일은 `DocumentConverterRegistry` 어댑터 경계로 분리해 OCR/VLM 플러그인을 교체할 수 있게 설계했습니다.
2. **최신본 관리 & Pre-Retrieval 열람 권한(ACL)**
   - 같은 `doc_family_id`의 개정본이 올라오면 이전 버전을 자동으로 `is_latest = 0` 처리해 검색 후보에서 제외합니다.
   - 검색 점수 계산 전에 사용자 역할(`staff` / `legal` / `exec`)에 맞지 않는 조항과 PMS 레코드를 차단합니다.
3. **사내 PMS/ERP + 공공 Open API 교차 검토**
   - 사내 문서 + SQLite Mock PMS/ERP + `skills/kr-public-api`(`kr_g2b` 나라장터, `kr_nts_biz` 국세청, `kr_law` 법제처, `kr_bizinfo` 기업마당 지원사업)를 결합해 출처(Citation)와 함께 리스크와 연계 가능 지원사업을 제시합니다.
4. **HWPX 검토 보고서 자동 생성 & HITL 승인**
   - 검토 결과를 사내 양식 `.hwpx` 템플릿에 채워 실제 한글/리브레오피스에서 열리는 `.hwpx` 파일로 내려줍니다.
   - `legal`/`exec` 역할이 승인·반려하면 문서 상태 표기가 갱신된 새 `.hwpx`가 생성되고 감사 로그(`audit_logs`)에 기록됩니다.

## 빠른 실행 (API 키 없이 1분 안에 기동)

```bash
cd capstone
uvicorn app.main:app --reload --port 8000
```

브라우저에서 아래 주소를 열면 바로 체험할 수 있습니다.
- 웹 UI: `http://127.0.0.1:8000`
- Swagger API 문서: `http://127.0.0.1:8000/docs`

공공데이터포털 서비스 키가 있다면 환경 변수에 넣어 Live 모드로 전환할 수 있습니다.

```bash
export DATA_GO_KR_SERVICE_KEY="발급받은_서비스키"
```

## 테스트 실행

```bash
pytest skills/tests capstone/tests
```
