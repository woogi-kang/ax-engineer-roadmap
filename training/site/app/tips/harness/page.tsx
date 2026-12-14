import { Entry } from "@/components/AxCourseLinks";
import { advanced, axNumber } from "@/lib/ax";
import { MessagesSquare } from "lucide-react";

export const metadata = { title: "실전 심화" };
export default function Tips() {
  return <div className="ax-study">
    <h1 className="page-title">실전 심화</h1>
    <p className="lede">팀에서 쓰는 AI 에이전트가 무엇을 읽고, 어떤 일을 실행할 수 있을지 정해요.</p>
    <h2 className="study-section">AI 에이전트 하네스</h2>
    <nav className="study-list" aria-label="심화 교안">
      {advanced.map((h,i) => <Entry key={h.slug} label={axNumber(i)} {...h} href={`/tips/harness/${h.slug}/`}/>)}
    </nav>
    <h2 className="study-section">실습에 쓰는 데이터</h2>
    <Entry icon={MessagesSquare} href="/ax/projects/support/" title="고객 문의 처리 시스템" summary="반품 문의 20건과 정답표로 분류 결과를 확인해요."/>
  </div>;
}
