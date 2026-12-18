import type { Metadata } from "next";
import Link from "next/link";
import JsonLd from "@/components/JsonLd";
import { advanced, axNumber } from "@/lib/ax";
import { load } from "@/lib/content";
import { roadmap } from "@/lib/roadmap";
import { REPO_URL, breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./tips.css";

const DESC =
  "팀 에이전트 하네스 4단계, AX Desk 10단계 로컬 Python 코드 랩, 한국형 HWPX·공공 API 캡스톤과 P1~P5 실전 통과 기준을 담백하게 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/tips/",
  title: "실전 심화 · AI 에이전트 하네스와 로컬 코드 랩",
  description: DESC,
  keywords: [
    "AI 에이전트 하네스",
    "에이전트 운영",
    "AX 코드 랩",
    "HWPX 스킬",
    "AX 캡스톤",
    "AX 실전 심화",
  ],
});

const GATE_NOTES: Record<string, { short: string; focus: string }> = {
  "01-safe-assistant": { short: "안전한 보조 도구", focus: "출처 · 거절 기준" },
  "02-human-approved-workflow": { short: "승인 워크플로우", focus: "승인 · 감사 기록" },
  "03-sandbox-integration": { short: "샌드박스 통합", focus: "권한 · 중복 방지" },
  "04-production-pilot": { short: "운영 파일럿", focus: "SLO · 롤백 · 인수" },
  "05-second-workflow-reuse": { short: "두 번째 재사용", focus: "공통화 · 버전 관리" },
};

const BUILD_CARDS = [
  {
    kicker: "labs/ · 105 TESTS",
    title: "AX Desk 코드 랩 10단계",
    desc: "v0.1 상태 머신부터 Eval, ACL RAG, MCP, Durable HITL, LLMOps까지 TODO를 채워 통과해요.",
    meta: "v0.1 → v1.0",
    cta: "랩 보기 →",
    href: `${REPO_URL}/tree/main/labs`,
    external: true,
  },
  {
    kicker: "skills/ · HWPX & API",
    title: "한국형 AX 스킬 팩",
    desc: "한글(.hwpx) 파싱·템플릿 생성과 나라장터·국세청·법제처·기업마당 공식 API 커넥터를 묶었어요.",
    meta: "Replay · Live",
    cta: "스킬 보기 →",
    href: `${REPO_URL}/tree/main/skills`,
    external: true,
  },
  {
    kicker: "capstone/ · 33 TESTS",
    title: "AX DocOps 캡스톤",
    desc: "ACL 하이브리드 검색, 다중 조항 교차 검토, HITL 승인 .hwpx 보고서를 FastAPI와 웹으로 시연해요.",
    meta: "FastAPI · Docker",
    cta: "체험하기 →",
    href: "/ax/workbench/",
    external: false,
  },
] as const;

