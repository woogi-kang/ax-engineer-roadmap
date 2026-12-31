import type { Metadata } from "next";
import SimAcceptance from "@/components/sim/SimAcceptance";
import SimHead from "@/components/sim/SimHead";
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
      <SimHead slug="acceptance" />
      <SimAcceptance />
    </div>
  );
}
