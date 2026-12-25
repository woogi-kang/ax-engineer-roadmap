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
  description: "한국의 조직 일곱 유형에서 AI를 들일 때 생기는 일을 직접 결정해 보는 시뮬레이션이에요.",
  noindex: true,
});

const SIMS = [
  ["consent", "93%가 동의한 카메라", "대기업", "동의서를 고치고 영상 요청이 와도 버티는지 봐요"],
  ["tool-usage", "고쳐서 늘어난 걸까요?", "대기업", "고친 도구와 견줄 도구를 정해 효과를 가려내요"],
  ["doc-access", "그 문서가 왜 검색돼요?", "대기업", "문서가 보인 까닭을 찾고 AI 검색에 열어 줄 범위를 정해요"],
  ["ai-call", "고객 대신 AI가 전화했어요", "공기업", "응대 규칙을 만들어 숨긴 통화 20건으로 채점해요"],
  ["call-queue", "쉬운 전화만 넘겼더니", "공기업", "전화를 나누고 고객센터의 하루를 돌려 봐요"],
  ["report-number", "30분이 3분이 됐다는 보고서", "공기업", "성과 숫자의 각주를 열고 보고서 문장을 고쳐요"],
  ["ai-interview", "떨어진 이유를 알려 주세요", "공기업", "AI 면접에서 남길 기록과 계약 조건을 정해요"],
  ["data-path", "데이터가 밖으로 나갑니까?", "정부기관", "질문이 지나는 길을 잇고 감사장에서 답해요"],
  ["budget-year", "10월에 예산이 떨어졌어요", "정부기관", "사용 규칙을 정하고 1년 치 사용료를 돌려 봐요"],
  ["fake-ruling", "그런 판결은 없습니다", "정부기관", "AI가 쓴 결정문의 판결을 확인하고 절차를 정해요"],
  ["coa-check", "서명란에 누구 이름을 쓰나", "중견기업", "성적서의 칸마다 누가 볼지 정하고 서명해요"],
  ["auto-order", "추천대로 시켰더니", "중견기업", "AI 추천 발주를 고칠 날과 그대로 둘 날을 정해요"],
  ["gauge", "계기판 사진 마흔 장", "중소기업", "판독기에 맡길 사진과 사람이 볼 사진을 나눠요"],
  ["acceptance", "검수 서류에 서명하기 전에", "중소기업", "납품된 프로그램을 눌러 보고 시험표를 만들어요"],
  ["work-order", "네 나라 말로 보낸 작업 지시", "중소기업", "지시 문장을 고치고 제대로 전해졌는지 확인해요"],
  ["silent-job", "닷새 동안 소식이 없었어요", "스타트업", "예약 작업에 알림을 붙이고 2주를 돌려요"],
  ["log-request", "에러 로그에 적힌 부탁", "스타트업", "AI가 혼자 할 일과 사람에게 물을 일을 나눠요"],
  ["restore-drill", "백업은 있다고 했잖아요", "스타트업", "백업을 되돌려 보고 다음 사고에 쓸 준비를 정해요"],
  ["review-reply", "환불해 드리겠습니다", "1인 사업자", "AI가 쓴 답글을 거르는 낱말을 정해요"],
  ["order-count", "주문 마흔 건이 서른일곱 건이 됐어요", "1인 사업자", "카톡 주문을 표로 옮기는 지시를 고쳐요"],
  ["ad-face", "써 본 적 없는 사람의 후기", "1인 사업자", "AI로 만든 광고 조각을 올리기 전에 가려내요"],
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
