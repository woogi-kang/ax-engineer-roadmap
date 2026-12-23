import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { projects } from "@/lib/ax";
import { libCounts } from "@/lib/home";
import { IND_KO, library, regionKo, stageTone } from "@/lib/library";
import { readRmJson, roadmap } from "@/lib/roadmap";
import { LIB_GROUP, LIB_HREF, LIB_NAME } from "@/lib/site";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import CasesShowcase from "./CasesShowcase";
import "./cases.css";

const DESC =
  "업무 설계 사례, 공개 AX 사례, 실패·중단 사례, 실무 템플릿과 AX 엔지니어링 실습 데이터를 한곳에 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/cases/",
  title: "사례·자료",
  description: DESC,
  keywords: ["AX 도입 사례", "AI 업무 자동화 사례", "AI 실패 사례", "AX 실무 템플릿", "엔터프라이즈 AI 사례"],
});

const GROUP_META: Record<(typeof LIB_GROUP)[number], { badge: string; tone: string; desc: string }> = {
  cases: {
    badge: "실행 예제 포함",
    tone: "ok",
    desc: "난이도·위험도·승인 경계를 명시한 연습용 업무 설계서예요.",
  },
  public: {
    badge: "운영 단계 구분",
    tone: "",
    desc: "회사와 기관이 직접 공개한 AX 사례와 검증 한계를 기록해요.",
  },
  failures: {
    badge: "사전 점검표 연결",
    tone: "err",
    desc: "AI를 도입했다가 멈추거나 되돌린 공개 기록과 예방 기준이에요.",
  },
  templates: {
    badge: "복사해 바로 사용",
    tone: "ac",
    desc: "업무 전환 시 판단과 책임 경계를 점검하는 실무 양식이에요.",
  },
};

export default function Cases() {
  const counts = libCounts();
  const r = roadmap();
  const lib = library();

  const orderMap = new Map(
    r.cases.map((c) => [c.id, readRmJson<{ learning_order: number }>(`case-studies/${c.id}/case.json`).learning_order]),
  );
  const designCases = [...r.cases]
    .sort((a, b) => (orderMap.get(a.id) ?? 99) - (orderMap.get(b.id) ?? 99))
    .slice(0, 6)
    .map((c) => ({
      id: c.id,
      title: c.t,
      area: c.area,
      industry: c.industry,
      diff: c.diff,
      risk: c.risk,
      runnable: c.runnable,
      scope: c.scope,
    }));

  const publicCases = [...lib.pub]
    .sort((a, b) => (a.region === "KR" ? -1 : 1) - (b.region === "KR" ? -1 : 1))
    .slice(0, 4)
    .map((p) => ({
      id: p.id,
      org: p.org,
      workflow: p.w,
      industry: IND_KO[p.ind] ?? p.ind,
      region: regionKo(p.region),
      stageLabel: lib.stageKo(p.stage),
      stageTone: stageTone(p.stage),
      verifyLabel: lib.verifyKo(p.verify),
    }));

  const failureCases = [...lib.fails]
    .slice(0, 3)
    .map((f) => ({
      id: f.id,
      org: f.org,
      domain: f.domain,
      change: f.change,
      outcomeLabel: f.outcome.map((code) => lib.outShort(code)).join(" · "),
      check: f.check,
    }));

  const templates = r.templates.slice(0, 4).map((t) => ({
    slug: t.slug,
    title: t.t,
    when: t.when,
  }));

  const kpis = LIB_GROUP.map((k) => ({
    key: k,
    href: LIB_HREF[k],
    name: LIB_NAME[k],
    count: counts[k],
    badge: GROUP_META[k].badge,
    tone: GROUP_META[k].tone,
    desc: GROUP_META[k].desc,
  }));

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

      <header className="cases-hero">
        <div className="cases-hero-badge">
          <span className="cases-hero-dot" aria-hidden="true" />
          <span>실행 단계 · 검증 근거 · 적용 한계를 분리해 기록해요</span>
        </div>
        <h1>
          근거 중심으로 검증하는
          <br />
          <span className="cases-key">AX 사례·자료실</span>
        </h1>
        <p className="lede">
          직접 설계해 본 업무 사례 {counts.cases}개, 기관·기업의 공개 AX 사례 {counts.public}개, 도입 후 중단·축소된 실패 사례 {counts.failures}개, 그리고 현업 판단용 실무 템플릿 {counts.templates}개를 한곳에 모았어요.
        </p>
      </header>

      <CasesShowcase
        kpis={kpis}
        counts={{
          cases: counts.cases,
          public: counts.public,
          failures: counts.failures,
          templates: counts.templates,
        }}
        designCases={designCases}
        publicCases={publicCases}
        failureCases={failureCases}
        templates={templates}
      />

      <section className="sec">
        <div className="cases-sec-head">
          <div>
            <span className="eyebrow">HANDS-ON PRACTICE DATA</span>
            <h2>브라우저에서 돌려 보는 실습 프로젝트</h2>
          </div>
          <Link href="/ax/">
            AX 엔지니어링 전체 보기 <ChevronRight aria-hidden="true" />
          </Link>
        </div>
        <p className="cases-sec-note">
          위 업무 사례({counts.cases}개)는 업무 설계 문서예요. 아래 {projects.length}개 프로젝트와 설계 실습은 데이터와 코드를 직접 실행하는 AX 엔지니어링 실습으로 이어져요.
        </p>
        <ul className="rows">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="row" href={`/ax/projects/${p.slug}/`}>
                <span className="tx">
                  <b>{p.title}</b>
                  <span>{p.summary}</span>
                </span>
                <span className="meta">
                  <span className="badge mono">{p.files.join(" · ")}</span>
                </span>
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
              <span className="meta">
                <span className="badge">설계 시뮬레이터</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
          <li>
            <Link className="row" href="/ax/workbench/">
              <span className="tx">
                <b>한국형 AX 문서·공공 API 워크벤치</b>
                <span>HWPX 최신본·열람 권한(ACL), PMS/ERP, 공공 API 4종 교차 검토와 HITL 승인을 체험해요.</span>
              </span>
              <span className="meta">
                <span className="badge ac">준서비스 캡스톤</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        </ul>
      </section>
    </>
  );
}
