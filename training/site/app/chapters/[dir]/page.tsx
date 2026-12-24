import type { Metadata } from "next";
import Link from "next/link";
import { getChapter, load } from "@/lib/content";
import { chapterLogos } from "@/lib/logos";
import { renderInline, plainInline } from "@/lib/inline";
import { MetadataPlaces } from "@/components/StudyFigures";
import { PageHead, coverSrc } from "@/components/ui";
import ChapterBody from "@/components/ChapterBody";
import JsonLd from "@/components/JsonLd";
import TechnologyMark from "@/components/TechnologyMark";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";
import "./chapter.css";

type Params = { params: Promise<{ dir: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return load().chapters.map((c) => ({ dir: c.dir }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const c = getChapter((await params).dir);
  const desc = plainInline(c.goal);
  const subjectLabel = c.stageTitle === "SQL" || c.dir.includes("-sql-") ? "SQL" : c.track;
  const hasSubject = c.title.toLowerCase().includes(subjectLabel.toLowerCase());
  const seoTitle = hasSubject ? `${c.title} · ${c.level} 무료 강의` : `${subjectLabel} ${c.title} · ${c.level} 무료 강의`;
  return pageMeta({
    path: `/chapters/${c.dir}/`,
    title: seoTitle,
    description: `${subjectLabel} ${c.level} 강의(${c.label}): ${desc} 브라우저에서 바로 실습할 수 있어요.`,
    image: coverSrc(c.no),
    imageAlt: `${c.label} ${c.title} 슬라이드 표지`,
    type: "article",
    publishedTime: c.added ?? undefined,
    section: c.stageTitle,
    tags: [subjectLabel, c.track, c.stageTitle, c.level, ...(c.keyword ? [c.keyword] : [])],
    keywords: [c.title, subjectLabel, c.track, c.stageTitle, c.groupTitle, `${subjectLabel} 기초`, "무료 개발 강의", "브라우저 실습"],
  });
}

export default async function ChapterPage({ params }: Params) {
  const c = getChapter((await params).dir);
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["개발 기초", "/lectures/"],
            [c.stageTitle, `/lectures/#stage-${c.stageNo}`],
            [`${c.seq} · ${c.title}`, `/chapters/${c.dir}/`],
          ]),
          learningResourceJsonLd({
            name: `${c.label} · ${c.title}`,
            description: plainInline(c.goal),
            path: `/chapters/${c.dir}/`,
            image: coverSrc(c.no),
            educationalLevel: c.level,
            datePublished: c.added,
            teaches: plainInline(c.goal),
            isPartOfName: `개발 기초 · ${c.stageTitle}`,
            isPartOfPath: "/lectures/",
            keywords: [c.track, c.stageTitle, c.groupTitle, c.title],
          }),
        ]}
      />
      <PageHead
        crumb={[["개발 기초", "/lectures/"], [c.stageTitle, `/lectures/#stage-${c.stageNo}`], [c.groupTitle]]}
        icon={<TechnologyMark tools={chapterLogos(c.no, c.track, c.dir)} />}
        eyebrow={`${c.label} · ${c.level}`}
        title={c.title}
        lede={<span dangerouslySetInnerHTML={{ __html: renderInline(c.goal) }} />}
      />
      {c.dir === "101-next-metadata" && <MetadataPlaces />}
      <ChapterBody chapter={c} />
      <nav className="pn chapter-pager" aria-label="이전, 다음 강의">
        {c.prevProject ? (
          <Link href={`/lectures/projects/${c.prevProject.dir}/`}>
            <span><small>이전</small><b>{c.prevProject.stageTitle} 미니 프로젝트 · {c.prevProject.title}</b></span>
          </Link>
        ) : c.prev ? (
          <Link href={`/chapters/${c.prev.dir}/`}>
            <span><small>이전</small><b>{c.prev.label} · {c.prev.title}</b></span>
          </Link>
        ) : <span className="empty" />}
        {c.nextProject ? (
          <Link className="r" href={`/lectures/projects/${c.nextProject.dir}/`}>
            <span><small>다음</small><b>{c.nextProject.stageTitle} 미니 프로젝트 · {c.nextProject.title}</b></span>
          </Link>
        ) : c.next && (
          <Link className="r" href={`/chapters/${c.next.dir}/`}>
            <span><small>다음</small><b>{c.next.label} · {c.next.title}</b></span>
          </Link>
        )}
      </nav>
    </>
  );
}
