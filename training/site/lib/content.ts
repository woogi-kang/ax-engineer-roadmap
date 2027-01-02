// 빌드할 때 레포의 curriculum.json, README, 덱 HTML을 읽어 사이트 데이터로 바꿔요.
// 내용은 사이트에서 고치지 않고 레포에서 고쳐요.
import fs from "node:fs";
import path from "node:path";
import { parseFragment, type DefaultTreeAdapterTypes } from "parse5";
import display from "../content/course-display.json";
import intros from "../content/course-intro.json";

export const ROOT = path.resolve(process.cwd(), "..");
export const REPO_URL = "https://github.com/woogi-kang/ax-engineer-roadmap";

import { TRACKS, LEVELS, type TrackName, type TrackKey, type LevelName } from "./meta";
import { LOGOS, type LogoKey } from "./logos";
export { TRACKS, LEVELS, type TrackName, type TrackKey, type LevelName };

type RawChapter = {
  dir: string;
  title: string;
  track: TrackName;
  goal: string;
  commands?: string;
  slides: string;
  level: LevelName;
  keyword?: string;
  shortGoal?: string;
  short?: string; // 사이트 목차와 화면에 쓰는 짧은 이름. 없으면 title을 써요
};
type RawExtra = { dir: string; title: string; related: string[]; summary: string; slides: string };
type RawUpdate = { dir: string; date: string; title: string; summary: string };
// also: from~to 밖에 있지만 이 묶음에 들어가는 폴더 번호예요. 나중에 나뉜 강의를 앞 묶음에 넣을 때 써요
type RawStage = { title: string; summary: string; groups: { title: string; from: string; to: string; also?: string[] }[] };
type RawArea = { id: string; title: string; short?: string; tab?: { short: string; logo: string }; summary: string; courses: { stage: number; logo: string; short?: string; line?: string }[] };
type RawProject = { dir: string; title: string; goal: string; level: LevelName; hours: number; review: { from: string; to: string }[] };
type Raw = { pages: string; stages: RawStage[]; chapters: RawChapter[]; extras: RawExtra[]; projects?: RawProject[]; updates: RawUpdate[] };

export type ChapterRef = { dir: string; no: string; title: string; seq: number; stageNo: number; stageTitle: string; label: string };
export type Chapter = RawChapter & {
  /** 덱과 README의 원래 제목(title은 사이트 이름 short로 바꿔 둬요) */
  deckTitle: string;
  no: string;
  /** 과목 안에서 1부터 세는 강의 번호. no는 폴더 앞 번호라 주소, 표지 파일, 덱 PDF 이름에만 써요 */
  seq: number;
  /** 화면에 보이는 번호, "터미널과 Git 13강" */
  label: string;
  trackKey: TrackKey;
  stageNo: number;
  stageTitle: string;
  groupTitle: string;
  added: string | null;
  prev: ChapterRef | null;
  next: ChapterRef | null;
  /** 과목 마지막 강의는 다음으로 그 과목의 미니 프로젝트를, 다음 과목 첫 강의는 이전으로 그 프로젝트를 가리켜요 */
  nextProject: ProjectRef | null;
  prevProject: ProjectRef | null;
};
/** 과목 끝의 복습 미니 프로젝트. 본문은 training/projects/<dir>/README.md예요. */
export type ProjectRef = { dir: string; title: string; stageTitle: string };
export type Project = RawProject & {
  stageNo: number;
  stageTitle: string;
  reviewed: ChapterRef[];
  /** 복습하는 강의 번호 범위, "1~17강" */
  range: string;
  prev: ChapterRef;
  next: ChapterRef | null;
};
export type Group = { title: string; from: string; to: string; chapters: Chapter[] };
/** 과목. 데이터 이름은 예전처럼 stage지만 화면에서는 번호 대신 로고와 이름으로 보여요. */
export type Stage = {
  no: number; title: string; summary: string; groups: Group[]; from: string; to: string; range: string; count: number;
  logo: LogoKey; areaId: string; areaTitle: string;
  /** 과목 화면 주소, "/lectures/python/" */
  href: string;
  /** 과목 띠와 첫 화면에 쓰는 짧은 이름 */
  short: string;
  /** 과목 화면 제목 아래 한 줄 */
  line: string;
  project: { dir: string; title: string; goal: string; level: LevelName; hours: number } | null;
};
/** 분야. 과목 여러 개를 묶어요(개발 도구, 프로그래밍, 데이터와 AI 같은). course-display.json의 areas에 적어요. */
export type Area = { id: string; title: string; short: string; summary: string;
  /** 과목이 많은 분야는 과목 띠에서 칸 하나로 묶어요 */
  tab: { short: string; logo: LogoKey } | null;
  stages: Stage[]; count: number };
