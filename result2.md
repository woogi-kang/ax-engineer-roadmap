고친 것
- 04강 요약: "GPT·Claude·Gemini 비교"를 본문 내용인 "Mock 후보 4종과 로컬 Ollama를 같은 Eval 기준으로 비교"로 바꿈 (`lib/ax.ts`)
- 03강 요약: "API와 파이썬"을 "파이썬과 SQLite로 한 번만 발행"으로 바꿈
- 03강 본문: 실습은 n8n을 다루지 않고 검증·집계 계층을 `sqlite3`로 구현한다는 문장 추가
- 03강 공식 문서: sqlite3를 맨 앞으로 옮기고, n8n 3종에 "트리거 계층 참고 · 실습 범위 밖" 표기
- 시나리오 수를 표 행 수에 맞춤
  - 08강: 8가지 → 5가지
  - 09강: 8개 → 6개
  - 10강: 8개 → 6개
- 06강 규정 ID: FIN-01(3곳)을 실습 데이터(policies.json)와 09강 표기인 FI-01로 통일
- 하네스 연결 재배치 (`lib/ax.ts`의 extra)
  - start → 07강 (04강에서는 제거)
  - workflow → 08강만
  - security → 09강만 (06강에서는 제거)
  - operations → 10강
- 07강 Tier 1의 심화 링크를 start 하네스로 바꿈
- 워크벤치를 과정 끝으로 이동
  - 허브 Phase 3 연계 실습을 설계 시뮬레이터로 교체
  - 하단 워크벤치 설명에 "10강 운영까지 마친 뒤 마지막 종합 과제" 문구 추가
  - 10강의 다음 링크를 워크벤치로, 워크벤치의 이전 링크를 10강으로 바꿈
- "확인일: 2026-12-18" 표기 추가: 05강 4절, 하네스 start, 하네스 workflow

근거가 없어 안 고친 것
- 허브와 /tips/의 105개 테스트·33개 테스트 합계: 레포가 없어 확인 불가
- 각 강의 Tier 2의 "8개 테스트" 표기: 표는 테스트 목록이 아니라 시나리오 결과라 테스트 수와 직접 비교할 수 없음
  - 07강 결과 표 6행은 데모의 "6개 시나리오"와 일치함
- labs/06의 `company_policies.json` 실제 ID: 미제공. 레포에서 FIN-01을 쓰고 있다면 데이터와 강의 중 한쪽을 다시 맞춰야 함
- 본문 속 하네스 링크 이름이 실제 하네스 제목과 다름(05·06·08·09·10강): 이번 작업 범위 밖
  - 04강 Tier 1의 start 링크, 05·06강의 security 링크도 교차 참조로 유지
