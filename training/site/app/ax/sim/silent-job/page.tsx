import type { Metadata } from "next";
import SimSilentJob from "@/components/sim/SimSilentJob";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/silent-job/",
  title: "닷새 동안 소식이 없었어요",
  description: "가상의 핀테크 회사에서 예약 작업 세 개에 알림을 붙이고, 2주를 돌려 숨은 사고 9개를 언제 알았는지 채점해요.",
  noindex: true,
});

export default function SilentJobSim() {
  return (
    <div className="ax-study">
      <SimHead slug="silent-job" />
      <SimSilentJob />
    </div>
  );
}
