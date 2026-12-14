import { lessons, projects, advanced } from "./ax";
import { scenarios } from "./ax-scenarios";
// 찾기 창이 읽는 목록을 만들어요. 빌드할 때 /search.json 한 파일로 나가요.
import { load } from "./content";
import { roadmap, readRm } from "./roadmap";
import { FOOTER_LINKS, LIB_GROUP, LIB_HREF, LIB_NAME, stageShort } from "./site";

export type SearchItem = { t: string; s: string; h: string; k?: string };

const plain = (s = "") => s.replace(/`/g, "").replace(/\*\*/g, "").replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");

/** 용어 사전 표: [용어, 뜻, 물을 질문] */
export function glossary() {
  const md = readRm("start-here/non-developer-glossary.md");
  const first = md.split("\n## ")[0];
  return first
    .split("\n")
    .filter((l) => /^\|/.test(l) && !/^\|[\s|:-]+\|$/.test(l))
    .slice(1)
    .map((l) => l.slice(1, -1).split("|").map((c) => c.trim()))
    .map(([term, mean, ask]) => ({ term, mean, ask, id: "g-" + term.replace(/\s+/g, "-").replace(/[()]/g, "") }));
}

/** 문서 본문에서 찾을 말만 남겨요(표 칸, 목록, 제목). 너무 길면 앞부분만 */
const body = (p: string) =>
  plain(readRm(p))
    .replace(/^#.*$/gm, " ")
    .replace(/[|#>*_-]+/g, " ")
    .replace(/\s+/g, " ")
    .slice(0, 2500);

export function searchItems(): SearchItem[] {
  const { chapters, extras, updates } = load();
  const r = roadmap();
  return [
    { t: "사례·자료", s: "실습과 업무 사례", h: "/cases/", k: "프로젝트 양식 템플릿" },
    { t: "학습 로드맵", s: "학습 경로", h: "/roadmap/", k: "상황별 시작점" },
    { t: "실전 심화", s: "학습 경로", h: "/tips/", k: "하네스 꿀팁" },
    { t: "개발 기초", s: "강의 목록", h: "/lectures/" },
    ...LIB_GROUP.map((key) => ({ t: LIB_NAME[key], s: "사례·자료", h: LIB_HREF[key] })),
    { t: LIB_NAME.jobs, s: "채용", h: LIB_HREF.jobs, k: "채용 공고 AI AX 에이전트 FDE" },
    ...FOOTER_LINKS.map(([t, h]) => ({ t, h, s: "이용 정보" })),
    { t: "AX 엔지니어링", s: "AX 실무", h: "/ax/" },
    { t: "AX 엔지니어의 첫 출근", s: "AX 실무", h: "/ax/first-week/", k: "입사 첫 주 면담 인터뷰 제안서 마케팅 운영 개발" },
    { t: "기업별 실무 시뮬레이션", s: "AX 실무", h: "/ax/scenarios/", k: "가상 회사 상황별 실습" },
    ...scenarios.map(s => ({ t: s.title, s: "기업별 실무 시뮬레이션", h: `/ax/scenarios/${s.slug}/`, k: [s.task, s.summary, s.stack, s.policy].join(" ") })),
    { t: "우리 회사에 맞는 AI 설계하기", s: "AX 설계 실습", h: "/ax/lab/", k: "예산 내부망 GPU" },
    { t: "에이전트 심화", s: "실전 심화", h: "/tips/#harness" },
    ...lessons.map((l) => ({ t: l.title, s: "AX 엔지니어링", h: `/ax/${l.slug}/`, k: l.summary })),
    ...projects.map((p) => ({ t: p.title, s: "AX 실무 프로젝트", h: `/ax/projects/${p.slug}/`, k: p.summary })),
    ...advanced.map((l) => ({ t: l.title, s: "에이전트 심화", h: `/tips/harness/${l.slug}/`, k: l.summary })),
    ...r.topics.map((t) => ({ t: t.t, s: `로드맵 ${t.stage}단계 · ${stageShort(r.stages[t.stage - 1].title)}`, h: `/roadmap/${t.slug}/`, k: `${t.q ?? ""} ${body(t.path)}` })),
    ...chapters.map((c) => ({ t: `${c.seq}. ${c.title}`, s: `강의 · ${c.stageTitle}`, h: `/chapters/${c.dir}/`, k: plain(`${c.no} ${c.deckTitle} ${c.keyword ?? ""} ${c.goal} ${c.commands ?? ""}`) })),
    ...extras.map((e) => ({ t: e.title, s: "번외 강의", h: `/extras/${e.dir}/`, k: plain(e.summary) })),
    ...r.cases.map((c) => ({ t: c.t, s: `${LIB_NAME.cases} · ${c.area}`, h: `/library/cases/${c.id}/`, k: `${c.industry} ${c.scope} ${body(c.path)}` })),
    ...r.publicCases.map((c) => ({ t: `${c.org}: ${c.w}`, s: LIB_NAME.public, h: `/library/public/${c.id}/`, k: c.ind })),
    ...r.failures.map((c) => ({ t: `${c.org}: ${c.change}`, s: LIB_NAME.failures, h: `/library/failures/${c.id}/`, k: c.domain })),
    ...r.templates.map((t) => ({ t: t.t, s: LIB_NAME.templates, h: `/library/templates/${t.slug}/`, k: t.when })),
    ...glossary().map((g) => ({ t: plain(g.term), s: "용어 사전", h: `/glossary/#${g.id}`, k: plain(g.mean) })),
    ...updates.map((u) => ({ t: u.title, s: `소식 · ${u.date}`, h: `/updates/${u.dir}/`, k: u.summary })),
  ];
}
