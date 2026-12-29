import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library, homeOf, regionKo, stageTone, verifyTone, IND_KO } from "@/lib/library";
import { More, PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import CaseMatrix from "@/components/CaseMatrix";
import LibTiles from "@/components/LibTiles";
import LibFilter from "@/components/LibFilter";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "../library.css";

const DESC = "국내외 기업과 공공기관이 직접 공개한 AX(AI 전환) 업무 사례를 산업, 도입 단계, 성과 검증 수준, 원문 출처별로 정리했어요.";

export const metadata: Metadata = pageMeta({
  path: "/library/public/",
  title: "기업 AI 도입 사례 · 국내외 공개 AX 사례",
  description: DESC,
  keywords: ["공개 AX 사례", "기업 AI 도입 사례", "국내 AI 전환 사례", "해외 AI 에이전트 사례", "AI ROI 근거"],
});

const count = <T,>(xs: T[], f: (x: T) => string) => {
  const m = new Map<string, number>();
  for (const x of xs) m.set(f(x), (m.get(f(x)) ?? 0) + 1);
  return [...m.entries()].sort((a, b) => b[1] - a[1]);
};
const order = (list: string[], key: string) => {
  const idx = list.indexOf(key);
  return idx < 0 ? list.length : idx;
};
const STAGE_ORDER = ["operation", "limited-operation", "pilot", "adjusted-operation", "unknown"];
const VERIFY_ORDER = ["cross-checked", "self-reported", "none"];
const SOURCE_ORDER = ["organization-official", "joint-official", "government-report", "mixed-official-independent", "vendor-customer-case"];

export default async function PublicPage() {
  const lib = library();
  const P = lib.pub;
  const src = "research/public-ax-cases.md";
  const stages = count(P, (p) => p.stage).sort((a, b) => order(STAGE_ORDER, a[0]) - order(STAGE_ORDER, b[0]));
  const verifies = count(P, (p) => p.verify).sort((a, b) => order(VERIFY_ORDER, a[0]) - order(VERIFY_ORDER, b[0]));
  const sources = count(P, (p) => p.source).sort((a, b) => order(SOURCE_ORDER, a[0]) - order(SOURCE_ORDER, b[0]));
  const inds = count(P, (p) => p.ind);
  const axesHtml = lib.pubMeta.axesMd ? await renderRoadmapMd(src, lib.pubMeta.axesMd) : "";

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["공개 AX 사례", "/library/public/"],
          ]),
          collectionPageJsonLd({
            name: "공개 AX 사례",
            description: DESC,
            path: "/library/public/",
            items: P.map((p) => ({ name: `${p.org}: ${p.w}`, path: `/library/public/${p.id}/` })),
          }),
        ]}
      />
      <PageHead crumb={[["사례·자료", "/cases/"], ["공개 AX 사례"]]} title="공개 AX 사례" lede="회사와 기관이 직접 공개한 AX 업무 사례예요. 사례를 누르면 업무 흐름과 근거를 볼 수 있어요." />
      <LibTiles on="public" />

      <div className="lb-pub">
      <div className="lb-map">
        <h2>어디까지 도입했고, 성과를 어떻게 확인했나</h2>
        <CaseMatrix />
      </div>

      <LibFilter
        target="#pub-list"
        search="회사, 업무 찾기"
        unit="개"
        groups={[
          { key: "home", label: "국내/해외", options: [{ value: "kr", label: "국내" }, { value: "abroad", label: "해외" }] },
          { key: "ind", label: "산업", kind: "select", options: inds.map(([i]) => ({ value: i, label: IND_KO[i] ?? i })) },
          { key: "stage", label: "도입 단계", kind: "fold", options: stages.map(([s]) => ({ value: s, label: lib.stageKo(s) })) },
          { key: "verify", label: "성과 검증", kind: "fold", options: verifies.map(([v]) => ({ value: v, label: lib.verifyKo(v) })) },
          { key: "source", label: "출처 유형", kind: "fold", options: sources.map(([s]) => ({ value: s, label: lib.sourceKo(s) })) },
        ]}
      />

      {axesHtml && (
        <More label="분류 기준 보기">
          <div className="prose" dangerouslySetInnerHTML={{ __html: axesHtml }} />
        </More>
      )}

      <ul className="rows" id="pub-list">
        {P.map((p) => (
          <li key={p.id} id={p.id} data-item="" data-home={homeOf(p.region)} data-stage={p.stage} data-verify={p.verify} data-source={p.source} data-ind={p.ind} data-q={`${p.id} ${p.org} ${p.w} ${IND_KO[p.ind] ?? ""}`}>
            <Link className="row" href={`/library/public/${p.id}/`}>
              <span className="tx">
                <b>{p.org}</b>
                <span>{p.w}</span>
                <small>
                  {regionKo(p.region)} · {IND_KO[p.ind] ?? p.ind}
                </small>
              </span>
              <span className="meta">
                <span className={`badge lb-c ${stageTone(p.stage)}`}>{lib.stageKo(p.stage)}</span>
                <span className={`badge lb-c ${verifyTone(p.verify)}`}>{lib.verifyKo(p.verify)}</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
      </div>
      <p className="lb-note">
        확인 {lib.pubMeta.verified} · 업데이트 {lib.pubMeta.updated}. 성과는 회사가 직접 밝힌 내용이고 독립 검증이 아니에요. 상표는 각 회사의 것이에요(<Link className="lk" href="/legal/">이용 안내</Link>). 원본: <a className="lk" href={ghBlob(src)}>research/public-ax-cases.md</a>
      </p>
    </>
  );
}
