import ChoiceDemo, { type ChoiceItem } from "./ChoiceDemo";

// 테스트 수는 2026-12-23에 labs/*/tests의 테스트 함수와 매개변수로 셌어요. 합계 116개예요.
const labs: [string, string, number][] = [
  ["01-discovery", "문제 발견과 실행 계약", 8],
  ["02-process-redesign", "업무 분석과 재설계", 24],
  ["03-reliable-automation", "업무 자동화", 9],
  ["04-llm-engineering-eval", "LLM 엔지니어링", 9],
  ["05-local-llm-serving", "로컬 LLM과 인프라", 9],
  ["06-enterprise-rag", "사내 지식 시스템", 10],
  ["07-agents-and-mcp", "AI 에이전트와 도구 호출", 9],
  ["08-hitl-workflows", "워크플로우 설계", 11],
  ["09-enterprise-security", "기업 환경과 보안", 14],
  ["10-llmops-operations", "AX 서비스 운영", 13],
];

const items: ChoiceItem[] = labs.map(([dir, lesson, tests]) => ({
  label: dir,
  verdict: `${lesson} · 테스트 ${tests}개`,
  note: "레퍼런스 구현으로 먼저 통과를 확인하고, starter로 바꿔 직접 채워요.",
  facts: [
    ["레퍼런스 실행", `pytest ${dir}/tests`],
    ["직접 구현 (macOS, Linux, Git Bash)", `AX_LAB_TARGET=starter pytest ${dir}/tests`],
    ["직접 구현 (PowerShell)", `$env:AX_LAB_TARGET = "starter"; pytest ${dir}/tests; Remove-Item Env:AX_LAB_TARGET`],
    ["필요한 것", dir.startsWith("04") ? "Python 3.11+ · pytest (Ollama·상용 API 모드는 로컬 모델이나 키 필요)" : "Python 3.11+ · pytest"],
  ],
}));

export default function Setup() {
  return <ChoiceDemo id="setup" prompt="실행할 코드 랩을 골라 보세요" items={items} footnote="labs 폴더에서 실행해요. 전체 116개는 인자 없이 pytest를 치면 돼요." />;
}
