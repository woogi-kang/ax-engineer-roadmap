import type { MetadataRoute } from "next";
import { advanced, lessons, projects } from "@/lib/ax";
import { load } from "@/lib/content";
import { library } from "@/lib/library";
import { readRmJson, roadmap } from "@/lib/roadmap";
import { absUrl } from "@/lib/seo";

export const dynamic = "force-static";

function toDate(value?: string | null, fallback?: string): Date | undefined {
  const raw = value || fallback;
  if (!raw) return undefined;
  const d = new Date(raw);
  return Number.isNaN(d.getTime()) ? undefined : d;
}

export default function sitemap(): MetadataRoute.Sitemap {
  const content = load();
  const rm = roadmap();
  const lib = library();
  const siteDate = rm.date || content.updates[0]?.date || "2026-12-16";

  const entries: MetadataRoute.Sitemap = [];
  const add = (
    path: string,
    opts: {
      lastModified?: string | null;
      changeFrequency?: MetadataRoute.Sitemap[number]["changeFrequency"];
      priority?: number;
    } = {},
  ) => {
    entries.push({
      url: absUrl(path),
      lastModified: toDate(opts.lastModified, siteDate),
      changeFrequency: opts.changeFrequency ?? "weekly",
      priority: opts.priority ?? 0.7,
    });
  };

  // 핵심 허브 페이지
  add("/", { changeFrequency: "daily", priority: 1.0 });
  add("/roadmap/", { changeFrequency: "weekly", priority: 0.95 });
  add("/ax/", { changeFrequency: "weekly", priority: 0.95 });
  add("/lectures/", { changeFrequency: "weekly", priority: 0.95 });
  add("/start/", { changeFrequency: "weekly", priority: 0.9 });
  add("/tips/", { changeFrequency: "weekly", priority: 0.85 });
  add("/cases/", { changeFrequency: "weekly", priority: 0.9 });
  add("/glossary/", { changeFrequency: "weekly", priority: 0.9 });
  add("/library/", { changeFrequency: "weekly", priority: 0.85 });
  add("/library/public/", { lastModified: lib.pubMeta.updated, changeFrequency: "weekly", priority: 0.85 });
  add("/library/failures/", { lastModified: lib.failMeta.checked, changeFrequency: "weekly", priority: 0.85 });
  add("/library/templates/", { changeFrequency: "monthly", priority: 0.85 });
  add("/library/jobs/", { changeFrequency: "weekly", priority: 0.9 });
  add("/updates/", { lastModified: content.updates[0]?.date, changeFrequency: "weekly", priority: 0.75 });
  add("/ax/lab/", { changeFrequency: "monthly", priority: 0.85 });
  add("/ax/workbench/", { changeFrequency: "monthly", priority: 0.85 });
  add("/legal/", { changeFrequency: "yearly", priority: 0.3 });

  // 로드맵 주제
  for (const t of rm.topics) {
    add(`/roadmap/${t.slug}/`, { changeFrequency: "monthly", priority: 0.85 });
  }

  // AX 엔지니어링 강의와 실습 프로젝트
  for (const l of lessons) {
    add(`/ax/${l.slug}/`, { changeFrequency: "monthly", priority: 0.85 });
  }
  for (const p of projects) {
    add(`/ax/projects/${p.slug}/`, { changeFrequency: "monthly", priority: 0.85 });
  }

  // 에이전트 심화 강의 (/tips/harness/ 자체는 noindex 리다이렉트이므로 제외)
  for (const h of advanced) {
    add(`/tips/harness/${h.slug}/`, { changeFrequency: "monthly", priority: 0.8 });
  }

  // 개발 기초 강의 & 번외 강의
  for (const c of content.chapters) {
    add(`/chapters/${c.dir}/`, {
      lastModified: c.added,
      changeFrequency: "monthly",
      priority: 0.8,
    });
  }
  add("/lectures/projects/", { changeFrequency: "monthly", priority: 0.7 });
  for (const p of content.projects) {
    add(`/lectures/projects/${p.dir}/`, { changeFrequency: "monthly", priority: 0.7 });
  }
  for (const e of content.extras) {
    add(`/extras/${e.dir}/`, { changeFrequency: "monthly", priority: 0.8 });
  }

  // 업무 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿
  for (const c of rm.cases) {
    const meta = readRmJson<{ verified_at?: string }>(`case-studies/${c.id}/case.json`);
    add(`/library/cases/${c.id}/`, {
      lastModified: meta.verified_at,
      changeFrequency: "monthly",
      priority: 0.8,
    });
  }
  for (const p of lib.pub) {
    add(`/library/public/${p.id}/`, {
      lastModified: p.checked,
      changeFrequency: "monthly",
      priority: 0.8,
    });
  }
  for (const f of lib.fails) {
    add(`/library/failures/${f.id}/`, {
      lastModified: lib.failMeta.checked,
      changeFrequency: "monthly",
      priority: 0.8,
    });
  }
  for (const t of rm.templates) {
    add(`/library/templates/${t.slug}/`, { changeFrequency: "monthly", priority: 0.75 });
  }

  // 소식(릴리스 노트)
  for (const u of content.updates) {
    add(`/updates/${u.dir}/`, {
      lastModified: u.date,
      changeFrequency: "yearly",
      priority: 0.6,
    });
  }

  return entries;
}
