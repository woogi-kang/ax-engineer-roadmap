import type { Metadata } from "next";
import Link from "next/link";
import { PageHead } from "@/components/ui";
import { load } from "@/lib/content";
import { renderReadme } from "@/lib/markdown";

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
  return { title: u.title, description: u.summary };
}

export default async function UpdatePage({ params }: Params) {
  const u = get((await params).dir);
  const { html } = await renderReadme(`updates/${u.dir}`);
  // 이전은 더 오래된 소식, 다음은 더 새 소식이에요.
  const all = [...load().updates].sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
  const i = all.indexOf(u);
  const prev = all[i - 1];
  const next = all[i + 1];
  return (
    <>
      <PageHead crumb={[["소식", "/updates/"], [u.title]]} eyebrow={<time dateTime={u.date}>{u.date}</time>} title={u.title} lede={u.summary} />
      <article className="prose" dangerouslySetInnerHTML={{ __html: html }} />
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
