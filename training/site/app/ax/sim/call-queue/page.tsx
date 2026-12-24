import type { Metadata } from "next";
import SimCallQueue from "@/components/sim/SimCallQueue";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/call-queue/",
  title: "쉬운 전화만 넘겼더니",
  description: "가상의 공공기관 고객센터에서 AI에 넘길 전화를 고르고, 하루를 돌려 상담사와 고객에게 생기는 일을 봐요.",
  noindex: true,
});

export default function CallQueueSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="쉬운 전화만 넘겼더니"
        lede="가상의 B공단에서 고객센터를 맡은 디지털혁신부 담당자가 되어 보세요. 어떤 전화를 AI에 넘길지 고르고, 고객센터의 하루를 돌려 봐요." />
      <SimCallQueue />
    </div>
  );
}
