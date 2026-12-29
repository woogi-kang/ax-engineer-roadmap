import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { projects } from "@/lib/ax";
import { libCounts } from "@/lib/home";
import { library } from "@/lib/library";
import { CASES, CAUSE_SHOW, TEMPLATES } from "@/lib/library-show";
import { roadmap } from "@/lib/roadmap";
import { LIB_GROUP, LIB_HREF, LIB_NAME } from "@/lib/site";
import CaseMatrix from "@/components/CaseMatrix";
import JsonLd from "@/components/JsonLd";
import LibraryTabs from "@/components/LibraryTabs";
import { Bars, Fold, Sec } from "@/components/LibShow";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import { Ic, PageHead } from "@/components/ui";
import "../library/library.css";

const DESC =
  "업무 설계 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿과 AX 엔지니어링 실습 데이터를 한곳에 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/cases/",
  title: "AI 도입 사례와 AX 실무 자료",
  description: DESC,
  keywords: ["AX 도입 사례", "AI 업무 자동화 사례", "AI 실패 사례", "AX 실무 템플릿", "엔터프라이즈 AI 사례"],
});

/** 첫 화면에 보여 줄 업무 사례와 템플릿 */
const FIRST_CASES = ["beauty-d2c-voc", "public-service-petition-response", "corporate-card-expense"];
const FIRST_TEMPLATES: [string, string][] = [
  ["workflow-discovery-card", "바꿀 업무를 찾을 때"],
  ["execution-contract", "권한과 멈출 기준을 정할 때"],
  ["experiment-card", "작게 시험하고 남길 때"],
];

function MoreLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link className="lb-more" href={href}>
      {children}
      <ChevronRight aria-hidden="true" />
    </Link>
  );
}

export default function Cases() {
  const counts = libCounts();
  const r = roadmap();
  const { causes } = library();
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([["사례·자료", "/cases/"]]),
          collectionPageJsonLd({
            name: "AX 사례·자료실",
            description: DESC,
            path: "/cases/",
            items: LIB_GROUP.map((k) => ({ name: LIB_NAME[k], path: LIB_HREF[k] })),
          }),
        ]}
      />
      <PageHead title="사례·자료" lede="내 업무와 닮은 사례를 찾아 보세요." />
      <LibraryTabs on="all" />

      <Sec title={`${LIB_NAME.cases} ${counts.cases}`} className="lb-first">
        <ul className="rows">
          {FIRST_CASES.map((id) => {
            const c = CASES.find((x) => x.id === id)!;
            return (
              <li key={id}>
                <Link className="row" href={`/library/cases/${id}/`}>
                  <span className="ib">
                    <Ic n={c.ic} />
                  </span>
                  <span className="tx">
                    <b>{c.t}</b>
                    <span>{c.ind}</span>
                  </span>
                  {r.cases.find((x) => x.id === id)?.runnable && <span className="lb-run">바로 돌려 봐요</span>}
                  <ChevronRight className="go lb-d" aria-hidden="true" />
                </Link>
              </li>
            );
          })}
        </ul>
        <MoreLink href={LIB_HREF.cases}>모두 보기</MoreLink>
      </Sec>

      <Sec title={`${LIB_NAME.public} ${counts.public}`} sub="회사들이 어디까지 갔고, 성과를 공개했는지 보여요.">
        <CaseMatrix />
        <MoreLink href={LIB_HREF.public}>회사별로 보기</MoreLink>
      </Sec>

      <Sec title={`${LIB_NAME.failures} ${counts.failures}`} sub="무엇 때문에 멈췄는지 모았어요.">
        <Bars items={causes.slice(0, 4).map((c) => ({ t: CAUSE_SHOW[c.code] ?? c.ko, n: c.n, h: `${LIB_HREF.failures}?cause=${c.code}` }))} max={causes[0].n} />
        <MoreLink href={LIB_HREF.failures}>원인별로 보기</MoreLink>
      </Sec>

      <Sec title={`${LIB_NAME.templates} ${counts.templates}`}>
        <ul className="rows">
          {FIRST_TEMPLATES.map(([slug, when]) => (
            <li key={slug}>
              <Link className="row" href={`/library/templates/${slug}/`}>
                <span className="ib">
                  <Ic n={TEMPLATES[slug].ic} />
                </span>
                <span className="tx">
                  <b>{r.templates.find((t) => t.slug === slug)?.t}</b>
                  <span>{when}</span>
                </span>
                <ChevronRight className="go lb-d" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
        <MoreLink href={LIB_HREF.templates}>모두 보기</MoreLink>
      </Sec>

      <div className="lb-folds sec">
        <Fold title="직접 돌려 볼 수 있는 실습">
          <ul className="lb-links">
            {projects.map((p) => (
              <li key={p.slug}>
                <Link className="lk" href={`/ax/projects/${p.slug}/`}>
                  {p.title}
                </Link>
              </li>
            ))}
          </ul>
        </Fold>
      </div>
    </>
  );
}
