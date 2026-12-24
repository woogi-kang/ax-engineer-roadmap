import type { Metadata } from "next";
import SimOrderCount from "@/components/sim/SimOrderCount";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/order-count/",
  title: "주문 마흔 건이 서른일곱 건이 됐어요",
  description: "AI가 카톡 주문을 옮긴 표를 대화와 견주고, 표로 옮기는 지시를 고쳐 숨긴 하루의 주문 40건으로 채점해요.",
  noindex: true,
});

export default function OrderCountSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="주문 마흔 건이 서른일곱 건이 됐어요"
        lede="가상의 디저트 가게 사장이 되어 보세요. AI가 카톡 주문을 옮긴 표를 대화와 견주고, 빠진 주문이 드러나도록 지시를 고쳐요." />
      <SimOrderCount />
    </div>
  );
}
