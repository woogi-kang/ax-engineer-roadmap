import type { Metadata } from "next";
import SimBudgetYear from "@/components/sim/SimBudgetYear";
import SimHead from "@/components/sim/SimHead";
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
      <SimHead slug="budget-year" />
      <SimBudgetYear />
    </div>
  );
}
