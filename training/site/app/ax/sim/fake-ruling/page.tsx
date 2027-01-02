import type { Metadata } from "next";
import SimFakeRuling from "@/components/sim/SimFakeRuling";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/fake-ruling/",
  title: "그런 판결은 없습니다",
  description: "가상 행정기관에서 AI가 쓴 결정문 초안의 인용 8개를 원문과 견주어 보고, 인용 확인 절차를 정해 처음 보는 결정문 5건으로 채점해요.",
  noindex: true,
});

export default function FakeRulingSim() {
  return (
    <div className="ax-study">
      <SimHead slug="fake-ruling" />
      <SimFakeRuling />
    </div>
  );
}
