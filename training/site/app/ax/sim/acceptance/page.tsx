import type { Metadata } from "next";
import SimAcceptance from "@/components/sim/SimAcceptance";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/acceptance/",
  title: "검수 서류에 서명하기 전에",
  description: "가상의 작은 공장에 납품된 작업일보 프로그램을 눌러 보고, 시험표를 만들어 숨긴 납품본 14개를 걸러 봐요.",
  noindex: true,
});

export default function AcceptanceSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="검수 서류에 서명하기 전에"
        lede="가상의 E금속에서 생산관리 과장이 되어 보세요. 납품된 프로그램을 눌러 보고, 서명해도 되는지 가려낼 시험표를 만들어요." />
      <SimAcceptance />
    </div>
  );
}
