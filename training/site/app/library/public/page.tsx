import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library, homeOf, IND_KO } from "@/lib/library";
import { PUBS, PUB_FIRST, PUB_ORDER, STAGE_SHOW, VERIFY_SHOW } from "@/lib/library-show";
import { PageHead } from "@/components/ui";
import { Fold, OrgTile, orgShort } from "@/components/LibShow";
import JsonLd from "@/components/JsonLd";
import LibraryTabs from "@/components/LibraryTabs";
import LibFilter from "@/components/LibFilter";
import ListMore from "@/components/ListMore";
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
const at = (list: string[], key: string) => (list.indexOf(key) < 0 ? list.length : list.indexOf(key));
const STAGES = ["operation", "limited-operation", "pilot", "adjusted-operation"];
const SOURCE_ORDER = ["organization-official", "joint-official", "government-report", "mixed-official-independent", "vendor-customer-case"];

export default async function PublicPage() {
  const lib = library();
  const P = [...lib.pub].sort((a, b) => at(PUB_ORDER, a.id) - at(PUB_ORDER, b.id));
  const src = "research/public-ax-cases.md";
  const stage = new Map(count(P, (p) => p.stage));
  const sources = count(P, (p) => p.source).sort((a, b) => at(SOURCE_ORDER, a[0]) - at(SOURCE_ORDER, b[0]));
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
      <PageHead title="공개 사례" lede={`회사가 직접 밝힌 도입 기록 ${P.length}건이에요.`} />
      <LibraryTabs on="public" />
      <LibFilter
        target="#pub-list"
        search="회사나 업무로 찾기"
        groups={[
          { key: "stage", label: "도입 단계", options: STAGES.map((s) => ({ value: s, label: `${STAGE_SHOW[s]} ${stage.get(s) ?? 0}` })) },
          { key: "home", label: "국내와 해외", kind: "fold", options: [{ value: "kr", label: "국내" }, { value: "abroad", label: "해외" }] },
          { key: "ind", label: "산업", kind: "fold", options: inds.map(([i]) => ({ value: i, label: IND_KO[i] ?? i })) },
          { key: "stage", label: "도입 단계", kind: "fold", options: [...STAGES, "unknown"].map((s) => ({ value: s, label: STAGE_SHOW[s] })) },
          { key: "verify", label: "성과 근거", kind: "fold", options: ["self-reported", "cross-checked", "none"].map((v) => ({ value: v, label: VERIFY_SHOW[v] })) },
          { key: "source", label: "출처", kind: "fold", options: sources.map(([s]) => ({ value: s, label: lib.sourceKo(s) })) },
        ]}
      />
      <ul className="rows" id="pub-list">
        {P.map((p, k) => (
          <li key={p.id} id={p.id} data-item="" data-late={k >= PUB_FIRST ? "" : undefined} data-home={homeOf(p.region)} data-stage={p.stage} data-verify={p.verify} data-source={p.source} data-ind={p.ind} data-q={`${p.id} ${p.org} ${p.w} ${PUBS[p.id]?.w ?? ""} ${IND_KO[p.ind] ?? ""}`}>
            <Link className="row" href={`/library/public/${p.id}/`}>
              <OrgTile id={p.id} org={p.org} />
              <span className="tx">
                <b>{orgShort(p.org)}</b>
                <span>{PUBS[p.id]?.w ?? p.w}</span>
              </span>
              <span className="lb-v lb-st lb-d">{STAGE_SHOW[p.stage]}</span>
              <span className="lb-v lb-ev lb-d">{p.verify === "none" ? "성과 공개 안 됨" : VERIFY_SHOW[p.verify]}</span>
              <ChevronRight className="go lb-d" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
      <ListMore target="#pub-list" rest={P.length - PUB_FIRST} />
      {axesHtml && (
        <div className="lb-folds sec">
          <Fold title="단계와 근거를 나눈 기준">
            <div className="prose" dangerouslySetInnerHTML={{ __html: axesHtml }} />
          </Fold>
        </div>
      )}
      <p className="lb-note">
        {lib.pubMeta.verified}에 확인했어요. 성과는 회사가 밝힌 값이고 따로 검증하지 않았어요. 상표는 각 회사의 것이에요(<Link className="lk" href="/legal/">이용 안내</Link>). 원문은 <a className="lk" href={ghBlob(src)}>공개 사례 문서</a>에 있어요.
      </p>
    </>
  );
}
