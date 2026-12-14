import Link from "next/link";
import StudyRows from "../StudyRows";
import { PageHead } from "@/components/ui";
import { scenarios } from "@/lib/ax-scenarios";
import "../study.css";

export const metadata = { title: "기업별 실무 시뮬레이션" };

export default function Scenarios() {
  return (
    <div className="ax-study">
      <PageHead
        crumb={[["AX 엔지니어링", "/ax/"], [metadata.title]]}
        title={metadata.title}
        lede="가상 회사에서 맡고 싶은 일을 골라 보세요. 회사가 쓰는 도구와 자료 사용 범위를 확인하고 새 소식이 오면 제안을 다시 검토해요."
      />
      <StudyRows label="회사별 업무 요청" items={scenarios.map(({ slug, title, summary }) => ({
        href: `/ax/scenarios/${slug}/`, title, summary,
      }))} />
      <nav className="pn ax-pager" aria-label="이전, 다음 학습">
        <Link href="/ax/first-week/"><span><small>이전 실습</small><b>AX 엔지니어의 첫 출근</b></span></Link>
        <Link className="r" href="/ax/#lessons"><span><small>강의 목록</small><b>AX 엔지니어링</b></span></Link>
      </nav>
    </div>
  );
}
