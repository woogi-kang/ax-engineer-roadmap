import type { Metadata } from "next";
import SimRestoreDrill from "@/components/sim/SimRestoreDrill";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/restore-drill/",
  title: "백업은 있다고 했잖아요",
  description: "가상의 스타트업에서 지워진 운영 자료를 백업으로 직접 되돌려 보고, 되돌릴 준비를 예산 안에서 정해 숨긴 사고 12건으로 채점해요.",
  noindex: true,
});

export default function RestoreDrillSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="백업은 있다고 했잖아요"
        lede="가상의 B스타트업 개발자가 되어 보세요. AI 코딩 도구가 지운 운영 자료를 백업으로 되돌리고, 다음 사고에 쓸 준비를 정해요." />
      <SimRestoreDrill />
    </div>
  );
}
