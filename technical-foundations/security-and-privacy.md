# 보안과 개인정보

## 왜 필요한가

LLM 시스템에서는 같은 자연어가 명령으로도, 데이터로도 쓰인다. 신뢰할 수 없는 문서나 메시지가 도구 호출을 유도할 수 있고, 넓은 권한과 과도한 데이터 보관은 작은 오류라도 큰 업무 사고로 바꾼다. 보안·개인정보 보호 기준은 배포 직전에만 검토할 항목이 아니다. 목적을 정할 때부터 운영을 종료할 때까지 함께 설계해야 한다.

## 알아야 할 것

- 데이터 분류, 처리 목적, 최소 수집, 보유·삭제
- 인증, 인가, 최소 권한, 서비스 계정
- 직접·간접 프롬프트 공격
- 민감정보 노출과 안전하지 않은 출력 처리
- 과도한 기능·권한·자율성
- 공급망과 외부 모델·도구
- 샌드박스, 허용 목록, 속도·비용 제한
- 위협 모델, 보안 시험, 사고 대응
- 정보주체 권리, 투명성, 내부 거버넌스

## 선택할 조건

### 데이터를 보낼 수 있는가

업무상 편리함보다 처리 목적, 데이터 종류, 적법 근거, 계약, 저장 위치, 보유·학습 조건, 삭제 방법을 먼저 확인한다. 익명화·가명화로 충분한지, 원본 조회 대신 최소 필드만 보낼 수 있는지 검토한다.

