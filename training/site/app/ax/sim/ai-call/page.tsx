import type { Metadata } from "next";
import AxCallSim from "@/components/AxCallSim";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/ai-call/",
  title: "고객 대신 AI가 전화했어요",
  description: "가상의 공공기관 고객센터에서 AI 비서의 전화를 받아 보고, 응대 규칙을 만들어 통화 20건으로 채점해요.",
  noindex: true,
});

export default function AiCallSim() {
  return (
    <div className="ax-study">
      <SimHead slug="ai-call" />
      <AxCallSim />
    </div>
  );
}
