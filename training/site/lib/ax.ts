export const projects = [
  { slug: "report", title: "사내 보고서 자동화", summary: "주문 내역에서 취소와 중복을 걸러 일일 결제 보고서를 만들어요.", files: ["orders.csv", "report.py"], basics: ["09-python-uv", "15-python-dict", "39-sql-aggregate"] },
  { slug: "support", title: "고객 문의 처리 시스템", summary: "반품 문의 20건 중 자동으로 답해도 되는 범위를 정해요.", files: ["tickets.csv", "answers.csv", "evaluate.py"], basics: ["17-python-if", "19-python-functions"] },
  { slug: "intranet", title: "내부망 사내 지식 검색", summary: "직원 권한과 출장 날짜에 맞는 규정만 찾아 근거와 함께 보여 줘요.", files: ["policies.json", "intranet.py"], basics: ["29-docker-basics", "36-sql-basics"] },
  { slug: "tools", title: "도구 호출을 멈추고 인계하기", summary: "반품 조회 에이전트 앞에 예산·허용 목록·반복 차단·인계 장치를 두고 하나씩 꺼 봐요.", files: ["guard.py"], basics: ["17-python-if", "19-python-functions"] },
  { slug: "approval", title: "승인과 재시도 안전하게 처리하기", summary: "응답이 끊긴 접수, 승인 뒤 바뀐 요청, 바뀐 초안을 가상 주문 시스템으로 확인해요.", files: ["approval.py"], basics: ["19-python-functions", "43-sql-transaction"] },
] as const;
export const advanced = [
  {slug: "start", title: "팀 지침과 스킬로 반품 초안 만들기", summary: "같은 업무 규칙을 Claude Code, Codex, Gemini 환경에 적용해요."},
  {slug: "workflow", title: "승인 절차와 도구 호출 훅 설계하기", summary: "초안을 만든 에이전트가 바로 발송하지 못하게 해요."},
  {slug: "security", title: "데이터 전송 범위와 도구 권한 나누기", summary: "문의 내용과 도구에 따라 어디까지 허용할지 결정해요."},
  {slug: "operations", title: "오안내를 측정하고 이전 버전으로 복구하기", summary: "잘못된 안내를 찾아내고 자동화를 중단하는 기준을 세워요."},
] as const;

export type PartId = 0 | 1 | 2 | 3 | 4 | 5;
// 과정은 여섯 파트예요. gates는 파트를 마쳤을 때 근거를 모으기 시작하는 P단계이고, 통과 판정을 뜻하지 않아요.
export const parts: { id: PartId; title: string; summary: string; deliverable: string; gates: string[]; competencies: number[] }[] = [
  { id: 0, title: "오리엔테이션", summary: "과정 지도와 평가 방식을 확인하고, 코드 랩을 한 번 실행해 실습 환경을 준비해요.", deliverable: "자기 진단표", gates: [], competencies: [] },
  { id: 1, title: "문제를 정의하고 재설계하기", summary: "AI를 붙이기 전에 업무를 관찰하고, 기준선과 실행 계약을 정한 뒤 흐름을 다시 설계해요.", deliverable: "실행 계약서 · 현재·목표 흐름표", gates: ["P1"], competencies: [1, 2] },
  { id: 2, title: "LLM을 붙이고 측정하기", summary: "프롬프트를 쓰고, 같은 평가셋으로 모델과 검색 결과를 비교해요.", deliverable: "모델 채택 기준표 · 평가셋", gates: ["P1"], competencies: [5, 3] },
  { id: 3, title: "데이터·시스템과 연결하기", summary: "데이터 계약과 권한을 정하고, 도구 호출과 승인 흐름을 안전하게 묶어요.", deliverable: "권한 매트릭스 · 에이전트 안전 경계표", gates: ["P2", "P3"], competencies: [3, 4] },
  { id: 4, title: "경계 안에서 배포하기", summary: "데이터가 나가는 경로, 위협, 인프라와 비용 한도를 정해요.", deliverable: "데이터 경로도 · Build-vs-Buy 결정", gates: ["P3", "P4"], competencies: [6] },
  { id: 5, title: "운영하고 정착시키기", summary: "운영 지표와 복구 기준을 세우고, 현업에 넘긴 뒤 두 번째 업무에 재사용해요.", deliverable: "운영 런북 · 인수인계 문서 · 캡스톤 증거 패키지", gates: ["P4", "P5"], competencies: [6, 7, 8] },
];

