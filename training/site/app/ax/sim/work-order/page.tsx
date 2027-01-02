import type { Metadata } from "next";
import SimWorkOrder from "@/components/sim/SimWorkOrder";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/work-order/",
  title: "네 나라 말로 보낸 작업 지시",
  description: "가상의 중소 제조사에서 번역 앱으로 보낸 지시가 제대로 전해졌는지 확인하는 방법을 정하고, 숨긴 지시 20건으로 채점해요.",
  noindex: true,
});

export default function WorkOrderSim() {
  return (
    <div className="ax-study">
      <SimHead slug="work-order" />
      <SimWorkOrder />
    </div>
  );
}
