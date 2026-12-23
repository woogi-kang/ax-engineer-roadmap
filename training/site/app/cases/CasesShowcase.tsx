"use client";

import { useState } from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";

type KpiCard = {
  key: string;
  href: string;
  name: string;
  count: number;
  badge: string;
  tone: string;
  desc: string;
};

type DesignPreview = {
  id: string;
  title: string;
  area: string;
  industry: string;
  diff: number;
  risk: string;
  runnable: boolean;
  scope: string;
};

type PublicPreview = {
  id: string;
  org: string;
  workflow: string;
  industry: string;
  region: string;
  stageLabel: string;
  stageTone: string;
  verifyLabel: string;
};

type FailurePreview = {
  id: string;
  org: string;
  domain: string;
  change: string;
  outcomeLabel: string;
  check: string;
};

type TemplatePreview = {
  slug: string;
  title: string;
  when: string;
};

type Props = {
  kpis: KpiCard[];
  counts: { cases: number; public: number; failures: number; templates: number };
  designCases: DesignPreview[];
  publicCases: PublicPreview[];
  failureCases: FailurePreview[];
  templates: TemplatePreview[];
};

type Tab = "all" | "design" | "public" | "failure" | "templates";

export default function CasesShowcase({
  kpis,
  counts,
  designCases,
  publicCases,
  failureCases,
  templates,
}: Props) {
  const [tab, setTab] = useState<Tab>("all");
  const totalCases = counts.cases + counts.public + counts.failures;

  const tabs: { key: Tab; label: string; count?: number }[] = [
    { key: "all", label: "전체", count: totalCases },
    { key: "design", label: "업무 설계 사례", count: counts.cases },
    { key: "public", label: "공개 AX 사례", count: counts.public },
    { key: "failure", label: "실패·중단 사례", count: counts.failures },
    { key: "templates", label: "실무 템플릿", count: counts.templates },
  ];

  const show = (k: Exclude<Tab, "all">) => tab === "all" || tab === k;

  return (
    <>
      <div className="cases-filter-wrap">
        <div className="cases-filter-bar" role="group" aria-label="사례 묶음 미리보기 필터">
          {tabs.map((t) => (
            <button
              key={t.key}
              type="button"
              className="cases-seg-btn"
              aria-pressed={tab === t.key}
              onClick={() => setTab(t.key)}
            >
              <span>{t.label}</span>
              {t.count !== undefined && <span className="cases-seg-cnt">{t.count}</span>}
            </button>
          ))}
        </div>
      </div>

      <nav className="cases-kpis" aria-label="사례·자료 묶음">
        {kpis.map((item) => (
          <Link className="cases-kpi" key={item.key} href={item.href}>
            <div>
              <div className="cases-kpi-top">
                <span className="cases-kpi-name">{item.name}</span>
                <span className={`badge${item.tone ? ` ${item.tone}` : ""}`}>{item.badge}</span>
              </div>
              <div className="cases-kpi-val">
                {item.count}
                <small>개</small>
              </div>
            </div>
            <p className="cases-kpi-desc">{item.desc}</p>
          </Link>
        ))}
      </nav>

      {show("design") && (
        <section className="sec" style={{ marginTop: 0 }}>
          <div className="cases-sec-head">
            <div>
              <span className="eyebrow">WORKFLOW BLUEPRINTS · {counts.cases} CASES</span>
              <h2>업무 설계 사례 — 재현 가능 파이프라인과 승인 경계</h2>
            </div>
            <Link href="/library/">
              전체 {counts.cases}개 보기 <ChevronRight aria-hidden="true" />
            </Link>
          </div>
          <p className="cases-sec-note">
            실제 회사의 성과가 아니라 업무 하나를 처음부터 끝까지 설계해 본 연습용 사례예요.
          </p>
          <div className="ev-grid-3">
            {designCases.map((c) => (
              <Link className="ev-card" key={c.id} href={`/library/cases/${c.id}/`}>
                <div>
                  <div className="ev-card-top">
                    <span className={`badge ${c.runnable ? "ok" : c.risk.includes("높") ? "warn" : ""}`}>
                      {c.runnable ? "실행 예제" : `위험 ${c.risk}`}
                    </span>
                    <span className="ev-card-meta">난이도 {c.diff} · {c.area}</span>
                  </div>
                  <h3>{c.title}</h3>
                  <p>{c.scope}</p>
                </div>
                <div className="ev-card-foot">
                  <strong>{c.industry}</strong>
                  <span>설계서 보기 →</span>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}

      {show("public") && (
        <section className="sec">
          <div className="cases-sec-head">
            <div>
              <span className="eyebrow">PUBLIC AX DEPLOYMENTS · {counts.public} CASES</span>
              <h2>공개 AX 사례 — 실제 기관·기업 적용 범위</h2>
            </div>
            <Link href="/library/public/">
              전체 {counts.public}개 보기 <ChevronRight aria-hidden="true" />
            </Link>
          </div>
          <p className="cases-sec-note">
            발표일·도입 단계·성과 검증 수준을 구분해 기록했어요. 자기보고 성과와 교차 검증 근거를 혼동하지 않아요.
          </p>
          <div className="ev-grid-4">
            {publicCases.map((p) => (
              <Link className="ev-card" key={p.id} href={`/library/public/${p.id}/`}>
                <div>
                  <div className="ev-card-top">
                    <span className={`badge ${p.stageTone}`}>{p.stageLabel}</span>
                    <span className="ev-card-meta">{p.industry}</span>
                  </div>
                  <h3>{p.org}</h3>
                  <p>{p.workflow}</p>
                </div>
                <div className="ev-card-foot">
                  <strong>{p.region}</strong>
                  <span>{p.verifyLabel}</span>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}

      {show("failure") && (
        <section className="sec">
          <div className="cases-sec-head">
            <div>
              <span className="eyebrow">FAILURE &amp; ROLLBACK LESSONS · {counts.failures} CASES</span>
              <h2>실패·중단 사례 — 도입 전 반드시 막아야 할 위험</h2>
            </div>
            <Link href="/library/failures/">
              전체 {counts.failures}개 보기 <ChevronRight aria-hidden="true" />
            </Link>
          </div>
          <div className="ev-grid-3">
            {failureCases.map((f) => (
              <Link className="ev-card" key={f.id} href={`/library/failures/${f.id}/`}>
                <div>
                  <div className="ev-card-top">
                    <span className="badge err">{f.outcomeLabel}</span>
                    <span className="ev-card-meta">{f.domain}</span>
                  </div>
                  <h3>{f.org}</h3>
                  <p>{f.change}</p>
                </div>
                <div className="ev-fail-check">점검 기준: {f.check}</div>
              </Link>
            ))}
          </div>
        </section>
      )}

      {show("templates") && (
        <section className="sec">
          <div className="cases-sec-head">
            <div>
              <span className="eyebrow">PRACTICAL TEMPLATES · {counts.templates} TEMPLATES</span>
              <h2>실무 템플릿 — 복사해 바로 쓰는 판단 양식</h2>
            </div>
            <Link href="/library/templates/">
              전체 {counts.templates}개 보기 <ChevronRight aria-hidden="true" />
            </Link>
          </div>
          <div className="ev-grid-4">
            {templates.map((t) => (
              <Link className="ev-card" key={t.slug} href={`/library/templates/${t.slug}/`}>
                <div>
                  <div className="ev-card-top">
                    <span className="badge">{t.when || "실무 양식"}</span>
                  </div>
                  <h3>{t.title}</h3>
                </div>
                <div className="ev-card-foot">
                  <strong>마크다운 양식</strong>
                  <span>양식 보기 →</span>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}
    </>
  );
}
