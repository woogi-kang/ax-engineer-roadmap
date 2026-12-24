import type { Metadata } from "next";
import SimReportNumber from "@/components/sim/SimReportNumber";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/report-number/",
  title: "30분이 3분이 됐다는 보고서",
  description: "가상의 공공기관에서 공급사가 준 AI 성과표의 각주를 열고, 경영평가 보고서에 실을 문장으로 고쳐 심사 문장 15개로 채점해요.",
  noindex: true,
});

export default function ReportNumberSim() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="30분이 3분이 됐다는 보고서"
        lede="가상의 B공단에서 AI 성과 보고를 맡은 디지털혁신부 담당자가 되어 보세요. 공급사가 준 숫자를 고르고, 각주를 열어 본 뒤 보고서에 실을 문장으로 고쳐요." />
      <SimReportNumber />
    </div>
  );
}
