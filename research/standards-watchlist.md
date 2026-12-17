# 표준과 제안의 검토 목록

확인일: `2026-12-17` (이전 기준 검토일: `2026-10-26`)

이 목록은 AX 엔지니어링과 직결되는 외부 프로토콜, 보안·관측 표준, 규제 시행 일정을 추적하는 검토표다. **제안·초안(Proposal/Draft)**, **정식 명세·선택 확장(Final Spec/Extension)**, **제품 지원(Product Support)**, **규제 시행·관리체계 기준(Regulatory Enforcement/Management Standard)** 을 섞지 않는다. 계획 문서나 정식 명세를 읽었다는 사실만으로 개별 제품 지원이나 법적 준수가 확인되지 않으며, 학습자는 현재 검증된 방식으로 실습을 진행할 수 있다.

## 상태 구분 기준

| 상태 코드 | 의미 | 로드맵 적용 원칙 |
|---|---|---|
| `PROPOSAL` | 초안·로드맵·이니셔티브·RFI 단계 | 검토 목록에만 유지하고 핵심 실습의 필수 조건으로 넣지 않는다. |
| `FINAL_SPEC` | 공개 확정된 정식 명세 또는 공식 선택 확장 | 사용하는 Host·Server·SDK의 실제 지원 버전과 호환 경로를 확인한 뒤 반영한다. |
| `PRODUCT_SUPPORT` | 특정 공급자·제품이 공개 또는 베타로 제공 중인 구현 | 공급자별 제약·기본값·장애 동작을 별도로 시험하고 범용 표준으로 일반화하지 않는다. |
| `REGULATORY` | 법령·시행령·규정 시행 일정 또는 국제 관리체계 표준 | 적용 주체·예외·시행일을 원문으로 확인하며, 실제 적용은 법무·개인정보·보안 책임자가 판단한다. |

## 추적 중인 표준·거버넌스·규제 (2026-12-17 기준)

