import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { Fold } from "@/components/Parts";
import { Crumb, Ic, Logo, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { load } from "@/lib/content";
import { renderReadme } from "@/lib/markdown";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";
import { dateKo, updateView } from "@/lib/updates-view";
import LaptopPicture from "./LaptopPicture";
import "../updates.css";

type Params = { params: Promise<{ dir: string }> };
const get = (dir: string) => {
  const u = load().updates.find((x) => x.dir === dir);
  if (!u) throw new Error(`없는 릴리스 노트 ${dir}`);
  return u;
};

/** 제목 태그 안의 글만 */
const plain = (h: string) => h.split("<").map((s, i) => (i ? s.slice(s.indexOf(">") + 1) : s)).join("").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#x?27;|&#39;/g, "'").replace(/&amp;/g, "&").trim();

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
  const view = updateView(u.dir, u.title);
  const { html } = await renderReadme(`updates/${u.dir}`);
  // 그림은 누르면 원래 크기로 열리고, 강사용 절은 접어 둬요.
  const body = html
    .replace(/<img [^>]*src="([^"]+)"[^>]*>/g, (img, src: string) => `<a class="up-img" href="${src}" target="_blank" rel="noopener">${img}<span>크게 보기</span></a>`)
    .replace(/<h2 id="강사용">[\s\S]*?<\/h2>([\s\S]*?)(?=<h2|$)/, (_, rest: string) => `<details><summary>강사용 안내</summary>${rest}</details>`);
  // 먼저 보여 줄 줄이 있는 소식은 원래 글을 절마다 접어 둬요. 차례(바뀐 점)는 접힌 제목과 같아서 빼요.
  const [intro, ...parts] = body.split(/(?=<h2[ >])/);
  const sections = parts.map((p) => {
    const m = /^<h2(?: id="([^"]*)")?[^>]*>([\s\S]*?)<\/h2>/.exec(p)!;
    return { id: m[1], title: plain(m[2]).replace(/^\d+\.\s*/, ""), html: p.slice(m[0].length) };
  }).filter((x) => x.title !== "바뀐 점");
  // 이전은 더 오래된 소식, 다음은 더 새 소식이에요. 날짜가 같으면 curriculum.json에서 위에 적은 소식이 더 새것이에요.
  const all = [...load().updates].reverse().sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0));
  const i = all.indexOf(u);
  const prev = all[i - 1];
  const next = all[i + 1];
  return (
    <div className="ud">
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
      <Crumb items={[["소식", "/updates/"], [dateKo(u.date.slice(0, 7)), "/updates/"]]} />
      <PageHead title={u.title} lede={<time dateTime={u.date}>{dateKo(u.date)}</time>} />
      {view.rows ? (
        <>
          {view.picture === "laptop" && <LaptopPicture />}
          <ul className="rows">
            {view.rows.map((r) => (
              <li key={r.href}>
                <Link className="row" href={r.href}>
                  <span className="ib">{r.logo ? <Logo k={r.logo} size={28} /> : <Ic n={r.icon!} />}</span>
                  <span className="tx"><b>{r.title}</b><span>{r.sub}</span></span>
                  <ChevronRight className="go" aria-hidden />
                </Link>
              </li>
            ))}
          </ul>
          {view.start && (
            <section className="sec">
              <SecHead title="먼저 볼 강의" />
              <p className="ud-start">{view.start.text}</p>
              <Link className="btn pri big" href={view.start.href}>{view.start.label}</Link>
            </section>
          )}
          <section className="sec">
            <SecHead title="바뀐 점 자세히" />
            <div className="prose ud-intro" dangerouslySetInnerHTML={{ __html: intro }} />
            <div className="folds">
              {sections.map((x) => <Fold key={x.title} title={x.title} anchor={x.id}><div className="prose ud-doc" dangerouslySetInnerHTML={{ __html: x.html }} /></Fold>)}
            </div>
          </section>
        </>
      ) : (
        <article className="prose ud-doc" dangerouslySetInnerHTML={{ __html: body }} />
      )}
      {(prev || next) && (
        <nav className="pn" aria-label="이전, 다음 소식">
          {prev ? (
            <Link href={`/updates/${prev.dir}/`}><span><small>이전 소식</small><b>{updateView(prev.dir, prev.title).title}</b></span></Link>
          ) : <span className="empty" />}
          {next && (
            <Link className="r" href={`/updates/${next.dir}/`}><span><small>다음 소식</small><b>{updateView(next.dir, next.title).title}</b></span></Link>
          )}
        </nav>
      )}
    </div>
  );
}
