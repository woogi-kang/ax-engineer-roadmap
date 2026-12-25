import type { Metadata } from "next";
import SimDocAccess from "@/components/sim/SimDocAccess";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/doc-access/",
  title: "그 문서가 왜 검색돼요?",
  description: "가상의 대기업에서 사내 AI 검색에 구조조정 문서가 나온 까닭을 권한표에서 찾고, 공개 규칙을 정해 숨긴 질문 20건으로 채점해요.",
  noindex: true,
});

export default function DocAccessSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="그 문서가 왜 검색돼요?"
        lede="가상의 대기업에서 사내 AI 검색을 맡은 담당자가 되어 보세요. 보이면 안 되는 문서가 왜 나왔는지 찾고, 무엇을 검색에 남길지 직접 정해요." />
      <SimDocAccess />
    </div>
  );
}
