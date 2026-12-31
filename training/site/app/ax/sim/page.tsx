import type { Metadata } from "next";
import SimList from "@/components/sim/SimList";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../study.css";

// 학습자가 써 보기 전이라 검색에 넣지 않아요(noindex). AX 엔지니어링 목록에서만 들어와요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/",
  title: "도입 시뮬레이션",
  description: "한국의 조직 일곱 유형에서 AI를 들일 때 생기는 일을 직접 결정해 보는 시뮬레이션이에요.",
  noindex: true,
});

export default function SimIndex() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="도입 시뮬레이션" lede="가상 회사의 담당자가 되어 결정해요. 끝나면 실제 사건을 봐요." />
      <SimList />
    </div>
  );
}
