import type { Metadata } from "next";
import SimAdFace from "@/components/sim/SimAdFace";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/ad-face/",
  title: "써 본 적 없는 사람의 후기",
  description: "가상의 온라인 가게에서 AI로 만든 모델과 후기를 올리기 전에 검토하는 규칙을 정하고, 숨긴 광고 조각 20개로 채점해요.",
  noindex: true,
});

export default function AdFaceSim() {
  return (
    <div className="ax-study">
      <SimHead slug="ad-face" />
      <SimAdFace />
    </div>
  );
}
