import type { Metadata } from "next";
import SimAutoOrder from "@/components/sim/SimAutoOrder";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/auto-order/",
  title: "추천대로 시켰더니",
  description: "가상의 식품 유통사에서 추천 발주를 고칠 날과 그대로 둘 날을 정하고, 숨긴 4주로 버린 양과 모자란 양을 채점해요.",
  noindex: true,
});

export default function AutoOrderSim() {
  return (
    <div className="ax-study">
      <SimHead slug="auto-order" />
      <SimAutoOrder />
    </div>
  );
}
