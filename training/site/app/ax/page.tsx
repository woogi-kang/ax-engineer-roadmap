import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import { axNumber, lessons, projects } from "@/lib/ax";
import "./study.css";

export const metadata: Metadata = {
  title: "AX 엔지니어링",
  description: "도해와 브라우저 실습으로 AX 엔지니어링 10개 핵심 강의와 3개 실무 프로젝트, 기업 환경 설계를 배워요.",
};

export default function Ax() {
  const projectTitle = new Map(projects.map((p) => [p.slug, p.title]));
  return (
    <div className="ax-study">
      <PageHead title="AX 엔지니어링" lede="사내 운영 플랫폼 AX Desk를 v0.1부터 v1.0까지 발전시키며, 웹 실무 설계(Tier 1)와 프로덕션 코드 랩(Tier 2)으로 배워요." />
      <section className="sec" id="lessons">
        <SecHead title="강의 · AX Desk v0.1 → v1.0" />
        <nav className="rows" aria-label="AX 강의">
          {lessons.map((l, i) => (
            <Link className="row" key={l.slug} href={`/ax/${l.slug}/`}>
              <span className="no">{axNumber(i)}</span>
              <span className="tx"><strong>{l.title}</strong><span>{l.summary}</span></span>
              <span className="meta">
                <span className="badge">AX Desk {l.version}</span>
                <span className="badge">{projectTitle.get(l.project)}</span>
              </span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          ))}
        </nav>
      </section>
      <section className="sec" id="projects">
        <SecHead title="실무 프로젝트" />
        <nav className="rows" aria-label="AX 프로젝트">
          {projects.map((p, i) => (
            <Link className="row" key={p.slug} href={`/ax/projects/${p.slug}/`}>
              <span className="no">{axNumber(i)}</span>
              <span className="tx"><strong>{p.title}</strong><span>{p.summary}</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          ))}
        </nav>
      </section>
      <section className="sec" id="lab">
        <SecHead title="설계 실습" />
        <nav className="rows" aria-label="설계 실습">
          <Link className="row" href="/ax/lab/">
            <span className="no">01</span>
            <span className="tx"><strong>우리 회사에 맞는 AI 설계하기</strong><span>예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해 보세요.</span></span>
            <ChevronRight className="go" aria-hidden />
          </Link>
        </nav>
      </section>
    </div>
  );
}
