import type { Metadata } from "next";
import SimCallQueue from "@/components/sim/SimCallQueue";
import SimHead from "@/components/sim/SimHead";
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
      <SimHead slug="call-queue" />
      <SimCallQueue />
    </div>
  );
}
