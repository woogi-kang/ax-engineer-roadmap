import type { Metadata } from "next";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { roadmap, ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library, regionKo, stageTone, verifyTone, IND_KO } from "@/lib/library";
import { More, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import OrgMark from "@/components/OrgMark";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";
import "../../library.css";

import flows from "@/content/public-flows.json";

type Params = { params: Promise<{ id: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return library().pub.map((p) => ({ id: p.id }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { id } = await params;
  const lib = library();
  const p = lib.pub.find((x) => x.id === id);
  const ind = p ? IND_KO[p.ind] ?? p.ind : "";
  const desc = p
    ? `${p.org}의 '${p.w}' 공개 AX 사례 분석이에요. ${regionKo(p.region)} ${ind} 분야, 도입 단계(${lib.stageKo(p.stage)})와 근거·한계를 원문 출처와 함께 정리했어요.`
    : undefined;
  return pageMeta({
    path: `/library/public/${id}/`,
    title: p && fitTitle([`${p.org} AI 도입 사례: ${p.w}`, `${p.org}: ${p.w}`]),
    description: desc,
    type: "article",
    modifiedTime: p?.checked,
    section: "공개 AX 사례",
    keywords: p ? [p.org, p.w, ind, "공개 AX 사례", "기업 AI 도입 사례"] : undefined,
  });
}

const RESULT = ["공개 결과", "이후 확인된 변화"];
const LEARN = ["로드맵에서 배울 점", "실습에서 물을 점"];
const EVID = ["근거와 한계", "주장 기록"];
const host = (u: string) => {
  try {
    return new URL(u).hostname.replace(/^www\./, "");
  } catch {
    return u;
  }
};

export default async function PublicCasePage({ params }: Params) {
  const { id } = await params;
  const lib = library();
  const r = roadmap();
  const k = lib.pub.findIndex((x) => x.id === id);
  const p = lib.pub[k];
  const prev = lib.pub[k - 1];
  const next = lib.pub[k + 1];
  const flow = (flows as Record<string, string[][]>)[id];
  const src = "research/public-ax-cases.md";
  const md = (s: string) => renderRoadmapMd(src, s);
  const steps = p.parts.filter((x) => ![...RESULT, ...LEARN, ...EVID].includes(x.label));
  const results = p.parts.filter((x) => RESULT.includes(x.label));
  const learns = p.parts.filter((x) => LEARN.includes(x.label));
  // 근거 코드 문장은 위 표의 도입 단계와 성과가 같은 뜻을 한국어로 보여 줘서 빼요
  const evid = p.parts.filter((x) => EVID.includes(x.label)).map((x) => ({ ...x, md: x.md.replace(/\s*근거 코드는 `[^`]+`(이?다)\./, "") }));
  const [stepsH, resultsH, learnsH, evidH, notesH] = await Promise.all([steps, results, learns, evid, p.notes].map((xs) => Promise.all(xs.map((x) => md(x.md)))));
  const related = p.related.map((cid) => r.cases.find((x) => x.id === cid)).filter((x) => !!x);
  const same = lib.pub.filter((x) => x.ind === p.ind && x.id !== p.id).slice(0, 4);

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["공개 AX 사례", "/library/public/"],
            [p.org, `/library/public/${p.id}/`],
          ]),
          articleJsonLd({
            type: "Article",
            headline: `${p.org}: ${p.w}`,
            description: `${p.org}의 '${p.w}' 공개 AX 사례예요. ${regionKo(p.region)} ${IND_KO[p.ind] ?? p.ind} 분야, ${lib.stageKo(p.stage)} 단계의 업무 흐름과 근거·한계를 정리했어요.`,
            path: `/library/public/${p.id}/`,
            dateModified: p.checked,
            section: "공개 AX 사례",
            keywords: [p.org, p.w, IND_KO[p.ind] ?? p.ind, "AX 사례"],
          }),
        ]}
      />
      <PageHead crumb={[["사례·자료", "/cases/"], ["공개 AX 사례", "/library/public/"], [p.org]]} icon={<OrgMark id={p.id} org={p.org} size="lg" />} title={p.org} lede={p.w} />

      <dl className="lb-sum">
        <div>
          <dt>분류</dt>
          <dd>
            {regionKo(p.region)} · {IND_KO[p.ind] ?? p.ind}
          </dd>
        </div>
        <div>
          <dt>도입 단계와 성과</dt>
          <dd>
            <span className={`badge ${stageTone(p.stage)}`}>{lib.stageKo(p.stage)}</span> <span className={`badge ${verifyTone(p.verify)}`}>{lib.verifyKo(p.verify)}</span>
          </dd>
        </div>
        <div>
          <dt>출처</dt>
          <dd>
            {lib.sourceKo(p.source)} <span className="muted lb-num">· 원문 확인 {p.checked}</span>
          </dd>
        </div>
      </dl>

      <section className="sec">
        <SecHead title="업무와 역할" />
        {flow && (
          <>
            <ol className="line lb-steps-line">
              {flow.map(([t, who]) => (
                <li key={t} className={who ? "is-human" : undefined}>{t}</li>
              ))}
            </ol>
            <p className="lb-note lb-lead">마름모는 사람이 하는 일이에요. 아래 공개 기록을 순서대로 옮겼어요.</p>
          </>
        )}
        <dl className="lb-sum lb-roles">
          {steps.map((s, n) => (
            <div key={s.label}>
              <dt>{s.label}</dt>
              <dd className="prose" dangerouslySetInnerHTML={{ __html: stepsH[n] }} />
            </div>
          ))}
        </dl>
      </section>

      {results.length > 0 && (
        <section className="sec">
          <SecHead title="회사가 발표한 결과" />
          {resultsH.map((h, n) => (
            <div key={n} className="prose lb-body" dangerouslySetInnerHTML={{ __html: h }} />
          ))}
        </section>
      )}

      <section className="sec">
        <SecHead title="근거와 한계" />
        {evidH.map((h, n) => (
          <div key={n} className="prose lb-body" dangerouslySetInnerHTML={{ __html: h }} />
        ))}
        {p.notes.length > 0 && (
          <More label="추가 확인과 정정">
            <ul className="lb-notes">
              {p.notes.map((x, n) => (
                <li key={n}>
                  {x.kind && <span className="badge">{x.kind}</span>}
                  <div className="prose" dangerouslySetInnerHTML={{ __html: notesH[n] }} />
                </li>
              ))}
            </ul>
          </More>
        )}
      </section>

      {learns.length > 0 && (
        <section className="sec">
          <SecHead title="내 설계에서 볼 것" />
          {learnsH.map((h, n) => (
            <div key={n} className="prose lb-body" dangerouslySetInnerHTML={{ __html: h }} />
          ))}
        </section>
      )}

      <section className="sec">
        <SecHead title="출처" />
        <ul className="rows">
          {p.urls.map((u) => (
            <li key={u}>
              <a className="row" href={u} target="_blank" rel="noopener">
                <span className="tx">
                  <b>{host(u)}</b>
                  <span className="lb-url">{decodeURI(u.replace(/^https?:\/\/[^/]+/, "")).slice(0, 80) || "/"}</span>
                </span>
                <ChevronRight className="go" aria-hidden="true" />
              </a>
            </li>
          ))}
        </ul>
        <p className="lb-note">
          원본: <a className="lk" href={ghBlob(src)}>research/public-ax-cases.md</a>. 주장마다 날짜, 표본, 방법, 한계는 <a className="lk" href={ghBlob("research/public-ax-cases.json")}>public-ax-cases.json</a>에 있어요.
        </p>
      </section>

      {related.length > 0 && (
        <section className="sec">
          <SecHead title="비슷한 업무를 직접 설계해 봐요" />
          <ul className="rows">
            {related.map((c) => (
              <li key={c.id}>
                <Link className="row" href={`/library/cases/${c.id}/`}>
                  <span className="tx">
                    <b>{c.t}</b>
                    <span>업무 사례 · {c.area}</span>
                  </span>
                  <ChevronRight className="go" aria-hidden="true" />
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {same.length > 0 && (
        <section className="sec">
          <SecHead title={`같은 산업의 공개 사례: ${IND_KO[p.ind] ?? p.ind}`} />
          <ul className="rows">
            {same.map((x) => (
              <li key={x.id}>
                <Link className="row" href={`/library/public/${x.id}/`}>
                  <span className="tx">
                    <b>{x.org}</b>
                    <span>{x.w}</span>
                  </span>
                  <ChevronRight className="go" aria-hidden="true" />
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <nav className="pn" aria-label="이전, 다음 공개 사례">
        {prev ? (
          <Link href={`/library/public/${prev.id}/`}>
            <ChevronLeft className="i" aria-hidden="true" />
            <span>
              <small>이전 사례</small>
              <b>{prev.org}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
        {next ? (
          <Link className="r" href={`/library/public/${next.id}/`}>
            <ChevronRight className="i" aria-hidden="true" />
            <span>
              <small>다음 사례</small>
              <b>{next.org}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
      </nav>
    </>
  );
}
