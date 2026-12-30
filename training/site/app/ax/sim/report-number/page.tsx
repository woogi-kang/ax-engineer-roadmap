import type { Metadata } from "next";
import SimReportNumber from "@/components/sim/SimReportNumber";
import SimHead from "@/components/sim/SimHead";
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
      <SimHead slug="report-number" />
      <SimReportNumber />
    </div>
  );
}
