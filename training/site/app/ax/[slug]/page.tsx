import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronRight } from "lucide-react";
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

export default async function Lesson({params}: Props) {
  const lesson = find((await params).slug);
  const i = lessons.indexOf(lesson);
  const [intro, body] = await lessonText(lesson.slug);
  const project = projects.find(p => p.slug === lesson.project)!;
  const extra = advanced.find(h => h.slug === lesson.extra);
  const to = (n: number) => ({href: `/ax/${lessons[n].slug}/`, title: `${axNumber(n)} · ${lessons[n].title}`});
  const prev = i ? {label: "이전 강의", ...to(i - 1)} : {label: "이전", href: "/ax/", title: "강의 목록"};
  const next = i + 1 < lessons.length ? {label: "다음 강의", ...to(i + 1)} : {label: "다음", href: "/ax/#projects", title: "프로젝트 선택"};
  const practice = [
    ...(["local", "enterprise"].includes(lesson.slug) ? [{href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기", meta: "설계 실습"}] : []),
    {href: `/ax/projects/${project.slug}/`, title: project.title, meta: "실무 프로젝트"},
    ...(extra ? [{href: `/tips/harness/${extra.slug}/`, title: extra.title, meta: "실전 심화"}] : []),
  ];
  return (
    <div className="ax-study">
      <PageHead crumb={[["AX 엔지니어링", "/ax/#lessons"], [`${axNumber(i)}강 · AX Desk ${lesson.version}`]]} title={lesson.title}
        lede={`Tier 1 실무 설계는 이 페이지에서 바로 진행하고, Tier 2 엔지니어링 실습은 labs/${lesson.lab}/ 코드 랩으로 검증합니다.`} />
      <article className="ax-reading">
        <div className="ax-intro" dangerouslySetInnerHTML={{ __html: intro }}/>
        <LessonGraphic slug={lesson.slug} />
        <div className="prose" dangerouslySetInnerHTML={{ __html: body }}/>
      </article>
      <AxQuiz key={lesson.slug} quiz={lesson.quiz}/>
      <section className="sec">
        <SecHead title="이어서 실습하기" />
        <nav className="rows" aria-label="이어서 실습하기">
          {practice.map(p => (
            <Link className="row" key={p.href} href={p.href}>
              <span className="tx"><strong>{p.title}</strong><span>{p.meta}</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          ))}
        </nav>
      </section>
      <nav className="pn ax-pager" aria-label="이전, 다음 강의">
        <Link href={prev.href}><span><small>{prev.label}</small><b>{prev.title}</b></span></Link>
        <Link className="r" href={next.href}><span><small>{next.label}</small><b>{next.title}</b></span></Link>
      </nav>
    </div>
  );
}
