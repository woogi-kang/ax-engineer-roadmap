import AxDesignLab from "@/components/AxDesignLab";
import { PageLabel, Sequence } from "@/components/AxCourseLinks";

export const metadata = { title: "우리 회사에 맞는 AI 설계하기" };
export default function Lab() {
  return <div className="ax-study">
    <PageLabel href="/ax/" area="AX 엔지니어링" label="설계 실습" />
    <h1 className="page-title">우리 회사에 맞는 AI 설계하기</h1>
    <p className="lede">사내 규정 검색 서비스를 만들어 보세요. 외부 API를 끄고, 사내 GPU가 없을 때도 답변 초안을 만들 수 있는지 확인해 보세요.</p>
    <AxDesignLab />
    <Sequence prev={{href: "/ax/enterprise/", title: "기업 환경과 보안"}} next={{href: "/ax/projects/intranet/", title: "사내 지식 검색 실습"}} />
  </div>;
}
