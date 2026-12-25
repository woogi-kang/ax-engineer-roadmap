import type { Metadata } from "next";
import SimAutoOrder from "@/components/sim/SimAutoOrder";
import { PageHead } from "@/components/ui";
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
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="추천대로 시켰더니"
        lede="가상의 중견 식품 유통사 D푸드에서 매점 발주를 맡아 보세요. 추천 수량을 고칠 날과 그대로 둘 날을 정하고, 처음 보는 4주로 확인해요." />
      <SimAutoOrder />
    </div>
  );
}
