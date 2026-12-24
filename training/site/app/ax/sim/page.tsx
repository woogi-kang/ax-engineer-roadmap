import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PageHead } from "@/components/ui";
import { pageMeta } from "@/lib/seo";
import "../study.css";

// 시제품을 한곳에서 열어 보는 목록이에요. 학습자가 써 보기 전이라 메뉴와 sitemap에 넣지 않아요.
export const metadata: Metadata = pageMeta({
  path: "/ax/sim/",
  title: "도입 시뮬레이션",
  description: "한국의 조직 여섯 유형에서 AI를 들일 때 생기는 일을 직접 결정해 보는 시뮬레이션이에요.",
  noindex: true,
});

const SIMS = [
  ["ai-call", "고객 대신 AI가 전화했어요", "공기업", "응대 규칙을 만들어 숨긴 통화 20건으로 채점해요"],
  ["report-number", "30분이 3분이 됐다는 보고서", "공기업", "성과 숫자의 각주를 열고 보고서 문장을 고쳐요"],
  ["data-path", "데이터가 밖으로 나갑니까?", "정부기관", "질문이 지나는 길을 잇고 감사장에서 답해요"],
  ["consent", "93%가 동의한 카메라", "대기업", "동의서를 고치고 영상 요청이 와도 버티는지 봐요"],
  ["gauge", "계기판 사진 마흔 장", "중소기업", "판독기에 맡길 사진과 사람이 볼 사진을 나눠요"],
  ["silent-job", "닷새 동안 소식이 없었어요", "스타트업", "예약 작업에 알림을 붙이고 2주를 돌려요"],
  ["review-reply", "환불해 드리겠습니다", "1인 사업자", "AI가 쓴 답글을 거르는 낱말을 정해요"],
] as const;

export default function SimList() {
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션"]]} title="도입 시뮬레이션"
        lede="가상 조직의 담당자가 되어 결정하고 채점받아요. 마치면 실제로 있었던 사건과 출처를 볼 수 있어요." />
      <ul className="rows">
        {SIMS.map(([path, title, org, what]) => (
          <li key={path}>
            <Link className="row" href={`/ax/sim/${path}/`}>
              <span className="tx"><b>{title}</b><span>{what}</span></span>
              <span className="meta">{org}</span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
