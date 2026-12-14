import Link from "next/link";
import { ArrowRight, MessagesSquare } from "lucide-react";
import { Entry } from "@/components/AxCourseLinks";
import { Cover, extraCoverSrc } from "@/components/ui";
import { advanced, axNumber } from "@/lib/ax";
import { load } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import "./tips.css";

export const metadata = { title: "실전 심화와 꿀팁", description: "AI 에이전트를 팀에서 운영하는 법과 기초 강의의 번외 자료를 모았어요." };

export default function TipsPage() {
  const { extras } = load();
  return (
    <div className="ax-study tips-hub">
      <h1>실전 심화</h1>
      <p className="lede">팀에서 쓰는 AI 에이전트가 무엇을 읽고 어떤 일을 실행할 수 있을지 정해요.</p>
      <h2 className="study-section">
        <Link href="/tips/harness/">AI 에이전트 하네스 <ArrowRight size={18} aria-hidden /></Link>
      </h2>
      <nav className="study-list" aria-label="심화 교안">
        {advanced.map((lesson, i) => (
          <Entry key={lesson.slug} label={axNumber(i)} {...lesson} href={`/tips/harness/${lesson.slug}/`} />
        ))}
      </nav>
      <h2 className="study-section">실습에 쓰는 데이터</h2>
      <Entry icon={MessagesSquare} href="/ax/projects/support/" title="고객 문의 처리 시스템" summary="반품 문의 20건과 정답표로 분류 결과를 확인해요." />

      <h2 className="study-section" id="extras">개발 기초 꿀팁</h2>
      <div className="tips-extras">
        {extras.map((e) => (
          <Link key={e.dir} className="lc" href={`/extras/${e.dir}/`}>
            <Cover src={extraCoverSrc(e.dir)} />
            <div className="bd">
              <b>{e.title}</b>
              <small className="clamp2">{plainInline(e.summary)}</small>
              <small>관련 강의 {e.relatedChapters.map((c) => `${c.stageTitle} ${c.seq}`).join(", ")}</small>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
