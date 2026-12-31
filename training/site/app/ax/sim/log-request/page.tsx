import type { Metadata } from "next";
import SimLogRequest from "@/components/sim/SimLogRequest";
import SimHead from "@/components/sim/SimHead";
import { pageMeta } from "@/lib/seo";
import "../../study.css";

// 시제품이라 허브, 검색, sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/log-request/",
  title: "에러 로그에 적힌 부탁",
  description: "가상의 핀테크 회사에서 밤마다 버그를 고치는 AI에게 맡길 일과 사람에게 물을 일을 나누고, 숨긴 밤 18건으로 채점해요.",
  noindex: true,
});

export default function LogRequestSim() {
  return (
    <div className="ax-study">
      <SimHead slug="log-request" />
      <SimLogRequest />
    </div>
  );
}
