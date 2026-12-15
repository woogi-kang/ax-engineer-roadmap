export const projects = [
  { slug: "report", title: "사내 보고서 자동화", summary: "주문 내역에서 취소와 중복을 걸러 일일 결제 보고서를 만들어요.", files: ["orders.csv", "report.py"], basics: ["09-python-uv", "15-python-dict", "39-sql-aggregate"] },
  { slug: "support", title: "고객 문의 처리 시스템", summary: "반품 문의 20건 중 자동으로 답해도 되는 범위를 정해요.", files: ["tickets.csv", "answers.csv", "evaluate.py"], basics: ["17-python-if", "19-python-functions"] },
  { slug: "intranet", title: "내부망 사내 지식 검색", summary: "직원 권한과 출장 날짜에 맞는 규정만 찾아 근거와 함께 보여 줘요.", files: ["policies.json", "intranet.py"], basics: ["29-docker-basics", "36-sql-basics"] },
] as const;
export const advanced = [
  {slug: "start", title: "팀 지침과 스킬로 반품 초안 만들기", summary: "같은 업무 규칙을 Claude Code, Codex, Gemini 환경에 적용해요."},
  {slug: "workflow", title: "승인 절차와 도구 호출 훅 설계하기", summary: "초안을 만든 에이전트가 바로 발송하지 못하게 해요."},
  {slug: "security", title: "데이터 전송 범위와 도구 권한 나누기", summary: "문의 내용과 도구에 따라 어디까지 허용할지 결정해요."},
  {slug: "operations", title: "오안내를 측정하고 이전 버전으로 복구하기", summary: "잘못된 안내를 찾아내고 자동화를 중단하는 기준을 세워요."},
] as const;

export const phases = [
  { id: 1, range: "v0.1 – v0.3", title: "Phase 1 · 문제 정의와 결정론적 자동화", summary: "AI를 붙이기 전에 업무 경계, 상태 머신, 멱등 파이프라인부터 단단히 세워요." },
  { id: 2, range: "v0.4 – v0.6", title: "Phase 2 · LLM · 로컬 서빙 · 사내 지식", summary: "구조화 출력·Eval 게이트, GPU 용량 산정, 권한·시행일 인식 RAG를 붙여요." },
  { id: 3, range: "v0.7 – v0.9", title: "Phase 3 · 에이전트 · HITL · 기업 보안", summary: "읽기 전용 MCP 도구, 승인 체크포인트, PII·인젝션·RBAC 보안 경계를 닫아요." },
  { id: 4, range: "v1.0", title: "Phase 4 · 프로덕션 운영 (LLMOps)", summary: "트레이싱, 분모 명시 SLO, 카나리 검증, 자동 킬스위치와 롤백을 완성해요." },
] as const;

export type Quiz = { question: string; options: [string, string, string]; correct: number; why: string };
type Lesson = {
  slug: string; title: string; summary: string; version: string; phase: 1 | 2 | 3 | 4; adds: string; lab: string;
  project: typeof projects[number]["slug"];
  extra?: typeof advanced[number]["slug"]; quiz: Quiz;
};

