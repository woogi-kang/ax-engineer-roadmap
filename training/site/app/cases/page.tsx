import type { Metadata } from "next";
import Link from "next/link";
import { projects } from "@/lib/ax";
import { libCounts } from "@/lib/home";
import { homeOf, library } from "@/lib/library";
import { readRmJson, roadmap } from "@/lib/roadmap";
import { LIB_GROUP, LIB_HREF, LIB_NAME } from "@/lib/site";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import { PageHead } from "@/components/ui";
import plain from "@/content/case-plain.json";
import "./cases.css";

const DESC =
  "업무 설계 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿과 AX 엔지니어링 실습 데이터를 한곳에 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/cases/",
  title: "AI 도입 사례와 AX 실무 자료",
  description: DESC,
  keywords: ["AX 도입 사례", "AI 업무 자동화 사례", "AI 실패 사례", "AX 실무 템플릿", "엔터프라이즈 AI 사례"],
});

export default function Cases() {
  const counts = libCounts();
  const r = roadmap();
  const lib = library();

  const pubs = lib.pub.filter((p) => homeOf(p.region) === "kr" && p.stage === "operation").slice(0, 4);

  const orderMap = new Map(
    r.cases.map((c) => [c.id, readRmJson<{ learning_order: number }>(`case-studies/${c.id}/case.json`).learning_order]),
  );
  const designCases = [...r.cases].sort((a, b) => (orderMap.get(a.id) ?? 99) - (orderMap.get(b.id) ?? 99)).slice(0, 5);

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

      <PageHead title="사례·자료" lede="직접 따라 해 보려면 업무 사례, 다른 회사가 어떻게 했는지 보려면 공개 사례부터 봐요." />

      <CaseGroup k="cases" text="업무 하나를 처음부터 끝까지 설계해 본 연습용 사례예요. 쉬운 것부터 순서대로 봐요." more={`${counts.cases}개 모두 보기`}>
        <ol className="line">
          {designCases.map((c, i) => (
            <li key={c.id}>
              <Link className="stop" href={`/library/cases/${c.id}/`}>
                <span className="no">{i + 1}</span>
                <b>{c.t}</b>
                <span className="ds">{plain[c.id as keyof typeof plain]}</span>
                {c.runnable && <span className="badge ok">실행 예제</span>}
              </Link>
            </li>
          ))}
        </ol>
      </CaseGroup>

      <CaseGroup k="public" text="회사와 기관이 직접 공개한 사례예요. 어떤 회사가 어디에 썼는지 궁금할 때 봐요." more={`${counts.public}개 모두 보기`}>
        <ul className="cs-fails">
          {pubs.map((p) => (
            <li key={p.id}>
              <Link href={`/library/public/${p.id}/`}>
                <b>{p.org}</b>
                <span>{p.w}</span>
              </Link>
            </li>
          ))}
        </ul>
      </CaseGroup>

      <CaseGroup k="failures" text="도입한 뒤 멈추거나 되돌린 기록이에요. 같은 일을 막으려면 무엇을 점검할지도 적었어요." more={`${counts.failures}개 모두 보기`}>
        <ul className="cs-fails">
          {lib.fails.slice(0, 4).map((f) => (
            <li key={f.id}>
              <Link href={`/library/failures/${f.id}/`}>
                <b>{f.org}</b>
                <span>
                  <strong>{lib.causes.find((x) => x.code === f.causes[0])?.ko}</strong> · {f.change}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </CaseGroup>

      <CaseGroup k="templates" text="업무를 바꿀 때 채워 넣는 양식이에요. 복사해서 바로 써요.">
        <ul className="cs-links">
          {r.templates.map((t) => (
            <li key={t.slug}>
              <Link href={`/library/templates/${t.slug}/`}>{t.t}</Link>
            </li>
          ))}
        </ul>
      </CaseGroup>

      <section className="cs-group">
        <header>
          <h2>직접 돌려 보기</h2>
          <p>사례와 비슷한 업무를 데이터와 코드로 실행해요.</p>
        </header>
        <ul className="cs-links">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link href={`/ax/projects/${p.slug}/`}>{p.title}</Link>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}

function CaseGroup({ k, text, more, children }: { k: (typeof LIB_GROUP)[number]; text: string; more?: string; children: React.ReactNode }) {
  return (
    <section className="cs-group">
      <header>
        <h2>
          <Link href={LIB_HREF[k]}>{LIB_NAME[k]}</Link>
        </h2>
        <p>{text}</p>
        {more && (
          <Link className="cs-more" href={LIB_HREF[k]}>
            {more}
          </Link>
        )}
      </header>
      {children}
    </section>
  );
}