export type Extra = RawExtra & { relatedChapters: ChapterRef[] };
export type Update = RawUpdate;
export type NewsItem = {
  kind: "update" | "chapter";
  date: string;
  title: string;
  summary: string;
  href: string;
  tag: string;
};

let cache: {
  pages: string;
  areas: Area[];
  stages: Stage[];
  chapters: Chapter[];
  extras: Extra[];
  projects: Project[];
  updates: Update[];
} | null = null;

export function load() {
  if (cache) return cache;
  const raw: Raw = JSON.parse(fs.readFileSync(path.join(ROOT, "curriculum.json"), "utf8"));

  const shortGoals: Record<string, string> = display.shortGoals;
  const { published }: { published: Record<string, string> } = JSON.parse(fs.readFileSync(path.join(ROOT, "course-source.json"), "utf8"));
  const chapters: Chapter[] = raw.chapters.map((c) => {
    if (!(c.track in TRACKS)) throw new Error(`${c.dir}: 모르는 분류 ${c.track}`);
    if (!(c.level in LEVELS)) throw new Error(`${c.dir}: 레벨이 없어요. curriculum.json에 level을 적어 주세요`);
    return {
      ...c,
      title: c.short ?? c.title,
      deckTitle: c.title,
      no: c.dir.split("-")[0],
      shortGoal: shortGoals[c.dir] ?? c.shortGoal,
      seq: 0,
      label: "",
      trackKey: TRACKS[c.track],
      stageNo: 0,
      stageTitle: "",
      groupTitle: "",
      added: published[c.dir] ?? null,
      prev: null,
      next: null,
      nextProject: null,
      prevProject: null,
    };
  });
  const ref = (c: Chapter): ChapterRef => ({ dir: c.dir, no: c.no, title: c.title, seq: c.seq, stageNo: c.stageNo, stageTitle: c.stageTitle, label: c.label });

  const stages: Stage[] = raw.stages.map((stage, si) => {
    const s = display.stages[si] ?? stage;
    const slug = (intros as unknown as Record<string, { slug: string } | undefined>)[stage.title]?.slug;
    if (!slug) throw new Error(`과목 ${stage.title}: 소개가 없어요. content/course-intro.json에 한 칸 더해 주세요`);
    let seq = 0;
    const groups = s.groups.map((g) => {
      const list = chapters.filter((c) => (Number(c.no) >= Number(g.from) && Number(c.no) <= Number(g.to)) || g.also?.includes(c.no));
      for (const c of list) {
        if (c.stageNo) throw new Error(`${c.dir}: 묶음 두 곳에 들어 있어요`);
        c.seq = ++seq;
        c.stageNo = si + 1;
        c.stageTitle = s.title;
        c.label = `${s.title} ${seq}강`;
        c.groupTitle = g.title;
      }
      return { ...g, chapters: list };
    });
    const from = groups[0].from;
    const to = groups[groups.length - 1].to;
    // 번호가 이어지지 않는 단계도 있어요(예: 01–08, 11). 이어진 묶음끼리 "–"로 적어요
    const nos = groups.flatMap((g) => g.chapters.map((c) => parseInt(c.no, 10))).sort((a, b) => a - b);
    const runs: [number, number][] = [];
    for (const n of nos) {
      const last = runs[runs.length - 1];
      if (last && n === last[1] + 1) last[1] = n;
      else runs.push([n, n]);
    }
    const pad = (n: number) => String(n).padStart(2, "0");
    const range = runs.map(([a, b]) => (a === b ? pad(a) : `${pad(a)}–${pad(b)}`)).join(", ");
    return {
      no: si + 1,
      title: s.title,
      summary: s.summary,
      groups,
      from,
      to,
      range,
      count: groups.reduce((n, g) => n + g.chapters.length, 0),
      logo: "git" as LogoKey,
      href: `/lectures/${slug}/`,
      areaId: "",
      areaTitle: "",
      short: s.title,
      line: s.summary,
      project: null,
    };
  });

  // 분야: 과목마다 정확히 한 분야에 들어가고, 분야를 차례로 이은 순서가 학습 순서와 같아야 해요.
  // 그래야 목록 순서와 강의 화면의 이전, 다음이 어긋나지 않아요. 새 분야(백엔드, RAG 등)는 순서에 맞는 자리에 넣어요.
  const seen: number[] = [];
  const areas: Area[] = (display.areas as RawArea[]).map((a) => {
    const list = a.courses.map(({ stage, logo, short, line }) => {
      const s = stages[stage - 1];
      if (!s) throw new Error(`분야 ${a.id}: 없는 과목 ${stage}`);
      if (seen.includes(stage)) throw new Error(`과목 ${stage}(${s.title})이 분야 두 곳에 들어 있어요`);
      if (!(logo in LOGOS)) throw new Error(`과목 ${s.title}: 모르는 로고 ${logo}`);
      seen.push(stage);
      s.logo = logo as LogoKey;
      s.short = short ?? s.title;
      s.line = line ?? s.summary;
      s.areaId = a.id;
      s.areaTitle = a.title;
      return s;
    });
    return { id: a.id, title: a.title, short: a.short ?? a.title, summary: a.summary, tab: (a.tab as Area["tab"]) ?? null, stages: list, count: list.reduce((n, s) => n + s.count, 0) };
  });
  if (seen.length !== stages.length || seen.some((n, i) => n !== i + 1))
    throw new Error(`course-display.json의 areas가 과목 ${stages.length}개를 학습 순서대로 한 번씩 담아야 해요(지금: ${seen.join(", ")})`);
  const loose = chapters.filter((c) => !c.stageNo).map((c) => c.dir);
  if (loose.length) throw new Error(`과목 묶음에 없는 챕터: ${loose.join(", ")}. curriculum.json의 stages에 넣어 주세요`);

  // 이전, 다음은 사이트 순서(단계, 단계 안 번호)로 이어요. 덱 번호로 이으면 단계 사이를 오가요
  const order = [...chapters].sort((a, b) => a.stageNo - b.stageNo || a.seq - b.seq);
  order.forEach((c, i) => {
    c.prev = i > 0 ? ref(order[i - 1]) : null;
    c.next = i < order.length - 1 ? ref(order[i + 1]) : null;
  });

  // 미니 프로젝트: 복습 강의는 한 과목 안에서만, 과목마다 하나예요(tools/build_readme.py와 같은 규칙).
  const projects: Project[] = (raw.projects ?? []).map((p) => {
    if (!(p.level in LEVELS)) throw new Error(`미니 프로젝트 ${p.dir}: 모르는 난이도 ${p.level}`);
    const reviewed = order.filter((c) => p.review.some((r) => Number(c.no) >= Number(r.from) && Number(c.no) <= Number(r.to)));
    if (!reviewed.length) throw new Error(`미니 프로젝트 ${p.dir}: 복습 강의가 없어요`);
    const stage = stages[reviewed[0].stageNo - 1];
    if (reviewed.some((c) => c.stageNo !== stage.no)) throw new Error(`미니 프로젝트 ${p.dir}: 복습 강의가 과목 여러 곳에 걸쳐 있어요`);
    if (stage.project) throw new Error(`미니 프로젝트 ${p.dir}: ${stage.title} 과목에 프로젝트가 이미 있어요`);
    if (!fs.existsSync(path.join(ROOT, "projects", p.dir, "README.md"))) throw new Error(`파일이 없어요: projects/${p.dir}/README.md`);
    stage.project = { dir: p.dir, title: p.title, goal: p.goal, level: p.level, hours: p.hours };
    const last = order.filter((c) => c.stageNo === stage.no).at(-1)!;
    const pref: ProjectRef = { dir: p.dir, title: p.title, stageTitle: stage.title };
    last.nextProject = pref;
    const after = last.next ? chapters.find((c) => c.dir === last.next!.dir)! : null;
    if (after) after.prevProject = pref;
    const seqs = reviewed.map((c) => c.seq);
    const range = seqs.length > 1 ? `${Math.min(...seqs)}~${Math.max(...seqs)}강` : `${seqs[0]}강`;
    return { ...p, stageNo: stage.no, stageTitle: stage.title, reviewed: reviewed.map(ref), range, prev: ref(last), next: last.next };
  });

  const byDir = new Map(chapters.map((c) => [c.dir, c]));
  const extras: Extra[] = raw.extras.map((e) => ({
    ...e,
    relatedChapters: e.related.map((d) => {
      const c = byDir.get(d);
      if (!c) throw new Error(`번외 ${e.dir}: 없는 챕터 ${d}`);
      return ref(c);
    }),
  }));

  cache = { pages: raw.pages, areas, stages, chapters, extras, projects, updates: raw.updates };
  return cache;
}