export const lessons: Lesson[] = [
  { slug: "role", version: "v0.1", phase: 1, adds: "자동화 경계 · Non-AI 기준선 · 실행 계약", lab: "01-discovery", title: "AX 엔지니어의 역할", summary: "팀에서 챗봇을 만들어 달라고 하면, 무엇부터 물어볼까요?", project: "support",
    quiz: {question: "상담팀이 ‘챗봇이 필요해요’라고 했어요. 오늘 가장 먼저 확인할 일은?", options: ["최근 문의를 유형별로 나누고 처리 시간을 잰다", "응답이 가장 빠른 모델을 산다", "모든 문의에 쓸 답변을 한 번에 만든다"], correct: 0, why: "반복되는 일이 메뉴 안내인지, 주문 조회인지, 승인 대기인지에 따라 해결 방법이 달라져요."} },
  { slug: "analysis", version: "v0.2", phase: 1, adds: "명시적 상태 머신 · 승인 대기 병목 분석", lab: "02-process-redesign", title: "업무 분석과 재설계", summary: "반복 작업과 대기 시간을 구분하고 자동화의 효과를 계산해요.", project: "report",
    quiz: {question: "하루에 15분을 절약하고 매달 20일 일해요. 월 점검에 1시간이 들면 매달 몇 시간이 남을까요?", options: ["5시간", "4시간", "6시간"], correct: 1, why: "15분 × 20일은 300분이에요. 매달 점검하는 60분을 빼면 240분, 즉 4시간이 남아요."} },
  { slug: "automation", version: "v0.3", phase: 1, adds: "멱등 정산 파이프라인 · DLQ · 원장 대조", lab: "03-reliable-automation", title: "업무 자동화", summary: "스케줄과 웹훅에서 시작해 API와 파이썬으로 보고서를 만들어요.", project: "report",
    quiz: {question: "같은 주문 번호에 결제 금액이 두 개예요. 최신 변경 시각도 없어요.", options: ["두 금액을 모두 더한다", "마지막 줄을 선택한다", "발행을 멈추고 원본을 대조한다"], correct: 2, why: "행 순서만으로 정정 여부를 알 수 없어요. 원본을 확인할 때까지 이전에 검증한 보고서를 보존해요."} },
  { slug: "models", version: "v0.4", phase: 2, adds: "구조화 출력 · 원문 근거 검증 · Eval 게이트", lab: "04-llm-engineering-eval", title: "LLM 엔지니어링", summary: "GPT·Claude·Gemini의 분류 결과를 같은 기준으로 비교해요.", project: "support", extra: "start",
    quiz: {question: "모델이 올바른 JSON으로 ‘대신 접수해 주세요’를 ‘안내’로 분류했어요. 어떤 검사에서 잡힐까요?", options: ["정답과 분류 결과 대조", "JSON 문법 검사", "응답 시간 측정"], correct: 0, why: "형식이 정확해도 고객의 의도를 놓칠 수 있어요. 미리 판정한 정답과 비교하면 잘못된 자동 안내를 찾을 수 있어요."} },
  { slug: "local", version: "v0.5", phase: 2, adds: "VRAM · KV 캐시 용량 산정 · TCO 손익분기", lab: "05-local-llm-serving", title: "로컬 LLM과 인프라", summary: "모델 크기와 GPU 메모리, 동시 요청 수를 보고 도입 여부를 판단해요.", project: "intranet",
    quiz: {question: "가중치가 GPU 메모리에 딱 들어가면 바로 운영할 수 있을까요?", options: ["항상 가능하다", "동시 요청과 긴 입력을 넣어 추가 메모리와 지연을 잰다", "입력 길이는 계산에서 제외한다"], correct: 1, why: "실행 중에는 중간 계산과 이전 토큰의 상태를 담을 공간도 필요해요. 목표 부하에서 측정한 값으로 판단해요."} },
  { slug: "knowledge", version: "v0.6", phase: 2, adds: "Hybrid RAG · 검색 전 ACL/시행일 필터", lab: "06-enterprise-rag", title: "사내 지식 시스템", summary: "직원이 열람할 수 있고 해당 날짜에 유효한 근거를 검색해요.", project: "intranet", extra: "security",
    quiz: {question: "내년부터 적용할 규정이 검색 1위예요. 올해 출장의 식비 한도는?", options: ["가장 최근 등록 문서를 따른다", "두 금액의 평균을 쓴다", "출장일에 유효하고 열람 가능한 근거를 다시 찾는다"], correct: 2, why: "유사도 순위에는 시행 시점과 열람 권한이 반영되지 않을 수 있어요. 유효한 근거가 없으면 답변을 보류해요."} },
  { slug: "agents", version: "v0.7", phase: 3, adds: "읽기 전용 MCP 서버 · ToolGuard · 예산 제한", lab: "07-agents-and-mcp", title: "AI 에이전트와 도구 호출", summary: "정해진 절차로 충분한 일과 도구 선택이 필요한 일을 구별해요.", project: "support", extra: "workflow",
    quiz: {question: "반품 방법을 묻는 버튼을 눌렀을 때 필요한 권한은?", options: ["주문 변경", "승인된 도움말 읽기", "고객 파일 내보내기"], correct: 1, why: "안내문을 보여 주는 일에는 주문을 바꿀 이유가 없어요. 정해진 도움말 하나라면 고정된 처리로 충분해요."} },
  { slug: "workflow", version: "v0.8", phase: 3, adds: "체크포인트/재개 · 멱등 복구 · 보상 트랜잭션", lab: "08-hitl-workflows", title: "워크플로우 설계", summary: "승인을 기다리거나 재시도해도 같은 요청이 두 번 처리되지 않게 해요.", project: "support", extra: "workflow",
    quiz: {question: "접수를 요청한 뒤 응답이 끊겼어요. 다음 행동은?", options: ["기존 요청 번호로 처리 결과를 확인한다", "새 요청 번호를 만들어 즉시 다시 접수한다", "바로 실패로 처리하고 고객에게 알린다"], correct: 0, why: "응답을 받지 못해도 상대 시스템에서는 접수가 끝났을 수 있어요. 결과가 불명확하면 확인 전까지 후속 처리를 멈춰요."} },
  { slug: "enterprise", version: "v0.9", phase: 3, adds: "AI 게이트웨이 · PII 마스킹 · RBAC 캐시 격리", lab: "09-enterprise-security", title: "기업 환경과 보안", summary: "내부망과 외부 API 사이에서 데이터가 이동할 수 있는 범위를 설계해요.", project: "intranet", extra: "security",
    quiz: {question: "회사 정책상 원문과 처리 기록의 외부 전송이 금지돼요. 모델만 사내에 두면 충분할까요?", options: ["모델 위치만 확인한다", "로그는 전송해도 된다", "검색·저장·로그의 목적지도 함께 확인한다"], correct: 2, why: "모델에 보내는 입력 외에도 검색어, 오류 메시지, 기록에 원문이 남을 수 있어요. 각 단계에서 경계를 확인해요."} },
  { slug: "operations", version: "v1.0", phase: 4, adds: "OTel 트레이싱 · 카나리 · 자동 킬스위치", lab: "10-llmops-operations", title: "AX 서비스 운영", summary: "오류와 비용을 비교하고 자동화를 멈추거나 되돌릴 기준을 정해요.", project: "support", extra: "operations",
    quiz: {question: "담당자 시간이 둘 다 36분이에요. 오안내 0건이 목표라면 어떤 설정을 다음 검증에 쓸까요?", options: ["오안내 1건, 자동 10건", "오안내 0건, 자동 8건", "자동 건수가 같아질 때까지 기준을 완화한다"], correct: 1, why: "처리량이 높아도 정정 시간이 늘어나면 이득이 없어요. 목표를 만족한 설정도 새로운 문의로 재검증해야 해요."} },
];
export const axNumber = (index: number) => String(index + 1).padStart(2, "0");
