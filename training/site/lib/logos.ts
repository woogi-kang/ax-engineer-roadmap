// 챕터마다 다루는 도구의 로고를 정해요. 브라우저 쪽 컴포넌트도 쓰니 node 모듈을 쓰지 않아요.
// assets/logos/ 원본은 devicon(MIT), uv는 Simple Icons(CC0), 데이터베이스와 로고가 없는 과목(compare, rag, ops, agent)의 그림은 Lucide(ISC)예요.
// scripts/copy-assets.mjs에서 HTML5, React, Next.js, FastAPI, Ollama, MCP, LangChain 로고도 Simple Icons로 만들어요.
// 도구를 가리키는 데만 쓰고 모양과 색을 바꾸지 않아요(이용 안내에 적어 둬요).

import type { TrackName } from "./meta";

export const LOGOS = {
  terminal: { title: "터미널", file: "bash" },
  git: { title: "Git", file: "git" },
  github: { title: "GitHub", file: "github" },
  uv: { title: "uv", file: "uv" },
  jupyter: { title: "Jupyter", file: "jupyter" },
  python: { title: "Python", file: "python" },
  docker: { title: "Docker", file: "docker" },
  nginx: { title: "nginx", file: "nginx" },
  database: { title: "데이터베이스", file: "database" },
  mysql: { title: "MySQL", file: "mysql" },
  postgresql: { title: "PostgreSQL", file: "postgresql" },
  numpy: { title: "NumPy", file: "numpy" },
  pandas: { title: "pandas", file: "pandas" },
  matplotlib: { title: "Matplotlib", file: "matplotlib" },
  sklearn: { title: "scikit-learn", file: "scikitlearn" },
  html: { title: "HTML", file: "html5" },
  css: { title: "CSS", file: "css3" },
  js: { title: "JavaScript", file: "javascript" },
  node: { title: "Node.js", file: "nodejs" },
  npm: { title: "npm", file: "npm" },
  vite: { title: "Vite", file: "vitejs" },
  ts: { title: "TypeScript", file: "typescript" },
  tailwind: { title: "Tailwind CSS", file: "tailwindcss" },
  react: { title: "React", file: "react" },
  nextjs: { title: "Next.js", file: "nextdotjs" },
  supabase: { title: "Supabase", file: "supabase" },
  firebase: { title: "Firebase", file: "firebase" },
  fastapi: { title: "FastAPI", file: "fastapi" },
  huggingface: { title: "Hugging Face", file: "huggingface" },
  ollama: { title: "Ollama", file: "ollama" },
  mcp: { title: "MCP", file: "modelcontextprotocol" },
  langchain: { title: "LangChain", file: "langchain" },
  claude: { title: "Claude Code", file: "claude" },
  compare: { title: "모델 비교", file: "compare" },
  rag: { title: "문서 찾기", file: "rag" },
  ops: { title: "운영 지표", file: "ops" },
  agent: { title: "업무 점검", file: "agent" },
} as const;
export type LogoKey = keyof typeof LOGOS;
export const logoSrc = (k: LogoKey) => `/img/logos/${LOGOS[k].file}.svg`;

/** 어두운 화면에서 바탕과 대비가 낮아 밝은 바탕을 까는 로고(짙은 남색, 짙은 파랑, 검정, 가는 글자) */
export const DARK_LOGOS: LogoKey[] = ["nextjs", "github", "terminal", "mysql", "postgresql", "pandas", "nginx", "ollama", "mcp"];

const BY_CHAPTER: Record<string, LogoKey> = {
  "01": "terminal",
  "09": "uv",
  "10": "jupyter",
  "11": "github",
  "31": "nginx",
  "32": "database",
  "33": "mysql",
  "34": "postgresql",
  "44": "python",
  "45": "numpy",
  "46": "pandas",
  "47": "matplotlib",
  "48": "sklearn",
  "49": "sklearn",
  "50": "sklearn",
  "51": "sklearn",
  "52": "sklearn",
  "53": "sklearn",
  "80": "node",
  "81": "vite",
  "83": "ts",
  "84": "tailwind",
  "148": "postgresql",
  "152": "database",
  "166": "claude",
  "167": "claude",
  "168": "claude",
  "169": "claude",
};

// 강의 번호가 달라지거나 새 강의가 들어와도 폴더 이름으로 세부 기술을 식별해요.
const BY_PREFIX: Record<string, LogoKey> = {
  html: "html", css: "css", js: "js", vite: "vite", ts: "ts", tailwind: "tailwind", react: "react", next: "nextjs", nextjs: "nextjs", supabase: "supabase", firebase: "firebase", fastapi: "fastapi",
};
export function extraLogos(dir: string): LogoKey[] {
  if (dir === "terminal-path-help" || dir === "dev-setup") return ["terminal"];
  if (dir === "agent-harness") return ["claude"];
  return [];
}

const SECOND: Record<string, LogoKey> = {
  "06": "github", "31": "docker", "33": "docker", "34": "docker", "44": "postgresql", "45": "pandas",
  "47": "numpy", "50": "pandas", "66": "node", "80": "npm", "81": "react", "83": "react", "84": "react",
  "114": "postgresql",
};
const BY_TRACK: Record<TrackName, LogoKey> = {
  터미널: "terminal",
  Git: "git",
  GitHub: "github",
  파이썬: "python",
  Docker: "docker",
  데이터베이스: "postgresql",
  웹: "html",
  React: "react",
  "Next.js": "nextjs",
  Supabase: "supabase",
  Firebase: "firebase",
  FastAPI: "fastapi",
  AI: "python",
};

/** 챕터의 로고(대표 하나, 있으면 둘째) */
export function chapterLogos(no: string, track: TrackName, dir?: string): LogoKey[] {
  const n = Number(no);
  const fallback = n >= 60 && n <= 61 ? "css" : n >= 66 && n <= 78 ? "js" : BY_TRACK[track];
  const a = BY_CHAPTER[no] ?? (dir ? BY_PREFIX[dir.split("-")[1]] : undefined) ?? fallback;
  const b = SECOND[no];
  return b ? [a, b] : [a];
}
export const chapterLogo = (no: string, track: TrackName, dir?: string) => chapterLogos(no, track, dir)[0];

/** 여러 챕터의 대표 로고를 나오는 순서대로, 겹치지 않게 */
export function logosOf(chapters: { no: string; track: TrackName; dir?: string }[]): LogoKey[] {
  // 많이 나오는 로고부터(같으면 먼저 나온 순서). 단계 맨 앞 챕터가 그 단계 대표가 아닐 때도 있어서요(예: 파이썬 단계의 09 uv)
  const out: LogoKey[] = [];
  const n = new Map<LogoKey, number>();
  for (const c of chapters)
    for (const k of chapterLogos(c.no, c.track, c.dir)) {
      if (!out.includes(k)) out.push(k);
      n.set(k, (n.get(k) ?? 0) + 1);
    }
  return out.map((k, i) => [k, i] as const).sort((a, b) => n.get(b[0])! - n.get(a[0])! || a[1] - b[1]).map(([k]) => k);
}
