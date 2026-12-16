import type { Metadata } from "next";
import Link from "next/link";
import AxDesignLab from "@/components/AxDesignLab";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
import { breadcrumbJsonLd, pageMeta, webAppJsonLd } from "@/lib/seo";
import "../study.css";

const DESC = "월 예산, 하루 요청 수, 개인정보와 사내 GPU 보유 여부에 따라 사내 검색·외부 API·사내 모델 중 가능한 구조를 비교해요.";

export const metadata: Metadata = pageMeta({
  path: "/ax/lab/",
  title: "기업 AI 아키텍처 설계 · GPU·예산·보안 시뮬레이터",
  description: DESC,
  keywords: ["기업 AI 아키텍처 설계", "로컬 LLM vs 외부 API", "사내 RAG 설계", "AI 인프라 비용 시뮬레이터"],
});
export default function Lab() {
  return <div className="ax-study">
    <JsonLd
      data={[
        breadcrumbJsonLd([
          ["AX 엔지니어링", "/ax/"],
          ["우리 회사에 맞는 AI 설계하기", "/ax/lab/"],
        ]),
        webAppJsonLd({
          name: "우리 회사에 맞는 AI 설계하기",
          description: DESC,
          path: "/ax/lab/",
        }),
      ]}
    />
    <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["설계 실습"]]} title="우리 회사에 맞는 AI 설계하기"
      lede="사내 규정 검색 서비스를 만들어 보세요. 외부 API를 끄고, 사내 GPU가 없을 때도 답변 초안을 만들 수 있는지 확인해 보세요." />
    <AxDesignLab />
    <section className="ax-guide" aria-labelledby="lab-guide">
      <h2 id="lab-guide">확인해 볼 순서</h2>
      <p>시나리오 버튼을 눌러 보거나 조건을 직접 바꾸며 세 가지를 차례로 확인해 보세요.</p>
      <ol>
        <li><strong>보안 우선 사내 문의</strong>를 누르고 선택된 방식과 월 비용을 확인해요.</li>
        <li><strong>사내 GPU 보유</strong>와 <strong>개인정보 포함</strong>을 모두 껐을 때 외부 API를 쓸 수 있는지 봐요.</li>
        <li><strong>사내 GPU 보유</strong>를 다시 켜고 하루 요청을 <strong>3,000건</strong>으로 늘리면 초안 작성이 왜 멈추는지 확인해요.</li>
      </ol>
    </section>
    <nav className="pn ax-pager" aria-label="이전, 다음 학습">
      <Link href="/ax/enterprise/"><span><small>이전 강의</small><b>기업 환경과 보안</b></span></Link>
      <Link className="r" href="/ax/projects/intranet/"><span><small>다음 프로젝트</small><b>사내 지식 검색 실습</b></span></Link>
    </nav>
  </div>;
}
