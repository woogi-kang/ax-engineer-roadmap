import type { Metadata } from "next";
import SimGauge from "@/components/sim/SimGauge";
import { PageHead } from "@/components/ui";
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
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="계기판 사진 마흔 장"
        lede="가상의 E금속에서 생산관리를 맡은 과장이 되어 보세요. 중고폰으로 찍은 계기판 사진을 판독기에 맡기고, 어떤 사진을 사람이 볼지 정해요." />
      <SimGauge />
    </div>
  );
}
