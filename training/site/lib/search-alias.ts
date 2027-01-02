// 찾기에서 한글로 친 도구 이름과 영문 이름을 서로 이어 줘요.
// 강의 제목은 영문(Docker, pandas)이나 한글(파이썬) 한쪽으로만 적혀 있어서, 다른 쪽으로 치면 아무것도 나오지 않았어요.
// 한 줄에 같은 것을 부르는 이름을 모아요. 글에 그중 하나가 있으면 나머지로도 찾아져요.
// ~가 붙은 이름은 다른 뜻으로도 쓰는 말이에요(그래프의 "노드"). 치면 찾아지지만, 글에 있어도 그 도구로 보지 않아요.

const NAMES = [
  "Git|깃",
  "GitHub|깃허브|깃헙",
  "GitHub Actions|깃허브 액션|깃헙 액션",
  "Docker|도커",
  "Docker Compose|도커 컴포즈",
  "Kubernetes|쿠버네티스",
  "React|리액트",
  "Next.js|NextJS|넥스트|넥스트제이에스",
  "JavaScript|자바스크립트|JS",
  "TypeScript|타입스크립트|TS",
  "Python|파이썬|파이선",
  "HTML|에이치티엠엘",
  "CSS|씨에스에스",
  "Tailwind|테일윈드",
  "Node.js|NodeJS|~노드",
  "npm|엔피엠",
  "pandas|판다스",
  "NumPy|넘파이",
  "Matplotlib|맷플롯립|매트플롯립",
  "scikit-learn|사이킷런",
  "Jupyter|주피터",
  "SQL|에스큐엘|시퀄",
  "PostgreSQL|Postgres|포스트그레스|포스트그레",
  "MySQL|마이에스큐엘",
  "Supabase|수파베이스|슈퍼베이스",
  "Firebase|파이어베이스",
  "Redis|레디스",
  "SQLAlchemy|알케미",
  "FastAPI|패스트API|패스트에이피아이",
  "Pydantic|파이단틱",
  "pytest|파이테스트",
  "Playwright|플레이라이트",
  "nginx|엔진엑스",
  "LangChain|랭체인",
  "LangGraph|랭그래프",
  "LangSmith|랭스미스",
  "Ollama|올라마",
  "Claude|클로드",
  "Claude Code|클로드 코드",
  "ChatGPT|챗GPT|챗지피티",
  "OpenAI|오픈AI",
  "Codex|코덱스",
  "RAG|래그",
  "LLM|엘엘엠",
  "API|에이피아이",
  "AWS|아마존 웹 서비스",
  "GCP|구글 클라우드",
  "Bedrock|베드락",
  "Vercel|버셀",
  "Zustand|주스탄드",
  "TanStack Query|탄스택 쿼리|리액트 쿼리|React Query",
  "Recharts|리차트",
  "VS Code|비주얼 스튜디오 코드",
  "Figma|피그마",
].map((line) => line.split("|"));

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
// 영문은 낱말째 맞을 때만 봐요. 그러지 않으면 "digit"에서 git이, "HTTPS"에서 TS가 잡혀요.
// 한글은 뒤에 조사가 붙으니("파이썬으로") 앞만 낱말의 처음인지 봐요.
const finder = (name: string) =>
  /^[\x20-\x7e]+$/.test(name) ? new RegExp(`(?<![a-z0-9])${esc(name)}(?![a-z0-9])`, "i") : new RegExp(`(?<![가-힣a-z0-9])${esc(name)}`, "i");
const TABLE = NAMES.map((names) => ({ names: names.map((n) => n.replace("~", "")), finders: names.filter((n) => !n.startsWith("~")).map(finder) }));

/** 글에 나온 도구의 다른 이름들. 글에 이미 있는 이름은 빼요. 없으면 빈 글자예요. */
export function aliasOf(text: string) {
  const lower = text.toLowerCase();
  const out = new Set<string>();
  for (const { names, finders } of TABLE) {
    if (!finders.some((f) => f.test(text))) continue;
    for (const n of names) if (!lower.includes(n.toLowerCase())) out.add(n);
  }
  return [...out].join(" ");
}
