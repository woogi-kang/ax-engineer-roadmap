import type { Metadata } from "next";
import SimBudgetYear from "@/components/sim/SimBudgetYear";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/budget-year/",
  title: "10월에 예산이 떨어졌어요",
  description: "가상의 교육청에서 쓴 만큼 내는 AI의 예산과 사용 규칙을 정하고, 12달을 하루씩 돌려 숨긴 해 12가지로 채점해요.",
  noindex: true,
});

export default function BudgetYearSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="10월에 예산이 떨어졌어요"
        lede="가상의 C교육청에서 교육정보과 주무관이 되어 보세요. 쓴 만큼 돈을 내는 AI의 내년 예산과 사용 규칙을 정하고, 12달을 돌려 돈이 언제 떨어지는지 확인해요." />
      <SimBudgetYear />
    </div>
  );
}
