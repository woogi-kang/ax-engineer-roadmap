import type { Chapter, Extra, TrackKey } from "./content";
import { chapterLogos, extraLogos, LOGOS, type LogoKey } from "./logos";

export type Subject = "all" | TrackKey | "html" | "data" | "ml" | "js";
export const subjects: { key: Subject; name: string; logo?: LogoKey }[] = [
  { key: "all", name: "전체" },
  { key: "term", name: "터미널", logo: "terminal" },
  { key: "git", name: "Git", logo: "git" },
  { key: "gh", name: "GitHub", logo: "github" },
  { key: "py", name: "파이썬", logo: "python" },
  { key: "docker", name: "Docker", logo: "docker" },
  { key: "db", name: "DB · SQL", logo: "postgresql" },
  { key: "data", name: "데이터 분석", logo: "numpy" },
  { key: "ml", name: "머신러닝", logo: "sklearn" },
  { key: "html", name: "HTML·CSS", logo: "html" },
  { key: "js", name: "JavaScript", logo: "js" },
  { key: "react", name: "React", logo: "react" },
  { key: "nextjs", name: "Next.js", logo: "nextjs" },
  { key: "supabase", name: "Supabase", logo: "supabase" },
  { key: "firebase", name: "Firebase", logo: "firebase" },
  { key: "fastapi", name: "FastAPI", logo: "fastapi" },
  { key: "ai", name: "AI · LLM", logo: "python" },
  { key: "cloud", name: "AWS · GCP", logo: "cloud" },
];

const aliases: Record<LogoKey, string> = {
  terminal: "terminal bash 셸", git: "깃", github: "깃허브 깃허브CLI", uv: "유브이",
  jupyter: "주피터", python: "파이썬", docker: "도커", nginx: "엔진엑스 엔지닉스",
  database: "db sql", mysql: "db 데이터베이스 마이SQL 마이에스큐엘",
  postgresql: "db 데이터베이스 postgres 포스트그레스", numpy: "넘파이", pandas: "판다스 팬더스",
  matplotlib: "맷플롯립 매트플롯립 시각화", sklearn: "scikitlearn sklearn 사이킷런 머신러닝 ML",
  html: "HTML5 에이치티엠엘", css: "CSS3 스타일시트", js: "JS 자바스크립트",
  node: "nodejs 노드", npm: "엔피엠", vite: "비트", ts: "TS 타입스크립트",
  nextjs: "nextjs 넥스트 넥스트JS 넥스트제이에스",
  supabase: "수파베이스 슈파베이스 수퍼베이스 supa",
  firebase: "파이어베이스 파베 firestore 파이어스토어",
  fastapi: "패스트API 패스트에이피아이 fast api 백엔드",
  tailwind: "tailwindcss 테일윈드", react: "리액트", claude: "클로드 하네스 harness agent",
  huggingface: "허깅페이스", ollama: "올라마", mcp: "엠씨피 도구 호출", langchain: "랭체인 랭그래프",
  compare: "", rag: "래그", ops: "", agent: "에이전트",
  cloud: "cloud aws gcp 아마존 구글 클라우드 배포",
  layers: "클린 아키텍처 clean architecture 계층 구조 리팩터링",
};

// FastAPI 과목의 강의는 분류가 파이썬이나 웹이라서 과목 이름으로 골라요.
const inFastApi = (c: Chapter) => c.trackKey === "fastapi" || c.stageTitle === "FastAPI";

// 원본의 '웹' 분류에는 HTML·CSS와 JavaScript가 함께 들어 있어요.
function inSubject(c: Chapter, tools: LogoKey[], key: Subject) {
  switch (key) {
    case "all": return true;
    case "data": return ["numpy", "pandas", "matplotlib"].includes(tools[0]);
    case "ml": return tools.includes("sklearn");
    case "html": return c.trackKey === "web" && !tools.includes("js") && !inFastApi(c);
    case "js": return tools.includes("js");
    case "db": return c.trackKey === "db" || tools.includes("postgresql") || tools.includes("mysql");
    case "py": return c.trackKey === "py" || (tools.includes("python") && c.trackKey !== "ai");
    case "gh": return c.trackKey === "gh" || tools.includes("github");
    case "fastapi": return inFastApi(c);
    default: return key === c.trackKey;
  }
}

function contains(query: string, fields: (string | undefined)[]) {
  const text = fields.join(" ").toLowerCase();
  // ML로 HTML이, TS로 projects가 검색되지 않도록 약어는 단어 단위로 찾아요.
  return query.split(/\s+/).every((word) =>
    /^(ml|ts|js)$/.test(word) ? text.split(/[^a-z]+/).includes(word) : text.includes(word)
  );
}

/** course는 과목 로고예요. AI 과목 강의는 강의 로고가 파이썬이라 "랭체인" 같은 말을 과목 로고로 찾아요. */
export function matchesChapter(c: Chapter, subject: Subject, query: string, course?: LogoKey) {
  const tools = chapterLogos(c.no, c.track, c.dir);
  if (!inSubject(c, tools, subject)) return false;
  if (!query) return true;
  if (/^\d+\s*강?$/.test(query)) return c.seq === parseInt(query, 10);
  return contains(query, [
    c.label, c.title, c.deckTitle, c.short, c.keyword, c.track, c.stageTitle, c.groupTitle, c.goal, c.shortGoal, c.commands,
    ...subjects.filter((s) => s.key !== "all" && s.key !== "html" && inSubject(c, tools, s.key)).map((s) => s.name),
    ...tools.flatMap((key) => [LOGOS[key].title, aliases[key]]),
    course ? LOGOS[course].title : "", course ? aliases[course] : "",
    c.trackKey === "py" ? "python" : "",
    c.trackKey === "react" ? "리액트" : "",
  ]);
}

export function matchesExtra(e: Extra, subject: Subject, query: string) {
  const tools = extraLogos(e.dir);
  const selected = subjects.find((s) => s.key === subject)?.logo;
  if (subject !== "all" && (!selected || !tools.includes(selected))) return false;
  if (/^\d+\s*강?$/.test(query)) return false;
  return !query || contains(query, [e.title, e.summary, "번외 기초 보충", ...tools.flatMap((key) => [LOGOS[key].title, aliases[key]])]);
}
