import type { Metadata } from "next";
import Link from "next/link";
import { load } from "@/lib/content";
import { extraLogos } from "@/lib/logos";
import { plainInline, renderInline } from "@/lib/inline";
import { HarnessScope } from "@/components/StudyFigures";
import { PageHead, extraCoverSrc } from "@/components/ui";
import ChapterBody from "@/components/ChapterBody";
import JsonLd from "@/components/JsonLd";
import TechnologyMark from "@/components/TechnologyMark";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";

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
  return pageMeta({
    path: `/extras/${e.dir}/`,
    title: `번외 ${e.title}`,
    description: plainInline(e.summary),
    image: extraCoverSrc(e.dir),
    imageAlt: `번외 강의 ${e.title} 표지`,
    type: "article",
    section: "실전 심화 · 번외 강의",
    keywords: [e.title, "번외 강의", "AX 엔지니어", "실전 심화"],
  });
}

export default async function ExtraPage({ params }: Params) {
  const e = get((await params).dir);
  const all = load().extras;
  const i = all.indexOf(e);
  const prev = all[i - 1];
  const next = all[i + 1];
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["실전 심화", "/tips/"],
            ["번외 강의", "/tips/#extras"],
            [e.title, `/extras/${e.dir}/`],
          ]),
          learningResourceJsonLd({
            name: `번외 강의 · ${e.title}`,
            description: plainInline(e.summary),
            path: `/extras/${e.dir}/`,
            image: extraCoverSrc(e.dir),
            isPartOfName: "실전 심화 · 번외 강의",
            isPartOfPath: "/tips/",
            keywords: [e.title, "번외 강의", "실전 심화"],
          }),
        ]}
      />
      <PageHead
        crumb={[["실전 심화", "/tips/"], ["번외 강의", "/tips/#extras"]]}
        icon={<TechnologyMark tools={extraLogos(e.dir)} />}
        title={e.title}
        lede={e.dir === "agent-harness" ? "하네스는 AI 코딩 도구에 붙이는 규칙, 권한, 검사예요. AI가 파일을 함부로 지우지 못하게 막고, 고친 코드를 스스로 검사하게 하는 법을 봐요." : <span dangerouslySetInnerHTML={{ __html: renderInline(e.summary) }} />}
      />
      <ChapterBody chapter={e} related={e.relatedChapters} inset={e.dir === "agent-harness" ? { after: "프롬프트에서-하네스까지", node: <HarnessScope /> } : undefined} />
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
