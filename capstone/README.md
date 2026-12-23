# AX DocOps Workbench (`capstone/`)

[한국형 AX 실무 스킬 팩 (`skills/`)](../skills/README.md)과 [`labs/`](../labs/README.ko.md)의 핵심 원리를 하나의 실행 가능한 **준(準)서비스**로 묶은 Phase 1 캡스톤 레퍼런스 앱입니다.

## 무엇을 시연하나

1. **한국형 문서 파이프라인 (`hwpx-kit` + 변환 어댑터)**
   - `.hwpx`(KS X 6101 OWPML) 문서를 순수 Python으로 파싱해 문서 순서대로 문단·표·조항(`제N조`) 구조로 인덱싱합니다.
   - 구형 `.hwp`, 스캔 PDF, 도면 파일은 `DocumentConverterRegistry` 어댑터 경계로 분리해 외부 OCR/VLM 또는 HWP→HWPX 변환 플러그인을 교체할 수 있게 설계했습니다.
2. **최신본 관리 · Pre-Retrieval 열람 권한(ACL) · 하이브리드 검색**
   - 같은 `doc_family_id`의 개정본이 올라오면 이전 버전을 자동으로 `is_latest = 0` 처리해 검색 후보에서 제외합니다.
   - 검색 점수 계산 전에 사용자 역할(`staff` / `legal` / `exec` / `admin`)에 맞지 않는 조항과 PMS 레코드를 차단합니다.
   - 허용된 최신 조항만 대상으로 Python 표준 라이브러리 기반 **BM25(`k1=1.5, b=0.75`) + 문자·토큰 TF-IDF 코사인 하이브리드 점수**(제목·조항명 가중치 포함)를 계산하며, 질의가 비어 있지 않을 때는 점수 `0`인 무관한 조항을 반환하지 않습니다.
3. **사내 PMS/ERP + 공공 Open API 교차 검토 (범용 다중 조항 규칙 + 확장 경계)**
   - Phase 1 레퍼런스 구현은 재현성과 오프라인 검증을 위해 업로드된 모든 정책 문서(`POLICY-*` 또는 제목에 `기준`/`정책`/`규정`/`지침`/`policy` 포함)와 시방서·계약서·제안서(`SPEC-*`/`CONTRACT-*` 또는 제목에 `시방서`/`계약`/`제안`/`spec`/`contract` 포함)를 자동 대조합니다.
   - **4개 구조화 조항 규칙**(지체상금률 상한, 하자보수·보증 기간 하한/상한, 선급금 상한, 개인정보 외부 전송·재위탁·접근권한 통제)과 ACL 경계 안내, SQLite Mock PMS/ERP, `skills/kr-public-api`(`kr_g2b` 나라장터, `kr_nts_biz` 국세청, `kr_law` 법제처, `kr_bizinfo` 기업마당)를 결합한 결정론적(deterministic) 교차 검토를 수행합니다.
   - 운영 환경으로 확장할 때는 검색·검토 모듈 경계에 외부 검색 인덱스, LLM 검토 어댑터, 실제 PMS/ERP 커넥터를 연결할 수 있습니다.
4. **HWPX 검토 보고서 자동 생성 & HITL 승인**
   - 검토 결과를 사내 양식 `.hwpx` 템플릿에 채워 KS X 6101 / OWPML 구조(`mimetype`, `version.xml`, 상대 경로 `Contents/content.hpf`, `<hh:refList>`, `<hp:secPr>`)를 목표로 하는 `.hwpx` 파일로 내려줍니다. (LibreOffice는 `.hwpx`를 기본 네이티브 지원하지 않으므로 한컴오피스 또는 OWPML 호환 도구에서 확인합니다.)
   - `legal`/`exec`/`admin` 역할이 승인·반려하면 문서 상태 표기가 갱신된 새 `.hwpx`가 생성되고 감사 로그(`audit_logs`)에 기록됩니다.
   - 보고서 상태는 `DRAFT`에서 `APPROVED`나 `REJECTED`로 한 번만 바뀝니다. 이미 결정한 보고서를 다시 승인·반려하면 HTTP `400`으로 거절하고, 상태·승인자·파일·감사 로그는 처음 결정 그대로 둡니다. 두 사람이 동시에 결정해도 먼저 저장된 하나만 남습니다. 반려한 건을 다시 검토하려면 보고서 초안을 새로 만듭니다.

## 보안·권한 경계 (로컬 데모 RBAC)

- 이 앱은 `X-AX-Role` HTTP 헤더 또는 `role` 쿼리/바디 파라미터를 이용해 **로컬 데모 RBAC 경계**를 강제합니다.
  - `GET /api/reports`: `staff`는 자신이 작성한 역할 범위 보고서만 조회하며, `legal`/`exec`/`admin` 작성 보고서는 차단됩니다.
  - `GET /api/reports/{id}/download`: 역할 미지정 또는 권한 불일치(`staff`가 `legal`/`exec` 보고서 다운로드 시도) 시 HTTP `403`을 반환합니다.
  - `GET /api/audit-logs`: `legal`/`exec`/`admin` 역할만 조회할 수 있으며, `staff` 또는 역할 미지정 시 HTTP `403`을 반환합니다.
- **중요**: 클라이언트 헤더/파라미터 기반 역할 전환은 학습·데모 목적이며 운영 인증(SSO/OIDC/JWT)을 대체하지 않습니다. 실제 사내 배포 시 IdP/SSO 미들웨어에서 검증된 클레임으로 역할을 주입해야 합니다.
- 업로드 시 `doc_family_id`, `version`, `filename`의 경로 이탈(`..`, 경로 구분자, 널 바이트)을 검증해 차단하며, 디스크 저장 파일명은 사용자 입력을 사용하지 않고 서버가 생성한 UUID와 허용 목록 확장자(미등록 확장자는 `.bin`)로만 결정합니다. 보고서 다운로드 경로 역시 DB의 `hwpx_path` 문자열을 신뢰하지 않고 정수 `report_id`와 검증된 상태 값(`DRAFT`/`APPROVED`/`REJECTED`)만으로 조합합니다. 업로드 파일 크기는 디코딩 기준 10 MiB(초과 시 HTTP `413`), HWPX ZIP 압축 해제는 항목당 20 MiB / 전체 50 MiB 상한을 적용합니다.

## 빠른 실행

### 1) 저장소 내에서 바로 기동 (API 키 불필요)

```bash
cd capstone
uvicorn app.main:app --reload --port 8000
```

### 2) 패키지 설치 후 CLI(`ax-docops`)로 단독 실행

```bash
pip install ./skills ./capstone
ax-docops --host 127.0.0.1 --port 8000
```

### 3) Docker로 실행

저장소 루트에서 [`capstone/Dockerfile`](./Dockerfile)과 [`capstone/.env.example`](./.env.example)을 사용해 빌드·기동합니다.

```bash
docker build -f capstone/Dockerfile -t ax-docops-workbench .
docker run --rm -p 8000:8000 --env-file capstone/.env.example ax-docops-workbench
```

브라우저에서 아래 주소를 열면 바로 체험할 수 있습니다.
- 웹 UI: `http://127.0.0.1:8000`
- Swagger API 문서: `http://127.0.0.1:8000/docs`

공공 Open API Live 모드 전환용 환경 변수는 [`capstone/.env.example`](./.env.example)을 참고하세요(`DATA_GO_KR_SERVICE_KEY`, `LAW_GO_KR_OC`, `BIZINFO_API_KEY`).

## 테스트 실행

```bash
pytest skills/tests capstone/tests
```