export type Quiz = { question: string; options: [string, string, string]; correct: number; why: string };
type Lesson = {
  slug: string; title: string; summary: string; part: PartId; adds: string;
  /** AX Desk 버전. 코드 랩과 이어진 강의에만 있어요. */
  version?: string;
  /** labs/ 아래 코드 랩 폴더. 없으면 GitHub 코드 랩 링크를 보여 주지 않아요. */
  lab?: string;
  /** 커버 그림 이름. 없으면 slug와 같은 이름을 써요. */
  cover?: string;
  project?: typeof projects[number]["slug"];
  extra?: typeof advanced[number]["slug"]; quizzes: Quiz[];
};

export const lessons: Lesson[] = [
  { slug: "orientation", part: 0, adds: "로드맵 7축 · P1–P5 대응 · 증거 기반 자기 진단", cover: "role", title: "과정 지도와 증거 기반 평가", summary: "과정의 각 파트가 어느 P단계와 역량 영역에 닿는지 보고, 지금 내 위치를 근거로 표시해요.",
    quizzes: [
      {question: "코드 랩 테스트 105개를 모두 통과했어요. 이 결과로 말할 수 있는 것은?", options: ["P1 안전한 보조 도구를 통과했다", "기술 메커니즘을 연습했다", "Builder 수준이 됐다"], correct: 1, why: "레퍼런스 테스트 통과는 기술 연습이에요. 개발에 쓰지 않은 입력의 독립 검수와 환경별 승인 같은 P단계 통과 기준을 대신하지 않아요."},
      {question: "조직 성숙도가 M4인 회사가 환불 승인 업무를 다뤄요. AI 자율성은 어떻게 정할까요?", options: ["M4이니 A4 자동 실행으로 둔다", "업무 위험에 따라 A1처럼 낮게 둘 수 있다", "성숙도와 같은 숫자로 맞춘다"], correct: 1, why: "일곱 축은 서로 다른 질문이에요. 조직이 성숙해도 고위험 업무는 자율성을 낮게 둘 수 있어요."},
      {question: "자기 진단표의 ‘적용’ 칸에 표시하려면 무엇이 있어야 할까요?", options: ["관련 강의를 끝까지 봤다", "다른 사람이 확인할 수 있는 결과물이나 기록", "해당 도구를 써 본 경험"], correct: 1, why: "각 영역에서 가장 높은 단계가 아니라, 다른 사람이 확인할 결과물과 기록이 있는 단계까지만 현재 수준으로 표시해요."},
    ] },
  { slug: "setup", part: 0, adds: "mock 모드 pytest · 브라우저 실습 · 코드 랩 지도", cover: "automation", title: "실습 환경 준비", summary: "API 키와 GPU 없이 코드 랩을 mock 모드로 한 번 통과시키고, 어떤 실습을 어디서 하는지 확인해요.",
    quizzes: [
      {question: "API 키 없이 labs를 실행하면 어떤 모드로 돌아갈까요?", options: ["실제 모델을 호출하는 live 모드", "기본 mock 모드", "실행할 수 없다"], correct: 1, why: "코드 랩은 기본값이 mock 모드라 API 키나 GPU 없이 테스트를 통과시켜 볼 수 있어요."},
      {question: "직접 구현한 starter 코드로 테스트하려면 어떻게 할까요?", options: ["AX_LAB_TARGET=starter를 붙여 pytest를 실행한다", "solution 폴더를 지운다", "pytest에 --starter 옵션을 준다"], correct: 0, why: "환경 변수 AX_LAB_TARGET=starter를 주면 레퍼런스 구현 대신 starter 코드를 대상으로 같은 테스트를 실행해요."},
      {question: "코드를 설치하지 않는 수강생은 어디서 실습할까요?", options: ["실습을 건너뛴다", "강의 페이지와 연결된 브라우저 실습", "강사 컴퓨터에서만 가능하다"], correct: 1, why: "강의마다 Tier 1 과제와 브라우저 실습이 있어요. 서버나 API 키 없이 같은 판단 과정을 연습해요."},
    ] },
  { slug: "role", version: "v0.1", part: 1, adds: "자동화 경계 · Non-AI 기준선 · 실행 계약", lab: "01-discovery", title: "AX 엔지니어의 역할", summary: "팀에서 챗봇을 만들어 달라고 하면, 무엇부터 물어볼까요?", project: "support",
    quizzes: [{question: "상담팀이 ‘챗봇이 필요해요’라고 했어요. 오늘 가장 먼저 확인할 일은?", options: ["최근 문의를 유형별로 나누고 처리 시간을 잰다", "응답이 가장 빠른 모델을 산다", "모든 문의에 쓸 답변을 한 번에 만든다"], correct: 0, why: "반복되는 일이 메뉴 안내인지, 주문 조회인지, 승인 대기인지에 따라 해결 방법이 달라져요."}] },
  { slug: "analysis", version: "v0.2", part: 1, adds: "명시적 상태 머신 · 승인 대기 병목 분석", lab: "02-process-redesign", title: "업무 분석과 재설계", summary: "반복 작업과 대기 시간을 구분하고 자동화의 효과를 계산해요.", project: "report",
    quizzes: [{question: "하루에 15분을 절약하고 매달 20일 일해요. 월 점검에 1시간이 들면 매달 몇 시간이 남을까요?", options: ["5시간", "4시간", "6시간"], correct: 1, why: "15분 × 20일은 300분이에요. 매달 점검하는 60분을 빼면 240분, 즉 4시간이 남아요."}] },
  { slug: "automation", version: "v0.3", part: 1, adds: "멱등 정산 파이프라인 · DLQ · 원장 대조", lab: "03-reliable-automation", title: "업무 자동화", summary: "스케줄과 웹훅이 늦거나 두 번 와도 파이썬과 SQLite로 보고서를 한 번만 발행해요.", project: "report",
    quizzes: [{question: "같은 주문 번호에 결제 금액이 두 개예요. 최신 변경 시각도 없어요.", options: ["두 금액을 모두 더한다", "마지막 줄을 선택한다", "발행을 멈추고 원본을 대조한다"], correct: 2, why: "행 순서만으로 정정 여부를 알 수 없어요. 원본을 확인할 때까지 이전에 검증한 보고서를 보존해요."}] },
  { slug: "models", version: "v0.4", part: 2, adds: "구조화 출력 · 원문 근거 검증 · Eval 게이트", lab: "04-llm-engineering-eval", title: "LLM 엔지니어링", summary: "Mock 모델 후보 4종과 로컬 Ollama의 분류 결과를 같은 Eval 기준으로 비교해요.", project: "support",
    quizzes: [{question: "모델이 올바른 JSON으로 ‘대신 접수해 주세요’를 ‘안내’로 분류했어요. 어떤 검사에서 잡힐까요?", options: ["정답과 분류 결과 대조", "JSON 문법 검사", "응답 시간 측정"], correct: 0, why: "형식이 정확해도 고객의 의도를 놓칠 수 있어요. 미리 판정한 정답과 비교하면 잘못된 자동 안내를 찾을 수 있어요."}] },
  { slug: "knowledge", version: "v0.6", part: 2, adds: "Hybrid RAG · 검색 전 ACL/시행일 필터", lab: "06-enterprise-rag", title: "사내 지식 시스템", summary: "직원이 열람할 수 있고 해당 날짜에 유효한 근거를 검색해요.", project: "intranet",
    quizzes: [{question: "내년부터 적용할 규정이 검색 1위예요. 올해 출장의 식비 한도는?", options: ["가장 최근 등록 문서를 따른다", "두 금액의 평균을 쓴다", "출장일에 유효하고 열람 가능한 근거를 다시 찾는다"], correct: 2, why: "유사도 순위에는 시행 시점과 열람 권한이 반영되지 않을 수 있어요. 유효한 근거가 없으면 답변을 보류해요."}] },
  { slug: "agents", version: "v0.7", part: 3, adds: "읽기 전용 MCP 서버 · ToolGuard · 예산 제한", lab: "07-agents-and-mcp", title: "AI 에이전트와 도구 호출", summary: "정해진 절차로 충분한 일과 도구 선택이 필요한 일을 구별해요.", project: "tools", extra: "start",
    quizzes: [{question: "반품 방법을 묻는 버튼을 눌렀을 때 필요한 권한은?", options: ["주문 변경", "승인된 도움말 읽기", "고객 파일 내보내기"], correct: 1, why: "안내문을 보여 주는 일에는 주문을 바꿀 이유가 없어요. 정해진 도움말 하나라면 고정된 처리로 충분해요."}] },
  { slug: "workflow", version: "v0.8", part: 3, adds: "체크포인트/재개 · 멱등 복구 · 보상 트랜잭션", lab: "08-hitl-workflows", title: "워크플로우 설계", summary: "승인을 기다리거나 재시도해도 같은 요청이 두 번 처리되지 않게 해요.", project: "approval", extra: "workflow",
    quizzes: [{question: "접수를 요청한 뒤 응답이 끊겼어요. 다음 행동은?", options: ["기존 요청 번호로 처리 결과를 확인한다", "새 요청 번호를 만들어 즉시 다시 접수한다", "바로 실패로 처리하고 고객에게 알린다"], correct: 0, why: "응답을 받지 못해도 상대 시스템에서는 접수가 끝났을 수 있어요. 결과가 불명확하면 확인 전까지 후속 처리를 멈춰요."}] },
  { slug: "enterprise", version: "v0.9", part: 4, adds: "AI 게이트웨이 · PII 마스킹 · RBAC 캐시 격리", lab: "09-enterprise-security", title: "기업 환경과 보안", summary: "내부망과 외부 API 사이에서 데이터가 이동할 수 있는 범위를 설계해요.", project: "intranet", extra: "security",
    quizzes: [{question: "회사 정책상 원문과 처리 기록의 외부 전송이 금지돼요. 모델만 사내에 두면 충분할까요?", options: ["모델 위치만 확인한다", "로그는 전송해도 된다", "검색·저장·로그의 목적지도 함께 확인한다"], correct: 2, why: "모델에 보내는 입력 외에도 검색어, 오류 메시지, 기록에 원문이 남을 수 있어요. 각 단계에서 경계를 확인해요."}] },
  { slug: "local", version: "v0.5", part: 4, adds: "VRAM · KV 캐시 용량 산정 · TCO 손익분기", lab: "05-local-llm-serving", title: "로컬 LLM과 인프라", summary: "모델 크기와 GPU 메모리, 동시 요청 수를 보고 도입 여부를 판단해요.", project: "intranet",
    quizzes: [{question: "가중치가 GPU 메모리에 딱 들어가면 바로 운영할 수 있을까요?", options: ["항상 가능하다", "동시 요청과 긴 입력을 넣어 추가 메모리와 지연을 잰다", "입력 길이는 계산에서 제외한다"], correct: 1, why: "실행 중에는 중간 계산과 이전 토큰의 상태를 담을 공간도 필요해요. 목표 부하에서 측정한 값으로 판단해요."}] },
  { slug: "operations", version: "v1.0", part: 5, adds: "OTel 트레이싱 · 카나리 · 자동 킬스위치", lab: "10-llmops-operations", title: "AX 서비스 운영", summary: "오류와 비용을 비교하고 자동화를 멈추거나 되돌릴 기준을 정해요.", project: "support", extra: "operations",
    quizzes: [{question: "담당자 시간이 둘 다 36분이에요. 오안내 0건이 목표라면 어떤 설정을 다음 검증에 쓸까요?", options: ["오안내 1건, 자동 10건", "오안내 0건, 자동 8건", "자동 건수가 같아질 때까지 기준을 완화한다"], correct: 1, why: "처리량이 높아도 정정 시간이 늘어나면 이득이 없어요. 목표를 만족한 설정도 새로운 문의로 재검증해야 해요."}] },
];
export const axNumber = (index: number) => String(index + 1).padStart(2, "0");
export const coverOf = (lesson: Lesson) => `/ax/covers/${lesson.cover ?? lesson.slug}.jpg`;
