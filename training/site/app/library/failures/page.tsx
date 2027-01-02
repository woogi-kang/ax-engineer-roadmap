import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library, homeOf } from "@/lib/library";
import { CAUSE_SHOW, FAILS, FAIL_ORDER } from "@/lib/library-show";
import { PageHead } from "@/components/ui";
import { Fold, OrgTile } from "@/components/LibShow";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import LibraryTabs from "@/components/LibraryTabs";
import OpenHash from "@/components/OpenHash";
import FailBoard from "./FailBoard";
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
  const F = FAIL_ORDER.map((id) => lib.fails.find((f) => f.id === id)!);
  const src = "research/ax-failure-cases.md";
  const outs = [...new Set(F.flatMap((f) => f.outcome))].map((o) => ({ value: o, label: lib.outShort(o) }));
  // 같은 건수는 짧은 이름을 적어 둔 순서대로 놓아요
  const rank = Object.keys(CAUSE_SHOW);
  const causes = [...lib.causes].sort((a, b) => b.n - a.n || rank.indexOf(a.code) - rank.indexOf(b.code));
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
      <OpenHash />
      <PageHead title="실패 사례" lede="무엇 때문에 멈췄는지 보고, 같은 실수를 피해요." />
      <LibraryTabs on="failures" />
      <FailBoard
        causes={causes.map((c) => ({ code: c.code, t: CAUSE_SHOW[c.code] ?? c.ko, n: c.n }))}
        shown={causes.filter((c) => c.n > 1).length}
        outs={outs}
        items={F.map((f) => ({
          id: f.id,
          out: f.outcome,
          home: homeOf(f.region),
          causes: f.causes,
          q: `${f.id} ${f.org} ${FAILS[f.id].org} ${f.domain} ${f.change} ${FAILS[f.id].w}`,
          row: (
            <Link className="row" href={`/library/failures/${f.id}/`}>
              <OrgTile id={f.id} org={FAILS[f.id].org} />
              <span className="tx">
                <b>{FAILS[f.id].org}</b>
                <span>{FAILS[f.id].w}</span>
              </span>
              <span className="lb-v">{FAILS[f.id].out}</span>
              <ChevronRight className="go lb-d" aria-hidden="true" />
            </Link>
          ),
        }))}
      />

      <div className="lb-folds sec">
        <Fold title={`원인 ${causes.length}개의 뜻`}>
          <dl className="lb-sum">
            {causes.map((c) => (
              <div key={c.code}>
                <dt>{CAUSE_SHOW[c.code] ?? c.ko}</dt>
                <dd>{c.mean}</dd>
              </div>
            ))}
          </dl>
        </Fold>
        <Fold title="되풀이되는 세 가지 흐름">
          <div className="prose" dangerouslySetInnerHTML={{ __html: patternsHtml }} />
        </Fold>
        <Fold title="내 설계를 점검하는 여덟 질문">
          <span id="캡스톤-설계에-쓰는-점검표" />
          <span id="capstone" />
          <p className="lb-p">
            업무를 고른 뒤 여덟 질문에 답해요. 답은{" "}
            <Link className="lk" href="/library/templates/execution-contract/">
              업무 실행 규칙
            </Link>
            과{" "}
            <Link className="lk" href="/library/templates/experiment-card/">
              실험 카드
            </Link>
            에 옮겨요. 질문 아래 이름은 근거가 된 사례예요.
          </p>
          <CopyText text={checklistMd} label="점검표 복사" className="btn lb-b48" />
          <ol className="lb-qs">
            {lib.capstone.map((c, n) => (
              <li key={n}>
                <b>{c.q}</b>
                <span>
                  {c.ids.map((id) => (
                    <Link key={id} className="lk" href={`/library/failures/${id}/`}>
                      {FAILS[id]?.org ?? id}
                    </Link>
                  ))}
                </span>
              </li>
            ))}
          </ol>
        </Fold>
      </div>
      <p className="lb-note">
        {lib.failMeta.checked}에 확인한 공개 기록이에요. 원인은 읽은 자료가 설명한 만큼만 붙였고, 저희가 따로 조사하지 않았어요. 상표는 각 회사의 것이에요(<Link className="lk" href="/legal/">이용 안내</Link>). 원문은 <a className="lk" href={ghBlob(src)}>실패 사례 문서</a>에 있어요.
      </p>
    </>
  );
}
