import type { Metadata } from "next";
import SimCoaCheck from "@/components/sim/SimCoaCheck";
import { PageHead } from "@/components/ui";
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
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="서명란에 누구 이름을 쓰나"
        lede="가상의 D제약 공장에서 품질관리팀 대리가 되어 보세요. AI가 만든 대조표에 서명할지 정하고, 성적서의 칸마다 누가 볼지 나눠요." />
      <SimCoaCheck />
    </div>
  );
}
