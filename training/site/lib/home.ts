// 홈과 사례와 자료 화면이 같이 쓰는 숫자와 시작 타일이에요. 숫자는 두 레포에 있는 값만 세요.
import { library } from "./library";
import { load } from "./content";
import { LOGOS, type LogoKey } from "./logos";
import { roadmap } from "./roadmap";
import type { LibKey } from "./site";

export function libCounts(): Record<LibKey, number> {
  const r = roadmap();
  return { cases: r.cases.length, public: r.publicCases.length, failures: r.failures.length, templates: r.templates.length, jobs: library().hiringTotal };
}

/** 단계 카드 아래 한 줄: "기술 7영역"처럼 */
export function stageCount(no: number) {
  const r = roadmap();
  const n = no === 5 ? r.cases.length : r.stages[no - 1].topics.length;
  return ["", `문서 ${n}개`, `기술 ${n}영역`, `업무 전환 ${n}단계`, `프로젝트 ${n}개`, `업무 사례 ${n}개`][no];
}

/** 홈의 시작 타일. 시작하기 화면(/start/)의 같은 키 자리로 가요 */
export const START = [
  { key: "new", icon: "square-terminal", label: "개발이 처음이에요", href: "/start/#new", hint: "터미널과 파이썬 기초" },
  { key: "dev", icon: "code-xml", label: "개발 경험이 있어요", href: "/start/#dev", hint: "AI 평가와 승인 절차" },
  { key: "biz", icon: "briefcase", label: "업무는 잘 알아요", href: "/start/#biz", hint: "업무 분석과 자동화 범위 정하기" },
  { key: "words", icon: "book-a", label: "용어부터 낯설어요", href: "/glossary/", hint: "용어 사전에서 뜻 찾기" },
  { key: "run", icon: "play", label: "코드부터 돌려 볼래요", href: "/start/#run", hint: "업무 사례로 실습하기" },
  { key: "class", icon: "presentation", label: "수업을 듣고 있어요", href: "/lectures/", hint: "수업 순서대로 강의 찾기" },
] as const;

const COUNT = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉", "열"];
export type HomeNews = { href: string; date: string; title: string; logo: LogoKey | null };

/** 첫 화면의 소식. 같은 날 같은 과목에 올라온 강의는 한 줄로 묶고, 소식 글이 있는 날은 글만 보여요. */
export function homeNews(limit = 3): HomeNews[] {
  const { stages, updates } = load();
  const written = new Set(updates.map((u) => u.date));
  const notes = updates.map((u): HomeNews => {
    // 폴더 이름에 도구 이름이 있으면 그 로고를 써요(2026-12-15-nextjs-track)
    const words = u.dir.split("-").slice(3);
    const logo = words.includes("llm") ? "ollama" : words.find((w) => w in LOGOS);
    return { href: `/updates/${u.dir}/`, date: u.date, title: u.title.replace(/가 올라왔어요$|이 올라왔어요$/, "").replace(/강의 (\d+)개$/, (_, n: string) => `강의 ${COUNT[Number(n)] ?? n} 편`), logo: (logo as LogoKey) ?? null };
  });
  const added = stages.flatMap((s) => {
    const days = new Map<string, number>();
    for (const c of s.groups.flatMap((g) => g.chapters)) if (c.added && !written.has(c.added)) days.set(c.added, (days.get(c.added) ?? 0) + 1);
    return [...days].map(([date, n]): HomeNews & { no: number } => ({ href: `/lectures/#stage-${s.no}`, date, title: `${s.title} 강의 ${COUNT[n] ? COUNT[n] + " " : n}편`, logo: s.logo, no: s.no }));
  });
  return [...added.sort((a, b) => b.no - a.no), ...notes].sort((a, b) => b.date.localeCompare(a.date)).slice(0, limit).map(({ href, date, title, logo }) => ({ href, date, title, logo }));
}
