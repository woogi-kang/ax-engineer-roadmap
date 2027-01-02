import type { Metadata } from "next";
import SimGauge from "@/components/sim/SimGauge";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/gauge/",
  title: "계기판 사진 마흔 장",
  description: "가상의 금속 회사에서 계기판 사진을 직접 읽어 보고, 픽셀을 읽는 판독기의 기준을 정해 사진 40장으로 채점해요.",
  noindex: true,
});

export default function GaugeSim() {
  return (
    <div className="ax-study">
      <SimHead slug="gauge" />
      <SimGauge />
    </div>
  );
}
