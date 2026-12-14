import Link from "next/link";
import { notFound } from "next/navigation";
import StudyRows from "../../StudyRows";
import { PageHead, SecHead } from "@/components/ui";
import { lessons, projects } from "@/lib/ax";
import { scenarios } from "@/lib/ax-scenarios";
import Decisions from "./Decisions";
import "../../study.css";
import "./scenario.css";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => scenarios.map(({ slug }) => ({ slug }));
const find = (slug: string) => scenarios.find(item => item.slug === slug) ?? notFound();

export async function generateMetadata({ params }: Props) {
  const { title, task, summary } = find((await params).slug);
  return { title: `${title} · ${task}`, description: summary };
}

export default async function ScenarioPage({ params }: Props) {
  const scenario = find((await params).slug);
  const { title, task, role, summary, stack, policy, owner } = scenario;
  const lesson = lessons.find(l => l.slug === scenario.lesson);
  const project = projects.find(p => p.slug === scenario.project);
  if (!lesson || !project) throw new Error(`${title}에 연결할 강의나 프로젝트가 없어요.`);

  const i = scenarios.indexOf(scenario);
  const prev = scenarios[i - 1];
  const next = scenarios[i + 1];
  return (
    <div className="ax-study">
      <PageHead
        crumb={[["AX 엔지니어링", "/ax/"], ["기업별 실무 시뮬레이션", "/ax/scenarios/"], [title]]}
        title={task}
        lede={role}
      />
      <section className="scenario-brief">
        <SecHead title="회사에서 확인한 내용" />
        <dl>
          <div><dt>업무 환경</dt><dd>{stack}</dd></div>
          <div><dt>AI 사용 기준</dt><dd>{policy}</dd></div>
          <div><dt>담당자와 승인</dt><dd>{owner}</dd></div>
        </dl>
        <p>이 회사의 계약과 정책은 실습을 위해 가정했어요.</p>
      </section>
      <Decisions key={scenario.slug}
        first={<SecHead title="어떤 방법을 제안할까요?" />}
        second={<SecHead title="조건이 바뀌었어요" />}
        request={summary} choices={scenario.choices} update={scenario.update} changes={scenario.changes}
        measure={scenario.measure}
      />
      <section className="sec">
        <SecHead title="이어서 실습하기" />
        <StudyRows label="관련 강의와 실무 프로젝트" items={[
          { href: `/ax/${lesson.slug}/`, title: lesson.title, summary: lesson.summary },
          { href: `/ax/projects/${project.slug}/`, title: project.title, summary: scenario.practice },
        ]} />
      </section>
      <nav className="pn ax-pager" aria-label="이전, 다음 실습">
        <Link href={prev ? `/ax/scenarios/${prev.slug}/` : "/ax/first-week/"}>
          <span><small>이전 실습</small><b>{prev?.title ?? "AX 엔지니어의 첫 출근"}</b></span>
        </Link>
        <Link className="r" href={next ? `/ax/scenarios/${next.slug}/` : "/ax/scenarios/"}>
          <span><small>{next ? "다음 실습" : "실습 목록"}</small><b>{next?.title ?? "기업별 실무 시뮬레이션"}</b></span>
        </Link>
      </nav>
    </div>
  );
}