| 영역 | 항목과 현재 상태 | 원문에서 확인한 핵심 범위 | 로드맵·실습에서 다시 확인할 질문 | 출처 |
|---|---|---|---|---|
| 프로토콜 · MCP | **MCP `2026-07-28` 정식 명세 · `SEP-2577` · Tasks 확장** (`FINAL_SPEC`) / **MCP Apps (`ext-apps`)** (`FINAL_SPEC`, 선택 확장) / **`2026-08-22` 로드맵 및 차기 마일스톤** (`PROPOSAL`) | `2026-07-28` 정식 명세는 프로토콜 세션과 `initialize` 교환을 제거해 요청별 버전·기능 협상(무상태 요청)으로 전환했고, 서버 `server/discover` 구현과 MRTR(추가 입력)을 반영했다. Tasks는 공식 선택 확장(협력적 취소)으로 이동했다. `SEP-2577`로 Roots·Sampling·Logging이 정식 폐기 예정(`deprecated`, 이행 기간 부여)으로 확정됐고 변경 이력에 DCR 폐기 예정도 포함됐다. `2026-08-22` 로드맵은 에이전트 신원·위임, 점진적 도구 발견, 결과 표현, Tasks·이벤트 조합을 후속 과제로 제시하며, 6개월 주기 전환에 따라 차기 정식 명세 목표일은 `2027-03-30`이다. MCP Apps(`ext-apps`)는 호스트 내 UI 확장 경로를 제공한다. | Host·Server·SDK별 `2026-07-28` 무상태 요청 및 `server/discover` 지원 범위는 어디까지인가? `SEP-2577` 폐기 예정 기능에 의존하는 기존 커넥터의 전환 일정은 확보됐는가? MCP Apps 사용 시 렌더링 경계와 권한 분리를 어떻게 검증할 것인가? | [MCP `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28), [변경 사항](https://modelcontextprotocol.io/specification/2026-07-28/changelog), [SEP-2577](https://modelcontextprotocol.io/seps/2577-deprecate-roots-sampling-and-logging), [Tasks 확장](https://modelcontextprotocol.io/extensions/tasks/overview), [MCP Apps](https://github.com/modelcontextprotocol/ext-apps), [MCP 계획 (2026-08-22)](https://blog.modelcontextprotocol.io/posts/mcp-roadmap/), [공식 로드맵](https://modelcontextprotocol.io/development/roadmap) |
| 거버넌스 · 오픈 스펙 (AAIF) | **Linux Foundation Agentic AI Foundation (AAIF)** (`2026-10-22` 기증 발표) 산하 **Agent Skills (`agentskills.io`)** (`FINAL_SPEC` / 거버넌스 전환 중), **Agent2Agent (`A2A`)** (`FINAL_SPEC` / 커뮤니티 진화 중), **`AGENTS.md`** (`FINAL_SPEC`), **Open Responses** (`PROPOSAL` / 공개 스펙) | `2026-10-22` Agent Skills의 AAIF 기증 발표는 버전별 릴리스, 제안 절차, 보안 지침 수립을 향후 거버넌스 과제로 제시했다. Agent Skills 명세는 YAML frontmatter의 `name`, `description`을 필수로 두고 `allowed-tools`는 experimental로 남긴다. A2A는 에이전트 간 발견·작업 위임 프로토콜을, `AGENTS.md`는 저장소 단위 에이전트 지침 규약을, Open Responses는 공급자 간 응답 API 상호운용 규격을 다룬다. | `AGENTS.md`와 Skill 지침이 런타임 권한·승인 통제를 대체하지 않도록 어떻게 경계를 강제하는가? A2A로 작업을 넘길 때 위임 범위·취소·감사 상관관계 ID가 끊기지 않는가? Open Responses 채택 시 공급자별 오류·재시도·비용 차이를 숨기지 않는가? | [AAIF](https://aaif.io), [Agent Skills 기증 발표 (2026-10-22)](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation), [Agent Skills 명세](https://agentskills.io/specification), [A2A](https://github.com/a2aproject/A2A), [AGENTS.md](https://agents.md), [Open Responses](https://github.com/open-responses/open-responses) |
| 보안 프레임워크 | **OWASP Top 10 for Agentic Applications (2026)** (`FINAL_SPEC`, 보안 기준) · **OWASP Top 10 for LLM Applications** (`FINAL_SPEC`, 보안 기준) | 2026년 에이전트 보안 기준은 `ASI01`(Agent Goal Hijack)부터 `ASI10`까지 목표 탈취, 도구 오남용, 신원·권한 남용, 메모리·공급망·연쇄 장애 위험을 분류하고, 핵심 설계 원칙으로 **최소 자율성(Least Agency)** 을 제시한다. 기존 OWASP LLM Top 10(`LLM06` Excessive Agency, 프롬프트 인젝션, 출력 처리 위험 등)과 함께 에이전트 실행 통제의 위협 모델 기준선으로 쓰인다. | `ASI01`~`ASI10` 각 항목이 실행 계약, 도구 허용 목록(`labs/07-agents-and-mcp`), 승인 큐(`labs/08-hitl-workflows`), AI Gateway(`labs/09-enterprise-security`)의 어떤 테스트로 검증되는가? 문서 점검이 아니라 런타임 차단으로 입증됐는가? | [OWASP GenAI Security Project](https://genai.owasp.org/), [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) |
| 관측성 · 트레이싱 | **OpenTelemetry GenAI Semantic Conventions (`gen_ai.*`)** (`PROPOSAL` / 발전 중인 공개 규약) + 공급자 OTLP 내보내기 (`PRODUCT_SUPPORT`) | OpenTelemetry는 GenAI 전용 규약 저장소(`semantic-conventions-genai`)에서 모델 클라이언트 호출, 에이전트 실행, 도구 호출, MCP 스팬과 OTLP JSON 내보내기용 `gen_ai.*` 속성을 정리한다. 한편 제품 차원의 OTLP 내보내기(예: `2026-10-14` Claude OTel export beta)는 기본 수집 범위가 메타데이터 전용이며 공급자별 지원 수준과 보관 조건이 다르다. | `gen_ai.*` 속성 변경 시 기존 대시보드·SLI/SLO 집계(`labs/10-llmops-operations`)가 깨지지 않는가? 프롬프트·도구 인자 내 개인정보 마스킹과 업무 ID·외부 작업 ID 상관관계가 함께 유지되는가? | [OpenTelemetry GenAI Semantic Conventions](https://github.com/open-telemetry/semantic-conventions-genai) |
| 정부·국제 표준 이니셔티브 | **NIST AI Agent Standards Initiative (2026)** (`PROPOSAL`, CAISI 주도) · **NIST AI RMF** (`FINAL_SPEC`) | NIST 산하 CAISI가 2026년 2월 출범한 AI Agent Standards Initiative는 에이전트 신원·인증·인가, 개방형 프로토콜 상호운용성, 보안 평가 연구를 3대 축으로 추진한다. 기존 NIST AI RMF의 위험 관리 체계 위에 에이전트 고유 위협을 다루는 표준·RFI·연구 작업이 진행 중이다. | CAISI 작업에서 구체적인 에이전트 신원·위임 프로파일이나 평가 벤치마크가 확정될 때 기존 권한표·자격증명 만료·회수 시험에 어떤 항목을 추가해야 하는가? | [NIST AI Agent Standards Initiative](https://www.nist.gov/caisi/ai-agent-standards-initiative), [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) |
| 규제 · 관리체계 기준 | **한국 인공지능기본법 및 시행령** (`REGULATORY`, `2026-01-22` 시행 · 시행령 제23조 `2026-08-20` 현행본) / **EU AI Act 제50조** (`REGULATORY`, `2026-08-02` 적용) + **Digital Omnibus (`Regulation (EU) 2026/1744`)** (`REGULATORY`, `2026-07-27` 발효) / **ISO/IEC 42001:2023** (`REGULATORY`, 국제 관리체계 표준) | 한국 인공지능기본법·시행령은 `2026-01-22` 시행됐으며, 시행령 제23조(고지·표시 방법과 제4항 내부 업무용 예외)는 타법개정(`2026-08-18` 대통령령 제36580호)을 반영해 `2026-08-20` 현행본이 적용 중이다(내부 업무용 예외가 개인정보보호법 등 타 법령 의무를 면제하지 않음). EU AI Act는 `2026-08-02` 제50조 투명성 의무(직접 상호작용 고지, 기계판독 생성물 표시, 딥페이크·공익 텍스트 표시; 위원회 지침 C/2026/6005)가 일정대로 적용됐고, Digital Omnibus(`Regulation (EU) 2026/1744`)가 고위험 AI 적용 시점을 Annex III `2027-12-02`, Annex I `2028-08-02`로 연기했다. ISO/IEC 42001은 조직 AI 관리체계(AIMS)의 국제 표준이지만, 그 자체로 EU AI Act의 법적 적합성 추정을 자동 부여하지는 않는다. | 대외 노출·합성 콘텐츠 생성·고위험 의사결정 지원 업무별로 어떤 고지·표시·로그 보관 의무가 붙는가? 한국·EU·국제 표준 간 공통 산출물(위험 목록, 데이터 출처, 승인 기록, 사고 대응)을 어디까지 통합 관리할 수 있는가? | [인공지능기본법 시행령 제23조](https://www.law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=198075), [EU Regulation 2026/1744 (EUR-Lex)](https://data.europa.eu/eli/reg/2026/1744/oj), [EU AI Act 지침 포털](https://digital-strategy.ec.europa.eu/), [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html) |

DPoP나 토큰 교환 같은 기존 인증 표준, 공급자가 이미 제공하는 워크로드 신원 기능, MCP·A2A가 공통으로 정하려는 연결 방식은 구분한다. 현재 MCP 기준과 선택 확장은 [도구 호출과 MCP](../technical-foundations/tools-and-mcp.md)를, 한국 인공지능기본법 시행령 제23조와 공급자 보안 통제는 [보안과 개인정보](../technical-foundations/security-and-privacy.md)를, OpenTelemetry 연계와 비용·운영 지표는 [운영과 관측성](../technical-foundations/production-operations.md)을 따른다. 이 목록은 기존 권한·평가·복구 기준을 완화하지 않으며 법률 자문을 대신하지 않는다.

## 정식 학습 기준에 반영할 조건

다음 표는 이 저장소의 편집 기준이다. 외부 표준이 요구하는 필드가 아니다.

| 확인 항목 | 남길 기록 |
|---|---|
| 문서 상태 | 제안·초안·선택 확장·정식 명세·폐기 예정·법령 시행 중 어디에 해당하는지와 그 근거 |
| 실제 지원 | 시험한 Host·Server·SDK·제품 버전, 설정과 확인일 |
| 업무 영향 | 바뀌는 입력·출력·권한·상태·비용과 영향을 받지 않는 범위 |
| 검증 | 이전 방식과 같은 입력·초기 상태로 비교한 결과, 실패·권한 회수·중복·복구 기록 |
| 전환과 복구 | 호환 기간, 복구할 버전, 담당자, 기존 방식의 유지·폐기 결정 |

명세가 정식이어도 사용하는 제품에서 지원하지 않으면 현재 실습의 필수 조건으로 넣지 않는다. 베타나 제안은 선택 실험으로 표시한다. 단순히 새 기능이 생겼다는 이유로 기존 통과 기준이나 평가 결과를 지우지 않는다.

## 다시 확인할 때

공식 릴리스나 폐기 공지가 나오거나, 사용하는 제품·SDK가 바뀌거나, 법령 시행일·하위 지침이 갱신되거나, 기존 방식으로 해결하지 못한 문제가 생기면 해당 항목을 검토한다. 원문에 접근하지 못하면 미확인 상태로 남기고 마지막으로 읽은 날짜를 유지한다.

### 검토 기록

| 검토일 | 항목·원문·버전 | 이전 상태 | 확인한 변경 | 유지·실험·정식 반영·보류 | 영향 문서·평가 기록 |
|---|---|---|---|---|---|
| `2026-10-26` | MCP `2026-07-28` 정식 명세, Tasks 확장, `2026-08-22` 로드맵 | `2025-06-18` 세션 기반 기준 | 무상태 요청·`server/discover`·MRTR 확정, Tasks 공식 확장 이동, Roots·Sampling·Logging·DCR 폐기 예정 지정 확인 | `2026-07-28` 기본 기준은 **정식 반영**, 로드맵 후속 제안(에이전트 신원·점진적 발견)은 **보류(추적)** | [도구 호출과 MCP](../technical-foundations/tools-and-mcp.md), [에이전트 시스템](../technical-foundations/agent-systems.md) |
| `2026-10-26` | Agent Skills AAIF 기증 발표 (`2026-10-22`), `agentskills.io` 명세 | 공급자 주도 공개 명세 | AAIF 기증과 버전 릴리스·보안 지침 계획 확인. `allowed-tools`는 experimental 유지 확인 | 명세 기본 구조는 **유지**, 거버넌스·설치 보안 절차는 **실험·추적** | [에이전트 시스템](../technical-foundations/agent-systems.md), [P5 재사용 실습](../projects/05-second-workflow-reuse.md) |
| `2026-10-26` | 인공지능기본법 시행령 제23조 (`2026-08-20` 현행본), 공급자 보안·관측 기능(OpenAI WIF, Claude inference hooks·OTel beta) | `2026-07-26` 확인본 | 시행령 제23조 제4항 내부 업무용 예외와 타법개정일 확인. 공급자별 기능은 `PRODUCT_SUPPORT`로 분리 기록 | 법령 원문 확인 원칙 **유지**, 공급자 기능은 **선택 실험**으로 구분 | [보안과 개인정보](../technical-foundations/security-and-privacy.md), [운영과 관측성](../technical-foundations/production-operations.md) |
| `2026-12-17` | MCP `SEP-2577`, MCP Apps (`ext-apps`), 차기 릴리스 주기 (`2027-03-30` 목표) | 로드맵 일반 항목으로만 추적 | `SEP-2577` 최종 확정(Roots·Sampling·Logging 폐기 예정)과 6개월 릴리스 주기(`2027-03-30` 목표), MCP Apps 확장 저장소 확인 | `SEP-2577` 마이그레이션 주의사항 **정식 반영**, MCP Apps는 **실험(보류)** | [표준과 제안의 검토 목록](standards-watchlist.md), [도구 호출과 MCP](../technical-foundations/tools-and-mcp.md) |
| `2026-12-17` | AAIF 생태계(`A2A`, `AGENTS.md`, Open Responses), OWASP Agentic Top 10 (2026), OTel `gen_ai.*`, NIST CAISI (2026) | 목록 미등재 또는 개별 문서에 분산 참조 | AAIF 산하 4대 프로젝트 경계 정리, `ASI01`~`ASI10` 및 Least Agency 추가, OTel 전용 GenAI 규약 저장소와 NIST CAISI 3대 축 반영 | OWASP Agentic·OTel `gen_ai.*` 기준은 **정식 반영(실습 연계)**, A2A·Open Responses·NIST CAISI는 **보류(추적)** | [표준과 제안의 검토 목록](standards-watchlist.md), [`labs/07`~`10`](../labs/README.ko.md) |
| `2026-12-17` | EU AI Act 제50조 (`2026-08-02` 적용), Digital Omnibus (`Regulation (EU) 2026/1744`), ISO/IEC 42001:2023 | 목록 미등재 | 제50조 투명성 의무 적용과 `2026/1744`의 고위험 일정 연기(Annex III `2027-12-02`, Annex I `2028-08-02`) 확인. ISO/IEC 42001의 비자동 적합성 한계 명시 | 규제 기준선 **정식 반영(참고 추적)**, 조직별 적용은 법무 검토 전제로 **유지** | [표준과 제안의 검토 목록](standards-watchlist.md), [보안과 개인정보](../technical-foundations/security-and-privacy.md) |

확인한 근거는 [근거 기록](../toolkit/evidence-ledger.md)에, 변경 전후 비교는 [실험 카드](../toolkit/experiment-card.md)에 남긴다.