export function getProject(dir: string) {
  const p = load().projects.find((x) => x.dir === dir);
  if (!p) throw new Error(`없는 미니 프로젝트 ${dir}`);
  return p;
}

export function getChapter(dir: string) {
  const c = load().chapters.find((x) => x.dir === dir);
  if (!c) throw new Error(`없는 챕터 ${dir}`);
  return c;
}

/** 새 소식: 릴리스 노트와 새 챕터를 날짜 순으로 섞어요. */
export function news(): NewsItem[] {
  const { chapters, updates } = load();
  const items: NewsItem[] = [
    ...updates.map((u) => ({
      kind: "update" as const,
      date: u.date,
      title: u.title,
      summary: u.summary,
      href: `/updates/${u.dir}/`,
      tag: "업데이트 노트",
    })),
    ...chapters
      .filter((c) => c.added)
      .map((c) => ({
        kind: "chapter" as const,
        date: c.added as string,
        title: `${c.label} · ${c.title}`,
        summary: c.goal,
        href: `/chapters/${c.dir}/`,
        tag: "새 챕터",
      })),
  ];
  return items.sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : a.kind === "update" && b.kind === "update" ? 0 : a.kind === b.kind ? b.href.localeCompare(a.href, "en", { numeric: true }) : a.kind === "update" ? -1 : 1));
}

