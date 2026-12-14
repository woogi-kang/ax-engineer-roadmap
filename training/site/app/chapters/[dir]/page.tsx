import type { Metadata } from "next";
import Link from "next/link";
import { getChapter, load } from "@/lib/content";
import { chapterLogos } from "@/lib/logos";
import { renderInline, plainInline } from "@/lib/inline";
import { Crumb, PageHead } from "@/components/ui";
import ChapterBody from "@/components/ChapterBody";
import TechnologyMark from "@/components/TechnologyMark";
import "./chapter.css";

type Params = { params: Promise<{ dir: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return load().chapters.map((c) => ({ dir: c.dir }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const c = getChapter((await params).dir);
  return { title: `${c.no} · ${c.title}`, description: plainInline(c.goal) };
}

export default async function ChapterPage({ params }: Params) {
  const c = getChapter((await params).dir);
  return (
    <>
      <Crumb items={[["개발 기초", "/lectures/"], [c.stageTitle, `/lectures/#stage-${c.stageNo}`], [c.groupTitle]]} />
      <PageHead
        icon={<TechnologyMark tools={chapterLogos(c.no, c.track, c.dir)} />}
        eyebrow={`${c.no}강 · ${c.level}`}
        title={c.title}
        lede={<span dangerouslySetInnerHTML={{ __html: renderInline(c.goal) }} />}
      />
      <ChapterBody chapter={c} />
      <nav className="pn chapter-pager" aria-label="이전, 다음 강의">
        {c.prev ? (
          <Link href={`/chapters/${c.prev.dir}/`}>
            <span><small>이전 강의</small><b>{c.prev.no} · {c.prev.title}</b></span>
          </Link>
        ) : <span className="empty" />}
        {c.next && (
          <Link className="r" href={`/chapters/${c.next.dir}/`}>
            <span><small>다음 강의</small><b>{c.next.no} · {c.next.title}</b></span>
          </Link>
        )}
      </nav>
    </>
  );
}
