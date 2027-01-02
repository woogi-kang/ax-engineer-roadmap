import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import Link from "next/link";
import { problemCases } from "@/lib/cases";
import { load, ROOT } from "@/lib/content";
import { mapRepoLink, renderMarkdown, zipName } from "@/lib/markdown";
import { Crumb } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";
import "../../projects/[dir]/project.css";
import "./case.css";

type Params = { params: Promise<{ dir: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return problemCases().map((c) => ({ dir: c.dir }));
}
const find = (dir: string) => problemCases().find((c) => c.dir === dir)!;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const c = find((await params).dir);
  return pageMeta({
    path: `/lectures/cases/${c.dir}/`,
    title: `${c.title} · 문제 해결 사례`,
    description: `${c.summary}. ${c.stack.join(", ")}로 만든 앱을 내 컴퓨터에서 실행하며 측정해요.`,
    type: "article",
    section: "문제 해결 사례",
    keywords: [...c.keywords, ...c.stack],
  });
}

const Html = ({ html, className = "prose" }: { html: string; className?: string }) => <div className={className} dangerouslySetInnerHTML={{ __html: html }} />;

export default async function CasePage({ params }: Params) {
  const c = find((await params).dir);
  const rel = `cases/${c.dir}`;
  const md = fs.readFileSync(path.join(ROOT, rel, "README.md"), "utf8").replace(/^# .+\n+/, "");
  // 맨 위 인용문(>)은 제목 아래 소개 글로 보여 줘요
  const at = md.indexOf("\n## ");
  const map = (href: string) => mapRepoLink(rel, href);
  const lede = await renderMarkdown(md.slice(0, at).replace(/^>\s?/gm, "").trim(), map);
  const html = await renderMarkdown(md.slice(at + 1), map);
  const steps = Array.from(html.matchAll(/<h2 id="([^"]+)">(\d)\. ([^<]+)<\/h2>/g), ([, id, no, name]) => ({ id, no, name }));
  const lectures = c.lectures.map((dir) => load().chapters.find((x) => x.dir === dir)!);
  const files = `/decks/cases/${c.dir}`;
  return (
    <div className="proj problem">
      <JsonLd
        data={[
          breadcrumbJsonLd([["개발 기초", "/lectures/"], ["문제 해결 사례", "/lectures/cases/"], [c.title, `/lectures/cases/${c.dir}/`]]),
          learningResourceJsonLd({
            name: c.title,
            description: c.summary,
            path: `/lectures/cases/${c.dir}/`,
            educationalLevel: c.level,
            teaches: c.summary,
            isPartOfName: "문제 해결 사례",
            isPartOfPath: "/lectures/cases/",
            keywords: [...c.keywords, ...c.stack],
          }),
        ]}
      />
      <Crumb items={[["개발 기초", "/lectures/"], ["문제 해결 사례", "/lectures/cases/"]]} />
      <div className="proj-grid">
        <header className="proj-head">
          <div>
            <h1>{c.title}</h1>
            <Html className="lede" html={lede} />
          </div>
        </header>
        <aside className="proj-card" aria-label="파일 내려받기와 목차">
          <a className="btn pri" href={`${files}/start.zip`} download={zipName(`${files}/start.zip`)}>시작 코드 받기</a>
          <dl>
            <div><dt>난이도</dt><dd className="lv" data-lv={c.level}>{c.level}</dd></div>
            <div><dt>혼자 할 때</dt><dd>{c.hours}시간</dd></div>
            <div><dt>사용 기술</dt><dd>{c.stack.join(", ")}</dd></div>
          </dl>
          <nav className="case-steps" aria-label="여섯 단계">
            {steps.map((s) => <a key={s.id} href={`#${s.id}`}><b>{s.no}</b>{s.name}</a>)}
          </nav>
          <a className="proj-all" href={`${files}/solution.zip`} download={zipName(`${files}/solution.zip`)}>고친 코드 받기</a>
          <a className="proj-all" href={`${files}/${c.slides}`} target="_blank" rel="noopener">특강 슬라이드 보기</a>
        </aside>
        <div className="proj-main">
          <Html html={html} />
          <section id="lectures" className="case-lectures">
            <h2>함께 보면 좋은 강의</h2>
            <ul className="proj-review">
              {lectures.map((x) => <li key={x.dir}><Link href={`/chapters/${x.dir}/`}>{x.label} · {x.title}</Link></li>)}
            </ul>
          </section>
        </div>
      </div>
    </div>
  );
}
