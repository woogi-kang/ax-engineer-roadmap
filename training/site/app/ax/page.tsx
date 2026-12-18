import type { Metadata } from "next";
import Link from "next/link";
import { ArrowRight, ChevronRight, Code2 } from "lucide-react";
import JsonLd from "@/components/JsonLd";
import { axNumber, lessons, phases, projects } from "@/lib/ax";
import { axSlides } from "@/lib/ax-slides";
import { REPO_URL, breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./study.css";

export const metadata: Metadata = pageMeta({
  path: "/ax/",
  title: "AX 엔지니어링",
  description:
    "하나의 업무 시스템이 v0.1에서 v1.0으로 자라는 4단계 마일스톤으로 AX 엔지니어링 10강과 브라우저 실습, 로컬 코드 랩을 익혀요.",
  keywords: ["AX 엔지니어링", "AI 업무 자동화 강의", "RAG 실습", "LLM 평가 Eval", "로컬 LLM", "AI 에이전트 MCP"],
});

const PHASE_META: Record<
  1 | 2 | 3 | 4,
  {
    short: string;
    cover: string;
    coverAlt: string;
    badge: string;
    practiceLabel: string;
    practiceTitle: string;
    practiceHref: string;
    practiceCta: string;
  }
> = {
  1: {
    short: "1. 결정론적 자동화",
    cover: "/ax/covers/automation.jpg",
    coverAlt: "Phase 1 결정론적 자동화 커버 일러스트",
    badge: "v0.1 – v0.3 · PHASE 1",
    practiceLabel: "연계 실습",
    practiceTitle: "사내 보고서 자동화 (orders.csv · report.py)",
    practiceHref: "/ax/projects/report/",
    practiceCta: "브라우저 실습 →",
  },
  2: {
    short: "2. LLM · 사내 RAG",
    cover: "/ax/covers/knowledge.jpg",
    coverAlt: "Phase 2 LLM과 사내 지식 시스템 커버 일러스트",
    badge: "v0.4 – v0.6 · PHASE 2",
    practiceLabel: "연계 실습",
    practiceTitle: "고객 문의 Eval · 내부망 사내 지식 검색",
    practiceHref: "/ax/projects/support/",
    practiceCta: "브라우저 실습 →",
  },
  3: {
    short: "3. 에이전트 · 보안",
    cover: "/ax/covers/agents.jpg",
    coverAlt: "Phase 3 에이전트와 기업 보안 커버 일러스트",
    badge: "v0.7 – v0.9 · PHASE 3",
    practiceLabel: "연계 실습",
    practiceTitle: "우리 회사에 맞는 AI 설계하기 (설계 시뮬레이터)",
    practiceHref: "/ax/lab/",
    practiceCta: "설계 실습 →",
  },
  4: {
    short: "4. 프로덕션 운영",
    cover: "/ax/covers/operations.jpg",
    coverAlt: "Phase 4 프로덕션 운영 LLMOps 커버 일러스트",
    badge: "v1.0 · FINAL PHASE",
    practiceLabel: "연계 자료",
    practiceTitle: "실패·중단 사례 16건 사전 점검표",
    practiceHref: "/library/failures/",
    practiceCta: "사례 대조 →",
  },
};

export default function Ax() {
  return (
    <div className="ax-study ax-hub">
      <JsonLd
        data={[
          breadcrumbJsonLd([["AX 엔지니어링", "/ax/"]]),
          courseJsonLd({
            name: "AX 엔지니어링 핵심 이론 10강 & 실무 실습",
            description:
              "문제 정의, 자동화, LLM·Eval, 로컬 인프라, RAG, 에이전트·MCP, 워크플로우, 보안, 운영을 슬라이드와 브라우저 실습으로 익히는 과정이에요.",
            path: "/ax/",
            items: [
              ...lessons.map((l, i) => ({ name: `${axNumber(i)}강 · ${l.title}`, path: `/ax/${l.slug}/` })),
              ...projects.map((p) => ({ name: p.title, path: `/ax/projects/${p.slug}/` })),
            ],
          }),
        ]}
      />

      <header className="ax-evo-head">
        <span className="eyebrow">AX ENGINEERING · V0.1 – V1.0</span>
        <h1>
          하나의 업무 시스템이 <span className="ax-key-word">v0.1 → v1.0</span>으로 자라는 4단계
        </h1>
        <p className="lede">
          이론 10강을 흩어 놓지 않고 4개 마일스톤으로 묶었어요. 각 단계마다 새로운 역량과 브라우저 실습을 더해 AX 시스템을 완성해요.
        </p>
      </header>

      <nav className="ax-ver-rail" aria-label="버전 마일스톤 이동">
        {phases.map((phase) => {
          const meta = PHASE_META[phase.id];
          return (
            <a
              key={phase.id}
              href={`#phase-${phase.id}`}
              className={`ax-ver-step${phase.id === 1 ? " is-hi" : ""}`}
            >
              <span>{meta.short}</span>
              <span className="mono">{phase.range.replace(" – ", "–")}</span>
            </a>
          );
        })}
      </nav>

      <section className="ax-evo-stack" id="lessons" aria-label="4단계 버전 마일스톤">
        {phases.map((phase) => {
          const meta = PHASE_META[phase.id];
          const group = lessons.filter((l) => l.phase === phase.id);
          const cleanTitle = phase.title.replace(/^Phase \d+ · /, "");
          return (
            <article className="ax-evo-card" id={`phase-${phase.id}`} key={phase.id}>
              <div className="ax-evo-media">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={meta.cover} alt={meta.coverAlt} loading={phase.id === 1 ? "eager" : "lazy"} />
                <span className="ax-evo-ver-badge">{meta.badge}</span>
              </div>
              <div className="ax-evo-body">
                <div>
                  <h2 className="ax-evo-title">{cleanTitle}</h2>
                  <p className="ax-evo-cap">{phase.summary}</p>
                </div>

                <ul className="ax-evo-lessons">
                  {group.map((l) => {
                    const idx = lessons.indexOf(l);
                    const slideCount = axSlides[l.slug]?.length ?? 5;
                    return (
                      <li key={l.slug}>
                        <Link className="ax-evo-lesson-link" href={`/ax/${l.slug}/`}>
                          <span className="ax-evo-lesson-main">
                            <span className="ax-evo-lesson-no">{axNumber(idx)}강</span>
                            <strong>{l.title}</strong>
                            <span className="ax-evo-lesson-adds">· {l.adds}</span>
                          </span>
                          <span className="ax-evo-lesson-go">
                            <small>슬라이드 {slideCount}장</small>
                            <span>열기 ›</span>
                          </span>
                        </Link>
                      </li>
                    );
                  })}
                </ul>

                <div className="ax-evo-foot">
                  <span>
                    {meta.practiceLabel}: <strong>{meta.practiceTitle}</strong>
                  </span>
                  <Link href={meta.practiceHref}>{meta.practiceCta}</Link>
                </div>
              </div>
            </article>
          );
        })}
      </section>

      <section className="ax-evo-bottom-wrap" id="projects" aria-label="실무 실습, 캡스톤, 코드 랩">
        <div className="sh">
          <h2>브라우저 실무 실습 &amp; 로컬 코드 랩</h2>
          <Link href="/ax/lab/">
            아키텍처 설계 시뮬레이터 <ChevronRight aria-hidden="true" />
          </Link>
        </div>

        <div className="ax-evo-bottom">
          <div className="ax-evo-workbench" id="workbench">
            <div>
              <span className="badge ac">준서비스 캡스톤</span>
              <h3>한국형 AX 문서·공공 API 워크벤치</h3>
              <p>
                HWPX 최신본(v2.1)·역할별 열람 권한(ACL)·PMS/ERP·공공 API 4종 교차 검토와 HITL 승인 게이트를 브라우저에서 체험해요. 10강 AX 서비스 운영까지 마친 뒤 과정의 마지막 종합 과제로 진행해요.
              </p>
            </div>

            <div className="ax-evo-quick-labs" aria-label="브라우저 실습 목록">
              {projects.map((p, i) => (
                <Link key={p.slug} href={`/ax/projects/${p.slug}/`} className="ax-quick-lab-item">
                  <span className="mono">{axNumber(i)}</span>
                  <strong>{p.title}</strong>
                  <ChevronRight aria-hidden="true" />
                </Link>
              ))}
              <Link href="/ax/lab/" id="lab" className="ax-quick-lab-item">
                <span className="mono">04</span>
                <strong>우리 회사에 맞는 AI 설계하기 (시뮬레이터)</strong>
                <ChevronRight aria-hidden="true" />
              </Link>
            </div>

            <div className="ax-evo-wb-foot">
              <Link className="btn pri" href="/ax/workbench/">
                워크벤치 체험하기 <ArrowRight aria-hidden="true" />
              </Link>
            </div>
          </div>

          <div className="ax-evo-terminal" id="code-labs">
            <div>
              <span className="ax-term-k">
                <Code2 size={15} aria-hidden="true" />
                LOCAL PYTHON CODE LABS · MOCK MODE
              </span>
              <h3>
                GitHub 코드 랩 (
                <a href={`${REPO_URL}/tree/main/labs`} target="_blank" rel="noopener noreferrer">
                  <code>labs/01</code>~<code>labs/10</code>
                </a>
                ) ·{" "}
                <a href={`${REPO_URL}/tree/main/skills`} target="_blank" rel="noopener noreferrer">
                  <code>skills/</code>
                </a>{" "}
                ·{" "}
                <a href={`${REPO_URL}/tree/main/capstone`} target="_blank" rel="noopener noreferrer">
                  <code>capstone/</code>
                </a>
              </h3>
              <p>
                API 키나 GPU 없이 기본 <code>mock</code> 모드로 10개 랩 테스트(105개)와 한국형 AX 스킬·FastAPI DocOps 캡스톤 테스트(33개)를 통과시켜 볼 수 있어요.
              </p>
              <pre className="ax-code-cmd">
                <code>{`cd labs && pytest                  # 105 tests (레퍼런스 구현)
AX_LAB_TARGET=starter pytest       # TODO 직접 구현하며 통과
cd .. && pytest skills/tests capstone/tests  # 33 tests`}</code>
              </pre>
            </div>
            <span className="ax-term-foot">Python 표준 라이브러리 + pytest · 로컬 즉시 검증</span>
          </div>
        </div>
      </section>
    </div>
  );
}