export default function TipsPage() {
  const harnessExtra = load().extras.find((e) => e.dir === "agent-harness");
  const projectTopics = roadmap().stages.find((s) => s.no === 4)?.topics ?? [];

  return (
    <div className="tips-page">
      <JsonLd
        data={[
          breadcrumbJsonLd([["실전 심화", "/tips/"]]),
          collectionPageJsonLd({
            name: "실전 심화 · AI 에이전트 하네스와 로컬 코드 랩",
            description: DESC,
            path: "/tips/",
            items: [
              ...advanced.map((a) => ({ name: a.title, path: `/tips/harness/${a.slug}/` })),
              ...(harnessExtra ? [{ name: harnessExtra.title, path: `/extras/${harnessExtra.dir}/` }] : []),
              { name: "AX DocOps 워크벤치", path: "/ax/workbench/" },
              ...projectTopics.map((t) => ({ name: t.t, path: `/roadmap/${t.slug}/` })),
            ],
          }),
        ]}
      />

      <header className="tips-head">
        <div className="tips-head-copy">
          <span className="eyebrow">PRACTICAL DEEP-DIVE</span>
          <h1>실전 심화</h1>
          <p className="tips-sub">
            팀 에이전트 하네스 설계부터 로컬 코드 랩, 한국형 캡스톤, 실전 통과 기준까지 필요한 것만 담백하게 모았어요.
          </p>
        </div>
        <a
          className="tips-cmd-pill mono"
          href={`${REPO_URL}/tree/main/labs`}
          target="_blank"
          rel="noopener noreferrer"
        >
          cd labs &amp;&amp; pytest · 105T
        </a>
      </header>

      <section className="tips-sec" id="harness" aria-labelledby="tips-sec-harness">
        <div className="tips-sec-top">
          <h2 id="tips-sec-harness">01 · 팀 에이전트 하네스</h2>
          <span className="tips-sec-meta">CLAUDE.md · AGENTS.md · GEMINI.md</span>
        </div>

        <ul className="tips-list" aria-label="팀 에이전트 하네스 4단계와 핵심 슬라이드">
          {advanced.map((lesson, i) => (
            <li key={lesson.slug}>
              <Link className="tips-row" href={`/tips/harness/${lesson.slug}/`}>
                <span className="tips-idx mono">{axNumber(i)}</span>
                <span className="tips-row-tx">
                  <strong>{lesson.title}</strong>
                  <span>{lesson.summary}</span>
                </span>
                <span className="tips-go">열기 →</span>
              </Link>
            </li>
          ))}
          {harnessExtra && (
            <li id="extras">
              <Link className="tips-row is-slide" href={`/extras/${harnessExtra.dir}/`}>
                <span className="tips-idx is-muted mono">도해</span>
                <span className="tips-row-tx">
                  <strong>{harnessExtra.title} (16:9 슬라이드)</strong>
                  <span>규칙·도구·MCP·권한·훅·스킬·서브에이전트 전체 구조를 한눈에 정리해요.</span>
                </span>
                <span className="tips-go">슬라이드 →</span>
              </Link>
            </li>
          )}
        </ul>
      </section>

      <section className="tips-sec" id="labs" aria-labelledby="tips-sec-labs">
        <div className="tips-sec-top">
          <h2 id="tips-sec-labs">02 · 로컬 코드 랩 &amp; 한국형 캡스톤</h2>
          <span className="tips-sec-meta">API 키 없이 오프라인 검증</span>
        </div>

        <div className="tips-cards-3">
          {BUILD_CARDS.map((card) =>
            card.external ? (
              <a
                key={card.title}
                className="tips-build-card"
                href={card.href}
                target="_blank"
                rel="noopener noreferrer"
              >
                <div>
                  <span className="tips-kicker mono">{card.kicker}</span>
                  <h3>{card.title}</h3>
                  <p>{card.desc}</p>
                </div>
                <div className="tips-build-foot">
                  <span className="mono">{card.meta}</span>
                  <span className="tips-go">{card.cta}</span>
                </div>
              </a>
            ) : (
              <Link key={card.title} className="tips-build-card" href={card.href}>
                <div>
                  <span className="tips-kicker mono">{card.kicker}</span>
                  <h3>{card.title}</h3>
                  <p>{card.desc}</p>
                </div>
                <div className="tips-build-foot">
                  <span className="mono">{card.meta}</span>
                  <span className="tips-go">{card.cta}</span>
                </div>
              </Link>
            ),
          )}
        </div>
      </section>

      <section className="tips-sec tips-sec-last" id="gates" aria-labelledby="tips-sec-gates">
        <div className="tips-sec-top">
          <h2 id="tips-sec-gates">03 · 실전 통과 기준 (P1 → P5)</h2>
          <Link className="tips-sec-link" href="/roadmap/">
            상세 기준 →
          </Link>
        </div>

        <div className="tips-gates" role="list" aria-label="P1에서 P5 실전 통과 기준">
          {projectTopics.map((topic, idx) => {
            const note = GATE_NOTES[topic.slug];
            return (
              <Link
                key={topic.slug}
                className="tips-gate"
                href={`/roadmap/${topic.slug}/`}
                role="listitem"
              >
                <span className="tips-gate-code mono">P{idx + 1}</span>
                <strong>{note?.short ?? topic.t}</strong>
                <small>{note?.focus ?? topic.q ?? ""}</small>
              </Link>
            );
          })}
        </div>

        <p className="tips-footnote">
          과정의 여섯 파트가 어느 P단계 근거로 이어지는지는 <Link href="/ax/orientation/">과정 지도와 증거 기반 평가</Link>에서 표로 확인해요.
        </p>
        <p className="tips-footnote">
          ※ 코드 랩·캡스톤 테스트 통과는 기술 연습이며, 개발에 쓰지 않은 입력의 독립 검수와 조직 승인을 대신하지 않아요.
        </p>
      </section>
    </div>
  );
}
