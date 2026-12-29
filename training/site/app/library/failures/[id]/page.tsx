import type { Metadata } from "next";
import Link from "next/link";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { roadmap, ghBlob } from "@/lib/roadmap";
import { library, regionKo } from "@/lib/library";
import { PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import OrgMark from "@/components/OrgMark";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";
import "../../library.css";

type Params = { params: Promise<{ id: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return library().fails.map((f) => ({ id: f.id }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { id } = await params;
  const lib = library();
  const f = lib.fails.find((x) => x.id === id);
  const desc = f
    ? `${f.org}의 AI 실패·중단 공개 기록이에요. ${f.change} ${f.happened}`
    : undefined;
  return pageMeta({
    path: `/library/failures/${id}/`,
    title: f && fitTitle([`${f.org} AI 실패·중단 사례: ${f.domain}`, `${f.org} AI 실패·중단 사례`]),
    description: desc,
    type: "article",
    modifiedTime: lib.failMeta.checked,
    section: "실패·중단 사례",
    keywords: f ? [f.org, f.domain, "AI 실패 사례", "AX 중단 사례", "리스크 점검"] : undefined,
  });
}
const host = (u: string) => {
  try {
    return new URL(u).hostname.replace(/^www\./, "");
  } catch {
    return u;
  }
};

export default async function FailurePage({ params }: Params) {
  const { id } = await params;
  const lib = library();
  const r = roadmap();
  const k = lib.fails.findIndex((x) => x.id === id);
  const f = lib.fails[k];
  const prev = lib.fails[k - 1];
  const next = lib.fails[k + 1];
  const causes = f.causes.map((c) => lib.causes.find((x) => x.code === c)!).filter(Boolean);
  const qs = lib.capstone.map((c, n) => ({ ...c, n: n + 1 })).filter((c) => c.ids.includes(f.id));
  const related = f.related.map((cid) => r.cases.find((x) => x.id === cid)).filter((x) => !!x);

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["실패·중단 사례", "/library/failures/"],
            [f.org, `/library/failures/${f.id}/`],
          ]),
          articleJsonLd({
            type: "Article",
            headline: `${f.org} · ${f.domain} (실패·중단 사례)`,
            description: `${f.change} ${f.happened}`,
            path: `/library/failures/${f.id}/`,
            dateModified: lib.failMeta.checked,
            section: "실패·중단 사례",
            keywords: [f.org, f.domain, "AI 실패 사례", "AX 리스크"],
          }),
        ]}
      />
      <PageHead
        crumb={[["사례·자료", "/cases/"], ["실패·중단 사례", "/library/failures/"], [f.org]]}
        icon={<OrgMark id={f.id} org={f.org} size="lg" />}
        title={f.org}
        lede={f.domain}
      />

      <p className="lb-tags">
        {f.outcome.map((o) => (
          <span key={o} className="badge err" title={lib.outMean(o)}>
            {lib.outShort(o)}
          </span>
        ))}
        <span className="muted lb-num">
          <span className="mono">{f.id}</span> · {regionKo(f.region)}
          {f.disclosed && ` · 공개 ${f.disclosed}`}
        </span>
      </p>

      <dl className="lb-sum">
        <div>
          <dt>바꾸려 한 것</dt>
          <dd>{f.change}</dd>
        </div>
        <div>
          <dt>무슨 일이 있었나</dt>
          <dd>{f.happened}</dd>
        </div>
        <div>
          <dt>내 설계에서 점검할 것</dt>
          <dd>{f.check}</dd>
        </div>
      </dl>

      <section className="sec">
        <SecHead title="왜 멈췄나" />
        <ul className="rows">
          {causes.map((c) => (
            <li key={c.code}>
              <Link className="row" href={`/library/failures/?cause=${c.code}#fail-list`}>
                <span className="tx">
                  <b>{c.ko}</b>
                  <span>{c.mean}</span>
                </span>
                <span className="meta">같은 원인 {c.n}개</span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
        <h3 className="lb-h3">판단 지표</h3>
        {f.id === "FG01" && (
          <figure className="lb-goal">
            <figcaption>주문 정확도</figcaption>
            <div role="img" aria-label="증권사 보고서가 본 정확도는 80% 초반이고 확대 목표는 95% 이상이었어요.">
              <i style={{ width: "82%" }} />
              <span className="now" style={{ left: "82%" }}>증권사 보고서 80% 초반</span>
              <u style={{ left: "95%" }} />
              <span style={{ left: "100%" }}>확대 목표 95% 이상</span>
            </div>
            <p>보고서는 정확한 값을 밝히지 않아 막대 끝은 어림한 위치예요.</p>
          </figure>
        )}
        <p className="lb-p">{f.metric}</p>
      </section>

      {qs.length > 0 && (
        <section className="sec">
          <SecHead title="이 사례가 근거인 캡스톤 질문" right={<Link href="/library/failures/#캡스톤-설계에-쓰는-점검표">점검표 전체</Link>} />
          <ol className="rows lb-qs">
            {qs.map((c) => (
              <li key={c.n} className="row">
                <span className="no">{String(c.n).padStart(2, "0")}</span>
                <span className="tx">
                  <span className="lb-q">{c.q}</span>
                </span>
              </li>
            ))}
          </ol>
        </section>
      )}

      <section className="sec">
        <SecHead title="근거" right={<span className="badge">{lib.evidShort(f.evidence)}</span>} />
        <p className="lb-p muted">{lib.evidMean(f.evidence)}</p>
        <ul className="rows">
          {f.sources.map((s) => (
            <li key={s.url}>
              <a className="row" href={s.url} target="_blank" rel="noopener">
                <span className="tx">
                  <b>{s.publisher || host(s.url)}</b>
                  <span>{s.supports}</span>
                  <small className="lb-num">
                    {s.published ? `발행 ${s.published} · ` : ""}확인 {s.checked}
                  </small>
                </span>
                <ChevronRight className="go" aria-hidden="true" />
              </a>
            </li>
          ))}
        </ul>
        {f.limits.length > 0 && (
          <div className="callout warn lb-callout">
            <b>한계</b>
            {f.limits.map((l) => (
              <p key={l}>{l}</p>
            ))}
          </div>
        )}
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

      <p className="lb-note">
        이 레포가 조직을 조사하거나 원인을 독립적으로 판정하지 않았어요. 원인은 읽은 출처가 설명한 범위에서 붙였어요. 원본: <a className="lk" href={ghBlob("research/ax-failure-cases.md")}>research/ax-failure-cases.md</a>
      </p>

      <nav className="pn" aria-label="이전, 다음 실패 사례">
        {prev ? (
          <Link href={`/library/failures/${prev.id}/`}>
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
          <Link className="r" href={`/library/failures/${next.id}/`}>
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