법령은 시행일뿐 아니라 적용 주체, 제품·서비스의 용도, 해당 조항과 예외를 확인한다. 인공지능기본법 시행령 제23조는 고지·표시 방법을 정한다. 제4항은 인공지능사업자의 내부 업무 용도로만 사용하는 경우 등에서 제1~3항의 전부 또는 일부를 적용하지 않을 수 있도록 한다. 이 예외를 개인정보 처리나 다른 법령 의무의 면제로 해석하지 않는다. 현행 법령의 타법개정일만으로 새 의무가 생겼다고 판단하지 않는다. [국가법령정보센터 제23조](https://www.law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=198075) (현행 시행일 2026-08-20, 확인일 2026-10-26).

### 어떤 권한을 줄까

기능을 기준으로 읽기·제안·승인 요청·쓰기·삭제를 분리한다. 모델이 사용할 수 있는 도구 수와 인자 범위를 제한한다. 사용자 권한을 그대로 위임하지 않는다.

### 신원·만료·회수

사람, 에이전트, 서비스 계정을 구분하고 각 자격증명의 소유자와 업무 범위를 적는다. 만료·교체·회수 뒤 실제 호출이 차단되는지 시험한다. 하위 에이전트에 넘기는 권한은 위임자가 받은 범위 안으로 제한한다.

구현 선택지는 공급자마다 다르다. OpenAI는 X.509 workload identity federation을 2026-08-29에 정식 제공했고 프로젝트 API key의 만료와 생성 통제도 추가했다. 키 생성 제한이 기존 키를 자동으로 회수하지는 않는다. [WIF 안내](https://developers.openai.com/api/docs/guides/workload-identity-federation/x509), [키 운영 안내](https://developers.openai.com/api/docs/guides/production-best-practices#api-keys), [발표 기록](https://developers.openai.com/api/docs/changelog) (키 만료 추가일 2026-09-10, 생성 통제 추가일 2026-09-15, 확인일 2026-10-26). 공급자 기능을 모든 환경에서 지원되는 표준으로 가정하지 않는다.

### 정책 서버가 응답하지 않을 때

정책 판단의 시간 초과·오류·연결 실패 때 차단할 작업과 계속 허용할 작업을 미리 정한다. 정책 서버가 답하지 않으면 위험한 쓰기는 실행하지 않는다. 경보 담당자, 수동 처리, 복구 뒤 누락·중복 확인을 함께 정한다.

Claude Enterprise inference hooks는 실행 전 정책 판정을 적용하는 공급자 사례다. 정책 서버 장애 시 차단 또는 허용 설정이 있으므로 실제 적용 범위와 장애 동작을 시험해야 한다. [공식 안내](https://platform.claude.com/docs/en/manage-claude/inference-hooks), [발표 기록](https://platform.claude.com/docs/en/release-notes/overview) (beta 종료일 2026-10-20, 확인일 2026-10-26).

### 화면 조작의 접근과 실행 경계

사이트 접근이나 로그인 허용을 발송·수정 승인으로 보지 않는다. 시스템 소유자가 허용한 테스트 환경·계정·업무 범위를 기록하고 실제 변경은 승인한 대상·입력·버전 안에서만 수행한다. 화면이 바뀌거나 다른 조직·대상으로 이동하면 다음 변경을 멈추고 범위를 다시 확인한다.

화면의 문서, 메시지, 팝업에 있는 지시는 업무 데이터로 취급한다. 다른 곳으로 전송하거나 권한을 바꾸라는 문구가 있어도 사용자의 승인으로 해석하지 않는다. CAPTCHA, 2FA, 서명이나 법적으로 사람의 직접 처리가 필요한 단계는 담당자에게 넘긴다. 사람의 처리가 끝나면 최신 대상과 승인 범위를 다시 확인한 뒤 재개한다.

화면 캡처와 실행 기록은 필요한 부분만 남기고 개인정보를 마스킹한다. 비밀번호·토큰·세션 쿠키·인증 코드는 근거 자료에 저장하지 않는다. 로그인 화면이나 민감한 팝업도 기록 범위에서 제외한다. 결과를 확인할 정보가 부족하면 반복 클릭으로 보완하지 않고 보류·인계한다. 구체적인 시험과 증거 항목은 [화면 연동 실습 점검표](../toolkit/ui-integration-checklist.md)를 따른다.

### 프롬프트 공격을 어떻게 볼까

모델에게 “외부 지시를 무시하라”고 쓰는 것만으로 막지 않는다. 신뢰 경계를 표시하고, 외부 콘텐츠를 명령과 분리하며, 도구 인자를 검증한다. 고위험 실행은 코드나 정책으로 정한 규칙과 담당자 승인을 거친다.

프롬프트 인젝션 방어는 단일 필터가 아니라 세 겹의 아키텍처로 설계한다.
- **Plan-then-Execute 분리**: 비신뢰 문서·메일을 읽기 전에 실행 가능한 도구 계획을 먼저 고정해, 문서 내부의 숨겨진 지시가 새로운 쓰기 도구를 추가하지 못하게 한다.
- **Spotlighting(데이터-명령 격리)**: 외부 문서·웹·도구 응답을 명시적 경계 태그나 인코딩으로 감싸 모델이 이를 실행 지시가 아닌 인용 데이터로 구분하게 한다.
- **결정론적 정책 가드(Deterministic Policy Guard)**: 허용 도구 목록, 인자 스키마, 외부 송출 허용 목록, 승인 상태 확인을 LLM 컨텍스트 바깥의 코드·게이트웨이에서 강제한다.

### OWASP Agentic Top 10 (2026)과 최소 행위성(Least Agency)

에이전트가 도구·메모리·다단계 자율성을 가지면 기존 OWASP LLM Top 10을 넘어서는 위험이 생긴다. **최소 행위성(Least Agency)** 원칙에 따라 각 단계가 수행하는 데 꼭 필요한 최소 권한·도구·토큰 수명만 부여하고, `OWASP Top 10 for Agentic Applications (2026)`의 `ASI01`~`ASI10`을 통제 항목과 연결한다.

| 코드 | 위험 항목 | AX 엔지니어링 대응 통제 |
|---|---|---|
| `ASI01` | Agent Goal Hijack | Plan-then-Execute 분리, 외부 데이터 Spotlighting, 목표 변경 탐지 |
| `ASI02` | Tool Misuse and Exploitation | 읽기/쓰기 도구 분리, `additionalProperties: false` 인자 검증, Tool Guard |
| `ASI03` | Identity and Privilege Abuse | 사용자·에이전트·서비스 계정 분리, 단기 토큰, 단조 축소 위임 |
| `ASI04` | Agentic Supply Chain Vulnerabilities | MCP `tools/list`의 도구 정의(이름·설명·입출력 스키마 등) 해시 고정과 변경 시 재승인([Rug-Pull 대응 절차](./tools-and-mcp.md#mcp-공격-표면과-도구-가드-미들웨어)), Skill·패키지 설치 전 코드·라이선스 검수 |
| `ASI05` | Unexpected Code Execution (RCE) | 코드 실행 격리(gVisor·Firecracker), 읽기 전용 루트 FS, 셸 직접 호출 금지 |
| `ASI06` | Memory and Context Poisoning | 업무 원본과 장기 메모리 분리, 출처·버전 태깅, 정정·삭제 전파 검증 |
| `ASI07` | Insecure Inter-Agent Communication | 에이전트 간 서명된 핸드오프 봉투, 발신자 인증 및 스키마 검증 |
| `ASI08` | Cascading Failures | 홉당 예산·깊이 제한, 단계별 근거 검증, 서킷브레이커·자동 롤백 |
| `ASI09` | Human-Agent Trust Exploitation | 승인 화면에 변경 전후·원문 출처·영향 범위를 명시해 맹목적 승인 차단 |
| `ASI10` | Rogue Agents | 독립 감사 로그, 외부 결과 대사, 즉시 중단(kill switch)·자격증명 회수 훈련 |

### 신뢰 경계·AI 게이트웨이와 샌드박스 격리 계층

```mermaid
flowchart LR
    U["사용자·외부 문서<br/>(비신뢰 영역)"] --> GW["AI 게이트웨이 (신뢰 경계)<br/>• 한국어 PII 5종 마스킹<br/>• 프롬프트 인젝션 탐지<br/>• 추론·텔레메트리 이중 송출 차단<br/>• RBAC 캐시 격리"]
    GW -->|"차단·보류"| AUD["감사 로그 (audit_logs)"]
    GW -->|"통과"| RT["모델·에이전트 런타임<br/>(샌드박스 격리)"]
    RT --> PG["정책 가드 · HITL 승인 큐"]
    PG -->|"승인 완료"| SYS["사내 ERP·PMS·HWPX<br/>(원본 시스템)"]
    SYS --> AUD
```

에이전트가 동적 코드 실행이나 외부 문서 파싱을 수행할 때는 위험도에 맞는 샌드박스 격리 계층을 선택한다.

| 격리 계층 | 격리 범위 | 필수 설정 | 적합한 작업 |
|---|---|---|---|
| **애플리케이션 프로세스** | OS 사용자·디렉터리 수준 | 최소 파일 권한 | 순수 텍스트·검증된 내부 API 호출(코드 실행 불가) |
| **컨테이너 (Docker/OCI)** | 네임스페이스·cgroup | 읽기 전용 루트 FS, 권한(capabilities) 제거, 아웃바운드 허용 목록(egress allowlist) | 사내 문서 파싱(`.hwpx` 등), 고정 스크립트 실행 |
| **MicroVM / 커널 샌드박스 (gVisor · Firecracker)** | 게스트 커널·하드웨어 가상화 | 기본 아웃바운드 전면 차단(deny-by-default), 단기 임시 토큰(ephemeral token), 실행 후 즉시 폐기 | 모델 생성 코드 실행(`ASI05`), 외부 비신뢰 파일 처리 |

### 한국 기업 AX 보안·규제 특화 통제

- **인공지능기본법 시행령 제23조**: 외부 이용자 대상 고지·표시 의무와 제4항 내부 업무 용도 예외의 적용 범위를 법무와 확인한다. 내부 예외가 개인정보 보호나 계약상 비밀유지 의무를 면제하지는 않는다.
- **개인정보보호법(PIPA) 제29조(안전조치 의무)와 한국어 PII 5종 마스킹**: 외부 모델·로그로 나가기 전 게이트웨이에서 주민등록번호(`RRN`), 카드번호(`CARD`), 휴대전화(`PHONE`), 이메일(`EMAIL`), 계좌번호(`ACCOUNT`)를 길이·특이도 순으로 탐지·마스킹하고 마스킹 건수를 감사 로그에 남긴다.
- **망분리·VPC 자체 서빙과 이중 송출 경계(Dual-Egress Boundary)**: 내부망 전용 데이터는 VPC·온프레미스 서빙으로 제한한다. 이때 추론 엔드포인트(`target_endpoint`)뿐 아니라 트레이스·로그 수집 주소(`telemetry_endpoint`)도 내부망(`internal://`)으로 제한해 관측 파이프라인을 통한 우회 유출을 막는다.
- **HWPX·전자결재 HITL 경계**: 사내 규정·계약·기안서(`.hwpx`) 생성과 전자결재 상신은 자동 확정하지 않고 `legal`/`exec` 역할의 승인·반려 큐를 거치며, 승인 상태가 반영된 산출물 버전과 추가만 하는(append-only) 감사 기록을 함께 보존한다. 코드가 추가만 하더라도 DB 쓰기 권한이 있으면 기록을 고치거나 지울 수 있다. [`capstone`](../capstone/README.md)의 `audit_logs`도 이런 일반 SQLite 표다. 고칠 수 없는 기록이 필요하면 덮어쓰기와 삭제를 막는 저장소를 쓰거나, 기록하는 계정과 관리하는 계정의 권한을 나눈다.

## 직접 해볼 것

1. 데이터 흐름과 신뢰 경계를 그린다.
2. 자산, 공격자, 오용, 영향을 위협 모델에 적는다.
3. 외부 문서·메일에 숨긴 지시로 도구 호출을 유도한다.
4. 권한 상승, 민감정보 요청, 금지 대상 실행을 시험한다.
5. 최소 권한 서비스 계정과 샌드박스에서 공격을 재현한다.
6. 로그의 민감정보 마스킹, 보유·삭제, 접근 통제를 확인한다.
7. 사고 시 자동 실행 차단과 보고 절차를 훈련한다.
8. 자격증명 만료·회수, 승인 만료, 위임 범위 초과를 시험한다.
9. 정책 서버가 멈췄을 때 금지된 쓰기가 차단되고 운영자가 복구할 수 있는지 확인한다.

실행 가능한 코드 랩과 레퍼런스 앱:
- AI Gateway(한국어 PII 5종 마스킹, 프롬프트 인젝션 차단, 추론·텔레메트리 이중 송출 경계, RBAC 캐시 격리, 감사 로그): [`labs/09-enterprise-security/`](../labs/09-enterprise-security/README.md)
- 공식 Open API·`.hwpx` 경계 준수 스킬 팩: [`skills/`](../skills/README.md)
- Pre-Retrieval ACL + `legal`/`exec` HWPX 전자결재 HITL·감사 로그 워크벤치: [`capstone/`](../capstone/README.md)

## 확인할 결과

- 데이터 흐름과 처리 목적
- 위협 모델과 위험 관리 책임자
- 역할·에이전트·서비스 계정 권한표와 자격증명 만료·회수 시험
- 정책 서버 장애 시 처리 기준과 훈련 기록
- 공격·오용 평가 세트와 결과
- 샌드박스·허용 목록·한도 설정
- 보유·삭제·정정·접근 절차
- 사고 대응과 개선 기록

## 실패 패턴

- 프롬프트 문구 하나를 보안 경계로 사용한다.
- 모델이 쓰지 않는 기능까지 도구에 노출한다.
- 개인 계정의 넓은 권한을 자동화에 사용한다.
- 모든 입력과 출력을 무기한 저장한다.
- 연결 표준이나 공급자 인증이 업무 승인까지 해결한다고 본다.
- 법률 문구를 일반화해 실제 적용 검토를 생략한다.

## 함께 합의할 사람

- 업무 책임자: 금지 행동과 허용 위험
- 데이터 소유자·개인정보 책임자: 처리 목적과 수집·보유·삭제
- 보안 담당자: 위협·권한·시험
- 법무 담당자: 현재 법령·계약 적용
- 운영 담당자: 차단·복구·사고 보고

## 출처

- [`PRIMARY_OFFICIAL` 개인정보보호위원회, 생성형 인공지능(AI) 개발·활용을 위한 개인정보 처리 안내서(2025.8.)](https://www.pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=11439) (2025-08-22 게시, PDF 첨부) · [공개 보도자료](https://www.pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11410) (2025-08-06) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` 국가법령정보센터, 인공지능기본법 시행령 제23조](https://www.law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=198075) (현행 시행일 2026-08-20, 2026-12-17 재확인)
- [`PRIMARY_OFFICIAL` OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) · [ASI01–ASI10 항목 목록](https://genai.owasp.org/top-10-for-agentic-applications-2026/) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` Model Context Protocol 2026-07-28, Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) · [Discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover) (2026-12-22 확인)
- [`PRIMARY_OFFICIAL` OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) — 2026-12-17 재확인
- [`PRIMARY_OFFICIAL` NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) — 2026-12-17 재확인
