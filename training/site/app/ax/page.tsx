import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import { axNumber, lessons, projects } from "@/lib/ax";
import "./study.css";

export const metadata = { title: "AX 엔지니어링" };

export default function Ax() {
  return (
    <div className="ax-study">
      <PageHead title="AX 엔지니어링" lede="어떤 업무를 자동화하고 어디서 사람이 판단할지, 세 프로젝트로 배워요." />
      <section className="sec" id="lessons">
        <SecHead title="강의" />
        <nav className="rows" aria-label="AX 강의">
          {lessons.map((l, i) => (
            <Link className="row" key={l.slug} href={`/ax/${l.slug}/`}>
              <span className="no">{axNumber(i)}</span>
              <span className="tx"><strong>{l.title}</strong><span>{l.summary}</span></span>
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
            <span className="tx"><strong>우리 회사에 맞는 AI 설계하기</strong><span>예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해 보세요.</span></span>
            <ChevronRight className="go" aria-hidden />
          </Link>
        </nav>
      </section>
    </div>
  );
}
