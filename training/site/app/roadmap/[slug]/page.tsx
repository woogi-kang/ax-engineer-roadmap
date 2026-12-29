import type { Metadata } from "next";
import Link from "next/link";
import GithubSlugger from "github-slugger";
import { lessons } from "@/lib/ax";
import { load, type Chapter } from "@/lib/content";
import { roadmap, topicBySlug, ghBlob, ROADMAP_URL, type Topic } from "@/lib/roadmap";
import { links, topicChapters } from "@/lib/links";
import { chapterLogo } from "@/lib/logos";
import { stageShort } from "@/lib/site";
import { topicSections, findSec, listOf, firstPara, secHtml, firstFlow, flowMarkup, templateLinks, docCards, type Sec } from "@/lib/topic";
import { ChevronRight } from "lucide-react";
import { CurrentFlow } from "@/components/StudyFigures";
import { Logo, More, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import LecCard from "@/components/LecCard";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { changedOn } from "@/lib/lastmod";
import OpenOnHash from "./OpenOnHash";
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

const code = (t: Topic) => `${t.stage}.${t.n}`;
function Chips({ nos, byNo }: { nos: string[]; byNo: Map<string, Chapter> }) {
  if (!nos.length) return <span className="kn-soon">강의 준비 중</span>;
  return (
    <span className="chips kn-chips">
      {nos.map((n) => {
        if (n.startsWith("ax:")) {
          const l = lessons.find((x) => `ax:${x.slug}` === n)!;
          return (
            <Link key={n} className="chip" href={`/ax/${l.slug}/`} title={`AX 과정 · ${l.title}`}>
              {l.title}
            </Link>
          );
        }
        const c = byNo.get(n)!;
        return (
          <Link key={n} className="chip" href={`/chapters/${c.dir}/`} title={c.label}>
            <Logo k={chapterLogo(n, c.track)} size={18} />
            {c.title}
          </Link>
        );
      })}
    </span>
  );
}

function CheckCols({ pass, stop, passTitle, stopTitle }: { pass?: Sec; stop?: Sec; passTitle: string; stopTitle: string }) {
  if (!pass && !stop) return null;
  return (
    <section className="sec">
      <div className="ckcols">
        {pass && (
          <div className="callout">
            <h3>{passTitle}</h3>
            <ul>
              {listOf(pass.md).map((x) => (
                <li key={x}>{x}</li>
              ))}
            </ul>
          </div>
        )}
        {stop && (
          <div className="callout warn">
            <h3>{stopTitle}</h3>
            <ul>
              {listOf(stop.md).map((x) => (
                <li key={x}>{x}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </section>
  );
}

export default async function TopicPage({ params }: Params) {
  const t = topicBySlug((await params).slug);
  const r = roadmap();
  const stage = r.stages[t.stage - 1];
  const byNo = new Map(load().chapters.map((c) => [c.no, c]));
  const { intro, secs } = topicSections(t);
  const link = links().byTopic[t.slug];
  const nos = topicChapters(t.slug);
  const used = new Set<Sec>();
  const take = (re: RegExp) => {
    const s = findSec(secs, re);
    if (s) used.add(s);
    return s;
  };

  /* 단계마다 앞에 꺼내 보일 것 */
  let ask = t.q ?? "";
  let lead: { label: string; md: string } | null = intro ? { label: "이 문서는", md: intro } : null;
  let know: { items: string[]; sec: Sec } | null = null;
  let tasks: string[] = [];
  let outputs: string[] = [];
  let outputsTitle = "";
  let pass: Sec | undefined, stop: Sec | undefined;
  let passTitle = "통과 기준";
  let stopTitle = "중단 신호";
  let flow = null as ReturnType<typeof firstFlow>;
  let flowTitle = "";

  if (t.kind === "area") {
    const why = take(/^왜 필요한가/);
    if (why) lead = { label: "왜 필요한가", md: why.md };
    const k = take(/^알아야 할 것/);
    if (k) know = { items: listOf(k.md), sec: k };
  }
  if (t.kind === "step") {
    const goal = take(/^목적/);
    if (goal) {
      const p1 = firstPara(goal.md);
      const cut = p1.indexOf(". ");
      ask = cut > 0 ? p1.slice(0, cut + 1) : p1;
      const more = cut > 0 ? p1.slice(cut + 2) : "";
      const rest = [more, ...goal.md.split("\n\n").slice(1)].join("\n\n").trim();
      lead = rest ? { label: "목적 자세히", md: rest } : null;
    }
    tasks = listOf(take(/^주요 작업/)?.md);
    const out = take(/^산출물/);
    outputs = listOf(out?.md);
    outputsTitle = "만들 산출물";
    pass = take(/^통과 기준/);
    stop = take(/^중단 신호/);
  }
  if (t.kind === "project") {
    const goal = take(/^목표$/);
    if (goal) {
      const p1 = firstPara(goal.md);
      const cut = p1.indexOf(". ");
      ask = cut > 0 ? p1.slice(0, cut + 1) : p1;
      const more = cut > 0 ? p1.slice(cut + 2) : "";
      const rest = [more, ...goal.md.split("\n\n").slice(1)].join("\n\n").trim();
      lead = rest ? { label: "목표 자세히", md: rest } : null;
    }
    const fs = findSec(secs, /^업무 흐름/);
    flow = fs ? firstFlow(fs.md) : null;
    if (flow && fs) {
      used.add(fs);
      flowTitle = "업무 흐름";
    }
    const out = take(/^확인할 결과/);
    outputs = listOf(out?.md);
    outputsTitle = "확인할 결과";
    pass = take(/^통과 기준/);
    stop = take(/^중단 조건/);
    stopTitle = "중단 조건";
  }
  if (t.kind === "doc") {
    const all = secs.map((s) => s.md).join("\n");
    flow = firstFlow(all);
    if (flow) flowTitle = findSec(secs, /책임의 끝/)?.title.replace(/^\d+\.\s*/, "") ?? (t.slug === "competency-map" ? "영역이 이어지는 순서" : "반복해서 나타난 공통 책임");
  }
  const cards = t.kind === "doc" ? docCards(t, secs) : null;
  const slugger = new GithubSlugger();
  const rest = secs.map((s, n) => ({ s, n, anchor: slugger.slug(s.title) })).filter(({ s }) => !used.has(s));
  // Each Markdown fragment starts its own heading counter. Reserve IDs in page order.
  const seen = new Set(rest.flatMap(({ anchor, n }) => [anchor, `sec-${n}`]));
  const uniqueHeadings = (html: string) =>
    html.replace(/(<h[1-6] id=")([^"]+)"/g, (_, prefix, id) => {
      let key = id;
      for (let suffix = 1; seen.has(key); suffix++) key = `${id}-${suffix}`;
      seen.add(key);
      return `${prefix}${key}"`;
    });
  const leadHtml = lead ? uniqueHeadings(await secHtml(t, lead.md)) : "";
  const restHtml = (await Promise.all(rest.map(({ s }) => secHtml(t, s.md)))).map(uniqueHeadings);
  const tmpls = templateLinks(t);
  const siblings = stage.topics;
  const i = r.topics.indexOf(t);
  const prev = r.topics[i - 1];
  const next = r.topics[i + 1];

  return (
    <div className="tpc">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["로드맵", "/roadmap/"],
            [`${t.stage}. ${stageShort(stage.title)}`, `/roadmap/#stage-${t.stage}`],
            [t.t, `/roadmap/${t.slug}/`],
          ]),
          articleJsonLd({
            type: "TechArticle",
            headline: t.t,
            description: ask || `AX 엔지니어 로드맵 ${t.stage}단계(${stage.title})의 '${t.t}' 기준 문서예요.`,
            path: `/roadmap/${t.slug}/`,
            dateModified: changedOn(t.path),
            section: `${t.stage}단계 · ${stage.title}`,
            keywords: [t.t, stage.title, "AX 엔지니어 로드맵"],
          }),
        ]}
      />
      <PageHead crumb={[["로드맵", "/roadmap/"], [`${t.stage}. ${stageShort(stage.title)}`, `/roadmap/#stage-${t.stage}`], [t.t]]} title={t.t} lede={ask || undefined} />
      {lead && (
        <More label={lead.label}>
          <div className="prose" dangerouslySetInnerHTML={{ __html: leadHtml }} />
        </More>
      )}

      <nav className="sibs" aria-label={`${t.stage}단계 주제`}>
        {siblings.map((s) => (
          <Link key={s.slug} href={`/roadmap/${s.slug}/`} aria-current={s.slug === t.slug ? "page" : undefined}>
            <span className="tpnum">{code(s)}</span>
            <span>{s.t}</span>
          </Link>
        ))}
      </nav>

      {tasks.length > 0 && (
        <section className="sec">
          <SecHead title="이 순서로 해요" />
          <ol className="line tp-tasks">
            {tasks.map((x, n) => (
              <li key={x}>
                <div className="stop">
                  <span className="no">{n + 1}</span>
                  <b>{x}</b>
                </div>
              </li>
            ))}
          </ol>
          {t.slug === "02-workflow-discovery" && <CurrentFlow />}
        </section>
      )}

      {t.kind === "project" && (
        <section className="sec">
          <dl className="goal2">
            <div>
              <dt>목표 결과물</dt>
              <dd>{t.q}</dd>
            </div>
            <div>
              <dt>다음 단계로 가기 전에 필요한 근거</dt>
              <dd>{t.need}</dd>
            </div>
          </dl>
        </section>
      )}

      {flow && (
        <section className="sec">
          <SecHead title={flowTitle} />
          <div dangerouslySetInnerHTML={{ __html: flowMarkup(flow) }} />
        </section>
      )}

      {cards && (
        <section className="sec">
          <SecHead title={cards.title} />
          <ul className="rows">
            {cards.cards.map((c) => {
              const inner = (
                <span className="tx">
                  <b>{c.t}</b>
                  {c.d && <span>{c.d}</span>}
                </span>
              );
              return (
                <li key={c.t}>
                  {c.id ? (
                    <a className="row" href={`#${c.id}`}>
                      {inner}
                      <ChevronRight className="go" aria-hidden />
                    </a>
                  ) : (
                    <div className="row">{inner}</div>
                  )}
                </li>
              );
            })}
          </ul>
        </section>
      )}

      {nos.length > 0 ? (
        <section className="sec">
          <SecHead title="먼저 익힐 기초 강의" />
          <div className="tiles t4">
            {nos.map((n) => (
              <LecCard key={n} c={byNo.get(n)!} />
            ))}
          </div>
          {link?.soon && <p className="soonline">강의 준비 중: {link.soon}</p>}
        </section>
      ) : link?.soon ? (
        <section className="sec">
          <SecHead title="먼저 익힐 기초 강의" />
          <p className="soonline">강의 준비 중: {link.soon}</p>
        </section>
      ) : null}

      {know && (
        <section className="sec">
          <SecHead title="알아야 할 것" />
          <div className="know">
            {know.items.map((k, n) => (
              <div key={k} className="kn">
                <span>{k}</span>
                {(link?.know ?? []).some((x) => x.length) && <Chips nos={link?.know?.[n] ?? []} byNo={byNo} />}
              </div>
            ))}
          </div>
        </section>
      )}

      {outputs.length > 0 && (
        <section className="sec">
          <SecHead title={outputsTitle} />
          <ul className="outs">
            {outputs.map((o) => (
              <li key={o}>{o}</li>
            ))}
          </ul>
        </section>
      )}

      <CheckCols pass={pass} stop={stop} passTitle={passTitle} stopTitle={stopTitle} />

      {tmpls.length > 0 && (
        <section className="sec">
          <SecHead title="같이 쓰는 양식" />
          <ul className="rows">
            {tmpls.map((x) => (
              <li key={x.slug}>
                <Link className="row" href={`/library/templates/${x.slug}/`}>
                  <span className="tx">
                    <b>{x.t}</b>
                  </span>
                  <ChevronRight className="go" aria-hidden />
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="sec doc">
        <SecHead
          title={t.kind === "doc" ? "문서 읽기" : "더 읽기"}
          right={
            <a href={ghBlob(t.path)} target="_blank" rel="noopener">
              원문 <ChevronRight aria-hidden />
            </a>
          }
        />
        {rest.map(({ s, n, anchor }, k) => (
          <details key={anchor} id={`sec-${n}`}>
            <summary id={anchor}>
              {s.title}
              <ChevronRight aria-hidden />
            </summary>
            <div className="in prose" dangerouslySetInnerHTML={{ __html: restHtml[k] }} />
          </details>
        ))}
        <p className="src">
          <span>ax-engineer-roadmap {r.version}</span>
          <a href={`${ROADMAP_URL}/edit/main/${t.path}`} target="_blank" rel="noopener">
            고치기 제안
          </a>
          <span>로드맵 레포의 글을 그대로 옮겼어요(MIT)</span>
        </p>
      </section>

      <nav className="pn" aria-label="이전, 다음 주제">
        {prev ? (
          <Link href={`/roadmap/${prev.slug}/`}>
            <span>
              <small>이전</small>
              <b>{prev.t}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
        {next ? (
          <Link className="r" href={`/roadmap/${next.slug}/`}>
            <span>
              <small>다음</small>
              <b>{next.t}</b>
            </span>
          </Link>
        ) : (
          <Link className="r" href="/roadmap/#stage-5">
            <span>
              <small>다음 단계</small>
              <b>{`5. ${r.stages[4].title}`}</b>
            </span>
          </Link>
        )}
      </nav>
      <OpenOnHash />
    </div>
  );
}
