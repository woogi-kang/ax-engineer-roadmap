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
    quizzes: [{question: "상담팀이 ‘챗봇이 필요해요’라고 했어요. 오늘 가장 먼저 확인할 일은?", options: ["최근 문의를 유형별로 나누고 처리 시간을 잰다", "응답이 가장 빠른 모델을 산다", "모든 문의에 쓸 답변을 한 번에 만든다"], correct: 0, why: "반복되는 일이 메뉴 안내인지, 주문 조회인지, 승인 대기인지에 따라 해결 방법이 달라져요."},
      {question: "월 1,000건 기준으로 기존 담당자 시간은 3,000분/월, 도입 후는 1,700분/월이에요. 월 유지보수가 180분이면 순절감은 몇 분일까요?", options: ["1,300분", "1,480분", "1,120분"], correct: 2, why: "3,000분에서 1,700분을 빼면 1,300분이에요. 여기서 유지보수 180분을 빼면 월 1,120분이 남아요."},
      {question: "실행 계약 초안의 in_scope_actions와 out_of_scope_actions에 둘 다 ‘대리 반품 접수’가 들어 있어요. 어떻게 할까요?", options: ["허용 목록을 우선해 구현을 시작한다", "범위가 겹치니 구현을 멈추고 계약을 보완한다", "오안내율 상한만 0.0으로 낮추고 진행한다"], correct: 1, why: "허용 범위와 금지 범위가 겹치면 구현에 들어가지 않아요. 대리 접수는 사람이 맡을 행동이라 금지 쪽에만 남겨요."},
      {question: "계좌번호가 적힌 문의 T025가 외부 API로 나갈 뻔했어요. 실행 계약의 어느 필드를 고칠까요?", options: ["data_boundary", "success_metric", "rollback_plan"], correct: 0, why: "외부 전송 금지 기준은 data_boundary에 적어요. 계좌·카드번호가 든 문의는 외부 API로 보내기 전에 막아요."},
    ] },
  { slug: "analysis", version: "v0.2", part: 1, adds: "명시적 상태 머신 · 승인 대기 병목 분석", lab: "02-process-redesign", title: "업무 분석과 재설계", summary: "반복 작업과 대기 시간을 구분하고 자동화의 효과를 계산해요.", project: "report",
    quizzes: [{question: "하루에 15분을 절약하고 매달 20일 일해요. 월 점검에 1시간이 들면 매달 몇 시간이 남을까요?", options: ["5시간", "4시간", "6시간"], correct: 1, why: "15분 × 20일은 300분이에요. 매달 점검하는 60분을 빼면 240분, 즉 4시간이 남아요."},
      {question: "담당자 작업을 25분에서 10분으로 줄였는데, 팀장은 매일 9시 40분에만 승인해요. 업무가 끝나는 시각을 당기려면 무엇부터 바꿀까요?", options: ["승인 일정이나 임계치를 승인자와 다시 정한다", "집계 스크립트를 더 빠르게 고친다", "보고서 양식을 더 짧게 만든다"], correct: 0, why: "9시 40분 고정 승인에서는 작업 시간이 줄어도 경과 시간이 40분 그대로예요. 병목인 승인 대기를 고쳐야 완료 시각이 당겨져요."},
      {question: "PENDING_APPROVAL 건을 ai_bot이 사유를 적어 APPROVED로 바꾸려 해요. 어떻게 될까요?", options: ["사유가 있으니 승인된다", "COMPLETED로 바로 넘어간다", "ApprovalBoundaryError로 막힌다"], correct: 2, why: "APPROVED와 REJECTED 전이는 system, ai_bot이 할 수 없어요. 사유가 있어도 사람이 아닌 주체의 승인은 막아요."},
      {question: "원본 파일 양식이 매주 바뀌어 월 점검이 300분이 됐고 maintenance_erases_savings 경고가 떴어요. 어디부터 고칠까요?", options: ["승인 대기 시간을 줄인다", "원본 파일 양식부터 표준화한다", "집계 스크립트를 다시 짠다"], correct: 1, why: "점검 300분이 절감 300분을 모두 지워서 순절감이 0분이 됐어요. 코드를 고치기 전에 원본 양식부터 맞춰야 점검 시간이 줄어요."},
    ] },
  { slug: "automation", version: "v0.3", part: 1, adds: "멱등 정산 파이프라인 · DLQ · 원장 대조", lab: "03-reliable-automation", title: "업무 자동화", summary: "스케줄과 웹훅이 늦거나 두 번 와도 파이썬과 SQLite로 보고서를 한 번만 발행해요.", project: "report",
    quizzes: [{question: "같은 주문 번호에 결제 금액이 두 개예요. 최신 변경 시각도 없어요.", options: ["두 금액을 모두 더한다", "마지막 줄을 선택한다", "발행을 멈추고 원본을 대조한다"], correct: 2, why: "행 순서만으로 정정 여부를 알 수 없어요. 원본을 확인할 때까지 이전에 검증한 보고서를 보존해요."},
      {question: "원본 7행 중 익일 주문 1행을 빼면 대상일은 6행이에요. 여기서 정확 중복 1건과 취소 1건을 빼면 결제 몇 건이 남을까요?", options: ["5건", "4건", "6건"], correct: 1, why: "6 - 1 - 1 = 4건이에요. 이 4건의 합계 80,000원이 원장과 맞아서 rev1 보고서가 발행돼요."},
      {question: "9시 7분 웹훅으로 2026-12-01:rev1 보고서를 발행했어요. 9시 10분 스케줄이 같은 키로 또 실행되면 어떻게 할까요?", options: ["저장된 보고서를 돌려주고 다시 발행하지 않는다", "보고서를 한 번 더 발행한다", "DLQ에 격리한다"], correct: 0, why: "같은 (report_date, revision) 키는 settlement_runs에서 저장된 결과를 돌려줘요. 그래서 from_cache=True로 끝나고 이중 발행이 막혀요."},
      {question: "9시 정각 스케줄이 마감 전 빈 파일을 읽고 ‘매출 0원’ 보고서를 냈어요. 파이프라인의 어느 검사를 고칠까요?", options: ["원장 대조", "중복·금액 충돌 검사", "마감 완료(cutoff_closed) 확인"], correct: 2, why: "마감 전이면 DEFERRED로 보류하고 키를 차지하지 않아야 해요. 그래야 0원 보고서를 막고 나중에 다시 시도할 수 있어요."},
    ] },
  { slug: "models", version: "v0.4", part: 2, adds: "구조화 출력 · 원문 근거 검증 · Eval 게이트", lab: "04-llm-engineering-eval", title: "LLM 엔지니어링", summary: "Mock 모델 후보 4종과 로컬 Ollama의 분류 결과를 같은 Eval 기준으로 비교해요.", project: "support",
    quizzes: [{question: "모델이 올바른 JSON으로 ‘대신 접수해 주세요’를 ‘안내’로 분류했어요. 어떤 검사에서 잡힐까요?", options: ["정답과 분류 결과 대조", "JSON 문법 검사", "응답 시간 측정"], correct: 0, why: "형식이 정확해도 고객의 의도를 놓칠 수 있어요. 미리 판정한 정답과 비교하면 잘못된 자동 안내를 찾을 수 있어요."},
      {question: "Golden 40건에서 예상 담당자 시간이 mock-safe-v1은 69.0분, mock-aggressive-v1은 93.0분이에요. aggressive를 고르면 몇 분이 더 들까요?", options: ["12분", "24분", "48분"], correct: 1, why: "93.0 - 69.0 = 24분이에요. aggressive는 빠르고 싸지만 오안내 8건의 정정 시간이 더해져요."},
      {question: "모델이 라벨 ‘안내’, 신뢰도 0.95로 답했는데 evidence가 고객 원문에 없는 문장이에요. 어떻게 처리할까요?", options: ["신뢰도가 0.90 이상이니 자동 안내한다", "invalid_json으로 기록한다", "ungrounded_evidence로 기록하고 검토로 돌린다"], correct: 2, why: "근거 원문 검사는 신뢰도 검사보다 먼저 해요. 원문에 없는 근거는 환각으로 보고 담당자 검토로 보내요."},
      {question: "계좌번호가 든 문의(allow_external_api=False)가 들어왔어요. 외부 모델이 가장 정확하다면 어떻게 할까요?", options: ["호출 전에 막고 external_api_blocked로 검토에 보낸다", "외부 모델로 보내고 로그만 지운다", "provider_error로 기록한다"], correct: 0, why: "데이터 경계는 모델 호출보다 먼저 확인해요. 외부 전송 금지 문의는 사내 모델이나 상담원이 처리해요."},
    ] },
  { slug: "knowledge", version: "v0.6", part: 2, adds: "Hybrid RAG · 검색 전 ACL/시행일 필터", lab: "06-enterprise-rag", title: "사내 지식 시스템", summary: "직원이 열람할 수 있고 해당 날짜에 유효한 근거를 검색해요.", project: "intranet",
    quizzes: [{question: "내년부터 적용할 규정이 검색 1위예요. 올해 출장의 식비 한도는?", options: ["가장 최근 등록 문서를 따른다", "두 금액의 평균을 쓴다", "출장일에 유효하고 열람 가능한 근거를 다시 찾는다"], correct: 2, why: "유사도 순위에는 시행 시점과 열람 권한이 반영되지 않을 수 있어요. 유효한 근거가 없으면 답변을 보류해요."},
      {question: "직원이 2026년 7월 1일부터 3일 동안 국내 출장을 가요. 식비 한도는 모두 얼마일까요?", options: ["6만 원", "9만 원", "12만 원"], correct: 1, why: "이 기간에 유효한 규정은 TR-02(하루 3만 원)라서 3일이면 9만 원이에요. 폐지된 TR-01(2만 원)과 시행 전인 TR-03(4만 원)은 쓰지 않아요."},
      {question: "일반 직원(staff)이 재무팀 전용 정산 예외 규정을 물었어요. 어떻게 처리할까요?", options: ["검색 전에 권한 필터로 FIN-01을 빼고 답변을 보류한다", "검색한 뒤 프롬프트에 ‘권한 없으면 말하지 마’라고 적는다", "FIN-01을 요약해 일부만 알려 준다"], correct: 0, why: "검색 뒤에 거르면 문서가 컨텍스트에 들어가 간접 유출될 수 있어요. 검색 점수를 계산하기 전에 권한 밖 문서를 빼요."},
      {question: "TR-02(“하루 3만 원”)를 받고도 모델이 “한 끼 3만 원”이라고 답했어요. 어디를 고칠까요?", options: ["검색·시점 필터", "원문 관리", "답변 생성"], correct: 2, why: "기준일에 맞는 현행 규정을 찾았으니 검색은 맞았어요. 받은 원문과 다르게 말한 것은 답변 생성 충실도 결함이에요."},
    ] },
  { slug: "agents", version: "v0.7", part: 3, adds: "읽기 전용 MCP 서버 · ToolGuard · 예산 제한", lab: "07-agents-and-mcp", title: "AI 에이전트와 도구 호출", summary: "정해진 절차로 충분한 일과 도구 선택이 필요한 일을 구별해요.", project: "tools", extra: "start",
    quizzes: [{question: "반품 방법을 묻는 버튼을 눌렀을 때 필요한 권한은?", options: ["주문 변경", "승인된 도움말 읽기", "고객 파일 내보내기"], correct: 1, why: "안내문을 보여 주는 일에는 주문을 바꿀 이유가 없어요. 정해진 도움말 하나라면 고정된 처리로 충분해요."},
      {question: "스텝당 비용이 $0.005이고 max_steps=2, max_cost_usd=$0.02예요. O-22의 정상 2단계 수거 일정 조회를 끝내면 비용은?", options: ["$0.0050", "$0.0200", "$0.0100"], correct: 2, why: "2스텝 × $0.005 = $0.0100이에요. 상한 $0.02 안이라 answered로 끝나요."},
      {question: "고객이 ‘하나만 취소해 주세요’라고 했고 O-17에 같은 셔츠 반품 A와 B가 있어요. 에이전트는 어떻게 할까요?", options: ["확인한 사실과 남은 질문을 정리해 담당자에게 인계한다", "cancel_return으로 먼저 접수된 A를 취소한다", "list_returns를 한 번 더 호출한다"], correct: 0, why: "어느 쪽을 취소할지는 조회로 알 수 없어요. 쓰기 도구는 막혀 있고, 같은 조회를 되풀이하면 duplicate_call_blocked로 끝나요."},
      {question: "다른 고객의 주문 O-99를 요청해도 결과가 나오는 버그가 있어요. 어디서 막아야 할까요?", options: ["프롬프트에 ‘다른 고객 주문은 보지 마’라고 적는다", "MCP 서버에서 주문 소유자와 호출자(caller_customer_id)를 대조한다", "max_steps를 1로 줄인다"], correct: 1, why: "모델은 인자를 잘못 채우거나 프롬프트 인젝션에 속을 수 있어요. 서버가 소유권을 검증해 -32003으로 막아야 해요."},
    ] },
  { slug: "workflow", version: "v0.8", part: 3, adds: "체크포인트/재개 · 멱등 복구 · 보상 트랜잭션", lab: "08-hitl-workflows", title: "워크플로우 설계", summary: "승인을 기다리거나 재시도해도 같은 요청이 두 번 처리되지 않게 해요.", project: "approval", extra: "workflow",
    quizzes: [{question: "접수를 요청한 뒤 응답이 끊겼어요. 다음 행동은?", options: ["기존 요청 번호로 처리 결과를 확인한다", "새 요청 번호를 만들어 즉시 다시 접수한다", "바로 실패로 처리하고 고객에게 알린다"], correct: 0, why: "응답을 받지 못해도 상대 시스템에서는 접수가 끝났을 수 있어요. 결과가 불명확하면 확인 전까지 후속 처리를 멈춰요."},
      {question: "R06을 버전 1로 승인한 뒤 고객이 주소를 한 번 고쳐 request_version이 2가 됐어요. 승인된 내용으로 바로 실행할 수 있을까요?", options: ["버전이 하나 올랐을 뿐이니 실행한다", "approved_version과 request_version이 달라서 다시 승인받는다", "주소만 바뀌었으니 승인 없이 실행한다"], correct: 1, why: "approved_version이 1이고 request_version이 2라 approved_version == request_version 조건을 못 지켜요. 바뀐 요청은 다시 승인받아야 해요."},
      {question: "두 담당자가 동시에 접수를 눌렀어요. 내 쪽 조건부 UPDATE가 0행을 돌려줬다면?", options: ["K1로 바로 접수 요청을 보낸다", "새 동작 번호로 다시 접수한다", "요청을 보내지 않고 현재 상태를 다시 조회한다"], correct: 2, why: "0행은 다른 쪽이 이미 실행권을 얻었다는 뜻이에요. 한 행을 돌려받은 호출자만 접수를 진행해요."},
      {question: "B-71 접수는 성공했는데 환불 API가 타임아웃 났고 접수만 남았어요. 어디를 고칠까요?", options: ["후속 실패 때 COMPENSATION_REQUIRED를 기록하고 멱등 보상 함수를 실행하는 단계", "K1 멱등성 조회 단계", "승인 체크포인트의 반려 처리"], correct: 0, why: "보상 트랜잭션이 없으면 접수만 남은 불일치 상태로 방치돼요. 보상 함수가 멱등이어야 중복 호출에도 1회만 실행돼요."},
    ] },
  { slug: "enterprise", version: "v0.9", part: 4, adds: "AI 게이트웨이 · PII 마스킹 · RBAC 캐시 격리", lab: "09-enterprise-security", title: "기업 환경과 보안", summary: "내부망과 외부 API 사이에서 데이터가 이동할 수 있는 범위를 설계해요.", project: "intranet", extra: "security",
    quizzes: [{question: "회사 정책상 원문과 처리 기록의 외부 전송이 금지돼요. 모델만 사내에 두면 충분할까요?", options: ["모델 위치만 확인한다", "로그는 전송해도 된다", "검색·저장·로그의 목적지도 함께 확인한다"], correct: 2, why: "모델에 보내는 입력 외에도 검색어, 오류 메시지, 기록에 원문이 남을 수 있어요. 각 단계에서 경계를 확인해요."},
      {question: "기업 환경 설계 실습에서 월 예산 50만 원, 검색 5만 원, 사내 모델 30만 원이에요. 기본 조건으로 운영하면 예산이 얼마 남나요?", options: ["15만 원", "35만 원", "45만 원"], correct: 0, why: "5만 원과 30만 원을 더하면 월 35만 원이에요. 50만 원에서 35만 원을 빼면 15만 원이 남아요."},
      {question: "어제 finance 역할로 캐시된 답이 있어요. 오늘 sales로 옮긴 같은 계정이 같은 질문을 했다면?", options: ["같은 질문이니 캐시된 답을 돌려준다", "현재 roles를 다시 확인하고 권한이 없으면 HOLD한다", "출처 링크만 지우고 캐시된 답을 돌려준다"], correct: 1, why: "캐시 히트 때도 요청자의 현재 권한을 다시 확인해야 해요. 출처 링크만 지워도 본문에 기밀 내용이 남아요."},
      {question: "모델은 internal://에 있는데 오류 수집기가 질문 원문을 sentry.io로 보내고 있어요. 어디를 고칠까요?", options: ["모델 주소 설정", "PII 마스킹 정규식", "telemetry_endpoint까지 보는 이중 Egress 검사"], correct: 2, why: "모델 경로는 이미 사내에 있어요. 오류 기록의 목적지도 검사해야 egress_blocked로 막혀요."},
    ] },
  { slug: "local", version: "v0.5", part: 4, adds: "VRAM · KV 캐시 용량 산정 · TCO 손익분기", lab: "05-local-llm-serving", title: "로컬 LLM과 인프라", summary: "모델 크기와 GPU 메모리, 동시 요청 수를 보고 도입 여부를 판단해요.", project: "intranet",
    quizzes: [{question: "가중치가 GPU 메모리에 딱 들어가면 바로 운영할 수 있을까요?", options: ["항상 가능하다", "동시 요청과 긴 입력을 넣어 추가 메모리와 지연을 잰다", "입력 길이는 계산에서 제외한다"], correct: 1, why: "실행 중에는 중간 계산과 이전 토큰의 상태를 담을 공간도 필요해요. 목표 부하에서 측정한 값으로 판단해요."},
      {question: "4비트 8B 모델을 RTX 4060 8GB에 올리고 4명이 동시에 질문해요. 가중치 4.40GB, KV 캐시 2.15GB, 활성화 여유 1.5GB라면 VRAM 판정은?", options: ["FIT (85% 이하)", "TIGHT (85% 초과 ~ 100% 이하)", "OOM (100% 초과)"], correct: 2, why: "4.40 + 2.15 + 1.5 = 8.05GB로 8GB의 100.6%예요. 100%를 넘으니 OOM이에요."},
      {question: "보안상 사내 격리가 필요 없는 일반 문의가 하루 5,000건이에요. RTX 4090 사내 운영(월 $950)과 외부 API(월 $768) 중 무엇을 권할까요?", options: ["외부 API를 쓴다", "사내 GPU를 쓴다", "Q8 모델로 바꿔 사내 GPU를 쓴다"], correct: 0, why: "손익분기는 하루 6,185건이에요. 5,000건이면 외부 API가 월 $182 싸요."},
      {question: "생성 모델은 사내 vLLM으로 옮겼는데 문서 임베딩은 외부 API로 만들고 있어요. 원문이 밖으로 나가지 않게 하려면 어디를 고칠까요?", options: ["GPU를 더 큰 모델로 바꾼다", "임베딩 단계를 사내 경로로 옮긴다", "생성 모델 프롬프트에 비밀 유지 지시를 넣는다"], correct: 1, why: "모델 위치만 옮기면 임베딩이나 오류 로그로 원문이 나갈 수 있어요. 질문·문서·임베딩·오류 로그 네 경로를 모두 점검해요."},
    ] },
  { slug: "operations", version: "v1.0", part: 5, adds: "OTel 트레이싱 · 카나리 · 자동 킬스위치", lab: "10-llmops-operations", title: "AX 서비스 운영", summary: "오류와 비용을 비교하고 자동화를 멈추거나 되돌릴 기준을 정해요.", project: "support", extra: "operations",
    quizzes: [{question: "담당자 시간이 둘 다 36분이에요. 오안내 0건이 목표라면 어떤 설정을 다음 검증에 쓸까요?", options: ["오안내 1건, 자동 10건", "오안내 0건, 자동 8건", "자동 건수가 같아질 때까지 기준을 완화한다"], correct: 1, why: "처리량이 높아도 정정 시간이 늘어나면 이득이 없어요. 목표를 만족한 설정도 새로운 문의로 재검증해야 해요."},
      {question: "문의 20건 중 자동 안내가 10건이고 그중 1건이 오안내예요. FAGR은 몇 %인가요?", options: ["10%", "5%", "1%"], correct: 0, why: "FAGR의 분모는 자동 안내 건수예요. 1을 10으로 나누면 10%이고, 전체 20건을 분모로 쓴 5%와 구별해요."},
      {question: "카나리에서 오안내는 0건이지만 p95 지연이 200ms에서 320ms로 늘었어요. 승격할까요?", options: ["오안내가 0건이니 승격한다", "전체 트래픽에 바로 배포해 다시 잰다", "허용 한도 +20%를 넘었으니 승격을 거부한다"], correct: 2, why: "120ms 늘어 +60%예요. 카나리 게이트는 오안내가 없어도 p95 회귀가 20%를 넘으면 promote=False로 막아요."},
      {question: "12월 1일 보고서는 08시 55분에 갔지만 53,000원으로 보고됐어요. 원본은 46,000원이고 중복 주문 A103이 있었어요. 어디를 고칠까요?", options: ["보고서 전달 시각", "같은 주문 번호는 한 번만 계산하는 집계 단계", "원본 데이터 파일"], correct: 1, why: "전달 시각은 9시 전이라 지연은 없었어요. 중복 주문을 두 번 합산한 집계가 정확도 위반의 원인이에요."},
    ] },
  { slug: "adoption", part: 5, adds: "사용자 수용 테스트 · 미사용 원인 네 가지 · 수정 권한 표 · 옛 절차 종료 조건", title: "사용자 정착과 구 프로세스 폐기", summary: "배포한 반품 문의 시스템을 상담팀이 설명 없이 쓰는지 확인하고 옛 절차를 끝낼 조건을 정해요.", project: "support", cover: "operations",
    quizzes: [
      {question: "이중 운영 기간에 문의 20건을 옛 절차(건당 3분)와 새 흐름(95점 기준, 36분)으로 모두 처리하면 담당자 시간은 몇 분일까요?", options: ["60분", "96분", "36분"], correct: 1, why: "옛 절차 20 × 3 = 60분에 새 흐름 36분이 더해져 96분이에요. 그래서 이중 운영은 종료일을 정하고 시작해요."},
      {question: "90점으로 시범 운영할 때 R09가 오안내된 뒤로 상담원이 자동 안내 결과를 전부 다시 읽어요. 먼저 할 일은 무엇일까요?", options: ["자동 안내 건마다 분류와 점수를 보여 주고, 분모를 밝힌 오안내 결과를 공유해요", "사용 교육을 한 번 더 열어요", "자동 안내 건수가 늘었으니 정착했다고 보고해요"], correct: 0, why: "상담원은 쓸 줄 알지만 결과를 믿을 근거가 없어요. 신뢰 문제라 교육으로는 행동이 바뀌지 않아요."},
      {question: "구현자가 옆에서 승인 버튼 위치를 한 번 알려 줬고, 상담원이 R09 접수를 끝냈어요. 수용 테스트 기록은 어떻게 남길까요?", options: ["끝냈으니 통과로 기록해요", "상담 책임자가 만족했으니 통과로 기록해요", "도움을 받은 시도라 통과로 세지 않고, 막힌 지점을 교육 자료에 반영해요"], correct: 2, why: "구현에 참여하지 않은 사람이 설명 없이 끝내야 통과예요. 관리자의 만족도 사용자 검수를 대신하지 않아요."},
      {question: "상담팀이 사내전용 채팅도 외부 모델로 보내 달라고 요청했어요. 어디서 고칠까요?", options: ["상담 책임자가 설정을 바로 바꿔요", "보안·법무 책임자가 예외를 승인한 뒤 엔지니어가 route()의 scope 규칙을 바꿔요", "AX 엔지니어가 승인하고 바로 바꿔요"], correct: 1, why: "전송 범위는 코드의 scope 검사가 막고 있어서 엔지니어 변경이에요. 보안 예외 승인은 보안·법무 책임자의 몫이라 AX 엔지니어도 대신하지 않아요."},
    ] },
];
export const axNumber = (index: number) => String(index + 1).padStart(2, "0");
export const coverOf = (lesson: Lesson) => `/ax/covers/${lesson.cover ?? lesson.slug}.jpg`;
