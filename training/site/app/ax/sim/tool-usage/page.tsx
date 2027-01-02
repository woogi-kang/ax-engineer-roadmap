import type { Metadata } from "next";
import SimToolUsage from "@/components/sim/SimToolUsage";
import SimHead from "@/components/sim/SimHead";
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
      <SimHead slug="tool-usage" />
      <SimToolUsage />
    </div>
  );
}
