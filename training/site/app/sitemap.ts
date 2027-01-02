import type { MetadataRoute } from "next";
import { advanced, lessons, projects } from "@/lib/ax";
import { problemCases } from "@/lib/cases";
import { postHref, posts } from "@/lib/blog";
import { load, news } from "@/lib/content";
import { changedOn, changedSince, latest } from "@/lib/lastmod";
import { library } from "@/lib/library";
import { readRmJson, roadmap } from "@/lib/roadmap";
import { absUrl } from "@/lib/seo";

export const dynamic = "force-static";

// 구글은 priority와 changefreq를 읽지 않아서 적지 않아요.
// lastmod는 실제로 바뀐 날을 아는 페이지에만 적어요. 틀린 날짜가 섞이면 sitemap의 날짜를 모두 믿지 않을 수 있어요.
export default function sitemap(): MetadataRoute.Sitemap {
  const content = load();
  const rm = roadmap();
  const lib = library();

  const entries: MetadataRoute.Sitemap = [];
  const add = (path: string, changed?: string | null) => {
    entries.push({ url: absUrl(path), ...(changed ? { lastModified: changed } : {}) });
    return changed;
  };
  /** 목록 화면은 목록에 있는 글 가운데 가장 최근에 바뀐 날을 써요. */
  const list = (path: string, items: Array<string | null | undefined>) => add(path, latest(...items));

  // 로드맵
  const topics = rm.topics.map((t) => [`/roadmap/${t.slug}/`, changedOn(t.path)] as const);
  // AX 엔지니어링 강의, 실습 프로젝트, 에이전트 심화(/tips/harness/는 /tips/로 옮겨서 빼요)
  const ax = lessons.map((l) => [`/ax/${l.slug}/`, changedOn(`training/site/content/ax/${l.slug}.md`)] as const);
  const harness = advanced.map((h) => [`/tips/harness/${h.slug}/`, changedOn(`training/site/content/harness/${h.slug}.md`)] as const);
  // 개발 기초 강의, 번외 강의, 미니 프로젝트
  const readme = (dir: string, added?: string | null) => changedSince(added, `training/${dir}/README.md`, `training/${dir}/quiz.json`);
  const chapters = content.chapters.map((c) => [`/chapters/${c.dir}/`, readme(c.dir, c.added)] as const);
  const extras = content.extras.map((e) => [`/extras/${e.dir}/`, readme(`extras/${e.dir}`)] as const);
  const minis = content.projects.map((p) => [`/lectures/projects/${p.dir}/`, readme(`projects/${p.dir}`)] as const);
  const problems = problemCases().map((c) => [`/lectures/cases/${c.dir}/`, readme(`cases/${c.dir}`)] as const);
  // 업무 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿
  const cases = rm.cases.map((c) => {
    const meta = readRmJson<{ verified_at?: string }>(`case-studies/${c.id}/case.json`);
    return [`/library/cases/${c.id}/`, changedSince(meta.verified_at, c.path, `case-studies/${c.id}/case.json`)] as const;
  });
  const pub = lib.pub.map((p) => [`/library/public/${p.id}/`, p.checked] as const);
  const fails = lib.fails.map((f) => [`/library/failures/${f.id}/`, lib.failMeta.checked] as const);
  const templates = rm.templates.map((t) => [`/library/templates/${t.slug}/`, changedOn(t.path)] as const);
  const updates = content.updates.map((u) => [`/updates/${u.dir}/`, changedSince(u.date, `training/updates/${u.dir}/README.md`)] as const);
  const blog = posts().map((p) => [postHref(p), p.updated ?? p.date] as const);

  const dates = (rows: ReadonlyArray<readonly [string, string | null | undefined]>) => rows.map(([, d]) => d);
  const dateOf = new Map<string, string | null | undefined>(chapters);
  const all = [...topics, ...ax, ...harness, ...chapters, ...extras, ...minis, ...problems, ...cases, ...pub, ...fails, ...templates, ...updates, ...blog];

  add("/", news()[0]?.date);
  list("/roadmap/", dates(topics));
  list("/ax/", dates(ax));
  list("/lectures/", dates(chapters));
  // 과목 화면은 그 과목 강의 가운데 가장 최근에 바뀐 날을 써요
  for (const s of content.stages) list(s.href, s.groups.flatMap((g) => g.chapters).map((c) => dateOf.get(`/chapters/${c.dir}/`)));
  add("/start/");
  add("/ax-engineer/", changedOn("training/site/app/ax-engineer/page.tsx"));
  list("/tips/", [...dates(harness), ...dates(extras)]);
  list("/cases/", [...dates(cases), ...dates(pub), ...dates(fails), ...dates(templates)]);
  add("/glossary/");
  list("/library/", dates(cases));
  add("/library/public/", lib.pubMeta.updated);
  add("/library/failures/", lib.failMeta.checked);
  list("/library/templates/", dates(templates));
  add("/library/jobs/", changedOn("research/hiring-signals.json", "research/hiring-additions.json"));
  add("/updates/", news()[0]?.date);
  list("/blog/", dates(blog));
  list("/lectures/projects/", dates(minis));
  list("/lectures/cases/", dates(problems));
  add("/ax/lab/");
  add("/ax/workbench/");
  add("/legal/");
  for (const p of projects) add(`/ax/projects/${p.slug}/`);
  for (const [path, changed] of all) add(path, changed);

  return entries;
}
