import type { Metadata } from "next";
import SimToolUsage from "@/components/sim/SimToolUsage";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/tool-usage/",
  title: "고쳐서 늘어난 걸까요?",
  description: "가상의 조선 회사에서 AI 도구를 고친 뒤 늘어난 사용이 정말 고친 덕분인지 재는 방법을 정하고, 숨긴 개선 16건으로 채점해요.",
  noindex: true,
});

export default function ToolUsageSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="고쳐서 늘어난 걸까요?"
        lede="가상의 A조선에서 사내 AI 도구를 맡은 AX팀 담당자가 되어 보세요. 고친 도구와 고치지 않은 도구의 그래프를 견주고, 효과를 재는 방법을 직접 정해요." />
      <SimToolUsage />
    </div>
  );
}
