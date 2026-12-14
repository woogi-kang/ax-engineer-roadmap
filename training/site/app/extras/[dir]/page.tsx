import type { Metadata } from "next";
import Link from "next/link";
import { load } from "@/lib/content";
import { extraLogos } from "@/lib/logos";
import { plainInline, renderInline } from "@/lib/inline";
import { PageHead } from "@/components/ui";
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
  const all = load().extras;
  const i = all.indexOf(e);
  const prev = all[i - 1];
  const next = all[i + 1];
  return (
    <>
      <PageHead
        crumb={[["실전 심화", "/tips/"], ["번외 강의", "/tips/#extras"]]}
        icon={<TechnologyMark tools={extraLogos(e.dir)} />}
        eyebrow="번외 강의"
        title={e.title}
        lede={<span dangerouslySetInnerHTML={{ __html: renderInline(e.summary) }} />}
      />
      <ChapterBody chapter={e} related={e.relatedChapters} />
      {(prev || next) && (
        <nav className="pn" aria-label="이전, 다음 번외 강의">
          {prev ? (
            <Link href={`/extras/${prev.dir}/`}><span><small>이전</small><b>{prev.title}</b></span></Link>
          ) : <span className="empty" />}
          {next && (
            <Link className="r" href={`/extras/${next.dir}/`}><span><small>다음</small><b>{next.title}</b></span></Link>
          )}
        </nav>
      )}
    </>
  );
}
