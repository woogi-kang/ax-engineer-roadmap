import type { Metadata } from "next";
import { load } from "@/lib/content";
import { extraLogos } from "@/lib/logos";
import { plainInline, renderInline } from "@/lib/inline";
import { Crumb, PageHead } from "@/components/ui";
import ChapterBody from "@/components/ChapterBody";
import TechnologyMark from "@/components/TechnologyMark";

type Params = { params: Promise<{ dir: string }> };
const get = (dir: string) => {
  const e = load().extras.find((x) => x.dir === dir);
  if (!e) throw new Error(`없는 번외 ${dir}`);
  return e;
};
export const dynamicParams = false;
export function generateStaticParams() {
  return load().extras.map((e) => ({ dir: e.dir }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const e = get((await params).dir);
  return { title: `번외 ${e.title}`, description: plainInline(e.summary) };
}

export default async function ExtraPage({ params }: Params) {
  const e = get((await params).dir);
  return (
    <>
      <Crumb items={[["개발 기초", "/lectures/"], ["기초 보충", "/lectures/#extras"], [e.title]]} />
      <PageHead
        icon={<TechnologyMark tools={extraLogos(e.dir)} />}
        eyebrow="번외"
        title={e.title}
        lede={<span dangerouslySetInnerHTML={{ __html: renderInline(e.summary) }} />}
      />
      <ChapterBody chapter={e} related={e.relatedChapters} />
    </>
  );
}
