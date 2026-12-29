import type { Metadata } from "next";
import SimAiInterview from "@/components/sim/SimAiInterview";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/ai-interview/",
  title: "떨어진 이유를 알려 주세요",
  description: "가상의 공기업에서 AI 면접 탈락자의 물음에 답해 보고, 업체 계약과 남길 기록을 정해 숨긴 물음과 사고 16건으로 채점해요.",
  noindex: true,
});

export default function AiInterviewSim() {
  return (
    <div className="ax-study">
      <SimHead slug="ai-interview" />
      <SimAiInterview />
    </div>
  );
}
