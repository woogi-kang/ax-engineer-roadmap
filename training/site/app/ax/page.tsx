import type { Metadata } from "next";
import Link from "next/link";
import { BookOpen, ChevronRight, Code2, PlayCircle } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { axNumber, lessons, phases, projects } from "@/lib/ax";
import { axSlides } from "@/lib/ax-slides";
import { REPO_URL, breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./study.css";

export const metadata: Metadata = pageMeta({
  path: "/ax/",
  title: "AX 엔지니어링",
  description: "슬라이드와 도해로 AX 엔지니어링 10개 핵심 이론을 익히고, 브라우저 실무 프로젝트와 코드 랩으로 연습해요.",
  keywords: ["AX 엔지니어링", "AI 업무 자동화 강의", "RAG 실습", "LLM 평가 Eval", "로컬 LLM", "AI 에이전트 MCP"],
});

export default function Ax() {
  const projectTitle = new Map(projects.map((p) => [p.slug, p.title]));
  return (
    <div className="ax-study">
      <JsonLd
        data={[
          breadcrumbJsonLd([["AX 엔지니어링", "/ax/"]]),
          courseJsonLd({
            name: "AX 엔지니어링 핵심 이론 10강 & 실무 실습",
            description: "문제 정의, 자동화, LLM·Eval, 로컬 인프라, RAG, 에이전트·MCP, 워크플로우, 보안, 운영을 슬라이드와 브라우저 실습으로 익히는 과정이에요.",
            path: "/ax/",
            items: [
              ...lessons.map((l, i) => ({ name: `${axNumber(i)}강 · ${l.title}`, path: `/ax/${l.slug}/` })),
              ...projects.map((p) => ({ name: p.title, path: `/ax/projects/${p.slug}/` })),
            ],
          }),
        ]}
      />
      <PageHead
        title="AX 엔지니어링"
        lede="AX 엔지니어에게 필요한 핵심 이론을 슬라이드와 도해로 익히고, 실무 프로젝트와 코드 랩으로 직접 연습해요."
      />

      <div className="ax-pillars" aria-label="AX 엔지니어링 구성">
        <a className="ax-pillar-card" href="#lessons">
          <span className="ax-pillar-tag"><BookOpen aria-hidden />PART 1 · 이론 강의</span>
          <strong>AX 엔지니어 핵심 역량 10강</strong>
          <p>문제 정의, 자동화, LLM·Eval, 로컬 인프라, RAG, 에이전트·MCP, 워크플로우, 보안, 운영까지 슬라이드와 도해로 정리했어요.</p>
        </a>
        <a className="ax-pillar-card" href="#projects">
          <span className="ax-pillar-tag"><PlayCircle aria-hidden />PART 2 · 실무 · 실습</span>
          <strong>브라우저 실습 &amp; 코드 랩</strong>
          <p>이론에서 배운 개념을 코드 없이 브라우저 시뮬레이터로 연습하고, 개발자는 GitHub 코드 랩(<code>labs/</code> · 105 tests)과 <code>skills/</code>·<code>capstone/</code>(29 tests)로 직접 구현해요.</p>
        </a>
      </div>

      <section className="sec" id="lessons">
        <SecHead title="PART 1 · AX 엔지니어링 이론 강의 (10강)" />
        {phases.map((phase) => {
          const group = lessons.filter((l) => l.phase === phase.id);
          const cleanTitle = phase.title.replace(/^Phase \d+ · /, "");
          return (
            <div className="ax-phase-group" key={phase.id}>
              <div className="ax-phase-group-head">
                <span className="ax-phase-ver">영역 {phase.id}</span>
                <h3>{cleanTitle}</h3>
                <span className="ax-phase-desc">{phase.summary}</span>
              </div>
              <nav className="ax-card-grid" aria-label={cleanTitle}>
                {group.map((l) => {
                  const idx = lessons.indexOf(l);
                  const slideCount = axSlides[l.slug]?.length ?? 5;
                  return (
                    <Link className="ax-lesson-card" key={l.slug} href={`/ax/${l.slug}/`}>
                      <div className="ax-lesson-thumb">
                        <img src={`/ax/covers/${l.slug}.jpg`} alt={`${l.title} 커버 일러스트`} loading="lazy" />
                        <span className="ax-lesson-no">{axNumber(idx)}강</span>
                        <span className="ax-lesson-slides">슬라이드 {slideCount}장</span>
                      </div>
                      <div className="ax-lesson-body">
                        <strong>{l.title}</strong>
                        <p>{l.adds}</p>
                        <span className="ax-lesson-foot">
                          <span>연계 실습 · {projectTitle.get(l.project)}</span>
                          <ChevronRight aria-hidden />
                        </span>
                      </div>
                    </Link>
                  );
                })}
              </nav>
            </div>
          );
        })}
      </section>

      <section className="sec" id="projects">
        <SecHead title="PART 2 · 실무 · 실습 (이론 적용 연습)" />
        <p className="ax-note">코드 설치 없이 브라우저에서 바로 실습하는 3개 업무 프로젝트, 아키텍처 설계 시뮬레이터, 한국형 AX 문서·공공 API 워크벤치 체험이에요.</p>
        <nav className="rows" aria-label="AX 프로젝트">
          {projects.map((p, i) => (
            <Link className="row" key={p.slug} href={`/ax/projects/${p.slug}/`}>
              <span className="no">{axNumber(i)}</span>
              <span className="tx"><strong>{p.title}</strong><span>{p.summary}</span></span>
              <span className="meta"><span className="badge">브라우저 실습</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          ))}
          <Link className="row" href="/ax/lab/" id="lab">
            <span className="no">04</span>
            <span className="tx"><strong>우리 회사에 맞는 AI 설계하기</strong><span>예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해 보세요.</span></span>
            <span className="meta"><span className="badge">설계 시뮬레이터</span></span>
            <ChevronRight className="go" aria-hidden />
          </Link>
          <Link className="row" href="/ax/workbench/" id="workbench">
            <span className="no">05</span>
            <span className="tx"><strong>한국형 AX 문서·공공 API 워크벤치</strong><span>HWPX 최신본·열람 권한(ACL), PMS/ERP, 공공 API 4종 교차 검토와 HITL 승인을 체험해 보세요.</span></span>
            <span className="meta"><span className="badge">준서비스 캡스톤</span></span>
            <ChevronRight className="go" aria-hidden />
          </Link>
        </nav>

        <div className="ax-code-labs" id="code-labs">
          <div className="ax-code-labs-head">
            <span className="ax-pillar-tag"><Code2 aria-hidden />개발자용 코드 구현 실습</span>
            <h3>
              GitHub 코드 랩 (
              <a href={`${REPO_URL}/tree/main/labs`} target="_blank" rel="noopener"><code>labs/01</code> ~ <code>labs/10</code></a>
              ) ·{" "}
              <a href={`${REPO_URL}/tree/main/skills`} target="_blank" rel="noopener"><code>skills/</code></a> ·{" "}
              <a href={`${REPO_URL}/tree/main/capstone`} target="_blank" rel="noopener"><code>capstone/</code></a>
            </h3>
            <p>
              10개 이론 강의를 Python 표준 라이브러리와 <code>pytest</code>로 직접 구현하고, 한국형 AX 스킬 팩과 FastAPI DocOps 캡스톤 서비스까지 로컬에서 검증해 볼 수 있어요.
              기본 <code>mock</code> 모드를 제공해 API 키나 GPU 없이도 모든 테스트와 Eval 게이트를 통과시켜 볼 수 있습니다.
            </p>
          </div>
          <pre className="ax-code-cmd"><code>{`cd labs && pytest                  # 10개 랩 레퍼런스 구현 검증
AX_LAB_TARGET=starter pytest       # 직접 TODO 구현하며 테스트 통과하기
cd .. && pytest skills/tests capstone/tests`}</code></pre>
        </div>
      </section>
    </div>
  );
}
