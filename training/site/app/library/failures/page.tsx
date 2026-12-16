import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library, homeOf, regionKo } from "@/lib/library";
import { More, PageHead, SecHead } from "@/components/ui";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import LibTiles from "@/components/LibTiles";
import LibFilter from "@/components/LibFilter";
import OrgMark from "@/components/OrgMark";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "../library.css";

const DESC = "AI를 도입했다가 멈추거나 되돌린 국내외 공개 실패·중단 사례와 반복되는 원인, 캡스톤 설계 점검표 8개 질문을 정리했어요.";

export const metadata: Metadata = pageMeta({
  path: "/library/failures/",
  title: "AI 도입 실패·중단 사례와 리스크 점검표",
  description: DESC,
  keywords: ["AI 도입 실패 사례", "AX 중단 사례", "AI 프로젝트 리스크", "AI 사고 사례", "캡스톤 설계 점검표"],
});

export default async function FailuresPage() {
  const lib = library();
  const F = lib.fails;
  const src = "research/ax-failure-cases.md";
  const outs = [...new Set(F.flatMap((f) => f.outcome))].map((o) => ({ o, n: F.filter((f) => f.outcome.includes(o)).length })).sort((a, b) => b.n - a.n);
  const max = Math.max(...lib.causes.map((c) => c.n));
  const causeKo = (c: string) => lib.causes.find((x) => x.code === c)?.ko ?? c;
  const patternsHtml = await renderRoadmapMd(src, lib.failMeta.patterns);
  const checklistMd = [
    "# 캡스톤 설계 점검표",
    "",
    ...lib.capstone.map((c, n) => `- [ ] ${n + 1}. ${c.q}${c.ids.length ? ` (${c.ids.join(", ")})` : ""}`),
  ].join("\n");

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["실패·중단 사례", "/library/failures/"],
          ]),
          collectionPageJsonLd({
            name: "AI/AX 실패·중단 사례",
            description: DESC,
            path: "/library/failures/",
            items: F.map((f) => ({ name: `${f.org} · ${f.domain}`, path: `/library/failures/${f.id}/` })),
          }),
        ]}
      />
      <PageHead crumb={[["사례·자료", "/cases/"], ["실패·중단 사례"]]} title="실패·중단 사례" lede="AI를 도입했다가 멈추거나 되돌린 공개 기록이에요. 사례를 누르면 무슨 일이 있었고 무엇을 점검할지 볼 수 있어요." />
      <LibTiles on="failures" />

      <LibFilter
        target="#fail-list"
        search="조직, 업무 찾기"
        unit="개"
        groups={[
          { key: "out", label: "결과", options: outs.map(({ o }) => ({ value: o, label: lib.outShort(o) })) },
          { key: "home", label: "국내/해외", kind: "select", options: [{ value: "kr", label: "국내" }, { value: "abroad", label: "해외" }] },
          { key: "cause", label: "원인", kind: "select", options: lib.causes.map((c) => ({ value: c.code, label: c.ko })) },
        ]}
      />
      <ul className="rows" id="fail-list">
        {F.map((f) => (
          <li key={f.id} id={f.id} data-item="" data-out={f.outcome.join(" ")} data-home={homeOf(f.region)} data-cause={f.causes.join(" ")} data-q={`${f.id} ${f.org} ${f.domain} ${f.change}`}>
            <Link className="row" href={`/library/failures/${f.id}/`}>
              <span className="tx">
                <b>{f.org}</b>
                <span>{f.domain}</span>
                <small>
                  {regionKo(f.region)} · {f.causes.slice(0, 2).map((c) => causeKo(c)).join(" · ")}
                  {f.causes.length > 2 ? ` 외 ${f.causes.length - 2}개` : ""}
                </small>
              </span>
              <span className="meta">
                <OrgMark id={f.id} org={f.org} />
                {f.outcome.map((o) => (
                  <span key={o} className="badge err">
                    {lib.outShort(o)}
                  </span>
                ))}
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
      <p className="lb-note">{lib.failMeta.checked}에 확인한 기록이에요.</p>

      <section className="sec">
        <SecHead title="반복되는 실패 원인" />
        <p className="lb-note lb-lead">한 사례에 원인을 여럿 붙였어요. 원인을 누르면 그 원인의 사례만 보여요.</p>
        <div className="lb-bars lb-causes">
          {lib.causes.map((c) => (
            <a key={c.code} className="lb-bar" href={`?cause=${c.code}#fail-list`} data-filter-key="cause" data-filter-value={c.code}>
              <span className="lb-bl">
                {c.ko}
                {c.mean && <span className="sr-only"> — {c.mean}</span>}
              </span>
              <span className="lb-track">
                <i style={{ width: `${(c.n / max) * 100}%` }} />
              </span>
              <b>{c.n}개</b>
            </a>
          ))}
        </div>
        <More label="원인별 설명 보기">
          <dl className="lb-sum">
            {lib.causes.map((c) => (
              <div key={c.code}>
                <dt>{c.ko}</dt>
                <dd>{c.mean}</dd>
              </div>
            ))}
          </dl>
        </More>
        <More label="세 가지 흐름이 반복돼요">
          <div className="prose" dangerouslySetInnerHTML={{ __html: patternsHtml }} />
        </More>
      </section>

      <section className="sec" id="캡스톤-설계에-쓰는-점검표">
        <span id="capstone" />
        <SecHead title="캡스톤 설계 점검표" right={<a href={ghBlob(`${src}#캡스톤-설계에-쓰는-점검표`)}>원문</a>} />
        <p className="lb-note lb-lead">
          캡스톤 업무를 고른 뒤 여덟 질문에 답해요. 답은{" "}
          <Link className="lk" href="/library/templates/execution-contract/">
            업무 실행 규칙
          </Link>
          과{" "}
          <Link className="lk" href="/library/templates/experiment-card/">
            실험 카드
          </Link>
          에 옮겨요. 질문 아래 번호는 근거가 된 사례예요.
        </p>
        <div className="acts" style={{ marginBottom: "var(--sp-4)" }}>
          <CopyText text={checklistMd} label="점검표 마크다운 복사" done="복사했어요" />
        </div>
        <ol className="rows lb-qs">
          {lib.capstone.map((c, n) => (
            <li key={n} className="row">
              <span className="no">{String(n + 1).padStart(2, "0")}</span>
              <span className="tx">
                <span className="lb-q">{c.q}</span>
                <span className="chips">
                  {c.ids.map((id) => (
                    <Link key={id} className="chip lb-id" href={`/library/failures/${id}/`}>
                      {id}
                    </Link>
                  ))}
                </span>
              </span>
            </li>
          ))}
        </ol>
      </section>

      <p className="lb-note">
        이 레포가 조직을 조사하거나 원인을 독립적으로 판정하지 않았어요. 원인은 읽은 출처가 설명한 범위에서 붙였어요. 원본: <a className="lk" href={ghBlob(src)}>research/ax-failure-cases.md</a>
      </p>
    </>
  );
}
