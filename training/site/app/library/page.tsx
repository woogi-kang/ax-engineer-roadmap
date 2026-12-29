import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { roadmap, ghBlob } from "@/lib/roadmap";
import { CASES, CASE_AREAS } from "@/lib/library-show";
import { Ic, PageHead } from "@/components/ui";
import { Level } from "@/components/LibShow";
import JsonLd from "@/components/JsonLd";
import LibraryTabs from "@/components/LibraryTabs";
import LibFilter from "@/components/LibFilter";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./library.css";

const DESC = "고객·매출, 사람·협업, 재무·구매, 데이터·운영 등 15개 업무를 처음부터 끝까지 AI로 설계해 본 AX 연습 사례와 실행 예제예요.";

export const metadata: Metadata = pageMeta({
  path: "/library/",
  title: "AX 업무 설계 사례 · 업무별 AI 자동화",
  description: DESC,
  keywords: ["AX 업무 설계 사례", "AI 자동화 설계", "VOC 자동화", "업무별 AI 도입", "실행 예제"],
});

export default function LibraryPage() {
  const byId = new Map(roadmap().cases.map((c) => [c.id, c]));
  const show = new Map(CASES.map((c) => [c.id, c]));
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
            items: CASES.map((c) => ({ name: byId.get(c.id)!.t, path: `/library/cases/${c.id}/` })),
          }),
        ]}
      />
      <PageHead title="업무 사례" lede="가상 데이터로 따라 하는 업무 설계예요." />
      <LibraryTabs on="cases" />
      <LibFilter
        target="#case-list"
        note="막대가 높을수록 어려워요"
        groups={[
          { key: "area", label: "업무 분야", options: CASE_AREAS.map((a) => ({ value: a.v, label: a.t })) },
          { key: "run", label: "실행 예제", kind: "toggle", options: [{ value: "yes", label: "바로 돌려 볼 것만" }] },
        ]}
      />
      <div id="case-list">
        {CASE_AREAS.map((a) => (
          <section className="lb-group" key={a.v}>
            <h2>{a.t}</h2>
            <ul className="rows">
              {a.ids.map((id) => {
                const c = byId.get(id)!;
                const s = show.get(id)!;
                return (
                  <li key={id} data-item="" data-area={a.v} data-run={c.runnable ? "yes" : "no"}>
                    <Link className="row" href={`/library/cases/${id}/`}>
                      <span className="ib">
                        <Ic n={s.ic} />
                      </span>
                      <span className="tx">
                        <b>{s.t}</b>
                        <span>
                          {s.ind}
                          {c.runnable && <span className="lb-m"> · 바로 돌려 볼 수 있어요</span>}
                        </span>
                      </span>
                      {c.runnable && <span className="lb-run">바로 돌려 봐요</span>}
                      <Level v={c.diff} />
                      <ChevronRight className="go lb-d" aria-hidden="true" />
                    </Link>
                  </li>
                );
              })}
            </ul>
          </section>
        ))}
      </div>
      <p className="lb-note">
        실제 회사의 성과가 아니라 연습용 설계예요. 원문은 <a className="lk" href={ghBlob("case-studies/README.md")}>사례 문서</a>에 있어요.
      </p>
    </>
  );
}
