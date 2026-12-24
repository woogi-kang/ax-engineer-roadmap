import type { Metadata } from "next";
import SimDataPath from "@/components/sim/SimDataPath";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/data-path/",
  title: "데이터가 밖으로 나갑니까?",
  description: "가상의 교육청 감사장에서 질문을 받아요. 서로 어긋나는 자료를 열고 질문이 지나는 길을 이은 뒤, 의원의 질문 열 가지에 답해요.",
  noindex: true,
});

export default function DataPathSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="데이터가 밖으로 나갑니까?"
        lede="가상의 C교육청에서 AI 서비스를 맡은 교육정보과 주무관이 되어 보세요. 감사장에서 받은 질문에 답하고, 자료를 열어 교사의 질문이 지나는 길을 찾아요." />
      <SimDataPath />
    </div>
  );
}
