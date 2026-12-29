import type { Metadata } from "next";
import Link from "next/link";
import { ArrowUpRight, ChevronRight, Gift, History, MessageCircle } from "lucide-react";
import JsonLd from "@/components/JsonLd";
import LessonTools from "@/components/LessonTools";
import PageToc from "@/components/PageToc";
import { StepFlow } from "@/components/Parts";
import { Crumb, Ic, Logo, SecHead } from "@/components/ui";
import { BLOG_FEED, CATEGORIES, DISCUSS_URL, KIND_IC, authorUrl, editUrl, getPost, historyUrl, postDescription, postHref, postLesson, postLogo, posts, renderPost, safeHref, type BlogPost, type PostBlock } from "@/lib/blog";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";
import { dateKo } from "@/lib/updates-view";
import "@/components/lesson.css";
import "../blog.css";

type Params = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return posts().map((p) => ({ slug: p.slug }));
}
export const dynamicParams = false;

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const p = getPost((await params).slug);
  return pageMeta({
    path: postHref(p),
    title: fitTitle([`${p.title} · 블로그`, p.title]),
    description: postDescription(p),
    type: "article",
    publishedTime: p.date,
    modifiedTime: p.updated ?? undefined,
    section: p.category,
    author: p.name,
    feed: { url: BLOG_FEED, title: "블로그 RSS" },
  });
}

/** 분류마다 꼭 적는 것: 원문과 날짜, 도구와 버전, 기간과 범위 */
function Facts({ p }: { p: BlogPost }) {
  const logo = postLogo(p);
  if (!p.facts.length) return null;
  return (
    <dl className="bp-facts">
      {p.facts.map((f, i) => (
        <div key={f.name}>
          <dt>{f.name}</dt>
          <dd>
            {i === 0 && logo && <Logo k={logo} size={20} />}
            {f.href ? <a href={safeHref(f.href)} target="_blank" rel="noopener noreferrer">{f.value}<ArrowUpRight aria-hidden="true" /></a> : f.value}
          </dd>
        </div>
      ))}
    </dl>
  );
}

function Block({ b }: { b: PostBlock }) {
  if (b.kind === "html") return <div className="prose" dangerouslySetInnerHTML={{ __html: b.html }} />;
  if (b.kind === "steps") return <StepFlow steps={b.steps} />;
  if (b.kind === "button") {
    const out = /^https?:/.test(b.href);
    return <p className="bp-go">{out ? <a className="btn pri" href={b.href} target="_blank" rel="noopener noreferrer">{b.label}</a> : <Link className="btn pri" href={b.href}>{b.label}</Link>}</p>;
  }
  return (
    <ul className="rows bp-rows">
      {b.rows.map((r) => {
        const kind = CATEGORIES.find((c) => c === r.title);
        return (
          <li className="row" key={r.title}>
            {kind && <span className="ib"><Ic n={KIND_IC[kind]} /></span>}
            <span className="tx"><b>{r.title}</b><span>{r.sub}</span></span>
            {r.note && <span className="bp-note">{r.note}</span>}
          </li>
        );
      })}
    </ul>
  );
}

export default async function BlogPostPage({ params }: Params) {
  const p = getPost((await params).slug);
  const { blocks, toc } = await renderPost(p);
  const lesson = postLesson(p);
  // 목록은 새 글이 위예요. 이전은 더 오래된 글, 다음은 더 새 글이에요.
  const all = posts();
  const i = all.indexOf(p);
  const prev = all[i + 1];
  const next = all[i - 1];
  return (
    <div className="bp">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["블로그", "/blog/"],
            [p.title, postHref(p)],
          ]),
          articleJsonLd({
            type: "BlogPosting",
            headline: p.title,
            description: postDescription(p),
            path: postHref(p),
            datePublished: p.date,
            dateModified: p.updated,
            section: p.category,
            author: { name: p.name, url: authorUrl(p) },
          }),
        ]}
      />
      <Crumb items={[["블로그", "/blog/"], [p.category, `/blog/?kind=${encodeURIComponent(p.category)}`]]} />
      <div className="two">
        <div>
          <header className="bp-head">
            <h1>{p.title}</h1>
            <p className="bp-meta">
              <b><Ic n={KIND_IC[p.category]} />{p.category}</b>
              <time dateTime={p.date}>{dateKo(p.date)}</time>
              <a href={authorUrl(p)} target="_blank" rel="noopener noreferrer">{p.name}</a>
            </p>
          </header>
          {p.sponsor && <aside className="bp-mark is-gift"><Gift aria-hidden="true" /><p><b>{p.sponsor.what}</b>{p.sponsor.terms}</p></aside>}
          {p.updated && <aside className="bp-mark"><History aria-hidden="true" /><p><b><time dateTime={p.updated}>{dateKo(p.updated)}</time>에 고쳤어요</b>{p.change}</p></aside>}
          <Facts p={p} />
          <article className="lesson bp-doc">
            {blocks.map((b, n) => <Block key={n} b={b} />)}
          </article>
          {lesson && (
            <section className="sec">
              <SecHead title="이어서 볼 강의" />
              <Link className="row" href={lesson.href}>
                <span className="ib"><Logo k={lesson.logo} size={28} /></span>
                <span className="tx"><b>{lesson.title}</b><span>{lesson.label}</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            </section>
          )}
          <aside className="bp-fix" aria-labelledby="fix">
            <div>
              <h2 id="fix">틀린 곳을 찾았나요?</h2>
              <p>고친 글을 보내면 확인하고 반영해요.</p>
            </div>
            <a className="bp-link" href={historyUrl(p)} target="_blank" rel="noopener noreferrer"><History aria-hidden="true" />바뀐 기록</a>
            <a className="bp-link" href={DISCUSS_URL} target="_blank" rel="noopener noreferrer"><MessageCircle aria-hidden="true" />의견 남기기</a>
            <a className="btn" href={editUrl(p)} target="_blank" rel="noopener noreferrer">GitHub에서 고치기</a>
          </aside>
          {(prev || next) && (
            <nav className="pn" aria-label="이전, 다음 글">
              {prev ? (
                <Link href={postHref(prev)}><span><small>이전 글</small><b>{prev.title}</b></span></Link>
              ) : <span className="empty" />}
              {next && (
                <Link className="r" href={postHref(next)}><span><small>다음 글</small><b>{next.title}</b></span></Link>
              )}
            </nav>
          )}
        </div>
        <PageToc items={toc} />
      </div>
      <LessonTools />
    </div>
  );
}