- 03강 Tier 1의 "n8n이나 스케줄러" 문구: 설계 질문 속 도구 예시라 유지
- 허브 Phase 4 연계 자료 `/library/failures/`: 확인 불가라 유지
- 허브 목록에서 시뮬레이터가 쓰는 "04" 번호 체계: 유지
---DIFF---
diff --git a/training/site/lib/ax.ts b/training/site/lib/ax.ts
--- a/training/site/lib/ax.ts
+++ b/training/site/lib/ax.ts
@@ -32,10 +32,10 @@
-  { slug: "automation", version: "v0.3", phase: 1, adds: "멱등 정산 파이프라인 · DLQ · 원장 대조", lab: "03-reliable-automation", title: "업무 자동화", summary: "스케줄과 웹훅에서 시작해 API와 파이썬으로 보고서를 만들어요.", project: "report",
+  { slug: "automation", version: "v0.3", phase: 1, adds: "멱등 정산 파이프라인 · DLQ · 원장 대조", lab: "03-reliable-automation", title: "업무 자동화", summary: "스케줄과 웹훅이 늦거나 두 번 와도 파이썬과 SQLite로 보고서를 한 번만 발행해요.", project: "report",
     quiz: {question: "같은 주문 번호에 결제 금액이 두 개예요. 최신 변경 시각도 없어요.", options: ["두 금액을 모두 더한다", "마지막 줄을 선택한다", "발행을 멈추고 원본을 대조한다"], correct: 2, why: "행 순서만으로 정정 여부를 알 수 없어요. 원본을 확인할 때까지 이전에 검증한 보고서를 보존해요."} },
-  { slug: "models", version: "v0.4", phase: 2, adds: "구조화 출력 · 원문 근거 검증 · Eval 게이트", lab: "04-llm-engineering-eval", title: "LLM 엔지니어링", summary: "GPT·Claude·Gemini의 분류 결과를 같은 기준으로 비교해요.", project: "support", extra: "start",
+  { slug: "models", version: "v0.4", phase: 2, adds: "구조화 출력 · 원문 근거 검증 · Eval 게이트", lab: "04-llm-engineering-eval", title: "LLM 엔지니어링", summary: "Mock 모델 후보 4종과 로컬 Ollama의 분류 결과를 같은 Eval 기준으로 비교해요.", project: "support",
     quiz: {question: "모델이 올바른 JSON으로 ‘대신 접수해 주세요’를 ‘안내’로 분류했어요. 어떤 검사에서 잡힐까요?", options: ["정답과 분류 결과 대조", "JSON 문법 검사", "응답 시간 측정"], correct: 0, why: "형식이 정확해도 고객의 의도를 놓칠 수 있어요. 미리 판정한 정답과 비교하면 잘못된 자동 안내를 찾을 수 있어요."} },
   { slug: "local", version: "v0.5", phase: 2, adds: "VRAM · KV 캐시 용량 산정 · TCO 손익분기", lab: "05-local-llm-serving", title: "로컬 LLM과 인프라", summary: "모델 크기와 GPU 메모리, 동시 요청 수를 보고 도입 여부를 판단해요.", project: "intranet",
     quiz: {question: "가중치가 GPU 메모리에 딱 들어가면 바로 운영할 수 있을까요?", options: ["항상 가능하다", "동시 요청과 긴 입력을 넣어 추가 메모리와 지연을 잰다", "입력 길이는 계산에서 제외한다"], correct: 1, why: "실행 중에는 중간 계산과 이전 토큰의 상태를 담을 공간도 필요해요. 목표 부하에서 측정한 값으로 판단해요."} },
-  { slug: "knowledge", version: "v0.6", phase: 2, adds: "Hybrid RAG · 검색 전 ACL/시행일 필터", lab: "06-enterprise-rag", title: "사내 지식 시스템", summary: "직원이 열람할 수 있고 해당 날짜에 유효한 근거를 검색해요.", project: "intranet", extra: "security",
+  { slug: "knowledge", version: "v0.6", phase: 2, adds: "Hybrid RAG · 검색 전 ACL/시행일 필터", lab: "06-enterprise-rag", title: "사내 지식 시스템", summary: "직원이 열람할 수 있고 해당 날짜에 유효한 근거를 검색해요.", project: "intranet",
     quiz: {question: "내년부터 적용할 규정이 검색 1위예요. 올해 출장의 식비 한도는?", options: ["가장 최근 등록 문서를 따른다", "두 금액의 평균을 쓴다", "출장일에 유효하고 열람 가능한 근거를 다시 찾는다"], correct: 2, why: "유사도 순위에는 시행 시점과 열람 권한이 반영되지 않을 수 있어요. 유효한 근거가 없으면 답변을 보류해요."} },
-  { slug: "agents", version: "v0.7", phase: 3, adds: "읽기 전용 MCP 서버 · ToolGuard · 예산 제한", lab: "07-agents-and-mcp", title: "AI 에이전트와 도구 호출", summary: "정해진 절차로 충분한 일과 도구 선택이 필요한 일을 구별해요.", project: "support", extra: "workflow",
+  { slug: "agents", version: "v0.7", phase: 3, adds: "읽기 전용 MCP 서버 · ToolGuard · 예산 제한", lab: "07-agents-and-mcp", title: "AI 에이전트와 도구 호출", summary: "정해진 절차로 충분한 일과 도구 선택이 필요한 일을 구별해요.", project: "support", extra: "start",
     quiz: {question: "반품 방법을 묻는 버튼을 눌렀을 때 필요한 권한은?", options: ["주문 변경", "승인된 도움말 읽기", "고객 파일 내보내기"], correct: 1, why: "안내문을 보여 주는 일에는 주문을 바꿀 이유가 없어요. 정해진 도움말 하나라면 고정된 처리로 충분해요."} },
diff --git a/training/site/app/ax/[slug]/page.tsx b/training/site/app/ax/[slug]/page.tsx
--- a/training/site/app/ax/[slug]/page.tsx
+++ b/training/site/app/ax/[slug]/page.tsx
@@ -59,4 +59,4 @@
   const to = (n: number) => ({href: `/ax/${lessons[n].slug}/`, title: `${axNumber(n)} · ${lessons[n].title}`});
   const prev = i ? {label: "이전 강의", ...to(i - 1)} : {label: "이전", href: "/ax/", title: "강의 목록"};
-  const next = i + 1 < lessons.length ? {label: "다음 강의", ...to(i + 1)} : {label: "다음", href: "/ax/#projects", title: "실무 실습 보기"};
+  const next = i + 1 < lessons.length ? {label: "다음 강의", ...to(i + 1)} : {label: "다음 · 캡스톤", href: "/ax/workbench/", title: "한국형 AX 문서·공공 API 워크벤치"};
   const practiceLinks = [
diff --git a/training/site/app/ax/page.tsx b/training/site/app/ax/page.tsx
--- a/training/site/app/ax/page.tsx
+++ b/training/site/app/ax/page.tsx
@@ -55,6 +55,6 @@
     badge: "v0.7 – v0.9 · PHASE 3",
     practiceLabel: "연계 실습",
-    practiceTitle: "한국형 HWPX·공공 API 워크벤치",
-    practiceHref: "/ax/workbench/",
-    practiceCta: "워크벤치 체험 →",
+    practiceTitle: "우리 회사에 맞는 AI 설계하기 (설계 시뮬레이터)",
+    practiceHref: "/ax/lab/",
+    practiceCta: "설계 실습 →",
   },
@@ -181,5 +181,5 @@
               <span className="badge ac">준서비스 캡스톤</span>
               <h3>한국형 AX 문서·공공 API 워크벤치</h3>
               <p>
-                HWPX 최신본(v2.1)·역할별 열람 권한(ACL)·PMS/ERP·공공 API 4종 교차 검토와 HITL 승인 게이트를 브라우저에서 체험해요.
+                HWPX 최신본(v2.1)·역할별 열람 권한(ACL)·PMS/ERP·공공 API 4종 교차 검토와 HITL 승인 게이트를 브라우저에서 체험해요. 10강 AX 서비스 운영까지 마친 뒤 과정의 마지막 종합 과제로 진행해요.
               </p>
diff --git a/training/site/app/ax/workbench/page.tsx b/training/site/app/ax/workbench/page.tsx
--- a/training/site/app/ax/workbench/page.tsx
+++ b/training/site/app/ax/workbench/page.tsx
@@ -92,7 +92,7 @@
       <nav className="pn ax-pager" aria-label="이전, 다음 학습">
-        <Link href="/ax/lab/">
+        <Link href="/ax/operations/">
           <span>
-            <small>이전 실습</small>
-            <b>우리 회사에 맞는 AI 설계하기</b>
+            <small>이전 강의</small>
+            <b>AX 서비스 운영</b>
           </span>
         </Link>
diff --git a/training/site/content/ax/knowledge.md b/training/site/content/ax/knowledge.md
--- a/training/site/content/ax/knowledge.md
+++ b/training/site/content/ax/knowledge.md
@@ -14,3 +14,3 @@
 
-1. **사후 필터링(Post-Retrieval ACL)에 따른 권한 유출** · 전체 문서를 먼저 검색한 뒤 LLM 프롬프트에서 “권한 없으면 말하지 마”라고 막으면, 재무팀 전용(`FIN-01`)·인사팀 전용(`HR-02`) 문서가 컨텍스트에 들어가 간접 유출됩니다.
+1. **사후 필터링(Post-Retrieval ACL)에 따른 권한 유출** · 전체 문서를 먼저 검색한 뒤 LLM 프롬프트에서 “권한 없으면 말하지 마”라고 막으면, 재무팀 전용(`FI-01`)·인사팀 전용(`HR-02`) 문서가 컨텍스트에 들어가 간접 유출됩니다.
 2. **구판·시행 예정판 혼선(Temporal Drift)** · 폐지된 식비 규정(`TR-01`, 2만 원)이나 아직 시행 전인 개정안(`TR-03`, 4만 원)이 문장 유사도가 높다는 이유로 검색 상위에 올라 오안내를 냅니다.
@@ -82,4 +82,4 @@
 | 국내 출장 식비 한도 (개정 시점) | `staff` | 2027-01-10 | `answered` | `TR-03` (`2027-01-01`) | 시행일 도래 시 4만 원 자동 전환 |
-| 재무 전용 정산 예외 — 일반 직원 | `staff` | 2026-07-01 | `abstain` | `FIN-01` 원천 미검색 | 권한 없는 재무 규정 유출 0건 |
-| 재무 전용 정산 예외 — 재무팀 | `finance` | 2026-07-01 | `answered` | `FIN-01` (`2026-01-01`) | 권한 확인 후 정상 인용 |
+| 재무 전용 정산 예외 — 일반 직원 | `staff` | 2026-07-01 | `abstain` | `FI-01` 원천 미검색 | 권한 없는 재무 규정 유출 0건 |
+| 재무 전용 정산 예외 — 재무팀 | `finance` | 2026-07-01 | `answered` | `FI-01` (`2026-01-01`) | 권한 확인 후 정상 인용 |
 | 인사 전용 징계 회의록 — 일반 직원 | `staff` | 2026-07-01 | `abstain` | `no_authorized_policy` | `HR-02` 원천 차단 |
diff --git a/training/site/content/ax/workflow.md b/training/site/content/ax/workflow.md
--- a/training/site/content/ax/workflow.md
+++ b/training/site/content/ax/workflow.md
@@ -84,3 +84,3 @@
 ## 4. 실제 검증 결과 (`labs/08-hitl-workflows`)
 
-AX Desk `v0.8` 레퍼런스 엔진(`SQLite` 영속화)에서 8가지 장애·경합 시나리오를 자동 테스트한 결과입니다.
+AX Desk `v0.8` 레퍼런스 엔진(`SQLite` 영속화)에서 5가지 장애·경합 시나리오를 자동 테스트한 결과입니다.
diff --git a/training/site/content/ax/enterprise.md b/training/site/content/ax/enterprise.md
--- a/training/site/content/ax/enterprise.md
+++ b/training/site/content/ax/enterprise.md
@@ -69,3 +69,3 @@
 ## 4. 실제 검증 결과 (`labs/09-enterprise-security`)
 
-AX Desk `v0.9` 보안 게이트웨이 레퍼런스 구현에서 8개 보안 시나리오를 자동 테스트한 결과입니다.
+AX Desk `v0.9` 보안 게이트웨이 레퍼런스 구현에서 6개 보안 시나리오를 자동 테스트한 결과입니다.
diff --git a/training/site/content/ax/operations.md b/training/site/content/ax/operations.md
--- a/training/site/content/ax/operations.md
+++ b/training/site/content/ax/operations.md
@@ -81,3 +81,3 @@
 ## 4. 실제 검증 결과 (`labs/10-llmops-operations`)
 
-AX Desk `v1.0` LLMOps 엔진에서 8개 관측성·카나리·킬스위치 시나리오를 자동 테스트한 결과입니다.
+AX Desk `v1.0` LLMOps 엔진에서 6개 관측성·카나리·킬스위치 시나리오를 자동 테스트한 결과입니다.
diff --git a/training/site/content/ax/agents.md b/training/site/content/ax/agents.md
--- a/training/site/content/ax/agents.md
+++ b/training/site/content/ax/agents.md
@@ -100,2 +100,2 @@
    - **인계 양식**: 담당자 화면에 표시할 `확인한 사실` / `남은 질문` 필수 필드
-3. 반복 작업을 안전한 워크플로우와 에이전트 경계로 묶는 실전 패턴은 **[하네스 워크플로우 설계](/tips/harness/workflow/)**와 **[하네스 보안과 권한 분리](/tips/harness/security/)**에서 이어서 확인합니다.
+3. 에이전트가 읽을 팀 공통 지침과 스킬로 도구 사용 범위와 멈출 지점을 고정하는 실전 패턴은 **[팀 지침과 스킬로 반품 초안 만들기](/tips/harness/start/)**에서 이어서 확인합니다.
diff --git a/training/site/content/ax/automation.md b/training/site/content/ax/automation.md
--- a/training/site/content/ax/automation.md
+++ b/training/site/content/ax/automation.md
@@ -23,3 +23,3 @@
 ## 2. 아키텍처와 트레이드오프: 스케줄 + 웹훅 하이브리드 & SQLite 멱등 파이프라인
 
-신뢰할 수 있는 자동화는 트리거 계층(n8n·Cron·Webhook)과 검증·집계 계층(Python + DB)을 분리합니다.
+신뢰할 수 있는 자동화는 트리거 계층(n8n·Cron·Webhook 등)과 검증·집계 계층(Python + DB)을 분리합니다. 이 강의의 실습은 n8n 같은 트리거 도구를 다루지 않고, 트리거가 넘겨준 실행 요청을 받는 검증·집계 계층을 Python 표준 라이브러리(`sqlite3`)로 구현합니다.
@@ -132,6 +132,6 @@
 ## 공식 문서
 
-- [n8n Schedule Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/)
-- [n8n Webhook](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)
-- [n8n HTTP Request](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
 - [Python sqlite3 표준 라이브러리 문서](https://docs.python.org/3/library/sqlite3.html)
+- [n8n Schedule Trigger (트리거 계층 참고 · 실습 범위 밖)](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/)
+- [n8n Webhook (트리거 계층 참고 · 실습 범위 밖)](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)
+- [n8n HTTP Request (트리거 계층 참고 · 실습 범위 밖)](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
diff --git a/training/site/content/ax/local.md b/training/site/content/ax/local.md
--- a/training/site/content/ax/local.md
+++ b/training/site/content/ax/local.md
@@ -63,2 +63,4 @@
 
+> **확인일: 2026-12-18** · 모델명(`Llama-3.1-8B`, `Qwen2.5-32B`), GPU 사양, 월 비용(`$450`, `$500`)과 API 단가(`$2.50` / `$10.00` per 1M tokens)는 이 날짜 기준 표기입니다. 실제 도입 전에는 공급사의 최신 가격과 모델 라이선스를 다시 확인합니다.
+
 ### 4-1. VRAM 용량 및 동시성 SLA 검증
diff --git a/training/site/content/harness/start.md b/training/site/content/harness/start.md
--- a/training/site/content/harness/start.md
+++ b/training/site/content/harness/start.md
@@ -12,2 +12,4 @@
 
+> 확인일: 2026-12-18 · 아래 지침 파일 이름, 스킬 저장 경로, 호출 방법(`/return-draft`, `$`)은 이 날짜 기준이에요. 도구 버전에 따라 달라질 수 있으니 실습 전에 맨 아래 공식 문서를 다시 확인해요.
+
 - **Claude Code**에서는 `CLAUDE.md`를 만들어요. 스킬은 `.claude/skills/return-draft/SKILL.md`에 저장하고 `/return-draft`로 불러요.
diff --git a/training/site/content/harness/workflow.md b/training/site/content/harness/workflow.md
--- a/training/site/content/harness/workflow.md
+++ b/training/site/content/harness/workflow.md
@@ -47,2 +47,4 @@
 
+> 확인일: 2026-12-18 · 훅 이름(`PreToolUse`), 설정 파일 경로(`.claude/settings.json`)와 도구 이름 형식은 이 날짜 기준이에요. 도구 버전에 따라 달라질 수 있으니 옮겨 쓰기 전에 아래 공식 문서를 다시 확인해요.
+
 훅은 특정 사건이 일어날 때 실행하는 코드예요. 초안 작성 단계에서 발송 도구를 호출하려는 순간에 멈추려면 호출 전 훅인 `PreToolUse`를 써요. 호출 후에 검사하면 이미 고객이 메시지를 받았을 수 있어요.
