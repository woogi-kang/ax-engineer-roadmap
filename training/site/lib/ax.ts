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

export type Quiz = { question: string; options: [string, string, string]; correct: number; why: string };
type Lesson = {
  slug: string; title: string; summary: string; project: typeof projects[number]["slug"];
  caseId: string; jobId: string;
  extra?: typeof advanced[number]["slug"]; quiz: Quiz;
};

export const lessonGroups: { title: string; items: Lesson[] }[] = [
  { title: "회사와 업무 환경 파악", items: [
    { slug: "role", title: "AX 엔지니어의 역할", summary: "현업의 요청을 듣고 직접 맡을 일과 담당자에게 확인할 일을 나눠요.", project: "support",
      caseId: "K04", jobId: "J028",
      quiz: {question: "상담팀이 ‘챗봇이 필요해요’라고 했어요. 오늘 가장 먼저 확인할 일은?", options: ["최근 문의를 유형별로 나누고 처리 시간을 잰다", "응답이 가장 빠른 모델을 산다", "모든 문의에 쓸 답변을 한 번에 만든다"], correct: 0, why: "반복되는 일이 메뉴 안내인지, 주문 조회인지, 승인 대기인지에 따라 해결 방법이 달라져요."} },
    { slug: "environment", title: "기업 IT 환경 조사", summary: "ERP와 계산표, 메신저에 적힌 매출이 다를 때 어디를 기준으로 삼을까요?", project: "report",
      caseId: "K05", jobId: "J010",
      quiz: {question: "ERP에서 매출을 확정하고 영업팀이 계획서에서 목표를 정해요. 달성률을 계산하려면 무엇을 확인할까요?", options: ["가장 최근에 수정한 파일 하나", "실적과 목표 각각의 원본과 집계 기간", "두 문서 중 합계가 더 큰 쪽"], correct: 1, why: "실적과 목표를 확정하는 사람이 달라요. 각 원본의 승인 여부와 기간, 단위가 맞는지 확인해요."} },
    { slug: "adoption", title: "조직의 AI 활용 현황 진단", summary: "회사가 지급한 계정 수와 실제로 업무에 쓴 결과를 구분해요.", project: "support",
      caseId: "FG05", jobId: "J016",
      quiz: {question: "팀 전원이 지난주 AI에 접속했어요. 업무에 도움이 됐는지 어떻게 알아볼까요?", options: ["로그인 횟수를 더해요", "구독한 계정 수를 세요", "같은 업무에서 검수 후 쓴 결과와 총 작업 시간을 비교해요"], correct: 2, why: "접속 기록만으로는 초안을 얼마나 고쳤는지 몰라요. 담당자가 채택한 결과와 검수 시간도 함께 봐요."} },
    { slug: "enterprise", title: "기업 보안과 데이터 사용 정책", summary: "회사 계정으로 기밀 자료를 첨부해도 될까요? 파일과 처리 기록의 이동 경로를 확인해요.", project: "intranet", extra: "security",
      caseId: "FK03", jobId: "J035",
      quiz: {question: "회사 정책상 원문과 처리 기록의 외부 전송이 금지돼요. 모델만 사내에 두면 충분할까요?", options: ["모델 위치만 확인한다", "로그는 전송해도 된다", "검색·저장·로그의 목적지도 함께 확인한다"], correct: 2, why: "모델에 보내는 입력 외에도 검색어, 오류 메시지, 기록에 원문이 남을 수 있어요. 각 단계에서 경계를 확인해요."} },
  ] },
  { title: "과제와 도구 선택", items: [
    { slug: "analysis", title: "현업 인터뷰와 업무 분석", summary: "담당자의 하루를 따라가며 반복 작업과 대기 시간을 구분해요.", project: "report",
      caseId: "K12", jobId: "J009",
      quiz: {question: "하루에 15분을 절약하고 매달 20일 일해요. 월 점검에 1시간이 들면 매달 몇 시간이 남을까요?", options: ["5시간", "4시간", "6시간"], correct: 1, why: "15분 × 20일은 300분이에요. 매달 점검하는 60분을 빼면 240분, 즉 4시간이 남아요."} },
    { slug: "priority", title: "AX 과제 발굴과 우선순위", summary: "여러 팀의 요청 중 이번 주에 시험할 일과 나머지를 보류할 이유를 정해요.", project: "report",
      caseId: "G06", jobId: "J032",
      quiz: {question: "가장 많은 시간을 아낄 것 같은 업무의 자료 사용 범위가 아직 불분명해요. 이번 주에는 어떻게 할까요?", options: ["승인된 범위에서 비교 가능한 후보를 시험하고 미확인 조건은 담당자에게 물어봐요", "예상 절감 시간이 크니 원본을 바로 연결해요", "모든 팀의 요청을 취소해요"], correct: 0, why: "확인할 담당자와 다시 검토할 시점을 정해 두면 조건이 바뀌었을 때 후보를 다시 비교할 수 있어요."} },
    { slug: "models", title: "AI 서비스와 모델 선정", summary: "상품 이미지, 코드, 고객 문의에 맞는 평가 기준을 세우고 모델을 비교해요.", project: "support", extra: "start",
      caseId: "G10", jobId: "J001",
      quiz: {question: "모델이 올바른 JSON으로 ‘대신 접수해 주세요’를 ‘안내’로 분류했어요. 어떤 검사에서 잡힐까요?", options: ["정답과 분류 결과 대조", "JSON 문법 검사", "응답 시간 측정"], correct: 0, why: "형식이 정확해도 고객의 의도를 놓칠 수 있어요. 미리 판정한 정답과 비교하면 잘못된 자동 안내를 찾을 수 있어요."} },
    { slug: "sourcing", title: "기존 도구 활용과 구매, 자체 개발", summary: "이미 쓰는 기능과 새 솔루션, 직접 만드는 방법을 비용과 운영 부담으로 비교해요.", project: "report",
      caseId: "G17", jobId: "J006",
      quiz: {question: "지금 쓰는 서비스에 원하는 알림 기능이 있어요. 직접 개발하기 전에 무엇을 확인할까요?", options: ["새 서비스의 기능 개수", "기존 계약에서 쓸 수 있는 범위와 예외 처리 방법", "가장 저렴한 모델의 단가"], correct: 1, why: "이미 비용을 내는 기능으로 필요한 조건과 권한을 충족하는지 먼저 시험하면 추가 개발이 필요한 부분이 보여요."} },
  ] },
  { title: "시스템 설계와 구현", items: [
    { slug: "automation", title: "업무 자동화와 시스템 연동", summary: "스케줄과 웹훅에서 시작해 API와 파이썬으로 보고서를 만들어요.", project: "report",
      caseId: "K14", jobId: "J003",
      quiz: {question: "같은 주문 번호에 결제 금액이 두 개예요. 최신 변경 시각도 없어요.", options: ["두 금액을 모두 더한다", "마지막 줄을 선택한다", "발행을 멈추고 원본을 대조한다"], correct: 2, why: "행 순서만으로 정정 여부를 알 수 없어요. 원본을 확인할 때까지 이전에 검증한 보고서를 보존해요."} },
    { slug: "knowledge", title: "사내 지식 검색과 RAG", summary: "직원이 열람할 수 있고 해당 날짜에 유효한 근거를 검색해요.", project: "intranet", extra: "security",
      caseId: "K13", jobId: "J036",
      quiz: {question: "내년부터 적용할 규정이 검색 1위예요. 올해 출장의 식비 한도는?", options: ["가장 최근 등록 문서를 따른다", "두 금액의 평균을 쓴다", "출장일에 유효하고 열람 가능한 근거를 다시 찾는다"], correct: 2, why: "유사도 순위에는 시행 시점과 열람 권한이 반영되지 않을 수 있어요. 유효한 근거가 없으면 답변을 보류해요."} },
    { slug: "agents", title: "AI 에이전트와 도구 호출", summary: "정해진 절차로 충분한 일과 도구 선택이 필요한 일을 구별해요.", project: "support", extra: "workflow",
      caseId: "G02", jobId: "J002",
      quiz: {question: "반품 방법을 묻는 버튼을 눌렀을 때 필요한 권한은?", options: ["주문 변경", "승인된 도움말 읽기", "고객 파일 내보내기"], correct: 1, why: "안내문을 보여 주는 일에는 주문을 바꿀 이유가 없어요. 정해진 도움말 하나라면 고정된 처리로 충분해요."} },
    { slug: "workflow", title: "승인과 예외를 다루는 워크플로우", summary: "승인을 기다리거나 재시도해도 같은 요청이 두 번 처리되지 않게 해요.", project: "support", extra: "workflow",
      caseId: "G21", jobId: "J013",
      quiz: {question: "접수를 요청한 뒤 응답이 끊겼어요. 다음 행동은?", options: ["기존 요청 번호로 처리 결과를 확인한다", "새 요청 번호를 만들어 즉시 다시 접수한다", "바로 실패로 처리하고 고객에게 알린다"], correct: 0, why: "응답을 받지 못해도 상대 시스템에서는 접수가 끝났을 수 있어요. 결과가 불명확하면 확인 전까지 후속 처리를 멈춰요."} },
    { slug: "local", title: "로컬 LLM과 기업 인프라", summary: "모델 크기와 GPU 메모리, 동시 요청 수를 보고 도입 여부를 판단해요.", project: "intranet",
      caseId: "G22", jobId: "J004",
      quiz: {question: "가중치가 GPU 메모리에 딱 들어가면 바로 운영할 수 있을까요?", options: ["항상 가능하다", "동시 요청과 긴 입력을 넣어 추가 메모리와 지연을 잰다", "입력 길이는 계산에서 제외한다"], correct: 1, why: "실행 중에는 중간 계산과 이전 토큰의 상태를 담을 공간도 필요해요. 목표 부하에서 측정한 값으로 판단해요."} },
  ] },
  { title: "효과 검증과 확산", items: [
    { slug: "operations", title: "도입 효과 검증과 운영", summary: "오류와 비용을 비교하고 자동화를 멈추거나 되돌릴 기준을 정해요.", project: "support", extra: "operations",
      caseId: "FG02", jobId: "J007",
      quiz: {question: "담당자 시간이 둘 다 36분이에요. 오안내 0건이 목표라면 어떤 설정을 다음 검증에 쓸까요?", options: ["오안내 1건, 자동 10건", "오안내 0건, 자동 8건", "자동 건수가 같아질 때까지 기준을 완화한다"], correct: 1, why: "처리량이 높아도 정정 시간이 늘어나면 이득이 없어요. 목표를 만족한 설정도 새로운 문의로 재검증해야 해요."} },
    { slug: "rollout", title: "사내 교육과 조직 확산", summary: "다른 부서에서도 쓸 수 있도록 담당자와 검수 절차를 정하고 인수인계를 연습해요.", project: "support", extra: "operations",
      caseId: "G24", jobId: "J021",
      quiz: {question: "새 팀이 기존 팀과 다른 고객군을 담당해요. 교육 후 첫 적용을 어떻게 시작할까요?", options: ["기존 팀 계정을 함께 써요", "첫날부터 모든 고객에게 자동 발송해요", "새 팀의 권한으로 예외 처리를 연습하고 검수자가 결과를 대조해요"], correct: 2, why: "팀마다 열람 가능한 정보와 예외 기준이 달라요. 실수를 발견하고 기존 절차로 돌아갈 수 있는지도 연습해요."} },
  ] },
];
export const lessons = lessonGroups.flatMap(group => group.items);
export const axNumber = (index: number) => String(index + 1).padStart(2, "0");
