import Link from "next/link";
import AxDesignLab from "@/components/AxDesignLab";
import { PageHead } from "@/components/ui";
import "../study.css";

export const metadata = { title: "우리 회사에 맞는 AI 설계하기" };
export default function Lab() {
  return <div className="ax-study">
    <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["설계 실습"]]} title="우리 회사에 맞는 AI 설계하기"
      lede="사내 규정 검색 서비스를 만들어 보세요. 외부 API를 끄고, 사내 GPU가 없을 때도 답변 초안을 만들 수 있는지 확인해 보세요." />
    <AxDesignLab />
    <nav className="pn ax-pager" aria-label="이전, 다음 학습">
      <Link href="/ax/enterprise/"><span><small>이전 강의</small><b>기업 보안과 데이터 사용 정책</b></span></Link>
      <Link className="r" href="/ax/projects/intranet/"><span><small>다음 프로젝트</small><b>사내 지식 검색 실습</b></span></Link>
    </nav>
  </div>;
}
