import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { roadmap, readRmJson, ghBlob } from "@/lib/roadmap";
import { Diff, PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import LibTiles from "@/components/LibTiles";
import LibFilter from "@/components/LibFilter";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import plain from "@/content/case-plain.json";
import "./library.css";

const DESC = "고객·매출, 사람·협업, 재무·구매, 데이터·운영 등 15개 업무를 처음부터 끝까지 AI로 설계해 본 AX 연습 사례와 실행 예제예요.";

export const metadata: Metadata = pageMeta({
  path: "/library/",
  title: "AX 업무 설계 사례 · 업무별 AI 자동화",
  description: DESC,
  keywords: ["AX 업무 설계 사례", "AI 자동화 설계", "VOC 자동화", "업무별 AI 도입", "실행 예제"],
});

export default function LibraryPage() {
  const r = roadmap();
  const areas = [...new Set(r.cases.map((c) => c.area))];
  const aKey = (a: string) => `a${areas.indexOf(a)}`;
  const order = new Map(r.cases.map((c) => [c.id, readRmJson<{ learning_order: number }>(`case-studies/${c.id}/case.json`).learning_order]));
  const cases = [...r.cases].sort((a, b) => order.get(a.id)! - order.get(b.id)!);
  const diffs = [...new Set(r.cases.map((c) => c.diff))].sort();
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["업무 사례", "/library/"],
          ]),
          collectionPageJsonLd({
            name: "AX 업무 설계 사례",
            description: DESC,
            path: "/library/",
            items: cases.map((c) => ({ name: c.t, path: `/library/cases/${c.id}/` })),
          }),
        ]}
      />
      <PageHead crumb={[["사례·자료", "/cases/"], ["업무 사례"]]} title="업무 사례" lede="업무 하나를 처음부터 끝까지 설계해 본 사례예요. 실제 회사의 성과가 아니라 연습용 설계예요. 쉬운 것부터 순서대로 뒀고, 막대 다섯 칸은 난이도예요." />
      <LibTiles on="cases" />
      <LibFilter
        target="#case-list"
        unit="개"
        groups={[
          { key: "area", label: "업무 분야", options: areas.map((a) => ({ value: aKey(a), label: a })) },
          { key: "run", label: "실행 예제", kind: "toggle", options: [{ value: "yes", label: "실행 예제만" }] },
        ]}
      />
      <div id="case-list">
        {diffs.map((d) => (
          <section className="lb-diff" key={d}>
            <h2>
              난이도 {d} <Diff v={d} />
            </h2>
          <ul className="rows">
            {cases.filter((c) => c.diff === d).map((c) => (
              <li key={c.id} data-item="" data-area={aKey(c.area)} data-diff={String(c.diff)} data-run={c.runnable ? "yes" : "no"}>
                <Link className="row" href={`/library/cases/${c.id}/`}>
                  <span className="tx">
                    <b>{c.t}</b>
                    <span>{plain[c.id as keyof typeof plain]}</span>
                      <small>{c.area}</small>
                  </span>
                  <span className="meta">
                    {c.runnable && <span className="badge ok">실행 예제</span>}
                  </span>
                  <ChevronRight className="go" aria-hidden="true" />
                </Link>
              </li>
            ))}
          </ul>
          </section>
        ))}
      </div>
      <p className="lb-note">
        원문: <a className="lk" href={ghBlob("case-studies/README.md")}>case-studies/README.md</a>
      </p>
    </>
  );
}
