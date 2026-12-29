import type { Metadata } from "next";
import { getChapter, load } from "@/lib/content";
import { chapterLogos } from "@/lib/logos";
import { renderInline, plainInline } from "@/lib/inline";
import { MetadataPlaces } from "@/components/StudyFigures";
import { coverSrc } from "@/components/ui";
import ReadingFrame, { LessonHead, LessonPager, type ReadingLink } from "@/components/ReadingFrame";
import ChapterBody from "@/components/ChapterBody";
import JsonLd from "@/components/JsonLd";
import TechnologyMark from "@/components/TechnologyMark";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";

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
  const stage = load().stages[c.stageNo - 1];
  const list = `/lectures/#stage-${c.stageNo}`;
  // 과목 마지막 강의의 다음과 첫 강의의 이전은 미니 프로젝트예요.
  const prev: ReadingLink | undefined = c.prevProject
    ? { href: `/lectures/projects/${c.prevProject.dir}/`, title: `미니 프로젝트: ${c.prevProject.title}` }
    : c.prev ? { href: `/chapters/${c.prev.dir}/`, title: c.prev.title } : undefined;
  const next: ReadingLink | undefined = c.nextProject
    ? { href: `/lectures/projects/${c.nextProject.dir}/`, title: `미니 프로젝트: ${c.nextProject.title}` }
    : c.next ? { href: `/chapters/${c.next.dir}/`, title: c.next.title } : undefined;
  return (
    <ReadingFrame
      here={`/chapters/${c.dir}/`}
      short={`${c.seq}강 ${c.title}`}
      crumb={[{ href: "/lectures/", title: "개발 기초" }, { href: list, title: c.stageTitle }]}
      list={list}
      prev={prev}
      next={next}
      course={{
        title: stage.title,
        logo: stage.logo,
        groups: stage.groups.map((g) => ({ title: g.title, items: g.chapters.map((x) => ({ href: `/chapters/${x.dir}/`, title: x.title })) })),
        project: stage.project ? { href: `/lectures/projects/${stage.project.dir}/`, title: stage.project.title } : undefined,
      }}
    >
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
      <LessonHead
        icon={<TechnologyMark tools={chapterLogos(c.no, c.track, c.dir)} />}
        title={c.title}
        level={c.level}
        lede={<span dangerouslySetInnerHTML={{ __html: renderInline(c.goal) }} />}
      />
      {c.dir === "101-next-metadata" && <MetadataPlaces />}
      <ChapterBody chapter={c} />
      <LessonPager prev={prev} next={next} />
    </ReadingFrame>
  );
}
