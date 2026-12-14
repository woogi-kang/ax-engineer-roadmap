import Link from "next/link";
import { notFound } from "next/navigation";
import { ghBlob, readRmJson, roadmap } from "@/lib/roadmap";
import { scenarios } from "@/lib/ax-scenarios";
import StudyRows, { type StudyLink } from "../StudyRows";
import { PageHead, SecHead } from "@/components/ui";
import AxQuiz from "@/components/AxQuiz";
import { advanced, axNumber, lessons, projects } from "@/lib/ax";
import { lessonText } from "@/lib/study";
import LessonGraphic from "@/components/visuals/LessonGraphic";
import "../study.css";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => lessons.map(({slug}) => ({slug}));
const find = (slug: string) => lessons.find(l => l.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props) {
  const {title, summary} = find((await params).slug);
  return {title, description: summary};
}

// 직무 해설은 당시 확인한 공고예요. 모집 중인 자리로 오해하지 않게 기록 날짜를 함께 보여 줘요.
function evidence({ caseId, jobId }: typeof lessons[number]): StudyLink[] {
  const { publicCases, failures } = roadmap();
  const item = publicCases.find(c => c.id === caseId) ?? failures.find(c => c.id === caseId);
  type Job = { id: string; company: string; title_original: string; added_at: string };
  const job = readRmJson<{ postings: Job[] }>("research/hiring-signals.json").postings.find(p => p.id === jobId);
  if (!item || !job) throw new Error(`AX 강의에 연결한 사례와 공고를 확인하세요. ${caseId}, ${jobId}`);
  const record = "w" in item
    ? { href: `/library/public/${item.id}/`, title: item.org, summary: `공개 AX 사례 · ${item.w}` }
    : { href: `/library/failures/${item.id}/`, title: item.org, summary: `실패·중단 사례 · ${item.domain}` };
  return [
    record,
    { href: ghBlob(`research/hiring-signals.md#${job.id.toLowerCase()}`), title: `${job.company} · ${job.title_original}`,
      summary: `채용공고 기록 · ${job.added_at} 수록 · 현재 모집 여부는 회사에서 확인하세요.` },
  ];
}

export default async function Lesson({params}: Props) {
  const lesson = find((await params).slug);
  const i = lessons.indexOf(lesson);
  const [intro, body] = await lessonText(lesson.slug);
  const project = projects.find(p => p.slug === lesson.project)!;
  const extra = advanced.find(h => h.slug === lesson.extra);
  const to = (n: number) => ({href: `/ax/${lessons[n].slug}/`, title: `${axNumber(n)} · ${lessons[n].title}`});
  const prev = i ? {label: "이전 강의", ...to(i - 1)} : {label: "이전", href: "/ax/first-week/", title: "AX 엔지니어의 첫 출근"};
  const next = i + 1 < lessons.length ? {label: "다음 강의", ...to(i + 1)} : {label: "다음", href: "/ax/#projects", title: "프로젝트 선택"};
  const practice: StudyLink[] = [
    ...scenarios.filter(s => s.lesson === lesson.slug).map(s => ({
      href: `/ax/scenarios/${s.slug}/`, title: s.task, summary: `기업별 실무 시뮬레이션 · ${s.title}`,
    })),
    ...(["local", "enterprise"].includes(lesson.slug) ? [{href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기", summary: "설계 실습"}] : []),
    {href: `/ax/projects/${project.slug}/`, title: project.title, summary: lesson.practice},
    ...(extra ? [{href: `/tips/harness/${extra.slug}/`, title: extra.title, summary: extra.summary}] : []),
  ];
  return (
    <div className="ax-study chapter-reading">
      <PageHead crumb={[["AX 엔지니어링", "/ax/#lessons"], [`${axNumber(i)}강`]]} title={lesson.title} />
      <article className="ax-reading">
        <div className="ax-intro" dangerouslySetInnerHTML={{ __html: intro }}/>
        <LessonGraphic slug={lesson.slug} />
        <div className="prose" dangerouslySetInnerHTML={{ __html: body }}/>
      </article>
      <AxQuiz key={lesson.slug} quiz={lesson.quiz}/>
      <section className="sec">
        <SecHead title="이어서 실습하기" />
        <StudyRows label="이어서 실습하기" items={practice} />
      </section>
      <section className="sec">
        <SecHead title="기업 사례와 채용공고" />
        <StudyRows label="기업 사례와 채용공고" items={evidence(lesson)} />
      </section>
      <nav className="pn ax-pager" aria-label="이전, 다음 강의">
        <Link href={prev.href}><span><small>{prev.label}</small><b>{prev.title}</b></span></Link>
        <Link className="r" href={next.href}><span><small>{next.label}</small><b>{next.title}</b></span></Link>
      </nav>
    </div>
  );
}
