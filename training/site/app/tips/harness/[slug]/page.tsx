import type { Metadata } from "next";
import { readFile } from "node:fs/promises";
import path from "node:path";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronRight } from "lucide-react";
import { IncidentTimeline, ReviewTime } from "@/components/StudyFigures";
import JsonLd from "@/components/JsonLd";
import LessonTools from "@/components/LessonTools";
import ReadingFrame, { LessonHead, LessonPager } from "@/components/ReadingFrame";
import { Ic } from "@/components/ui";
import { advanced, lessons } from "@/lib/ax";
import { rehypeLesson } from "@/lib/lesson";
import { renderMarkdown } from "@/lib/markdown";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { changedOn } from "@/lib/lastmod";
import "@/components/lesson.css";
import "@/components/chapter-reading.css";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => advanced.map(({slug}) => ({slug}));
const find = (slug: string) => advanced.find(h => h.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props): Promise<Metadata> {
  const {slug, title, summary} = find((await params).slug);
  return pageMeta({
    path: `/tips/harness/${slug}/`,
    title: `${title} · AI 에이전트 하네스`,
    description: joinDescription([summary, "쇼핑몰 반품 안내 업무로 배우는 AI 에이전트 하네스 심화 강의예요."]),
    modifiedTime: changedOn(`training/site/content/harness/${slug}.md`),
    type: "article",
    section: "에이전트 심화",
    keywords: [title, "AI 에이전트 하네스", "에이전트 운영", "AX 심화"],
  });
}
function Row({ href, icon, title, kind }: { href: string; icon: string; title: string; kind: string }) {
  return (
    <li>
      <Link className="row" href={href}>
        <span className="ib"><Ic n={icon} /></span>
        <span className="tx"><b>{title}</b><span>{kind}</span></span>
        <ChevronRight className="go" aria-hidden />
      </Link>
    </li>
  );
}
export default async function Deep({params}: Props) {
  const lesson = find((await params).slug);
  const i = advanced.indexOf(lesson);
  const items = advanced.map((a) => ({ href: `/tips/harness/${a.slug}/`, title: a.title }));
  const prev = items[i - 1];
  const next = items[i + 1] ?? { href: "/ax/projects/support/", title: "고객 문의 처리 시스템" };
  const related = lessons.filter(l => l.extra === lesson.slug);
  const md = await readFile(path.join(process.cwd(), "content", "harness", `${lesson.slug}.md`), "utf8");
  const html = await renderMarkdown(md, (h) => h, [rehypeLesson]);
  const cut = lesson.slug === "operations" ? html.indexOf("</table>") : -1;
  const end = cut < 0 ? html.length : html.indexOf("</div>", cut) + 6;
  const rest = html.slice(end);
  // 중단과 복구의 상황을 적은 둘째 문단 바로 뒤에 시간선을 놓아요
  const at = rest.indexOf("중단과 복구</");
  const stop = at < 0 ? rest.length : rest.indexOf("</p>", rest.indexOf("</p>", at) + 4) + 4;
  const [head, tail, after] = [html.slice(0, end), rest.slice(0, stop), rest.slice(stop)];
  return (
    <ReadingFrame
      here={items[i].href}
      short={lesson.title}
      mini={`에이전트 심화 ${i + 1}편`}
      crumb={[{ href: "/tips/", title: "실전 심화" }, { href: "/tips/#harness", title: "에이전트 심화" }]}
      list="/tips/#harness"
      prev={prev}
      next={next}
      course={{ title: "에이전트 심화", logo: "claude", groups: [{ title: "에이전트 심화", items }] }}
    >
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["실전 심화", "/tips/"],
            ["에이전트 심화", "/tips/#harness"],
            [lesson.title, `/tips/harness/${lesson.slug}/`],
          ]),
          articleJsonLd({
            type: "TechArticle",
            headline: lesson.title,
            description: lesson.summary,
            path: `/tips/harness/${lesson.slug}/`,
            dateModified: changedOn(`training/site/content/harness/${lesson.slug}.md`),
            section: "에이전트 심화",
            keywords: [lesson.title, "AI 에이전트", "하네스", "AX 엔지니어링"],
          }),
        ]}
      />
      <LessonHead title={lesson.title} />
      <p className="lede rd-lede">{lesson.summary}</p>
      <div className="chapter-reading rd-doc">
        <div id="panel-lesson">
          <article className="lesson" aria-label="강의">
            {/* 첫 표 바로 뒤에 두 버전의 시간을 막대로 견줘요 */}
            <div className="prose" dangerouslySetInnerHTML={{__html: head}}/>
            {tail && <ReviewTime />}
            {tail && <div className="prose" dangerouslySetInnerHTML={{__html: tail}}/>}
            {after && <IncidentTimeline />}
            {after && <div className="prose" dangerouslySetInnerHTML={{__html: after}}/>}
          </article>
          <nav className="sec lesson-related" aria-labelledby="related-h">
            <h2 id="related-h">이어서 볼 것</h2>
            <ul className="rows">
              {related.map((l) => <Row key={l.slug} href={`/ax/${l.slug}/`} icon="briefcase" title={l.title} kind="AX 엔지니어링" />)}
              <Row href="/extras/agent-harness/" icon="book-open" title="AI 에이전트 하네스 만들기" kind="번외 강의" />
              {lesson.slug === "operations" && <Row href="/ax/projects/support/#files" icon="download" title="반품 문의와 평가 파일 받기" kind="이 글의 실습 파일" />}
            </ul>
          </nav>
        </div>
      </div>
      <LessonTools />
      <LessonPager prev={prev} next={next} />
    </ReadingFrame>
  );
}
