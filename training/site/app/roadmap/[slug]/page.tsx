import type { Metadata } from "next";
import Link from "next/link";
import GithubSlugger from "github-slugger";
import { lessons } from "@/lib/ax";
import { load, type Chapter } from "@/lib/content";
import views from "@/content/topic-view.json";
import { roadmap, topicBySlug, ghBlob, ROADMAP_URL, type Topic } from "@/lib/roadmap";
import { links, topicChapters } from "@/lib/links";
import { chapterLogo } from "@/lib/logos";
import { polite } from "@/lib/polite";
import { shortTitle, stageShort } from "@/lib/site";
import { topicSections, findSec, firstPara, listOf, secHtml, templateLinks, type Sec } from "@/lib/topic";
import { Check, ChevronRight, X } from "lucide-react";
import { CurrentFlow } from "@/components/StudyFigures";
import { Checks, Fold, PlainTable, StepFlow } from "@/components/Parts";
import PageToc from "@/components/PageToc";
import { Crumb, Ic, Logo, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { changedOn } from "@/lib/lastmod";
import OpenOnHash from "./OpenOnHash";
import { Seats, WorkLoop } from "./RolePictures";
import "./topic.css";

type Params = { params: Promise<{ slug: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return roadmap().topics.map((t) => ({ slug: t.slug }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const t = topicBySlug((await params).slug);
  const stage = roadmap().stages[t.stage - 1];
  // "P1 · 안전한 보조 도구"는 검색 결과에서 뜻이 통하게 이름을 앞에 둬요
  const [, code, bare] = /^(P\d) · (.+)$/.exec(t.t) ?? [];
  const goal = t.kind === "step" ? firstPara(findSec(topicSections(t).secs, /^목적/)?.md).split(/(?<=[.?!]) /)[0] : t.q;
  const about = {
    doc: `AX 엔지니어 로드맵 ${t.stage}단계 문서 '${t.t}'의 내용을 옮겼어요.`,
    area: `AX 엔지니어 로드맵 ${t.stage}단계 '${t.t}'에서 알아야 할 것과 그 까닭을 정리했어요.`,
    step: `AX 엔지니어 로드맵 ${t.stage}단계 '${t.t}'의 할 일, 산출물, 통과 기준을 정리했어요.`,
    project: `AX 엔지니어 로드맵 ${t.stage}단계 프로젝트의 확인할 결과, 통과 기준, 중단 조건을 정리했어요.`,
  }[t.kind];
  return pageMeta({
    path: `/roadmap/${t.slug}/`,
    title: `${bare ? `${bare} 프로젝트(${code})` : t.t} · AX 엔지니어 로드맵`,
    description: joinDescription([goal || about, goal && about]),
    modifiedTime: changedOn(t.path),
    type: "article",
    section: `로드맵 ${t.stage}단계`,
    keywords: [t.t, "AX 엔지니어 로드맵", stage.title, "AI 업무 전환"],
  });
}

/** 주제마다 먼저 보여 줄 짧은 글. 원문은 화면 아래 접어 둔 문서에 그대로 있어요. */
type View = {
  lede: string;
  title?: string;
  short?: string;
  own?: string[][];
  cardsTitle?: string;
  cards?: { t: string; d: string; ic?: string }[];
  flowTitle?: string;
  flow?: (string | number)[][];
  tableTitle?: string;
  table?: { head: string[]; rows: string[][] };
  pass?: string[];
  next?: string[];
};
const viewOf = (slug: string): View => {
  const v = (views.topics as Record<string, View>)[slug];
  if (!v) throw new Error(`content/topic-view.json에 없는 로드맵 주제: ${slug}`);
  return v;
};
/** "P2 · 담당자 승인" → "담당자 승인" */
const nameOf = (t: Topic) => t.t.replace(/^P\d · /, "");
const SHOWN = 6; // 이어서 볼 강의를 이만큼만 펼치고 나머지는 접어요

function LessonRows({ list, byNo }: { list: string[]; byNo: Map<string, Chapter> }) {
  return (
    <ul className="rows tp-lec">
      {list.map((n) => {
        const c = byNo.get(n)!;
        return (
          <li key={n}>
            <Link className="row" href={`/chapters/${c.dir}/`}>
              <Logo k={chapterLogo(n, c.track, c.dir)} size={30} />
              <span className="tx"><b>{shortTitle(c.title)}</b><span>{c.stageTitle}</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        );
      })}
    </ul>
  );
}

/** "알아야 할 것" 한 줄에 붙는 강의 이름들 */
function KnowLinks({ nos, byNo }: { nos: string[]; byNo: Map<string, Chapter> }) {
  if (!nos.length) return <span>강의를 준비하고 있어요</span>;
  return (
    <span className="tp-know">
      {nos.map((n) => {
        const l = n.startsWith("ax:") ? lessons.find((x) => `ax:${x.slug}` === n)! : null;
        const c = l ? null : byNo.get(n)!;
        return <Link key={n} href={l ? `/ax/${l.slug}/` : `/chapters/${c!.dir}/`}>{l ? l.title : shortTitle(c!.title)}</Link>;
      })}
    </span>
  );
}

export default async function TopicPage({ params }: Params) {
  const t = topicBySlug((await params).slug);
  const r = roadmap();
  const stage = r.stages[t.stage - 1];
  const stageName = stageShort(stage.title);
  const view = viewOf(t.slug);
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const { intro, secs } = topicSections(t);
  const link = links().byTopic[t.slug];
  const nos = view.next ?? topicChapters(t.slug);

  /* 화면 위로 꺼내 보인 절은 아래 문서에서 빼요. 줄여 적은 것(content/topic-view.json)은 원문도 남겨 둬요. */
  const used = new Set<Sec>();
  const take = (re: RegExp) => {
    const s = findSec(secs, re);
    if (s) used.add(s);
    return listOf(s?.md);
  };
  const know = t.kind === "area" ? take(/^알아야 할 것/) : [];
  const tasks = t.kind === "step" ? take(/^주요 작업/).map(polite) : [];
  const pass = view.pass ?? (t.kind === "step" ? take(/^통과 기준/).map(polite) : []);
  const stop = t.kind === "step" ? take(/^중단 신호/).map(polite) : [];
  const cardHref = (n: number) => (t.slug === "competency-map" ? `#sec-${secs.findIndex((s) => s.title.startsWith(`${n + 2}. `))}` : undefined);

  const slugger = new GithubSlugger();
  const rest = secs.map((s, n) => ({ s, n, anchor: slugger.slug(s.title) })).filter(({ s }) => !used.has(s));
  // Each Markdown fragment starts its own heading counter. Reserve IDs in page order.
  const own = ["own", "end", "seats", "cards", "flow", "tasks", "know", "cases", "pass", "stop", "next", "forms", "doc"].map((x) => `tp-${x}`);
  const seen = new Set([...own, ...rest.flatMap(({ anchor, n }) => [anchor, `sec-${n}`])]);
  const uniqueHeadings = (html: string) =>
    html.replace(/(<h[1-6] id=")([^"]+)"/g, (_, prefix, id) => {
      let key = id;
      for (let suffix = 1; seen.has(key); suffix++) key = `${id}-${suffix}`;
      seen.add(key);
      return `${prefix}${key}"`;
    });
  const introHtml = intro ? uniqueHeadings(await secHtml(t, intro)) : "";
  const restHtml = (await Promise.all(rest.map(({ s }) => secHtml(t, s.md)))).map(uniqueHeadings);
  const forms = templateLinks(t);
  const i = r.topics.indexOf(t);
  const prev = r.topics[i - 1];
  const next = r.topics[i + 1];
  const project = t.kind === "project";
  const title = view.title ?? nameOf(t);

  const toc = [
    view.own && { id: "tp-own", text: "맡는 일" },
    view.own && { id: "tp-end", text: "일이 끝나는 곳" },
    view.own && { id: "tp-seats", text: "조직에서 앉는 자리" },
    view.cards && { id: "tp-cards", text: view.cardsTitle! },
    view.flowTitle && { id: "tp-flow", text: view.flowTitle },
    tasks.length > 0 && { id: "tp-tasks", text: "이 순서로 해요" },
    know.length > 0 && { id: "tp-know", text: "알아야 할 것" },
    !project && pass.length > 0 && { id: "tp-pass", text: "통과 기준" },
    stop.length > 0 && { id: "tp-stop", text: "이러면 멈춰요" },
    nos.length > 0 && { id: "tp-next", text: "이어서 볼 강의" },
    forms.length > 0 && { id: "tp-forms", text: "같이 쓰는 양식" },
    { id: "tp-doc", text: "문서 자세히 읽기" },
  ].filter((x) => !!x);

  return (
    <div className="tp-page">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["로드맵", "/roadmap/"],
            [`${t.stage}. ${stageName}`, `/roadmap/#stage-${t.stage}`],
            [t.t, `/roadmap/${t.slug}/`],
          ]),
          articleJsonLd({
            type: "TechArticle",
            headline: t.t,
            description: view.lede,
            path: `/roadmap/${t.slug}/`,
            dateModified: changedOn(t.path),
            section: `${t.stage}단계 · ${stage.title}`,
            keywords: [t.t, stage.title, "AX 엔지니어 로드맵"],
          }),
        ]}
      />
      <Crumb items={[["로드맵", "/roadmap/"], [stageName, `/roadmap/#stage-${t.stage}`], ...(project ? [[`P${t.n}`] as [string]] : [])]} />
      <div className={project ? "two has-card" : "two"}>
        <div>
          <PageHead title={title} lede={view.lede} />

          {view.own && (
            <>
              <section id="tp-own" aria-label="맡는 일" className="tp-own">
                <p className="tp-own-h" aria-hidden="true"><span>맡아요</span><span>혼자 정하지 않아요</span></p>
                <ul>
                  {view.own.map(([yes, no]) => (
                    <li key={yes}>
                      <b><Check aria-label="맡아요" /><span>{yes}</span></b>
                      <span><X aria-label="혼자 정하지 않아요" /><span>{no}</span></span>
                    </li>
                  ))}
                </ul>
              </section>
              <section className="sec" id="tp-end">
                <SecHead title="일이 끝나는 곳" />
                <p className="sec-sub">만들고 끝나지 않아요. 넘겨받을 사람이 정해져야 끝나요.</p>
                <WorkLoop />
              </section>
              <section className="sec" id="tp-seats">
                <SecHead title="조직에서 앉는 자리" />
                <p className="sec-sub">파란 점이 AX 엔지니어예요.</p>
                <Seats />
              </section>
            </>
          )}

          {project && view.flow && <StepFlow steps={view.flow.map(([text, human]) => ({ text: String(text), human: !!human }))} />}

          {view.cards && (
            <section id="tp-cards">
              <SecHead title={view.cardsTitle} />
              <ul className="rows">
                {view.cards.map((c, n) => {
                  const href = cardHref(n);
                  const inner = (
                    <>
                      <span className="ib">{c.ic ? <Ic n={c.ic} /> : <b>{n + 1}</b>}</span>
                      <span className="tx"><b>{c.t}</b><span>{c.d}</span></span>
                      {href && <ChevronRight className="go" aria-hidden />}
                    </>
                  );
                  return <li key={c.t}>{href ? <a className="row" href={href}>{inner}</a> : <div className="row">{inner}</div>}</li>;
                })}
              </ul>
            </section>
          )}

          {!project && view.flow && (
            <section className="sec" id="tp-flow">
              <SecHead title={view.flowTitle} />
              <StepFlow steps={view.flow.map(([text, human]) => ({ text: String(text), human: !!human }))} />
            </section>
          )}

          {tasks.length > 0 && (
            <section id="tp-tasks">
              <SecHead title="이 순서로 해요" />
              <ol className="tp-steps">
                {tasks.map((x, n) => <li key={x}><span aria-hidden="true">{n + 1}</span><b>{x}</b></li>)}
              </ol>
              {t.slug === "02-workflow-discovery" && <CurrentFlow />}
            </section>
          )}

          {know.length > 0 && (
            <section id="tp-know">
              <SecHead title="알아야 할 것" />
              <ul className="rows">
                {know.map((k, n) => (
                  <li key={k}>
                    <div className="row"><span className="tx"><b>{k}</b><KnowLinks nos={link?.know?.[n] ?? []} byNo={byNo} /></span></div>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {view.table && (
            <section className="sec" id="tp-cases">
              <SecHead title={view.tableTitle} />
              <PlainTable head={view.table.head} rows={view.table.rows} widths={["44%", "56%"]} />
            </section>
          )}

          {pass.length > 0 && (
            <section className="sec" id="tp-pass">
              <SecHead title="통과 기준" />
              <Checks items={pass} />
            </section>
          )}
          {stop.length > 0 && (
            <section className="sec" id="tp-stop">
              <SecHead title="이러면 멈춰요" />
              <Checks items={stop} stop />
            </section>
          )}

          {!project && nos.length > 0 && (
            <section className="sec" id="tp-next">
              <SecHead title="이어서 볼 강의" />
              <LessonRows list={nos.slice(0, SHOWN)} byNo={byNo} />
              {nos.length > SHOWN && (
                <div className="folds tp-more">
                  <Fold title={`강의 ${nos.length - SHOWN}개 더 보기`}><LessonRows list={nos.slice(SHOWN)} byNo={byNo} /></Fold>
                </div>
              )}
              {link?.soon && <p className="note">준비하고 있는 강의: {link.soon}</p>}
            </section>
          )}

          {!project && forms.length > 0 && (
            <section className="sec" id="tp-forms">
              <SecHead title="같이 쓰는 양식" />
              <ul className="rows">
                {forms.map((x) => (
                  <li key={x.slug}>
                    <Link className="row" href={`/library/templates/${x.slug}/`}>
                      <span className="ib"><Ic n="file-text" /></span>
                      <span className="tx"><b>{x.t}</b><span>{x.when}</span></span>
                      <ChevronRight className="go" aria-hidden />
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          )}

          <section className="sec" id="tp-doc">
            <SecHead title="문서 자세히 읽기" right={<a href={ghBlob(t.path)} target="_blank" rel="noopener">원문 <ChevronRight aria-hidden /></a>} />
            <div className="folds">
              {project && (
                <Fold title="목표 결과물과 다음 단계에 필요한 근거">
                  <dl className="tp-goal"><dt>목표 결과물</dt><dd>{t.q}</dd><dt>다음 단계로 가기 전에 필요한 근거</dt><dd>{t.need}</dd></dl>
                </Fold>
              )}
              {project && nos.length > 0 && <Fold title="먼저 익힐 기초 강의"><LessonRows list={nos} byNo={byNo} /></Fold>}
              {project && forms.length > 0 && (
                <Fold title="같이 쓰는 양식">
                  <ul className="rows">
                    {forms.map((x) => (
                      <li key={x.slug}>
                        <Link className="row" href={`/library/templates/${x.slug}/`}><span className="tx"><b>{x.t}</b></span><ChevronRight className="go" aria-hidden /></Link>
                      </li>
                    ))}
                  </ul>
                </Fold>
              )}
              {introHtml && <Fold title="이 문서는"><div className="prose" dangerouslySetInnerHTML={{ __html: introHtml }} /></Fold>}
              {rest.map(({ s, n, anchor }, k) => (
                <Fold key={anchor} id={`sec-${n}`} anchor={anchor} title={s.title.replace(/^\d+\.\s*/, "")}>
                  <div className="prose" dangerouslySetInnerHTML={{ __html: restHtml[k] }} />
                </Fold>
              ))}
              {!project && (
                <Fold title={`${stageName}의 다른 주제`}>
                  <ul className="rows">
                    {stage.topics.filter((s) => s !== t).map((s) => (
                      <li key={s.slug}>
                        <Link className="row" href={`/roadmap/${s.slug}/`}><span className="tx"><b>{s.t}</b><span>{viewOf(s.slug).lede}</span></span><ChevronRight className="go" aria-hidden /></Link>
                      </li>
                    ))}
                  </ul>
                </Fold>
              )}
            </div>
            <p className="note tp-src">
              로드맵 저장소 {r.version}의 글을 그대로 옮겼어요(MIT).{" "}
              <a href={`${ROADMAP_URL}/edit/main/${t.path}`} target="_blank" rel="noopener">고치기 제안</a>
            </p>
          </section>

          <nav className="pn" aria-label="이전, 다음 주제">
            {prev ? <Link href={`/roadmap/${prev.slug}/`}><span><small>이전</small><b>{nameOf(prev)}</b></span></Link> : <span className="empty" />}
            {next ? (
              <Link className="r" href={`/roadmap/${next.slug}/`}><span><small>다음</small><b>{nameOf(next)}</b></span></Link>
            ) : (
              <Link className="r" href="/roadmap/#stage-5"><span><small>다음</small><b>{stageShort(r.stages[4].title)}</b></span></Link>
            )}
          </nav>
        </div>

        {project ? (
          <aside className="tp-five">
            <h2>다섯 프로젝트</h2>
            <ol>
              {stage.topics.map((s) => (
                <li key={s.slug}>
                  <Link href={`/roadmap/${s.slug}/`} aria-current={s === t ? "page" : undefined}><span>P{s.n}</span>{viewOf(s.slug).short ?? nameOf(s)}</Link>
                </li>
              ))}
            </ol>
          </aside>
        ) : (
          <PageToc items={toc} />
        )}
      </div>
      <OpenOnHash />
    </div>
  );
}
