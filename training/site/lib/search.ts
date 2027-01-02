import { lessons, projects, advanced } from "./ax";
import { problemCases } from "./cases";
// 찾기 창이 읽는 목록을 만들어요. 빌드할 때 /search.json 한 파일로 나가요.
import { aliasOf } from "./search-alias";
import { postHref, posts } from "./blog";
import { load } from "./content";
import { courseIntro } from "./course";
import { roadmap, readRm } from "./roadmap";
import { MORE_LINKS, LIB_GROUP, LIB_HREF, LIB_NAME, stageShort } from "./site";

/** a는 제목에 나온 도구의 다른 이름이에요("Docker" 제목이면 "도커"). b는 요약이나 묶음 이름에 나온 도구의 다른 이름이에요. 둘 다 화면에는 안 보이고 찾을 때만 써요 */
export type SearchItem = { t: string; s: string; h: string; k?: string; a?: string; b?: string };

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

function withAlias(x: SearchItem): SearchItem {
  const a = aliasOf(x.t);
  const b = aliasOf(`${x.s} ${x.k ?? ""}`);
  return { ...x, ...(a && { a }), ...(b && b !== a && { b }) };
}

export function searchItems(): SearchItem[] {
  const { stages, chapters, extras, projects: miniProjects, updates } = load();
  const r = roadmap();
  const items: SearchItem[] = [
    { t: "사례·자료", s: "실습과 업무 사례", h: "/cases/", k: "프로젝트 양식 템플릿" },
    { t: "학습 로드맵", s: "학습 경로", h: "/roadmap/", k: "상황별 시작점" },
    { t: "실전 심화", s: "학습 경로", h: "/tips/", k: "하네스 꿀팁" },
    { t: "개발 기초", s: "강의 목록", h: "/lectures/" },
    ...LIB_GROUP.map((key) => ({ t: LIB_NAME[key], s: "사례·자료", h: LIB_HREF[key] })),
    { t: LIB_NAME.jobs, s: "채용", h: LIB_HREF.jobs, k: "채용 공고 AI AX 에이전트 FDE" },
    ...MORE_LINKS.map(([t, h]) => ({ t, h, s: "이용 정보" })),
    { t: "AX 엔지니어링", s: "AX 실무", h: "/ax/" },
    { t: "우리 회사에 맞는 AI 고르기", s: "AX 실험실", h: "/ax/lab/", k: "예산 내부망 GPU" },
    { t: "계약 전에 입찰 서류 검토하기", s: "AX 준서비스 캡스톤", h: "/ax/workbench/", k: "HWPX ACL HITL 나라장터 국세청 법제처 기업마당 FastAPI" },
    { t: "에이전트 심화", s: "실전 심화", h: "/tips/#harness" },
    ...lessons.map((l) => ({ t: l.title, s: "AX 엔지니어링", h: `/ax/${l.slug}/`, k: l.summary })),
    ...projects.map((p) => ({ t: p.title, s: "AX 실무 프로젝트", h: `/ax/projects/${p.slug}/`, k: p.summary })),
    ...advanced.map((l) => ({ t: l.title, s: "에이전트 심화", h: `/tips/harness/${l.slug}/`, k: l.summary })),
    ...r.topics.map((t) => ({ t: t.t, s: `로드맵 ${t.stage}단계 · ${stageShort(r.stages[t.stage - 1].title)}`, h: `/roadmap/${t.slug}/`, k: `${t.q ?? ""} ${body(t.path)}` })),
    ...stages.map((s) => ({ t: s.title, s: `개발 기초 · ${s.areaTitle}`, h: s.href, k: `${s.short} ${courseIntro(s).desc}` })),
    ...chapters.map((c) => ({ t: `${c.seq}. ${c.title}`, s: `강의 · ${c.stageTitle}`, h: `/chapters/${c.dir}/`, k: plain(`${c.label} ${c.deckTitle} ${c.keyword ?? ""} ${c.goal} ${c.commands ?? ""}`) })),
    ...extras.map((e) => ({ t: e.title, s: "번외 강의", h: `/extras/${e.dir}/`, k: plain(e.summary) })),
    { t: "미니 프로젝트", s: "개발 기초", h: "/lectures/projects/", k: "복습 과제 실습 프로젝트" },
    ...miniProjects.map((p) => ({ t: p.title, s: `미니 프로젝트 · ${p.stageTitle}`, h: `/lectures/projects/${p.dir}/`, k: plain(`${p.goal} 복습 과제`) })),
    { t: "문제 해결 사례", s: "개발 기초", h: "/lectures/cases/", k: "트래픽 성능 장애 설계 특강" },
    ...problemCases().map((c) => ({ t: c.title, s: `문제 해결 사례 · ${c.area}`, h: `/lectures/cases/${c.dir}/`, k: `${c.summary} ${c.stack.join(" ")} ${c.keywords.join(" ")}` })),
    ...r.cases.map((c) => ({ t: c.t, s: `${LIB_NAME.cases} · ${c.area}`, h: `/library/cases/${c.id}/`, k: `${c.industry} ${c.scope} ${body(c.path)}` })),
    ...r.publicCases.map((c) => ({ t: `${c.org}: ${c.w}`, s: LIB_NAME.public, h: `/library/public/${c.id}/`, k: c.ind })),
    ...r.failures.map((c) => ({ t: `${c.org}: ${c.change}`, s: LIB_NAME.failures, h: `/library/failures/${c.id}/`, k: c.domain })),
    ...r.templates.map((t) => ({ t: t.t, s: LIB_NAME.templates, h: `/library/templates/${t.slug}/`, k: t.when })),
    ...glossary().map((g) => ({ t: plain(g.term), s: "용어 사전", h: `/glossary/#${g.id}`, k: plain(g.mean) })),
    ...updates.map((u) => ({ t: u.title, s: `소식 · ${u.date}`, h: `/updates/${u.dir}/`, k: u.summary })),
    ...posts().map((p) => ({ t: p.title, s: `블로그 · ${p.category}`, h: postHref(p), k: p.summary })),
  ];  return items.map(withAlias);
}
