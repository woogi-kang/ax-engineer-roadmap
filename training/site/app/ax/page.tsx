import type { Metadata } from "next";
import Link from "next/link";
import { ArrowRight, ChevronRight, Code2 } from "lucide-react";
import JsonLd from "@/components/JsonLd";
import { axNumber, lessons, parts, projects, type PartId } from "@/lib/ax";
import { axSlides } from "@/lib/ax-slides";
import { REPO_URL, breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./study.css";

export const metadata: Metadata = pageMeta({
  path: "/ax/",
  title: "AX 엔지니어링",
  description:
    `오리엔테이션부터 운영과 정착까지 여섯 파트로 AX 엔지니어링 ${lessons.length}강과 브라우저 실습, 로컬 코드 랩을 익혀요.`,
  keywords: ["AX 엔지니어링", "AI 업무 자동화 강의", "RAG 실습", "LLM 평가 Eval", "로컬 LLM", "AI 에이전트 MCP"],
});

const PART_META: Record<
  PartId,
  {
    cover: string;
    coverAlt: string;
    practiceLabel: string;
    practiceTitle: string;
    practiceHref: string;
    practiceCta: string;
  }
> = {
  0: {
    cover: "/ax/covers/role.jpg",
    coverAlt: "오리엔테이션 커버 일러스트",
    practiceLabel: "첫 실습",
    practiceTitle: "코드 랩 mock 모드로 pytest 한 번 통과하기",
    practiceHref: "/ax/setup/",
    practiceCta: "환경 준비 →",
  },
  1: {
    cover: "/ax/covers/automation.jpg",
    coverAlt: "파트 1 문제 정의와 재설계 커버 일러스트",
    practiceLabel: "연계 실습",
    practiceTitle: "사내 보고서 자동화 (orders.csv · report.py)",
    practiceHref: "/ax/projects/report/",
    practiceCta: "브라우저 실습 →",
  },
  2: {
    cover: "/ax/covers/knowledge.jpg",
    coverAlt: "파트 2 LLM과 사내 지식 시스템 커버 일러스트",
    practiceLabel: "연계 실습",
    practiceTitle: "고객 문의 Eval · 내부망 사내 지식 검색",
    practiceHref: "/ax/projects/support/",
    practiceCta: "브라우저 실습 →",
  },
  3: {
    cover: "/ax/covers/agents.jpg",
    coverAlt: "파트 3 데이터와 시스템 연결 커버 일러스트",
    practiceLabel: "연계 실습",
    practiceTitle: "도구 호출을 멈추고 인계하기 · 승인과 재시도",
    practiceHref: "/ax/projects/tools/",
    practiceCta: "브라우저 실습 →",
  },
  4: {
    cover: "/ax/covers/enterprise.jpg",
    coverAlt: "파트 4 보안과 배포 경계 커버 일러스트",
    practiceLabel: "연계 실습",
    practiceTitle: "우리 회사에 맞는 AI 설계하기 (설계 시뮬레이터)",
    practiceHref: "/ax/lab/",
    practiceCta: "설계 실습 →",
  },
  5: {
    cover: "/ax/covers/operations.jpg",
    coverAlt: "파트 5 운영과 정착 커버 일러스트",
    practiceLabel: "캡스톤",
    practiceTitle: "워크벤치 실행과 증거 패키지 작성",
    practiceHref: "/ax/workbench/",
    practiceCta: "캡스톤 시작 →",
  },
};

export default function Ax() {
  return (
    <div className="ax-study ax-hub">
      <JsonLd
        data={[
          breadcrumbJsonLd([["AX 엔지니어링", "/ax/"]]),
          courseJsonLd({
            name: `AX 엔지니어링 ${lessons.length}강 & 실무 실습`,
            description:
              "문제 정의, 자동화, LLM·평가, RAG, 데이터·통합, 에이전트·워크플로우, 보안·인프라, 운영과 정착을 슬라이드와 브라우저 실습으로 익히는 과정이에요.",
            path: "/ax/",
            items: [
              ...lessons.map((l, i) => ({ name: `${axNumber(i)}강 · ${l.title}`, path: `/ax/${l.slug}/` })),
              ...projects.map((p) => ({ name: p.title, path: `/ax/projects/${p.slug}/` })),
            ],
          }),
        ]}
      />

      <header className="ax-evo-head">
        <span className="eyebrow">AX ENGINEERING · 6 PARTS</span>
        <h1>
          문제 정의에서 <span className="ax-key-word">운영과 정착</span>까지 여섯 파트
        </h1>
        <p className="lede">
          {lessons.length}강을 여섯 파트로 묶었어요. 파트마다 남길 산출물과 실습이 있고, 마지막에 캡스톤 증거 패키지로 정리해요. 처음이라면 <Link href="/ax/orientation/">과정 지도</Link>부터 봐요.
        </p>
      </header>

      <nav className="ax-ver-rail" aria-label="파트 이동">
        {parts.map((part) => (
          <a key={part.id} href={`#part-${part.id}`} className={`ax-ver-step${part.id === 0 ? " is-hi" : ""}`}>
            <span>{part.id}. {part.title}</span>
            <span className="mono">{part.gates.length ? part.gates.join("·") : "시작"}</span>
          </a>
        ))}
      </nav>

      <section className="ax-evo-stack" id="lessons" aria-label="여섯 파트와 강의 목록">
        {parts.map((part) => {
          const meta = PART_META[part.id];
          const group = lessons.filter((l) => l.part === part.id);
          return (
            <article className="ax-evo-card" id={`part-${part.id}`} key={part.id}>
              <div className="ax-evo-media">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={meta.cover} alt={meta.coverAlt} loading={part.id < 2 ? "eager" : "lazy"} />
                <span className="ax-evo-ver-badge">
                  PART {part.id}{part.gates.length ? ` · ${part.gates.join("·")}` : ""}
                </span>
              </div>
              <div className="ax-evo-body">
                <div>
                  <h2 className="ax-evo-title">{part.title}</h2>
                  <p className="ax-evo-cap">{part.summary}</p>
                  <p className="ax-evo-cap"><strong>남길 산출물</strong> · {part.deliverable}</p>
                </div>

                <ul className="ax-evo-lessons">
                  {group.map((l) => {
                    const idx = lessons.indexOf(l);
                    const slideCount = axSlides[l.slug]?.length ?? 0;
                    return (
                      <li key={l.slug}>
                        <Link className="ax-evo-lesson-link" href={`/ax/${l.slug}/`}>
                          <span className="ax-evo-lesson-main">
                            <span className="ax-evo-lesson-no">{axNumber(idx)}강</span>
                            <strong>{l.title}</strong>
                            <span className="ax-evo-lesson-adds">· {l.adds}</span>
                          </span>
                          <span className="ax-evo-lesson-go">
                            <small>{slideCount ? `슬라이드 ${slideCount}장` : "읽기"}</small>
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
                HWPX 최신본(v2.1)·역할별 열람 권한(ACL)·PMS/ERP·공공 API 4종 교차 검토와 HITL 승인 게이트를 브라우저에서 체험해요. 파트 5의 운영·정착 강의를 마친 뒤 종합 과제로 진행하고, 실행 기록은 마지막 강의 <Link href="/ax/evidence/">캡스톤 증거 패키지 작성</Link>에서 증거 문서로 묶어요.
              </p>
            </div>

            <div className="ax-evo-quick-labs" aria-label="브라우저 실습 목록">
              {projects.map((p, i) => (
                <Link key={p.slug} href={`/ax/projects/${p.slug}/`} className="ax-quick-lab-item">
                  <span className="mono">실습 {i + 1}</span>
                  <strong>{p.title}</strong>
                  <ChevronRight aria-hidden="true" />
                </Link>
              ))}
              <Link href="/ax/lab/" id="lab" className="ax-quick-lab-item">
                <span className="mono">시뮬</span>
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
                실행 방법과 랩별 테스트 수는 <Link href="/ax/setup/">실습 환경 준비</Link>에 모았어요. API 키나 GPU 없이 기본 <code>mock</code> 모드로 돌아가요.
              </p>
              <p>
                먼저 레퍼런스 구현으로 테스트를 모두 통과시켜요. 그다음 <code>AX_LAB_TARGET</code>을 <code>starter</code>로 정하고, <code>starter/</code>의 <code>TODO</code>를 직접 채우며 같은 테스트를 통과시켜요. 마지막 줄은 한국형 스킬과 캡스톤 테스트예요.
              </p>
              <pre className="ax-code-cmd">
                <code>{`cd labs
pytest
AX_LAB_TARGET=starter pytest
cd ..
pytest skills/tests capstone/tests`}</code>
              </pre>
              <p>
                Windows에서는 Git Bash를 열고 그대로 쳐요. PowerShell은 <code>AX_LAB_TARGET</code>을 정하는 모양이 달라요. <Link href="/ax/setup/">실습 환경 준비</Link> 2절을 봐요.
              </p>
            </div>
            <span className="ax-term-foot">Python 표준 라이브러리 + pytest · 로컬 즉시 검증</span>
          </div>
        </div>
      </section>
    </div>
  );
}
