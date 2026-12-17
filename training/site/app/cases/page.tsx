import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { projects } from "@/lib/ax";
import { libCounts } from "@/lib/home";
import { LIB_GROUP, LIB_HREF, LIB_NAME } from "@/lib/site";
import { PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./cases.css";

const DESC = "업무 설계 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿과 AX 엔지니어링 실습 데이터를 한곳에 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/cases/",
  title: "사례·자료",
  description: DESC,
  keywords: ["AX 도입 사례", "AI 업무 자동화 사례", "AI 실패 사례", "AX 실무 템플릿", "엔터프라이즈 AI 사례"],
});

/** 묶음마다 한 줄 설명. 각 화면 머리 설명과 같은 내용이에요. */
const GROUP_DESC: Record<(typeof LIB_GROUP)[number], string> = {
  cases: "업무 하나를 처음부터 끝까지 설계해 본 연습용 사례예요.",
  public: "회사와 기관이 직접 공개한 AX 업무 사례와 근거예요.",
  failures: "AI를 도입했다가 멈추거나 되돌린 공개 기록과 점검표예요.",
  templates: "업무를 바꿀 때 빠뜨리기 쉬운 판단과 책임을 확인하는 양식이에요.",
};

export default function Cases() {
  const counts = libCounts();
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
      <PageHead
        title="사례·자료"
        lede="업무 설계 사례, 공개 기록, 실패·중단 사례, 실무 양식을 모았어요. 읽고 기준을 확인하는 자료실이에요."
      />
      <ul className="rows">
        {LIB_GROUP.map((k) => (
          <li key={k}>
            <Link className="row" href={LIB_HREF[k]}>
              <span className="tx">
                <b>{LIB_NAME[k]}</b>
                <span>{GROUP_DESC[k]}</span>
              </span>
              <span className="meta">{counts[k]}건</span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>

      <section className="sec">
        <SecHead
          title="브라우저에서 돌려 보는 실습 프로젝트"
          right={
            <Link href="/ax/">
              AX 엔지니어링 전체 보기 <ChevronRight aria-hidden="true" />
            </Link>
          }
        />
        <p className="note" style={{ marginBottom: "var(--sp-4)" }}>
          위 업무 사례({counts.cases}건)는 업무 설계 문서예요. 아래 {projects.length}개 프로젝트와 설계 실습은 데이터와 코드를
          직접 실행하는 AX 엔지니어링 실습으로 이어져요.
        </p>
        <ul className="rows">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="row" href={`/ax/projects/${p.slug}/`}>
                <span className="tx">
                  <b>{p.title}</b>
                  <span>{p.summary}</span>
                </span>
                <span className="meta">{p.files.join(" · ")}</span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
          <li>
            <Link className="row" href="/ax/lab/">
              <span className="tx">
                <b>우리 회사에 맞는 AI 설계하기</b>
                <span>예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해 봐요.</span>
              </span>
              <span className="meta">설계 실습</span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
          <li>
            <Link className="row" href="/ax/workbench/">
              <span className="tx">
                <b>한국형 AX 문서·공공 API 워크벤치</b>
                <span>HWPX 최신본·열람 권한(ACL), PMS/ERP, 공공 API 4종 교차 검토와 HITL 승인을 체험해요.</span>
              </span>
              <span className="meta">준서비스 캡스톤</span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        </ul>
      </section>
    </>
  );
}
