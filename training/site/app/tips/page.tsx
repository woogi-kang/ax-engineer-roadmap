import type { Metadata } from "next";
import Link from "next/link";
import JsonLd from "@/components/JsonLd";
import { advanced, axNumber } from "@/lib/ax";
import { load } from "@/lib/content";
import { REPO_URL, breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./tips.css";

const DESC =
  "팀 지침과 스킬, 승인 훅, 데이터 전송 범위, 오안내 복구까지 AX 강의와 이어지는 팀 에이전트 하네스 4편을 모았어요.";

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

export default function TipsPage() {
  const harnessExtra = load().extras.find((e) => e.dir === "agent-harness");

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
            ],
          }),
        ]}
      />

      <header className="tips-head">
        <div className="tips-head-copy">
          <span className="eyebrow">PRACTICAL DEEP-DIVE</span>
          <h1>실전 심화</h1>
          <p className="tips-sub">
            AX 강의에서 이어지는 팀 에이전트 하네스 4편을 모았어요. 코드 랩과 캡스톤, 통과 기준은 강의 쪽으로 옮겼어요.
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

      <section className="tips-sec tips-sec-last" id="labs" aria-labelledby="tips-sec-labs">
        <div className="tips-sec-top">
          <h2 id="tips-sec-labs">02 · 코드 랩, 캡스톤, 통과 기준은 강의에서</h2>
        </div>

        <p className="tips-footnote">
          로컬 코드 랩(<code>labs/</code>, <code>skills/</code>, <code>capstone/</code>)의 실행 방법과 랩별 테스트 수는 <Link href="/ax/setup/">실습 환경 준비</Link>에 모았어요. 캡스톤은 <Link href="/ax/workbench/">한국형 AX 문서·공공 API 워크벤치</Link>에서 실행하고 <Link href="/ax/evidence/">캡스톤 증거 패키지 작성</Link>에서 정리해요.
        </p>
        <p className="tips-footnote" id="gates">
          P1~P5 실전 통과 기준이 과정의 여섯 파트와 어떻게 이어지는지는 <Link href="/ax/orientation/">과정 지도와 증거 기반 평가</Link>에서 표로 확인해요. 단계별 상세 기준은 <Link href="/roadmap/">로드맵</Link>에 있어요.
        </p>
        <p className="tips-footnote">
          ※ 코드 랩·캡스톤 테스트 통과는 기술 연습이며, 개발에 쓰지 않은 입력의 독립 검수와 조직 승인을 대신하지 않아요.
        </p>
      </section>
    </div>
  );
}
