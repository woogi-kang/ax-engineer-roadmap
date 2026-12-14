import Link from "next/link";
import { ArrowRight, BriefcaseBusiness, Network } from "lucide-react";
import { Entry, ProjectList } from "@/components/AxCourseLinks";
import { libCounts } from "@/lib/home";
import "./cases.css";

export const metadata = { title: "사례·자료" };

const cases = [
  ["협업", "회의록에서 승인할 후속 업무 찾기", "slack-meeting-actions"],
  ["재무", "법인카드 증빙으로 전표 초안 만들기", "corporate-card-expense"],
  ["고객 경험", "해외 고객의 의견에서 개선 과제 찾기", "beauty-d2c-voc"],
  ["물류", "재고가 부족할 때 발주와 창고 이동 비교하기", "inventory-exception-replenishment"],
  ["인사", "입사와 부서 이동에 맞춰 접근 권한 관리하기", "employee-lifecycle-access"],
];

const templates = [
  ["업무 분석 기록지", "workflow-discovery-card"],
  ["도입 후보 평가표", "use-case-scorecard"],
  ["실험 계획서", "experiment-card"],
  ["실행 범위와 승인 기준", "execution-contract"],
];

export default function Cases() {
  const counts = libCounts();
  return (
    <div className="ax-study cases-hub">
      <h1>사례·자료</h1>
      <nav className="study-actions" aria-label="사례와 자료 목록">
        <Link className="course-link" href="/library/">업무 사례 {counts.cases}개</Link>
        <Link className="course-link" href="/library/public/">공개 AX 사례 {counts.public}개</Link>
        <Link className="course-link" href="/library/failures/">실패·중단 사례 {counts.failures}개</Link>
        <Link className="course-link" href="/library/templates/">실무 템플릿 {counts.templates}개</Link>
      </nav>
      <Entry href="/library/jobs/" icon={BriefcaseBusiness} title="채용 현황" summary="AX·AI Agent·FDE 공고를 월별로 찾아보세요." />

      <h2 className="study-section">실습 데이터와 코드</h2>
      <ProjectList />
      <Entry icon={Network} href="/ax/lab/" title="기업 환경별 AI 설계 실습" />

      <h2 className="study-section">다른 업무에 적용하기</h2>
      <nav className="study-list" aria-label="업무 사례">
        {cases.map(([label, title, slug]) => (
          <Entry key={slug} label={label} title={title} href={`/library/cases/${slug}/`} />
        ))}
      </nav>
      <Link className="course-link" href="/library/">모든 업무 사례 보기 <ArrowRight size={15} aria-hidden /></Link>

      <h2 className="study-section">프로젝트 양식</h2>
      <nav className="study-list" aria-label="프로젝트 양식">
        {templates.map(([title, slug]) => (
          <Entry key={slug} title={title} href={`/library/templates/${slug}/`} />
        ))}
      </nav>
      <Link className="course-link" href="/library/templates/">모든 실무 템플릿 보기 <ArrowRight size={15} aria-hidden /></Link>
    </div>
  );
}