export function deckUrl(dir: string, slides: string, extra = false) {
  return `/decks/${extra ? "extras/" : ""}${dir}/${slides}`;
}
export function pdfUrl(dir: string, slides: string, extra = false) {
  return deckUrl(dir, slides, extra).replace(/\.html$/, ".pdf");
}

export type SlideInfo = { n: number; id: string; title: string; note: string };

function slideText(node: DefaultTreeAdapterTypes.Node): string {
  if ("value" in node) return node.value;
  if ("tagName" in node) {
    if (node.tagName === "br") return " ";
    if (node.tagName === "script" || node.tagName === "style") return "";
  }
  return "childNodes" in node ? node.childNodes.map(slideText).join("") : "";
}

function strip(fragment: string): string {
  return slideText(parseFragment(fragment)).replace(/\s+/g, " ").trim();
}

/** 덱 HTML에서 장마다 제목과 발표자 노트를 꺼내요. */
export function slidesOf(file: string): SlideInfo[] {
  const html = fs.readFileSync(path.join(ROOT, file), "utf8");
  const out: SlideInfo[] = [];
  const re = /<section\b([^>]*)>([\s\S]*?)<\/section>/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(html))) {
    const id = /\bid="([^"]+)"/.exec(m[1])?.[1] ?? "";
    const body = m[2];
    const aside = /<aside\b[^>]*>([\s\S]*?)<\/aside>/.exec(body)?.[1] ?? "";
    const noAside = body.replace(/<aside\b[\s\S]*?<\/aside>/g, "");
    const h = /<h([1-3])\b[^>]*>([\s\S]*?)<\/h\1>/.exec(noAside);
    const note = strip(aside);
    out.push({ n: out.length + 1, id, title: h ? strip(h[2]) : note.split(/(?<=요\.)\s/)[0] || id, note });
  }
  return out;
}
