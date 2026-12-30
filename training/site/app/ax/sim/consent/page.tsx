import type { Metadata } from "next";
import SimConsent from "@/components/sim/SimConsent";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요. 다섯 명이 해 본 뒤에 공개할지 정해요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/consent/",
  title: "93%가 동의한 카메라",
  description: "가상의 조선소에서 영상 동의서의 문제 문장을 찾아 고치고, 고친 동의서로 영상 요청 20건을 처리해요.",
  noindex: true,
});

export default function ConsentSim() {
  return (
    <div className="ax-study">
      <SimHead slug="consent" />
      <SimConsent />
    </div>
  );
}
