import { Entry, ProjectList } from "@/components/AxCourseLinks";
import { axNumber, lessons } from "@/lib/ax";
import { Network, ArrowRight } from "lucide-react";
import Link from "next/link";

export const metadata = { title: "AX 엔지니어링" };

export default function Ax() {
  return (
    <div className="ax-study">
      <h1 className="page-title">AX 엔지니어링</h1>
      <p className="lede">어떤 업무를 자동화하고 어디서 사람이 판단할지, 세 프로젝트로 배워요.</p>
      <div className="study-actions">
        <Link href="/ax/role/" className="btn pri">첫 수업 시작하기 <ArrowRight size={16}/></Link>
        <a className="course-link" href="#lessons">강의 목록</a>
        <Link className="course-link" href="/tips/harness/">에이전트 실전 심화</Link>
      </div>
      <h2 className="study-section" id="projects">실무 프로젝트</h2>
      <ProjectList />
      <div className="study-experiment">
        <Entry icon={Network} title="우리 회사에 맞는 AI 설계하기" summary="예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해 보세요." href="/ax/lab/" />
      </div>
      <h2 className="study-section" id="lessons">강의 목록</h2>
      <nav className="study-list" aria-label="AX 강의">
        {lessons.map((lesson, i) => <Entry key={lesson.slug} label={axNumber(i)} href={`/ax/${lesson.slug}/`} {...lesson}/>)}
      </nav>
    </div>
  );
}
