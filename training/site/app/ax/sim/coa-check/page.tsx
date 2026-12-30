import type { Metadata } from "next";
import SimCoaCheck from "@/components/sim/SimCoaCheck";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/coa-check/",
  title: "서명란에 누구 이름을 쓰나",
  description: "가상의 제약 공장에서 원료 성적서 대조표에 서명해 보고, 칸마다 규칙과 AI와 사람 가운데 누가 볼지 정해 성적서 40장으로 채점해요.",
  noindex: true,
});

export default function CoaCheckSim() {
  return (
    <div className="ax-study">
      <SimHead slug="coa-check" />
      <SimCoaCheck />
    </div>
  );
}
