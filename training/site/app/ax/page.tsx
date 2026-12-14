import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import { axNumber, lessonGroups, lessons, projects } from "@/lib/ax";
import { roadmap } from "@/lib/roadmap";
import { TEMPLATE_DESC } from "../library/templates/desc";
import FilterChips from "@/components/FilterChips";
import StudyRows from "./StudyRows";
import "./study.css";

export const metadata = {
  title: "AX 엔지니어링",
  description: "가상 회사에 합류해 현업의 요청을 듣고 업무 환경과 보안 정책에 맞는 첫 실험을 설계해요.",
};

export default function Ax() {
  const stages = lessonGroups.map(g => ({ value: g.items[0].slug, label: g.title }));
  const course = lessonGroups.flatMap((g, i) => g.items.map(l => ({
    group: stages[i].value, no: axNumber(lessons.indexOf(l)), href: `/ax/${l.slug}/`, title: l.title, summary: l.summary,
  })));
  const templates = roadmap().templates.filter(t =>
    ["company-environment", "workflow-discovery-card", "use-case-scorecard", "experiment-card"].includes(t.slug)
  );

  return (
    <div className="ax-study">
      <PageHead title="AX 엔지니어링" lede="첫 출근 날, 세 팀이 AI 도입을 요청했어요. 회사에서 쓰는 도구와 자료를 살펴보고 어떤 일부터 바꿀지 정해 보세요." />
      <section id="practice-start">
        <SecHead title="상황별 실습" right={<a href="#lessons">강의 바로 가기 <ChevronRight aria-hidden /></a>} />
        <StudyRows label="상황별 실습" items={[
          { href: "/ax/first-week/", title: "AX 엔지니어의 첫 출근", summary: "마케팅팀, 운영팀, 개발팀을 만나 금요일에 제출할 첫 실험 제안서를 써요." },
          { href: "/ax/scenarios/", title: "기업별 실무 시뮬레이션", summary: "마케팅 대행사나 금융기관을 골라 업무 환경과 보안 정책에 맞는 방법을 찾아요." },
        ]} />
      </section>
      <section className="sec" id="lessons">
        <SecHead title="강의" right={<a href="#projects">실무 프로젝트 <ChevronRight aria-hidden /></a>} />
        <div className="filters">
          <FilterChips target="#lessons" param="stage" label="학습 단계" options={stages} />
        </div>
        <StudyRows label="AX 강의" items={course} />
      </section>
      <section className="sec" id="projects">
        <SecHead title="실무 프로젝트" />
        <StudyRows label="AX 프로젝트" items={projects.map((p, i) => ({
          no: axNumber(i), href: `/ax/projects/${p.slug}/`, title: p.title, summary: p.summary,
        }))} />
      </section>
      <section className="sec" id="lab">
        <SecHead title="기업 환경 설계 실습" />
        <StudyRows label="기업 환경 설계 실습" items={[
          { href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기", summary: "예산과 외부 통신 허용 여부, GPU 보유 조건을 바꿔 사내 규정 검색 시스템을 설계해요." },
        ]} />
      </section>
      <section className="sec" id="templates">
        <SecHead title="실무 템플릿" right={<Link href="/library/templates/">모두 보기 <ChevronRight aria-hidden /></Link>} />
        <StudyRows label="실무 템플릿" items={templates.map(t => ({
          href: `/library/templates/${t.slug}/`, title: t.t, summary: TEMPLATE_DESC[t.slug],
        }))} />
      </section>
    </div>
  );
}
