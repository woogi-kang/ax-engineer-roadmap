import type { Metadata } from "next";
import AxCallSim from "@/components/AxCallSim";
import { PageHead } from "@/components/ui";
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
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="고객 대신 AI가 전화했어요"
        lede="가상의 B공단에서 고객센터를 맡은 디지털혁신부 담당자가 되어 보세요. AI 비서가 건 전화를 들어 보고, 상담사 200명이 쓸 응대 규칙을 만들어요." />
      <AxCallSim />
    </div>
  );
}
