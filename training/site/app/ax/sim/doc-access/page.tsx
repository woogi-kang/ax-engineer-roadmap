import type { Metadata } from "next";
import SimDocAccess from "@/components/sim/SimDocAccess";
import SimHead from "@/components/sim/SimHead";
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
      <SimHead slug="doc-access" />
      <SimDocAccess />
    </div>
  );
}
