import type { Metadata } from "next";
import Link from "next/link";
import { PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { load } from "@/lib/content";
import { renderReadme } from "@/lib/markdown";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";

type Params = { params: Promise<{ dir: string }> };
const get = (dir: string) => {
  const u = load().updates.find((x) => x.dir === dir);
  if (!u) throw new Error(`없는 릴리스 노트 ${dir}`);
  return u;
};

export function generateStaticParams() {
  return load().updates.map((u) => ({ dir: u.dir }));
}
export const dynamicParams = false;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const u = get((await params).dir);
  return pageMeta({
    path: `/updates/${u.dir}/`,
    title: fitTitle([`${u.title} · 소식`, u.title]),
    description: u.summary,
    type: "article",
    publishedTime: u.date,
    section: "업데이트",
    keywords: [u.title, "AX Engineer Roadmap 업데이트", "릴리스 노트"],
  });
}

export default async function UpdatePage({ params }: Params) {
  const u = get((await params).dir);
  const { html } = await renderReadme(`updates/${u.dir}`);
  // 그림은 누르면 원래 크기로 열리고, 강사용 절은 접어 둬요.
  const body = html
    .replace(/<img [^>]*src="([^"]+)"[^>]*>/g, (img, src: string) => `<a class="up-img" href="${src}" target="_blank" rel="noopener">${img}<span>크게 보기</span></a>`)
    .replace(/<h2 id="강사용">[\s\S]*?<\/h2>([\s\S]*?)(?=<h2|$)/, (_, rest: string) => `<details><summary>강사용 안내</summary>${rest}</details>`);
  // 이전은 더 오래된 소식, 다음은 더 새 소식이에요. 날짜가 같으면 curriculum.json에서 위에 적은 소식이 더 새것이에요.
  const all = [...load().updates].reverse().sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
  const i = all.indexOf(u);
  const prev = all[i - 1];
  const next = all[i + 1];
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["소식", "/updates/"],
            [u.title, `/updates/${u.dir}/`],
          ]),
          articleJsonLd({
            type: "BlogPosting",
            headline: u.title,
            description: u.summary,
            path: `/updates/${u.dir}/`,
            datePublished: u.date,
            section: "업데이트",
          }),
        ]}
      />
      <PageHead crumb={[["소식", "/updates/"], [u.title]]} eyebrow={<time dateTime={u.date}>{u.date}</time>} title={u.title} lede={u.summary} />
      <article className="prose up-doc" dangerouslySetInnerHTML={{ __html: body }} />
      {(prev || next) && (
        <nav className="pn" aria-label="이전, 다음 소식">
          {prev ? (
            <Link href={`/updates/${prev.dir}/`}><span><small>이전</small><b>{prev.title}</b></span></Link>
          ) : <span className="empty" />}
          {next && (
            <Link className="r" href={`/updates/${next.dir}/`}><span><small>다음</small><b>{next.title}</b></span></Link>
          )}
        </nav>
      )}
    </>
  );
}
